# Page: GDB Dashboard Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)
- [README.md](README.md)

</details>



This document provides instructions for installing and configuring GDB Dashboard. It covers the installation prerequisites, basic installation steps, initialization process, and configuration options. For information about using dashboard features and commands, see the [Command Reference](#5).

## Installation Prerequisites

Before installing GDB Dashboard, ensure you have:

- GDB with Python support (GDB 7.7 or later recommended)
- Python 2.7+ or Python 3.x
- (Optional) Pygments for syntax highlighting

Sources: [README.md:9-22]()

## Basic Installation

The simplest way to install GDB Dashboard is to download the `.gdbinit` file to your home directory:

```bash
wget -P ~ https://github.com/cyrus-and/gdb-dashboard/raw/master/.gdbinit
```

Alternatively, you can clone the repository and create a symbolic link to the `.gdbinit` file:

```bash
git clone https://github.com/cyrus-and/gdb-dashboard.git
ln -sf $(pwd)/gdb-dashboard/.gdbinit ~/.gdbinit
```

Sources: [README.md:11-15]()

## Optional Components

### Pygments for Syntax Highlighting

To enable syntax highlighting in the dashboard, install the Pygments library:

```bash
pip install pygments
```

The dashboard automatically detects and uses Pygments if available. Syntax highlighting is controlled through the `syntax_highlighting` attribute:

```
dashboard -style syntax_highlighting 'monokai'
```

To see all available highlighting styles:

```
python from pygments.styles import *
python for style in get_all_styles(): print(style)
```

Sources: [README.md:17-21](), [.gdbinit:53-62]()

## Initialization Process

### How GDB Dashboard Starts

When GDB starts, it processes the `.gdbinit` file, which initializes the dashboard through the following steps:

1. The `Dashboard.start()` method creates a global `dashboard` instance
2. Python configuration files are parsed from configuration directories
3. Dashboard modules are loaded via `Dashboard.get_modules()`
4. GDB configuration files are parsed
5. Event handlers are registered for program execution events (continue, stop, exit)
6. GDB's pagination is disabled with `set pagination off`

Sources: [.gdbinit:582-601]()

### Dashboard Initialization Workflow

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant Modules
    
    User->>GDB: Start GDB
    GDB->>Dashboard: Load ".gdbinit"
    Dashboard->>Dashboard: "Dashboard.start()"
    Dashboard->>Dashboard: "Dashboard.parse_inits(True)"
    Dashboard->>Dashboard: "Dashboard.get_modules()"
    Dashboard->>Dashboard: "dashboard.load_modules()"
    Dashboard->>Dashboard: "Dashboard.parse_inits(False)"
    Dashboard->>GDB: "gdb.events.cont.connect(on_continue)"
    Dashboard->>GDB: "gdb.events.stop.connect(on_stop)"
    Dashboard->>GDB: "gdb.events.exited.connect(on_exit)"
    
    User->>GDB: Run/continue program
    GDB->>Dashboard: Fire continue event
    Dashboard->>Dashboard: "dashboard.on_continue()"
    
    GDB->>Dashboard: Fire stop event (breakpoint/step)
    Dashboard->>Dashboard: "dashboard.on_stop()"
    Dashboard->>Dashboard: "dashboard.render()"
    loop For each module
        Dashboard->>Modules: "module.lines(width, height, style_changed)"
        Modules-->>Dashboard: Return content lines
    end
    Dashboard->>User: Display formatted dashboard
```

Sources: [.gdbinit:582-601](), [.gdbinit:424-438](), [.gdbinit:436-439](), [.gdbinit:440-456](), [.gdbinit:492-577]()

## Configuration System

### Configuration Directories

GDB Dashboard searches for configuration files in the following directories (in order):

1. `/etc/gdb-dashboard`
2. `${XDG_CONFIG_HOME}/gdb-dashboard` (defaults to `~/.config/gdb-dashboard`)
3. `~/Library/Preferences/gdb-dashboard`
4. `~/.gdbinit.d`

These directories are searched for both Python files (`.py`) and GDB command files. Python files are loaded first, followed by GDB command files, all in alphabetical order.

Sources: [.gdbinit:640-659]()

### Configuration Flow

```mermaid
flowchart TD
    Start["Start GDB"] --> LoadGDBinit["Load .gdbinit file"]
    LoadGDBinit --> ParsePython["Dashboard.parse_inits(True)"]
    ParsePython --> LoadModules["dashboard.load_modules()"]
    LoadModules --> ParseGDB["Dashboard.parse_inits(False)"]
    ParseGDB --> Ready["Dashboard ready"]
    
    subgraph "Configuration Methods"
        CLI["dashboard -style commands"]
        SaveConfig["Dashboard.ConfigurationCommand"]
        ConfigFiles["Custom .gdbinit.d files"]
    end
    
    subgraph "Configuration Directories"
        EtcDir["/etc/gdb-dashboard"]
        XdgDir["${XDG_CONFIG_HOME}/gdb-dashboard"]
        LibDir["~/Library/Preferences/gdb-dashboard"]
        GdbInitDir["~/.gdbinit.d"]
    end
    
    Ready --> CLI
    CLI --> SaveConfig
    SaveConfig --> ConfigFiles
    
    EtcDir --> ParsePython
    XdgDir --> ParsePython
    LibDir --> ParsePython
    GdbInitDir --> ParsePython
```

Sources: [.gdbinit:640-659](), [.gdbinit:800-861]()

### Dashboard Attributes

The dashboard has various global attributes that can be configured using the `dashboard -style` command. Here are some key attributes:

| Attribute | Description | Default Value | Type |
|-----------|-------------|--------------|------|
| ansi | Control the ANSI output of the dashboard | True | bool |
| syntax_highlighting | Pygments style for syntax highlighting | 'monokai' | string |
| discard_scrollback | Discard the scrollback buffer at each redraw | True | bool |
| compact_values | Display complex objects in a single line | True | bool |
| max_value_length | Maximum length of displayed values before truncation | 100 | int |
| dereference | Annotate pointers with the pointed value | True | bool |
| prompt | GDB prompt format string | '{status}' | string |

Sources: [.gdbinit:42-187]()

### Module-specific Configuration

Each module has its own configurable attributes, accessible via `dashboard <module> -style`:

```
dashboard source -style height 20
dashboard assembly -style opcodes True
```

Each module defines its attributes using the `attributes()` method, which returns a dictionary of available attributes with their documentation, default values, and types.

Sources: [.gdbinit:1124-1148](), [.gdbinit:762]()

### Saving Configuration

You can save your current dashboard configuration to a file using:

```
dashboard -configuration ~/.gdbinit.d/my_config
```

This creates a file with GDB commands that recreate your current setup. When GDB starts next time, it will load this configuration automatically.

Sources: [.gdbinit:800-861]()

## Dashboard Layout Configuration

The dashboard layout can be customized using the `dashboard -layout` command, which accepts a space-separated list of module names. Each module can be prefixed with `!` to disable it by default.

```
dashboard -layout source assembly !variables stack
```

To reset to the default layout:

```
dashboard -layout !
```

To view the current layout:

```
dashboard -layout
```

Sources: [.gdbinit:934-1017]()

## Module Output Configuration

Each module's output can be directed to a specific file or TTY using the `-output` command:

```
dashboard -output /dev/pts/1
dashboard source -output /tmp/source.txt
```

To reset a module to use the default output:

```
dashboard source -output
```

Sources: [.gdbinit:862-906]()

## Verifying Installation

To verify that the dashboard is installed correctly:

1. Start GDB: `gdb`
2. Load a program: `file my_program`
3. Run the program with a breakpoint: `start`
4. The dashboard should appear automatically when the program stops

If the dashboard doesn't appear, you can:
- Check if it's enabled: `dashboard -enabled`
- Manually display it: `dashboard`
- Enable it: `dashboard -enabled on`

Sources: [README.md:23]()

## Troubleshooting

### Dashboard Not Appearing

If the dashboard doesn't appear:

1. Check if GDB has Python support: `python print("Python works")`
2. Ensure the `.gdbinit` file is in your home directory
3. Check if the dashboard is enabled: `dashboard -enabled`
4. Try manually refreshing the dashboard: `dashboard`

### Syntax Highlighting Not Working

If syntax highlighting is not working:

1. Check if Pygments is installed: `pip list | grep Pygments`
2. Verify the `syntax_highlighting` attribute is set to a valid style: `dashboard -style syntax_highlighting`
3. Try a different style: `dashboard -style syntax_highlighting 'default'`

Sources: [.gdbinit:198-216]()

### Custom Configuration Not Loading

If your custom configuration is not being loaded:

1. Check if the configuration files are in one of the recognized directories
2. Ensure the files have the correct permissions
3. Try loading the configuration file directly: `source ~/.gdbinit.d/my_config`

Sources: [.gdbinit:640-659]()

---

# Page: Dashboard Architecture

# Dashboard Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



This document explains the internal architecture of the GDB Dashboard system, including its core components and how they interact. The dashboard provides a modular visual interface for GDB by organizing debugging information into distinct modules that update dynamically during the debugging session.

For information about specific modules, see [Dashboard Modules](#4). For how to use the command system, see [Command Reference](#5).

## Core Architecture

The GDB Dashboard is built as an extension to GDB using its Python API. It follows a modular architecture consisting of these primary components:

```mermaid
classDiagram
    class Dashboard {
        +modules: list
        +output: file
        +enabled: bool
        +start()
        +render()
        +redisplay()
        +on_continue()
        +on_stop()
        +on_exit()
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
        +name: string
        +enabled: bool
        +output: file
        +instance: Module
    }

    class GDBEvents {
        +cont
        +stop
        +exited
    }
    
    Dashboard --> "0..*" ModuleInfo : contains
    ModuleInfo --> "1" Module : wraps
    Dashboard --> GDBEvents : subscribes
    
    class DashboardCommands {
        +ConfigurationCommand
        +OutputCommand
        +EnabledCommand
        +LayoutCommand
        +StyleCommand
    }
    
    Dashboard --> DashboardCommands : implements
```

The Dashboard class is the central component that coordinates all dashboard activities. It:

1. Initializes the dashboard system
2. Registers event handlers with GDB
3. Loads and manages modules
4. Handles command processing
5. Renders the output display

Sources: [.gdbinit:404-478](), [.gdbinit:582-602]()

## Initialization Process

When GDB starts, the Dashboard initialization process follows these steps:

```mermaid
sequenceDiagram
    participant GDB
    participant Dashboard
    participant PythonInits
    participant Modules
    participant GDBInits
    
    GDB->>Dashboard: Load .gdbinit
    Dashboard->>Dashboard: Dashboard.start()
    Dashboard->>Dashboard: Create dashboard instance
    Dashboard->>Dashboard: Set custom prompt
    Dashboard->>Dashboard: Inhibit display temporarily
    Dashboard->>PythonInits: Parse Python init files
    Dashboard->>Modules: Get available modules
    Dashboard->>Dashboard: Load modules
    Dashboard->>GDBInits: Parse GDB init files
    Dashboard->>Dashboard: Remove display inhibition
    Dashboard->>GDB: Set pagination off
    Dashboard->>Dashboard: Redisplay if enabled
```

The initialization process is handled by the `Dashboard.start()` static method, which:

1. Creates the dashboard instance
2. Sets up a custom GDB prompt
3. Parses initialization files in a specific order
4. Loads available modules
5. Sets up GDB settings
6. Displays the dashboard if enabled

Sources: [.gdbinit:582-602](), [.gdbinit:639-674]()

## Module System

Modules are the building blocks of the dashboard that display specific types of debugging information. The module system follows this architecture:

```mermaid
classDiagram
    class Dashboard {
        +modules: list
        +load_modules()
    }
    
    class Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class ModuleInfo {
        +name: string
        +enabled: bool
        +output: file
        +instance: Module
        +add_main_command()
        +add_output_command()
        +add_style_command()
        +add_subcommands()
    }
    
    Dashboard --> "0..*" ModuleInfo : contains
    ModuleInfo --> "1" Module : wraps
    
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

The module system consists of:

1. The **Module base class** - Defines the interface for all dashboard modules
2. **ModuleInfo** - Wraps module instances with metadata and command handling
3. **Concrete module classes** - Implement specific debugging information display

During initialization, the Dashboard:
- Scans the global scope for classes that inherit from `Dashboard.Module`
- Creates instances of each module and wraps them in `ModuleInfo` objects
- Adds module-specific commands to GDB

When the dashboard is rendered, each module's `lines()` method is called to generate its content, which is then composited into the final display.

Sources: [.gdbinit:475-480](), [.gdbinit:661-674](), [.gdbinit:725-786](), [.gdbinit:1092-1166]()

## Event Handling System

The dashboard uses GDB's event system to automatically update the display in response to program execution events.

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant Modules
    
    Note over Dashboard: During Initialization
    Dashboard->>GDB: Register event handlers
    
    Note over User,Modules: Runtime Events
    
    User->>GDB: run/continue program
    GDB->>Dashboard: Fire continue event
    Dashboard->>Dashboard: on_continue()
    Dashboard->>GDB: Clear screen & show Output/messages area
    
    GDB->>Dashboard: Fire stop event (breakpoint/step)
    Dashboard->>Dashboard: on_stop()
    Dashboard->>Dashboard: render()
    loop For each module
        Dashboard->>Modules: lines(width, height, style_changed)
        Modules-->>Dashboard: Return content lines
    end
    Dashboard->>User: Display formatted dashboard
    
    User->>GDB: Exit program
    GDB->>Dashboard: Fire exit event
    Dashboard->>Dashboard: on_exit()
    Dashboard->>GDB: Reset terminal state
```

The Dashboard class connects to GDB events during the `enable()` method:
- **cont event** - Triggered when program execution continues, handled by `on_continue()`
- **stop event** - Triggered when program execution stops, handled by `on_stop()`
- **exited event** - Triggered when the program exits, handled by `on_exit()`

These event handlers ensure that the dashboard display is always up-to-date with the program state and properly manages terminal display areas.

Sources: [.gdbinit:424-455](), [.gdbinit:457-473]()

## Command System

The dashboard implements a hierarchical command system that allows users to control both global dashboard behavior and module-specific functionality.

```mermaid
classDiagram
    class Dashboard {
        +modules: list
    }
    
    class DashboardCommand {
        +invoke(arg, from_tty)
    }
    
    class ConfigurationCommand {
        +invoke(arg, from_tty)
        +dump()
    }
    
    class OutputCommand {
        +invoke(arg, from_tty)
    }
    
    class EnabledCommand {
        +invoke(arg, from_tty)
        +complete(text, word)
    }
    
    class LayoutCommand {
        +invoke(arg, from_tty)
        +reset()
        +show()
        +layout(directives)
        +complete(text, word)
    }
    
    class StyleCommand {
        +invoke(arg, from_tty)
        +add_styles()
    }
    
    class ModuleInfo {
        +name: string
        +prefix: string
        +add_main_command()
        +add_output_command()
        +add_style_command()
        +add_subcommands()
    }
    
    Dashboard --|> DashboardCommand
    Dashboard --> ConfigurationCommand
    Dashboard --> OutputCommand
    Dashboard --> EnabledCommand
    Dashboard --> LayoutCommand
    Dashboard --> StyleCommand
    Dashboard --> "0..*" ModuleInfo
    
    ModuleInfo --> OutputCommand
    ModuleInfo --> StyleCommand
    ModuleInfo --> "0..*" ModuleCommand
    
    class ModuleCommand {
        +invoke(arg, from_tty)
    }
```

The command system has two main parts:

1. **Global dashboard commands**:
   - `dashboard` - Main command that redisplays the dashboard
   - `dashboard -configuration` - Dumps or saves dashboard configuration
   - `dashboard -output` - Sets output file/TTY for the dashboard
   - `dashboard -enabled` - Enables or disables the dashboard
   - `dashboard -layout` - Sets or shows the dashboard layout
   - `dashboard -style` - Manages dashboard styles

2. **Module-specific commands**:
   - `dashboard <module>` - Toggles a specific module visibility
   - `dashboard <module> -output` - Sets output file/TTY for a module
   - `dashboard <module> -style` - Manages module styles
   - `dashboard <module> <command>` - Module-specific commands (e.g., `dashboard source scroll`)

Each command is implemented as a GDB command object registered through the GDB Python API. The Dashboard uses a helper method `create_command()` to simplify the process of registering these commands.

Sources: [.gdbinit:407-414](), [.gdbinit:677-691](), [.gdbinit:736-786](), [.gdbinit:789-933]()

## Rendering System

The dashboard's rendering system is responsible for collecting the output from all modules and compositing it into a unified display.

```mermaid
flowchart TD
    A["Dashboard.render()"] --> B{Is program running?}
    B -->|No| Z[Exit - nothing to render]
    B -->|Yes| C[Collect module information]
    C --> D[Group modules by output destination]
    D --> E[Loop through each output destination]
    E --> F[Determine terminal size]
    F --> G[Clear screen if needed]
    G --> H{Any enabled modules?}
    H -->|No| I[Display warning message]
    H -->|Yes| J[Process modules]
    J --> K[Loop through each module]
    K --> L{Module enabled?}
    L -->|No| K
    L -->|Yes| M["Call module.lines()"]
    M --> N[Create divider]
    N --> O[Add content to buffer]
    O --> K
    K --> P[Add final divider if main terminal]
    P --> Q[Write buffer to output]
    Q --> E
    E --> R[End rendering]
```

The rendering process occurs in the `render()` method and follows these steps:

1. Check if the debugged program is running
2. Collect information about all modules and their output destinations
3. For each output destination:
   - Determine the terminal size
   - Clear the screen if needed
   - For each enabled module:
     - Call the module's `lines()` method to get content
     - Create a divider with the module's label
     - Add the content to the output buffer
   - Write the formatted output to the destination

The rendering system handles multiple output destinations (including files and the main terminal), dynamically adapts to terminal size, and gracefully handles errors in module content generation.

Sources: [.gdbinit:492-578]()

## Configuration System

The dashboard's configuration system manages both runtime configuration and persistent settings through configuration files.

```mermaid
flowchart TD
    A[Configuration Sources] --> B[Init Files]
    A --> C[Command Line]
    
    B --> D[System init files]
    B --> E[User init files]
    
    D --> D1["/etc/gdb-dashboard/*.py"]
    D --> D2["/etc/gdb-dashboard/*.gdb"]
    
    E --> E1["~/.config/gdb-dashboard/*.py"]
    E --> E2["~/.config/gdb-dashboard/*.gdb"]
    E --> E3["~/Library/Preferences/gdb-dashboard/*.py"]
    E --> E4["~/Library/Preferences/gdb-dashboard/*.gdb"]
    E --> E5["~/.gdbinit.d/*.py"]
    E --> E6["~/.gdbinit.d/*.gdb"]
    
    C --> F[Dashboard Attributes]
    C --> G[Module Attributes]
    
    F --> H[R.attributes]
    G --> I[module.attributes]
    
    J[Configuration Command] --> K[Save Configuration]
    K --> L[Write to file]
    
    D1 --> M[Python Initialization]
    D2 --> N[GDB Initialization]
    E1 --> M
    E2 --> N
    E3 --> M
    E4 --> N
    E5 --> M
    E6 --> N
    
    M --> O[Load dashboard components]
    N --> O
    O --> P[Apply configuration]
```

The configuration system has several key components:

1. **Initialization files**:
   - Python initialization files (`.py`) loaded before modules
   - GDB initialization files (other extensions) loaded after modules
   - Files loaded from system and user-specific locations

2. **Attributes**:
   - Global dashboard attributes in the `R` class
   - Module-specific attributes in each module's `attributes()` method
   - Attributes have metadata including documentation, type, and validation

3. **Configuration command**:
   - `dashboard -configuration` dumps current configuration
   - Can save configuration to a file for persistence
   - Saved configurations can be loaded at startup

The initialization process occurs in two phases:
1. Python files are loaded first to set up the dashboard components
2. GDB files are loaded after modules are initialized

This allows for proper setup of the dashboard system before applying user-specific configuration.

Sources: [.gdbinit:40-188](), [.gdbinit:639-659](), [.gdbinit:800-860]()

## Styling System

The dashboard implements a flexible styling system for customizing its appearance.

```mermaid
classDiagram
    class R {
        +attributes()
        +ansi: bool
        +syntax_highlighting: string
        +discard_scrollback: bool
        +compact_values: bool
        +max_value_length: int
        +value_truncation_string: string
        +dereference: bool
        +prompt: string
        +prompt_running: string
        +prompt_not_running: string
        +omit_divider: bool
        +divider_fill_char_primary: string
        +divider_fill_char_secondary: string
        +divider_fill_style_primary: string
        +divider_fill_style_secondary: string
        +divider_label_style_on_primary: string
        +divider_label_style_on_secondary: string
        +divider_label_style_off_primary: string
        +divider_label_style_off_secondary: string
        +divider_label_skip: int
        +divider_label_margin: int
        +divider_label_align_right: bool
        +style_selected_1: string
        +style_selected_2: string
        +style_low: string
        +style_high: string
        +style_error: string
        +style_critical: string
    }
    
    class StyleCommand {
        +invoke(arg, from_tty)
        +add_styles()
    }
    
    class Beautifier {
        +process(source)
    }
    
    class ansi {
        <<function>>
    }
    
    StyleCommand --> R : manages
    ansi --> R : uses styles
    Beautifier --> R : uses styles
    
    class Module {
        +attributes()
    }
    
    StyleCommand --> Module : manages
```

The styling system consists of:

1. **R class** - Contains default styles and attributes for the dashboard
2. **StyleCommand** - Handles style-related commands and attribute management
3. **Beautifier** - Provides syntax highlighting using Pygments
4. **ansi function** - Formats text with ANSI color codes

Styles can be customized at runtime using:
- `dashboard -style <attribute> <value>` for global styles
- `dashboard <module> -style <attribute> <value>` for module-specific styles

Each style attribute has associated documentation, type information, and validation logic, providing a robust system for customizing the dashboard appearance.

Sources: [.gdbinit:40-188](), [.gdbinit:192-227](), [.gdbinit:232-236](), [.gdbinit:1023-1090]()

## Dashboard-Module Interface

Modules interact with the dashboard through a well-defined interface implemented by the `Module` base class.

```mermaid
sequenceDiagram
    participant Dashboard
    participant ModuleInfo
    participant ModuleInstance
    
    Note over Dashboard,ModuleInstance: Initialization Phase
    Dashboard->>+ModuleInfo: new ModuleInfo(module)
    ModuleInfo->>+ModuleInstance: new Module()
    ModuleInstance-->>-ModuleInfo: instance
    ModuleInfo->>ModuleInfo: add_main_command()
    ModuleInfo->>ModuleInfo: add_output_command()
    ModuleInfo->>ModuleInfo: add_style_command()
    ModuleInfo->>ModuleInfo: add_subcommands()
    ModuleInfo-->>-Dashboard: moduleInfo
    
    Note over Dashboard,ModuleInstance: Rendering Phase
    Dashboard->>+ModuleInfo: enabled?
    ModuleInfo-->>-Dashboard: true/false
    Dashboard->>+ModuleInstance: lines(width, height, style_changed)
    ModuleInstance-->>-Dashboard: content lines
    Dashboard->>+ModuleInstance: label()
    ModuleInstance-->>-Dashboard: module label
    
    Note over Dashboard,ModuleInstance: Command Phase
    Dashboard->>+ModuleInstance: attributes()
    ModuleInstance-->>-Dashboard: attribute definitions
    Dashboard->>+ModuleInstance: commands()
    ModuleInstance-->>-Dashboard: command definitions
```

The interface between the dashboard and modules includes:

1. **Required Methods**:
   - `label()` - Returns the module label for the divider
   - `lines(term_width, term_height, style_changed)` - Generates module content
   - `attributes()` - Returns dictionary of configurable attributes
   - `commands()` - Returns dictionary of module-specific commands

2. **ModuleInfo wrapper**:
   - Wraps each module instance with metadata
   - Creates GDB commands for the module
   - Manages module state (enabled/disabled, output)

This interface provides a clean separation between the dashboard core and the individual modules, allowing modules to focus on their specific debugging information display without worrying about dashboard infrastructure.

Sources: [.gdbinit:725-786](), [.gdbinit:1092-1166]()

## Summary

The GDB Dashboard architecture follows a modular design that separates concerns effectively:

1. **Core Dashboard** - Manages initialization, events, and rendering
2. **Module System** - Provides extensibility through independent modules
3. **Command System** - Offers a consistent interface for configuration
4. **Event System** - Ensures automatic updates during debugging
5. **Configuration System** - Supports customization and persistence
6. **Styling System** - Allows for visual appearance customization

This architecture makes the dashboard both powerful and flexible, enabling users to tailor their debugging experience while maintaining a clean codebase.

Sources: [.gdbinit:404-602]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Module System forms the foundation of the GDB Dashboard's extensible architecture. This document details the design, implementation, and interaction patterns of the module system that allows the dashboard to display various information panels called "modules" during debugging sessions. For information about specific modules like Source or Variables, see [Dashboard Modules](#4).

## Overview of the Module System

The GDB Dashboard uses a modular architecture where each piece of displayed information is encapsulated in a separate "module". The Module System provides a standardized way to define, register, load, and display these modules. Each module is responsible for displaying specific debugging information, such as source code, assembly instructions, variables, or stack traces.

The system is designed with extensibility in mind, allowing both built-in modules to function consistently and enabling users to create custom modules that integrate seamlessly with the dashboard.

```mermaid
classDiagram
    class Dashboard {
        +modules: list
        +load_modules(modules)
        +render()
        +get_modules()
    }
    
    class ModuleInfo {
        +name: string
        +enabled: boolean
        +output: string
        +instance: Module
        +prefix: string
        +doc: string
        +add_main_command()
        +add_output_command()
        +add_style_command()
        +add_subcommands()
    }
    
    class "Module(Abstract)" {
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    Dashboard "1" --* "many" ModuleInfo : contains
    ModuleInfo "1" --* "1" "Module(Abstract)" : wraps
    "Module(Abstract)" <|-- "SourceModule"
    "Module(Abstract)" <|-- "AssemblyModule"
    "Module(Abstract)" <|-- "VariablesModule"
    "Module(Abstract)" <|-- "..."
```

Sources: [.gdbinit:1095-1167](), [.gdbinit:726-786](), [.gdbinit:475-480]()

## Module Architecture

### Base Module Class

At the core of the module system is the abstract `Module` class, which defines the interface that all modules must implement. This class serves as a contract for module behavior, ensuring that all modules provide the necessary functionality to work within the dashboard framework.

```mermaid
classDiagram
    class "Module" {
        +label(): string
        +lines(term_width, term_height, style_changed): list
        +attributes(): dict
        +commands(): dict
    }
    
    note for "Module" "Abstract base class that defines\nthe module interface contract"
    
    "Module" <|-- "Source"
    "Module" <|-- "Assembly"
    "Module" <|-- "Variables"
    "Module" <|-- "Stack"
    "Module" <|-- "Memory"
    "Module" <|-- "Registers"
    "Module" <|-- "Threads"
    "Module" <|-- "Expressions"
    "Module" <|-- "Breakpoints"
    "Module" <|-- "History"
    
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

Sources: [.gdbinit:1095-1167](), [.gdbinit:1170-1330](), [.gdbinit:1331-1560](), [.gdbinit:1562-1648]()

The `Module` class has four key methods:

1. `label()`: Returns the module label that appears in the divider.
2. `lines(term_width, term_height, style_changed)`: Returns a list of strings that form the module content.
3. `attributes()`: Returns a dictionary of attributes that can be configured by the user.
4. `commands()`: Returns a dictionary of commands that can be executed by the user.

### Module Information Wrapper

The `Dashboard.ModuleInfo` class serves as a wrapper around each module instance, providing additional metadata and functionality:

| Property | Description |
|----------|-------------|
| `name` | The module name (derived from the class name in lowercase) |
| `enabled` | Boolean flag indicating if the module is enabled |
| `output` | File/TTY where the module output is directed (or None for default) |
| `instance` | The actual module instance |
| `doc` | The module documentation string |
| `prefix` | Command prefix for module commands (e.g., 'dashboard source') |

When a module is loaded, a corresponding `ModuleInfo` object is created. This object acts as a bridge between the dashboard and the module, handling command registration, output management, and enabling/disabling the module.

Sources: [.gdbinit:726-786]()

### Module Registration and Loading

Modules are automatically discovered and registered at startup. The `Dashboard.get_modules()` method scans the global scope for classes that inherit from `Dashboard.Module` and returns a list of these classes. The `Dashboard.load_modules()` method then creates instances of each module class and wraps them in `ModuleInfo` objects.

```mermaid
sequenceDiagram
    participant GDB
    participant Dashboard
    participant Globals
    participant ModuleClass
    participant ModuleInfo
    participant ModuleInstance
    
    GDB->>Dashboard: start()
    Dashboard->>Dashboard: parse_inits(True)
    Dashboard->>Dashboard: get_modules()
    Dashboard->>Globals: scan for Module subclasses
    Globals-->>Dashboard: return Module subclasses
    Dashboard->>Dashboard: load_modules(modules)
    
    loop For each module class
        Dashboard->>ModuleInfo: create(dashboard, module_class)
        ModuleInfo->>ModuleClass: instantiate()
        ModuleClass-->>ModuleInfo: return module_instance
        ModuleInfo->>ModuleInfo: setup commands and metadata
        ModuleInfo-->>Dashboard: return module_info
        Dashboard->>Dashboard: modules.append(module_info)
    end
    
    Dashboard->>Dashboard: parse_inits(False)
    Dashboard->>Dashboard: redisplay()
```

Sources: [.gdbinit:582-601](), [.gdbinit:661-674](), [.gdbinit:475-480]()

## Module Lifecycle

### Initialization

Modules are initialized during the dashboard startup process:

1. The dashboard parses Python initialization files.
2. Available modules are detected using `Dashboard.get_modules()`.
3. Modules are loaded and wrapped using `Dashboard.load_modules()`.
4. GDB initialization files are parsed, which may modify module configuration.
5. The dashboard is displayed if enabled and a program is running.

Sources: [.gdbinit:582-601](), [.gdbinit:661-674](), [.gdbinit:475-480]()

### Rendering

Modules are rendered when the dashboard is displayed through the `Dashboard.render()` method. The rendering process:

1. Creates a map of module instances grouped by output destination.
2. For each output destination, collects content from enabled modules.
3. Formats the output with appropriate dividers and styling.
4. Writes the formatted output to the appropriate destination.

When a module is rendered, its `lines()` method is called with the current terminal dimensions and a flag indicating if styles have changed. The module's job is to return a list of strings that will be displayed in the dashboard.

```mermaid
flowchart TD
    A["Dashboard.render()"] --> B["For each module"]
    B --> C{"Is module enabled?"}
    C -->|Yes| D["module.instance.lines(width, height, style_changed)"]
    C -->|No| E["Skip module"]
    D --> F["Format with divider"]
    F --> G["Add to output buffer"]
    E --> B
    G --> H["Write buffer to output"]
```

Sources: [.gdbinit:492-578]()

### Command Handling

Each module can define custom commands that are exposed to the user through the GDB command interface. These commands are registered when the module is loaded and handled by the corresponding `ModuleInfo` object.

The command structure follows a hierarchical pattern:
- Global dashboard commands (e.g., `dashboard -layout`)
- Module-specific commands (e.g., `dashboard source`)
- Module sub-commands (e.g., `dashboard source scroll`)

When a module defines commands in its `commands()` method, the `ModuleInfo` class creates GDB command handlers for each command and registers them with appropriate prefixes.

Sources: [.gdbinit:756-785](), [.gdbinit:1150-1166]()

## Creating Custom Modules

To create a custom module, you need to subclass `Dashboard.Module` and implement its methods. Here's the interface that custom modules must implement:

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `label()` | Provide the module label | String |
| `lines(term_width, term_height, style_changed)` | Generate module content | List of strings |
| `attributes()` | Define configurable attributes | Dictionary |
| `commands()` | Define custom commands | Dictionary |

The `attributes()` method should return a dictionary where:
- Keys are attribute names
- Values are dictionaries with keys like `default`, `doc`, `name`, `type`, and `check`

The `commands()` method should return a dictionary where:
- Keys are command names
- Values are dictionaries with keys like `action`, `doc`, and `complete`

Sources: [.gdbinit:1095-1167](), [.gdbinit:1124-1166]()

### Example Module Structure

```mermaid
classDiagram
    class "Dashboard.Module" {
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class "MyCustomModule" {
        -internal_state
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
        +custom_action()
    }
    
    "Dashboard.Module" <|-- "MyCustomModule"
```

## Built-in Modules

The GDB Dashboard comes with several built-in modules, each extending the base `Module` class to provide specific debugging information:

| Module | Description | Key Methods/Commands |
|--------|-------------|----------------------|
| Source | Shows program source code | `scroll()` |
| Assembly | Shows disassembled code | `scroll()` |
| Variables | Shows arguments and locals | - |
| Stack | Shows stack trace | - |
| Memory | Inspects memory regions | `watch()`, `unwatch()`, `clear()` |
| Registers | Shows CPU registers | - |
| Threads | Lists available threads | - |
| Expressions | Watches user expressions | `watch()`, `unwatch()`, `clear()` |
| Breakpoints | Shows breakpoints list | - |
| History | Shows command history | - |

Each built-in module implements the `Module` interface and can be extended or used as reference for custom modules.

Sources: [.gdbinit:1170-2359]()

## Module Communication and Integration

Modules primarily operate independently, but they can interact with the same GDB state and system. The dashboard coordinates the modules' rendering and command handling, but modules themselves are responsible for gathering and formatting their own data.

Some key integration points:

1. **GDB API Access**: Modules use the GDB Python API to access debugger state.
2. **Styling System**: Modules use common styling attributes via the `R` class.
3. **Common Utilities**: Modules can use utility functions like `format_value()` or `ansi()`.
4. **Event Handling**: Modules are rendered in response to GDB events (continue, stop, exit).

Sources: [.gdbinit:424-439](), [.gdbinit:41-188](), [.gdbinit:229-236]()

## Configuration and Customization

The Module System provides several ways to configure and customize modules:

1. **Enabling/Disabling Modules**: Modules can be enabled or disabled using the `dashboard -layout` command or by toggling individual modules with `dashboard <module>`.

2. **Module Attributes**: Each module can define attributes that can be configured using the `dashboard <module> -style <attribute> <value>` command.

3. **Output Redirection**: Module output can be redirected to different files or TTYs using the `dashboard <module> -output <file>` command.

4. **Command Customization**: Modules can define custom commands that are accessible through the `dashboard <module> <command>` interface.

These configuration options are managed by the `ModuleInfo` wrapper and registered as GDB commands when modules are loaded.

Sources: [.gdbinit:756-785](), [.gdbinit:862-906](), [.gdbinit:1023-1090]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Command System in GDB Dashboard provides the hierarchical structure of user commands that interact with the dashboard. It defines how commands are registered with GDB, how they're processed, and how they handle user input. This document explains the internal architecture of the command system, not the specific commands available (for a comprehensive reference of available commands, see [Command Reference](#5)).

## Command Hierarchy Overview

The dashboard implements a hierarchical command structure with the `dashboard` command as the root. Commands are organized into two main categories:

1. **Global Commands**: Apply to the entire dashboard (configuration, output, layout, etc.)
2. **Module-Specific Commands**: Apply to individual modules

```mermaid
flowchart TD
    dashboard["dashboard"]
    
    subgraph "Global Commands"
        config["dashboard -configuration"]
        output["dashboard -output"]
        enabled["dashboard -enabled"]
        layout["dashboard -layout"]
        style["dashboard -style"]
    end
    
    subgraph "Module Commands"
        module["dashboard &lt;module&gt;"]
        mod_output["dashboard &lt;module&gt; -output"]
        mod_style["dashboard &lt;module&gt; -style"]
        mod_cmd["dashboard &lt;module&gt; &lt;command&gt;"]
    end
    
    dashboard --> config
    dashboard --> output
    dashboard --> enabled
    dashboard --> layout
    dashboard --> style
    
    dashboard --> module
    module --> mod_output
    module --> mod_style
    module --> mod_cmd
    
    mod_cmd --> source_scroll["dashboard source scroll"]
    mod_cmd --> memory_watch["dashboard memory watch"]
    mod_cmd --> expressions_watch["dashboard expressions watch"]
```

Sources: [.gdbinit:403-422](), [.gdbinit:800-861](), [.gdbinit:862-907](), [.gdbinit:908-933](), [.gdbinit:934-1022](), [.gdbinit:1023-1090]()

## Command Registration Architecture

The dashboard leverages GDB's Python API to register custom commands. At its core, the command system builds on GDB's `gdb.Command` class to create a hierarchy of commands and subcommands.

```mermaid
classDiagram
    class gdb.Command {
        +__init__(name, command_class, completer_class, prefix)
        +invoke(arg, from_tty)
        +complete(text, word)
    }
    
    class Dashboard {
        +invoke(arg, from_tty)
        +static create_command(name, invoke, doc, is_prefix, complete)
    }
    
    class ConfigurationCommand {
        +invoke(arg, from_tty)
    }
    
    class OutputCommand {
        +invoke(arg, from_tty)
    }
    
    class EnabledCommand {
        +invoke(arg, from_tty)
        +complete(text, word)
    }
    
    class LayoutCommand {
        +invoke(arg, from_tty)
        +complete(text, word)
    }
    
    class StyleCommand {
        +invoke(arg, from_tty)
    }
    
    class ModuleInfo {
        +add_main_command(dashboard)
        +add_output_command(dashboard)
        +add_style_command(dashboard)
        +add_subcommands(dashboard)
        +add_subcommand(dashboard, name, command)
    }
    
    gdb.Command <|-- Dashboard
    gdb.Command <|-- ConfigurationCommand
    gdb.Command <|-- OutputCommand
    gdb.Command <|-- EnabledCommand
    gdb.Command <|-- LayoutCommand
    gdb.Command <|-- StyleCommand
    
    Dashboard --> ConfigurationCommand : creates
    Dashboard --> OutputCommand : creates
    Dashboard --> EnabledCommand : creates
    Dashboard --> LayoutCommand : creates
    Dashboard --> StyleCommand : creates
    Dashboard --> ModuleInfo : creates per module
    
    ModuleInfo --> gdb.Command : creates module commands
```

Sources: [.gdbinit:677-690](), [.gdbinit:407-415](), [.gdbinit:726-786]()

The key method for registering commands is `Dashboard.create_command()` which creates a new GDB command by:

1. Defining a new class that inherits from `gdb.Command`
2. Setting the invoke function and optionally the complete function
3. Instantiating the class, which registers it with GDB

## Command Processing Flow

When a user enters a command, it flows through several components before being executed:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant ModuleCommand
    
    User->>GDB: Enter "dashboard memory watch 0x12345678"
    GDB->>Dashboard: Locate command by prefix matching
    Note over GDB,Dashboard: GDB passes "memory watch 0x12345678" as arg
    Dashboard->>ModuleCommand: Forward to module command handler
    Note over Dashboard,ModuleCommand: "watch 0x12345678" is passed as arg
    ModuleCommand->>ModuleCommand: Parse arguments
    ModuleCommand->>ModuleCommand: Execute action
    ModuleCommand->>Dashboard: Trigger redisplay
    Dashboard->>User: Show updated dashboard
```

Sources: [.gdbinit:790-798](), [.gdbinit:772-786]()

The key steps in command processing are:

1. **Command Lookup**: GDB searches for the registered command matching the prefix
2. **Argument Parsing**: The command handler parses the provided arguments
3. **Action Execution**: The command performs its intended action
4. **Redisplay**: If needed, the dashboard is redrawn to reflect changes

## Global Command Implementation

The dashboard implements several global commands, each with its own class:

| Command | Class | Purpose |
|---------|-------|---------|
| `dashboard -configuration` | `ConfigurationCommand` | Dump or save configuration |
| `dashboard -output` | `OutputCommand` | Control output destination |
| `dashboard -enabled` | `EnabledCommand` | Toggle dashboard visibility |
| `dashboard -layout` | `LayoutCommand` | Manage module layout |
| `dashboard -style` | `StyleCommand` | Control visual styling |

Each command class contains:
- An `invoke()` method that processes the command
- Optional `complete()` method for argument completion
- Specific helper methods for command functionality

Sources: [.gdbinit:800-861](), [.gdbinit:862-907](), [.gdbinit:908-933](), [.gdbinit:934-1022](), [.gdbinit:1023-1090]()

## Module Command Architecture

Module-specific commands are generated dynamically based on the module's implementation. The `ModuleInfo` class handles this process:

```mermaid
flowchart TD
    DashboardInit["Dashboard.__init__()"]
    LoadModules["dashboard.load_modules()"]
    ModuleInfoCreate["ModuleInfo.__init__()"]
    
    subgraph "ModuleInfo Command Registration"
        AddMainCommand["add_main_command()"]
        AddOutputCommand["add_output_command()"]
        AddStyleCommand["add_style_command()"]
        AddSubcommands["add_subcommands()"]
        
        ModuleCommands["module.commands()"]
        AddSubcommand["add_subcommand()"]
        CreateCommand["Dashboard.create_command()"]
    end
    
    DashboardInit --> LoadModules
    LoadModules --> ModuleInfoCreate
    ModuleInfoCreate --> AddMainCommand
    ModuleInfoCreate --> AddOutputCommand
    ModuleInfoCreate --> AddStyleCommand
    ModuleInfoCreate --> AddSubcommands
    
    AddSubcommands --> ModuleCommands
    ModuleCommands --> AddSubcommand
    AddSubcommand --> CreateCommand
```

Sources: [.gdbinit:726-786](), [.gdbinit:1150-1166]()

The process for module commands works as follows:

1. Each module defines a `commands()` method that returns a dictionary of commands
2. The `ModuleInfo` class creates command handlers for each module command
3. When invoked, these handlers execute the module's command action
4. After execution, the dashboard is typically redrawn to show changes

## Command Completion Mechanism

For better usability, some dashboard commands provide command completion. The completion system allows tab-completion of command arguments.

Command completion is implemented through:

1. Optional `complete()` methods in command classes
2. The `Dashboard.complete()` utility method that filters candidates
3. Specifying completion types when creating commands

For example, the `EnabledCommand` provides completion for "on" and "off" arguments, while some module commands use GDB's expression completion.

Sources: [.gdbinit:932-933](), [.gdbinit:697-698](), [.gdbinit:687-690]()

## Command Argument Parsing

Commands parse their arguments to determine the action to take. The dashboard provides utility methods to handle argument parsing consistently:

1. `Dashboard.parse_arg()`: Handles encoding for compatibility
2. Each command's `invoke()` method contains parsing logic
3. For style commands, arguments are evaluated as Python literals using `ast.literal_eval()`

The parsing approach varies by command type:
- Toggle commands check for empty arguments
- Value-setting commands parse the provided value
- Complex commands may perform more extensive parsing

Sources: [.gdbinit:701-705](), [.gdbinit:1058-1076]()

## Relation to Module System

The Command System works closely with the [Module System](#3.1) to provide module-specific commands. Module authors define commands by implementing the `commands()` method in their module class:

```python
def commands(self):
    return {
        'command_name': {
            'action': self.action_method,
            'doc': 'Command documentation',
            'complete': gdb.COMPLETE_EXPRESSION  # optional
        }
    }
```

This declarative approach allows modules to define their own command interface without having to understand the underlying command registration mechanism.

Sources: [.gdbinit:1150-1166](), [.gdbinit:1287-1292](), [.gdbinit:1904-1919](), [.gdbinit:2208-2221]()

## Command Execution and Display

After a command is executed, the dashboard typically needs to be redrawn to reflect changes:

```mermaid
flowchart TD
    UserCommand["User issues command"]
    CommandInvoke["Command invoke() method"]
    ActionExecution["Execute command action"]
    
    CommandInvoke --> ActionExecution
    
    subgraph "Redisplay Process"
        RedisplayCall["dashboard.redisplay()"]
        Render["dashboard.render()"]
        ModuleLines["module.lines()"]
        WriteOutput["Write to output"]
    end
    
    ActionExecution --> RedisplayCall
    RedisplayCall --> Render
    Render --> ModuleLines
    ModuleLines --> WriteOutput
```

Sources: [.gdbinit:481-485](), [.gdbinit:492-578](), [.gdbinit:784-785]()

The command execution and display flow consists of:

1. The command handler executes the requested action
2. It then calls `dashboard.redisplay()` to update the display
3. This triggers the `render()` method to collect content from all modules
4. The dashboard is redrawn to show the updated state

This mechanism ensures that changes made by commands are immediately visible to the user.

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The GDB Dashboard's event handling system manages how the dashboard responds to debugger events like program execution, breakpoints, and program termination. This system is responsible for maintaining a synchronized display of debugging information by automatically updating the dashboard when the program state changes.

## Overview

The event handling system connects to GDB's internal event mechanisms to respond when:
- Program execution continues
- Program execution stops (at breakpoints, watchpoints, or after stepping)
- Program exits

When these events occur, the dashboard updates its display to reflect the current program state, providing real-time feedback during debugging sessions.

Sources: [.gdbinit:424-455](), [.gdbinit:457-473]()

## Event Lifecycle

The Dashboard creates and manages the event handling lifecycle as follows:

```mermaid
sequenceDiagram
    participant "GDB" as gdb
    participant "Dashboard" as dash
    participant "GDB Events" as events
    participant "Dashboard Modules" as modules

    gdb->>dash: start()
    dash->>dash: initialize()
    dash->>dash: enable()
    dash-->>events: gdb.events.cont.connect(on_continue)
    dash-->>events: gdb.events.stop.connect(on_stop)
    dash-->>events: gdb.events.exited.connect(on_exit)
    
    Note over gdb,modules: Program Execution
    
    gdb->>events: Program continues
    events->>dash: on_continue()
    dash->>gdb: display divider for output/messages
    
    gdb->>events: Program stops
    events->>dash: on_stop()
    dash->>dash: render(clear_screen=False)
    dash->>modules: Get content for each module
    dash->>gdb: Display updated dashboard
    
    gdb->>events: Program exits
    events->>dash: on_exit()
    dash->>dash: Reset terminal for all outputs
```

Sources: [.gdbinit:424-455](), [.gdbinit:457-473](), [.gdbinit:492-578]()

## Event Registration

The Dashboard registers and unregisters event handlers through the `enable()` and `disable()` methods:

```mermaid
classDiagram
    class Dashboard {
        +enable()
        +disable()
        +on_continue()
        +on_stop()
        +on_exit()
        +is_running()
        +render()
    }

    class "GDB Events" {
        +cont
        +stop
        +exited
    }

    Dashboard --> "GDB Events" : connects handlers to
```

The Dashboard class connects its event handler methods to GDB's event system when enabled. When disabled, it disconnects these handlers to prevent unnecessary dashboard updates.

Sources: [.gdbinit:457-473]()

## Event Handlers

### Continue Event Handler

When program execution continues, the `on_continue()` method:

1. Checks if there are enabled modules to display in the main terminal
2. If so, clears the screen and creates a dedicated area for GDB output and messages
3. This helps contain GDB's messages in a specific section rather than interfering with the dashboard display

```python
def on_continue(self, _):
    # try to contain the GDB messages in a specified area unless the
    # dashboard is printed to a separate file (dashboard -output ...)
    # or there are no modules to display in the main terminal
    enabled_modules = list(filter(lambda m: not m.output and m.enabled, self.modules))
    if self.is_running() and not self.output and len(enabled_modules) > 0:
        width, _ = Dashboard.get_term_size()
        gdb.write(Dashboard.clear_screen())
        gdb.write(divider(width, 'Output/messages', True))
        gdb.write('\n')
        gdb.flush()
```

Sources: [.gdbinit:424-435]()

### Stop Event Handler

When program execution stops (at breakpoints, after stepping, etc.), the `on_stop()` method:

1. Verifies the program is running
2. Triggers a dashboard render without clearing the screen
3. This updates all the dashboard modules to reflect the current program state

```python
def on_stop(self, _):
    if self.is_running():
        self.render(clear_screen=False)
```

Sources: [.gdbinit:436-438]()

### Exit Event Handler

When the debugged program exits, the `on_exit()` method:

1. Checks if the program was running
2. Collects all output destinations (files and terminals)
3. Resets terminal settings for each output to restore the normal terminal state
4. This prevents terminal corruption after the debugging session ends

```python
def on_exit(self, _):
    if not self.is_running():
        return
    # collect all the outputs
    outputs = set()
    outputs.add(self.output)
    outputs.update(module.output for module in self.modules)
    outputs.remove(None)
    # reset the terminal status
    for output in outputs:
        try:
            with open(output, 'w') as fs:
                fs.write(Dashboard.reset_terminal())
        except:
            # skip cleanup for invalid outputs
            pass
```

Sources: [.gdbinit:440-455]()

## Integration with Rendering System

The event handlers integrate with the dashboard's rendering system to update the display when program state changes:

```mermaid
flowchart TD
    A["GDB Event"]-->|"Triggers"| B["Event Handler"]
    B-->|"Calls"| C["render()"]
    C-->D["Check enabled modules"]
    C-->E["Determine terminal size"]
    C-->F["Format module content"]
    
    subgraph "Module Processing"
    F-->G["For each module:"]
    G-->H["Call module.lines()"]
    H-->I["Generate module output"]
    end
    
    I-->J["Display formatted dashboard"]
    
    K["Command Input"]-->|"Calls"| L["redisplay()"]
    L-->|"Calls"| C
```

The `render()` method is called by event handlers to update the dashboard display. This method:

1. Collects content from all enabled modules
2. Formats the output with appropriate dividers
3. Writes the formatted content to the appropriate output (terminal or file)

Sources: [.gdbinit:492-578](), [.gdbinit:481-484]()

## Enabling and Disabling Events

The Dashboard can be enabled or disabled through the `dashboard -enabled` command:

- When enabled: Event handlers are connected to GDB events
- When disabled: Event handlers are disconnected, preventing automatic dashboard updates

```python
def enable(self):
    if self.enabled:
        return
    self.enabled = True
    # setup events
    gdb.events.cont.connect(self.on_continue)
    gdb.events.stop.connect(self.on_stop)
    gdb.events.exited.connect(self.on_exit)

def disable(self):
    if not self.enabled:
        return
    self.enabled = False
    # setup events
    gdb.events.cont.disconnect(self.on_continue)
    gdb.events.stop.disconnect(self.on_stop)
    gdb.events.exited.disconnect(self.on_exit)
```

Sources: [.gdbinit:457-473]()

## Event-driven Updates vs. Manual Updates

The Dashboard supports two methods of updating:

1. **Event-driven updates**: Automatic updates triggered by GDB events
2. **Manual updates**: Using the `dashboard` command to manually refresh the display

The event-driven approach ensures the dashboard remains synchronized with program state without requiring manual intervention. This allows developers to focus on debugging rather than managing the dashboard display.

Sources: [.gdbinit:790-798]()

## Initialization of Event Handling

Event handling is initialized during the Dashboard startup process:

```mermaid
flowchart TD
    A["Dashboard.start()"]-->B["Create Dashboard instance"]
    B-->C["Parse Python initialization files"]
    C-->D["Load modules"]
    D-->E["Parse GDB initialization files"]
    E-->F["Enable Dashboard"]
    F-->G["Connect event handlers"]
    G-->H["First render if program is running"]
```

During initialization, the Dashboard:

1. Creates an instance of the Dashboard class
2. Enables the dashboard, connecting event handlers
3. Performs initial rendering if a program is already running

Sources: [.gdbinit:582-601]()

## Relationship to Other Dashboard Systems

The event handling system interacts with several other Dashboard components:

1. **Command System**: For manual dashboard updates and controlling event handling
2. **Module System**: Provides content to display in response to events
3. **Configuration System**: Controls event handling behavior through settings

For more details on these systems, see [Command System](#3.2) and [Module System](#3.1).

Sources: [.gdbinit:457-473](), [.gdbinit:492-578]()

## Summary

The GDB Dashboard's event handling system provides a responsive debugging interface by automatically updating the display when program state changes. By connecting to GDB's event mechanisms, it ensures that the dashboard always reflects the current program state, enhancing the debugging experience.

Key features of the event handling system include:

- Automatic updates when program execution continues or stops
- Clean terminal restoration when the debugged program exits
- Ability to enable or disable event handling as needed
- Integration with the dashboard rendering system for synchronized updates

This event-driven architecture reduces the need for manual dashboard updates, allowing developers to focus on debugging rather than managing the dashboard display.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The GDB Dashboard configuration system provides mechanisms for initializing, persisting, and modifying dashboard settings. This page explains how configuration works from initialization time through runtime modification. For information about specific commands available for configuration, see [Command Reference](#5).

## Overview

The GDB Dashboard configuration system is designed around a layered approach that combines:

1. Default values defined in code
2. Configuration files loaded at startup
3. Runtime commands for interactive customization
4. Persistence mechanisms to save changes

```mermaid
flowchart TD
    start["Start GDB"]
    initPy["Parse Python init files (.py)"]
    loadModules["Load dashboard modules"]
    initGdb["Parse GDB init files"]
    ready["Dashboard ready"]
    runtime["Runtime configuration"]
    save["Save configuration"]
    
    start --> initPy
    initPy --> loadModules
    loadModules --> initGdb
    initGdb --> ready
    ready --> runtime
    runtime --> save
    save -.-> initPy
```

Sources: [.gdbinit:582-601](), [.gdbinit:640-659]()

## Configuration Initialization

When GDB Dashboard starts, the configuration initialization follows a specific sequence:

1. Default values are loaded from code
2. Python initialization files are parsed (`.py` files in config directories)
3. Dashboard modules are loaded
4. GDB initialization files are parsed (non-`.py` files in config directories)
5. The dashboard is displayed (if enabled and a program is running)

This sequence ensures that Python code is evaluated before GDB commands, allowing modules to be properly registered before any module-specific configuration is applied.

Sources: [.gdbinit:582-601]()

## Configuration File Locations

The dashboard searches for configuration files in multiple locations, following the XDG Base Directory Specification where appropriate:

```mermaid
flowchart TD
    search["Search for configuration files"]
    system["/etc/gdb-dashboard"]
    xdg["$XDG_CONFIG_HOME/gdb-dashboard\nor ~/.config/gdb-dashboard"]
    mac["~/Library/Preferences/gdb-dashboard"]
    legacy["~/.gdbinit.d"]
    
    search --> system
    search --> xdg
    search --> mac
    search --> legacy
    
    subgraph "For each directory"
        walk["Walk directory tree"]
        sort["Sort directories and files"]
        skip["Skip dotfiles"]
        python["Load .py files first"]
        gdb["Load non-.py files second"]
    end
    
    system --> walk
    xdg --> walk
    mac --> walk
    legacy --> walk
    
    walk --> sort
    sort --> skip
    skip --> python
    python --> gdb
```

Files within each directory are processed in alphabetical order, with Python files (`.py` extension) loaded first during the Python initialization phase, followed by all other files during the GDB initialization phase.

Sources: [.gdbinit:642-659]()

## Attribute System

The configuration system is built around attributes - named properties with default values, types, and documentation.

```mermaid
classDiagram
    class "R" {
        +attributes()
    }
    
    class "Dashboard" {
        +StyleCommand
    }
    
    class "Module" {
        +attributes()
    }
    
    class "StyleCommand" {
        +add_styles()
        +invoke()
    }
    
    Dashboard --> "R": uses attributes
    Dashboard --> "StyleCommand": creates
    Module --> "StyleCommand": uses
    "StyleCommand" --> "invoke": handles attribute changes
```

Both the dashboard itself (via the `R` class) and each module define attributes through their `attributes()` method. Each attribute definition includes:

- `default`: The initial value
- `doc`: Documentation text
- `type`: The Python type for value validation
- `check`: An optional validation function
- `name`: The optional attribute name in the object (defaults to the key)

This system enables strong typing and validation of configuration values while providing user documentation.

Sources: [.gdbinit:42-188](), [.gdbinit:1023-1090]()

## Dashboard-wide Attributes

The dashboard defines global attributes that affect its overall behavior:

| Category | Attribute | Purpose | Default |
|----------|-----------|---------|---------|
| **Display** | `ansi` | Control ANSI output | `True` |
| | `syntax_highlighting` | Pygments style for code | `'monokai'` |
| | `discard_scrollback` | Clear scrollback on redraw | `True` |
| **Values** | `compact_values` | Single-line complex objects | `True` |
| | `max_value_length` | Truncation threshold | `100` |
| | `value_truncation_string` | Truncation marker | `'…'` |
| | `dereference` | Show pointed values | `True` |
| **Prompt** | `prompt` | GDB prompt format | `'{status}'` |
| | `prompt_running` | When target is running | `'\[\e[1;35m\]>>>\[\e[0m\]'` |
| | `prompt_not_running` | When target is stopped | `'\[\e[90m\]>>>\[\e[0m\]'` |
| **Divider** | `omit_divider` | Hide divider when alone | `False` |
| | `divider_fill_char_primary` | Primary divider filler | `'─'` |
| | `divider_label_style_on_primary` | Primary divider label style | `'1;33'` |
| | Various other divider styles | Customize divider appearance | *Various* |

Sources: [.gdbinit:42-188]()

## Configuration Commands

GDB Dashboard provides several commands for runtime configuration:

### Dashboard-level Commands

```mermaid
flowchart TD
    dashboard["dashboard command"]
    
    config["dashboard -configuration"]
    output["dashboard -output"]
    enabled["dashboard -enabled"]
    layout["dashboard -layout"]
    style["dashboard -style"]
    
    dashboard --> config
    dashboard --> output
    dashboard --> enabled
    dashboard --> layout
    dashboard --> style
    
    subgraph "Configuration Command"
        dumpConfig["Dump current configuration"]
        saveFile["Save to file"]
    end
    
    config --> dumpConfig
    config --> saveFile
    
    subgraph "Style Command"
        listStyles["List all attributes"]
        getStyle["Get attribute value"]
        setStyle["Set attribute value"]
    end
    
    style --> listStyles
    style --> getStyle
    style --> setStyle
```

- `dashboard -configuration [file]`: Dump or save configuration to a file
- `dashboard -output [file]`: Set the output file/TTY for the dashboard
- `dashboard -enabled [on|off]`: Enable or disable the dashboard
- `dashboard -layout [directives]`: Set or show the dashboard layout
- `dashboard -style [attribute [value]]`: Access stylable attributes

Sources: [.gdbinit:800-1090]()

### Module-level Commands

Each module has its own set of commands:

```mermaid
flowchart TD
    dashboard["dashboard"]
    
    module["dashboard <module>"]
    modOutput["dashboard <module> -output"]
    modStyle["dashboard <module> -style"]
    modCmd["dashboard <module> <command>"]
    
    dashboard --> module
    module --> modOutput
    module --> modStyle
    module --> modCmd
    
    subgraph "Module-specific Commands"
        source["dashboard source scroll"]
        memory["dashboard memory watch/unwatch"]
        expressions["dashboard expressions watch/unwatch"]
    end
    
    modCmd --> source
    modCmd --> memory
    modCmd --> expressions
```

- `dashboard <module>`: Toggle module visibility
- `dashboard <module> -output [file]`: Set module-specific output
- `dashboard <module> -style [attribute [value]]`: Module-specific styling
- `dashboard <module> <command>`: Module-specific commands

Sources: [.gdbinit:726-786]()

## The Configuration Command

The `dashboard -configuration` command is the primary tool for persisting configuration changes. When invoked with a file path, it writes the current configuration to that file in a format that can be sourced by GDB.

The generated configuration file includes:

1. Dashboard layout (enabled/disabled modules and their order)
2. Custom style attributes for the dashboard and modules
3. Custom output file settings

Example usage:
```
dashboard -configuration ~/.gdbinit.d/myconfig
```

This creates a file with commands that, when sourced by GDB, will restore the current configuration.

Sources: [.gdbinit:800-860]()

## Style System

The style system is a key part of configuration, allowing customization of how the dashboard looks and behaves.

```mermaid
classDiagram
    class "StyleCommand" {
        +obj: object
        +attributes: dict
        +invoke(arg, from_tty)
        +add_styles()
    }
    
    class "AttributeCommand" {
        +invoke(arg, from_tty)
    }
    
    "StyleCommand" --> "AttributeCommand": creates for each attribute
```

The `dashboard -style` command and its module-specific variants (`dashboard <module> -style`) provide access to stylable attributes. With no arguments, they list all available attributes and their current values. With an attribute name, they show the value of that attribute. With an attribute name and value, they set the attribute.

Values are parsed as Python literals, allowing for rich types like strings, integers, booleans, and complex structures.

Sources: [.gdbinit:1023-1090]()

## Configuration Workflow Examples

### Initial Setup

A common workflow for initial configuration:

1. Run GDB with the dashboard loaded
2. Customize settings using `dashboard -style` and other commands
3. Save the configuration: `dashboard -configuration ~/.gdbinit.d/init`
4. Next time GDB starts, the configuration is automatically applied

### Module-Specific Configuration

To configure a specific module:

1. Enable the module: `dashboard source`
2. Configure its attributes: `dashboard source -style height 15`
3. Add module-specific commands: `dashboard source scroll 5`
4. Save the configuration as above

### Persistent Layout

To create a custom layout:

1. Arrange modules: `dashboard -layout source assembly variables stack`
2. Disable some modules: `dashboard -layout source !assembly variables !stack`
3. Save configuration

Sources: [.gdbinit:800-860](), [.gdbinit:934-1017]()

## Configuration Debugging

If you encounter issues with configuration:

1. Check loaded files with `info auto-load`
2. Examine the current configuration with `dashboard -configuration`
3. Reset individual attributes with their default values
4. Use `dashboard -enabled off` and `dashboard -enabled on` to restart the dashboard

Sources: [.gdbinit:908-932]()

---

# Page: Dashboard Modules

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

# Page: Source Module

# Source Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Source Module is a core component of the GDB Dashboard that displays the program source code surrounding the current execution point. When a debugging session is stopped at a line of code, this module shows the actual source content, highlighting the current line and any breakpoints that are set.

For information about the assembly code view, see [Assembly Module](#4.2).

## Overview

The Source Module presents a formatted view of the original source code with line numbers, making it easy to understand the program's execution context. It features:

- Syntax highlighting (when Pygments is available)
- Current line indication
- Breakpoint visualization
- Scrollable view with configurable height
- Tab character conversion

```mermaid
classDiagram
    class Dashboard_Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class Source {
        -file_name
        -source_lines
        -ts
        -highlighted
        -offset
        +label()
        +lines(width, height, style_changed)
        +commands()
        +attributes()
        +scroll(arg)
    }
    
    Dashboard_Module <|-- Source
```

Sources: [.gdbinit:1093-1166](), [.gdbinit:1170-1330]()

## Configuration Attributes

The Source Module can be customized through the following attributes:

| Attribute | Default | Description |
|-----------|---------|-------------|
| height | 10 | Number of source lines to display (0 uses full height) |
| tab-size | 4 | Number of spaces used to display tab characters |
| path | False | Whether to show the file path in the module label |
| highlight-line | False | Whether to highlight the entire current line |

These attributes can be configured using the `dashboard source -style` command followed by the attribute name and value.

Sources: [.gdbinit:1294-1323]()

## Commands

The Source Module supports the following commands:

### scroll

```
dashboard source scroll [LINES]
```

Scrolls the source view by the specified number of lines. When called without arguments, it resets the view to center on the current line.

Sources: [.gdbinit:1286-1293](), [.gdbinit:1325-1329]()

## Source Code Display Process

When the GDB Dashboard is displayed, the Source Module follows this process to show the relevant code:

```mermaid
flowchart TD
    A["Check if thread is stopped"] --> B{"Is thread stopped?"}
    B -->|"No"| C["Return empty lines"]
    B -->|"Yes"| D["Get current line from selected frame"]
    D --> E{"Is line info available?"}
    E -->|"No"| C
    E -->|"Yes"| F["Find and open source file"]
    F --> G{"File changed or not cached?"}
    G -->|"Yes"| H["Load and process source file\n(with optional syntax highlighting)"]
    G -->|"No"| I["Use cached source lines"]
    H --> I
    I --> J["Compute visible line range"]
    J --> K["Format lines with numbers\nand highlight current line"]
    K --> L["Mark breakpoints"]
    L --> M["Return formatted source lines"]
```

Sources: [.gdbinit:1186-1284]()

## Source Display Mechanics

### Source File Resolution

The module attempts to locate the source file through several paths:
1. The full path from the symbol table
2. The filename from the symbol table
3. The basename of the file

When the file is found, its timestamp is recorded to detect changes and reload if necessary.

### Line Highlighting and Formatting

The module formats each source line with:
- Line numbers (right-aligned)
- Syntax highlighting (if Pygments is available)
- Current line highlighting (style can be configured)
- Breakpoint indicators in the margin

```mermaid
graph LR
    A["Select frame"] --> B["Find source location"]
    B --> C["Load source file"]
    C --> D["Format and highlight"]
    D --> E["Mark current line"]
    E --> F["Mark breakpoints"]
    F --> G["Display source view"]
    
    subgraph "Source Line Format"
        H["Breakpoint\nIndicator"] --- I["Line\nNumber"] --- J["Source\nCode"]
    end
```

Sources: [.gdbinit:1190-1230](), [.gdbinit:1245-1278]()

### Integration with Pygments

If the Pygments library is available, the module uses it to provide syntax highlighting for the source code. The Beautifier class handles the syntax highlighting process:

```mermaid
classDiagram
    class Beautifier {
        -tab_spaces
        -active
        -lexer
        -formatter
        +__init__(hint, tab_size)
        +process(source)
    }
    
    class Source {
        +lines()
    }
    
    Source --> Beautifier: uses
```

Sources: [.gdbinit:192-227](), [.gdbinit:1214-1221]()

## Breakpoint Visualization

The Source Module integrates with GDB's breakpoint system to visually indicate where breakpoints are set in the code:

1. Breakpoints are marked with a `!` character in the left margin when enabled
2. Disabled breakpoints are shown with a `-` character
3. The symbols are color-styled differently for enabled vs. disabled breakpoints

```mermaid
flowchart TD
    A["Fetch all breakpoints"] --> B["Process each source line"]
    B --> C{"Line has breakpoint?"}
    C -->|"No"| D["Show space in margin"]
    C -->|"Yes"| E{"Breakpoint enabled?"}
    E -->|"Yes"| F["Show '!' in margin"]
    E -->|"No"| G["Show '-' in margin"]
    F --> H["Format and return line"]
    G --> H
    D --> H
```

Sources: [.gdbinit:323-400](), [.gdbinit:1245-1278]()

## Usage Examples

### Basic Display

When debugging a program, the Source Module automatically shows the relevant source code when execution stops:

```
┌──Source─────────────────────────────────────────────────┐
│  1  #include <stdio.h>                                  │
│  2                                                       │
│  3  int main() {                                         │
│! 4      printf("Hello, world!\n");                      │
│  5      return 0;                                        │
│  6  }                                                    │
│                                                          │
│                                                          │
│                                                          │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Scrolling Through Source

To view code above or below the current execution point:

```
dashboard source scroll 5     # Scroll down 5 lines
dashboard source scroll -3    # Scroll up 3 lines
dashboard source scroll       # Reset to center on current line
```

### Configuring the Module

Customizing the appearance of the Source Module:

```
dashboard source -style height 15        # Show 15 lines of source
dashboard source -style tab-size 2       # Use 2 spaces for tabs
dashboard source -style path on          # Show file path in label
dashboard source -style highlight-line on # Highlight entire current line
```

## Internal Implementation

The Source Module tracks:

1. The current file name and timestamp to detect changes
2. Cached source lines to avoid redundant file reads
3. Offset from the current line for scrolling
4. Highlighting state based on Pygments availability

When GDB stops execution, the module:

1. Identifies the current source file and line
2. Loads the file if it hasn't been loaded or has changed
3. Applies syntax highlighting if available
4. Computes the visible range based on the current line and scroll offset
5. Formats each line with appropriate styling
6. Adds breakpoint indicators where applicable

Sources: [.gdbinit:1173-1179](), [.gdbinit:1186-1284]()

## Key Functions

1. **label()**: Returns the module's title, optionally including the file path
2. **lines()**: The main function that generates content for display
3. **scroll()**: Handles scrolling through the source
4. **attributes()**: Defines configuration parameters
5. **commands()**: Provides the command interface

Sources: [.gdbinit:1180-1184](), [.gdbinit:1186-1284](), [.gdbinit:1325-1329](), [.gdbinit:1294-1323](), [.gdbinit:1286-1293]()

## Relation to Other Modules

The Source Module complements other Dashboard modules, particularly:

- **Assembly Module**: Shows disassembled code while Source shows original source
- **Breakpoints Module**: Lists all breakpoints while Source shows their locations in code
- **Variables Module**: Shows variables' values while Source provides context for those variables

Sources: [.gdbinit:405-602]()

---

# Page: Assembly Module

# Assembly Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Assembly Module is a core component of GDB Dashboard that displays disassembled code surrounding the program counter. It allows developers to inspect the machine instructions being executed, helping with low-level debugging when source code visualization isn't enough or available.

## Overview

The Assembly Module shows a window of disassembled instructions centered around the current execution point (program counter). It highlights the current instruction and, when possible, all instructions that belong to the current source code line. The module also indicates which instructions have breakpoints set on them.

```mermaid
flowchart TD
    subgraph "Dashboard System"
        Dashboard["Dashboard Core"]
        Modules["Module System"]
    end
    
    subgraph "Assembly Module"
        AssemblyClass["Assembly Class"]
        DisplayLogic["Display Logic"]
        FetchLogic["Assembly Fetching"]
        ScrollCmd["scroll Command"]
    end
    
    Dashboard --> Modules
    Modules --> AssemblyClass
    AssemblyClass --> DisplayLogic
    AssemblyClass --> FetchLogic
    AssemblyClass --> ScrollCmd
    
    GDB["GDB"]
    Program["Program Being Debugged"]
    
    GDB -- "reads" --> Program
    FetchLogic -- "uses" --> GDB
    GDB -- "provides disassembly" --> FetchLogic
    DisplayLogic -- "formats" --> Output["Formatted Assembly Display"]
```

Sources: [.gdbinit:1331-1560]()

## Implementation Details

The Assembly Module is implemented as a Python class that inherits from the abstract `Dashboard.Module` class. It overrides methods to provide assembly-specific functionality.

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class Assembly {
        -offset
        -cache_key
        -cache_asm
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
        -scroll(arg)
        -fetch_function_boundaries()
        -fetch_asm(start, end_or_count, relative, highlighter)
    }
    
    Module <|-- Assembly
```

Sources: [.gdbinit:1331-1333](), [.gdbinit:1342-1560]()

### Key Methods

The Assembly module implements these key methods:

1. `label()` - Returns the module label "Assembly"
2. `lines()` - Main method that generates the assembly display content
3. `attributes()` - Defines the customizable options
4. `commands()` - Defines the module-specific commands
5. `scroll()` - Handles scrolling through the assembly code
6. `fetch_function_boundaries()` - Determines the start and end addresses of the current function
7. `fetch_asm()` - Fetches disassembled code from GDB

Sources: [.gdbinit:1342-1560]()

## Display Format

The Assembly Module formats each instruction line with the following elements:

```
[breakpoint] address indicator opcodes function_info assembly_text
```

Where:
- **breakpoint**: A marker (`!` for enabled, `-` for disabled) if a breakpoint exists at this address
- **address**: The memory address of the instruction
- **indicator**: Arrow (`>`) or marker showing the current execution point
- **opcodes**: (Optional) Hexadecimal representation of the machine code bytes
- **function_info**: (Optional) Function name and offset from function start
- **assembly_text**: The disassembled instruction text

The current instruction (at PC) is highlighted, as are all instructions corresponding to the current source line.

Sources: [.gdbinit:1413-1473]()

## Configuration Options

The Assembly Module provides several configuration options that can be set using the `dashboard assembly -style` command:

| Option | Description | Default | Type |
|--------|-------------|---------|------|
| height | Maximum number of lines to display (0 uses full terminal height) | 10 | Integer ≥ 0 |
| opcodes | Show raw machine code bytes for each instruction | False | Boolean |
| function | Show function name and offset information | True | Boolean |
| highlight-line | Highlight the entire line for current instructions | False | Boolean |

Sources: [.gdbinit:1489-1517]()

## Commands

The Assembly Module supports the following commands:

### scroll

```
dashboard assembly scroll [COUNT]
```

This command scrolls the assembly view by the specified number of lines. Positive values scroll down, negative values scroll up. If no count is specified, the view resets to center on the current program counter.

Sources: [.gdbinit:1481-1523]()

## Implementation Internals

### Instruction Fetching

The Assembly Module tries to fetch disassembly in two ways:

1. **Function Mode**: It attempts to disassemble the entire current function by identifying function boundaries
2. **Fallback Mode**: If function boundaries can't be determined, it disassembles a window of instructions around the PC

The module caches disassembly results to improve performance when repeatedly displaying the same code region.

```mermaid
flowchart TD
    Start["lines() called"] --> CheckThread{"Is thread stopped?"}
    CheckThread -- "No" --> ReturnEmpty["Return empty list"]
    CheckThread -- "Yes" --> TryFunction["Try to get function boundaries"]
    
    TryFunction -- "Success" --> FetchFunction["Fetch assembly for entire function"]
    TryFunction -- "Failure" --> FetchWindow["Fetch assembly window around PC"]
    
    FetchFunction --> FindPC["Find PC in disassembly"]
    FindPC --> ComputeWindow["Compute visible instruction window"]
    
    FetchWindow --> ComputeWindow
    
    ComputeWindow --> FormatInstructions["Format each instruction"]
    FormatInstructions --> ReturnResult["Return formatted lines"]
```

Sources: [.gdbinit:1344-1402](), [.gdbinit:1525-1560]()

### Function Boundary Detection

The module uses two strategies to determine function boundaries:

1. Parse the output of GDB's `disassemble` command to find address ranges
2. If that fails, traverse the block hierarchy using GDB's Python API

This allows it to properly display functions that span multiple discontinuous memory blocks.

Sources: [.gdbinit:1525-1543]()

### Syntax Highlighting

The Assembly Module uses the Pygments library (if available) to apply syntax highlighting to the assembly code. It automatically detects whether to use AT&T or Intel syntax based on GDB's `disassembly-flavor` parameter.

Sources: [.gdbinit:192-227](), [.gdbinit:1352-1356]()

## Usage Examples

To configure the Assembly Module:

```
dashboard assembly -style height 20     # Show 20 lines of assembly
dashboard assembly -style opcodes on    # Show the machine code bytes
dashboard assembly -style function off   # Hide function information
```

To navigate through the assembly:

```
dashboard assembly scroll 10    # Scroll down 10 lines
dashboard assembly scroll -5    # Scroll up 5 lines
dashboard assembly scroll       # Reset view to center on PC
```

To toggle the module visibility:

```
dashboard assembly              # Toggle the Assembly module on/off
```

## Interaction with Other Modules

The Assembly Module complements the Source Module by providing a low-level view of the program execution. While the Source Module shows the original code, the Assembly Module shows the actual machine instructions being executed.

For detailed information about other modules, see:
- Source Module [4.1]
- Variables Module [4.3]
- Stack Module [4.4]

Sources: [.gdbinit:1170-1330](), [.gdbinit:1562-1649](), [.gdbinit:1650-1790]()

## Technical Details

### Performance Considerations

The Assembly Module implements caching to avoid repeatedly disassembling the same code region:

```mermaid
flowchart TD
    CheckCache{"Is cache valid?"}
    CheckCache -- "Yes" --> UseCache["Use cached assembly"]
    CheckCache -- "No" --> Disassemble["Disassemble code"]
    Disassemble --> UpdateCache["Update cache"]
    UpdateCache --> UseCache
    UseCache --> FormatDisplay["Format for display"]
```

This caching is particularly important for larger functions where disassembly can be time-consuming.

Sources: [.gdbinit:1338-1340](), [.gdbinit:1546-1560]()

### Error Handling

The module includes several error handling mechanisms to gracefully handle cases like:
- When disassembly fails (e.g., stripped binaries)
- When the PC is not found in the disassembly output
- When function boundaries cannot be determined

In these cases, it falls back to simpler display methods or shows appropriate error messages.

Sources: [.gdbinit:1389-1402]()

## Summary

The Assembly Module provides a critical low-level view of program execution in GDB Dashboard. It displays disassembled code with rich formatting and navigation capabilities, making it easier for developers to understand machine-level execution flow during debugging.

---

# Page: Variables Module

# Variables Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Variables Module is a core component of the GDB Dashboard that displays the arguments and local variables of the currently selected stack frame during debugging. This module provides a clean, organized view of variable values, making it easier to track the state of your program at different execution points.

Sources: [.gdbinit:1562-1602]()

## Overview

The Variables Module inspects the currently selected stack frame and displays both function arguments and local variables in a structured format. It supports various display options including compact (single-line) or expanded (multi-line) views, variable alignment, and alphabetical sorting.

```mermaid
graph TD
    subgraph "Variables Module Architecture"
        VMod["Variables Module"]
        Label["label()"]
        Lines["lines()"]
        Attributes["attributes()"]
        FormatFrame["format_frame()"]
        Fetch["fetch()"]
        
        VMod --> Label
        VMod --> Lines
        VMod --> Attributes
        VMod --> FormatFrame
        VMod --> Fetch
        
        Lines --> FormatFrame
        FormatFrame --> Fetch
    end
    
    subgraph "Dashboard Integration"
        Dashboard["Dashboard System"]
        ModuleSystem["Module System"]
        Rendering["Rendering Engine"]
        
        Dashboard --> ModuleSystem
        ModuleSystem --> VMod
        VMod --> Rendering
    end
    
    subgraph "Data Sources"
        GDB["GDB Python API"]
        Frame["gdb.selected_frame()"]
        FrameDecorator["gdb.FrameDecorator"]
        
        GDB --> Frame
        GDB --> FrameDecorator
        Frame --> FormatFrame
        FrameDecorator --> FormatFrame
    end
```

Sources: [.gdbinit:1562-1602](), [.gdbinit:1603-1648]()

## Module Implementation

The Variables Module is implemented as a class that inherits from `Dashboard.Module`. It provides three main interface methods that are required by the module system:

1. `label()`: Returns the title "Variables" for the module divider
2. `lines()`: Generates the content lines showing variables and their values
3. `attributes()`: Defines the configurable options for the module

Additionally, two static methods handle the core functionality:

1. `format_frame()`: Formats the variables from a given frame
2. `fetch()`: Retrieves and prepares variable data for display

Sources: [.gdbinit:1562-1571](), [.gdbinit:1603-1648]()

## Configuration Options

The Variables Module supports the following configuration options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `arguments` | Boolean | `True` | Controls whether function arguments are shown |
| `locals` | Boolean | `True` | Controls whether local variables are shown |
| `compact` | Boolean | `True` | When enabled, shows variables in a single line; otherwise in multiple lines |
| `align` | Boolean | `False` | When enabled (and not in compact mode), aligns variables in columns |
| `sort` | Boolean | `False` | When enabled, sorts variables alphabetically by name |

These options can be configured using the dashboard command system with commands like:
```
dashboard variables -style arguments False
dashboard variables -style compact False
```

Sources: [.gdbinit:1572-1601]()

## Variable Display Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dashboard as "Dashboard"
    participant VarModule as "Variables Module"
    participant GDB as "GDB Python API"
    
    User->>Dashboard: Stops at breakpoint/step
    Dashboard->>VarModule: Request content (lines())
    VarModule->>GDB: Get selected_frame()
    GDB-->>VarModule: Returns current frame
    VarModule->>GDB: Request frame decorator
    GDB-->>VarModule: Returns frame decorator
    VarModule->>GDB: Request frame_args and frame_locals
    GDB-->>VarModule: Returns variable data
    
    Note over VarModule: Process variables according to configuration
    
    VarModule->>VarModule: Apply formatting (compact/align/sort)
    VarModule-->>Dashboard: Return formatted content
    Dashboard-->>User: Display dashboard with variables
```

Sources: [.gdbinit:1568-1570](), [.gdbinit:1603-1633]()

## Variable Formatting 

The module formats variables in two main ways:

1. **Compact mode (default)**: Arguments and locals are each displayed in a single line with comma separators between variables.
2. **Expanded mode**: Each variable is shown on a separate line, and can be aligned in columns if the `align` option is enabled.

Variables are displayed with:
- Variable name (highlighted)
- Equals sign separator
- Variable value (with special formatting for pointers, references, etc.)

The module also respects global dashboard settings like `dereference` (which shows what pointers point to) and `max_value_length` (which truncates overly long values).

Sources: [.gdbinit:1635-1648](), [.gdbinit:1616-1633]()

## Integration with Stack Module

The Variables Module is designed to work seamlessly with the [Stack Module](#4.4). While the Variables Module shows only the variables in the currently selected frame, the Stack Module can be configured to show variables for each frame in the call stack.

The Stack Module leverages the same variable formatting functions used by the Variables Module to maintain consistent display across both modules.

```mermaid
graph TD
    subgraph "Module Integration"
        Stack["Stack Module"]
        Variables["Variables Module"]
        FormatFrame["format_frame()"]
        
        Stack -->|"Uses"| FormatFrame
        Variables -->|"Defines"| FormatFrame
    end
    
    subgraph "Stack Module Config"
        StackConfig["Stack Module Configuration"]
        ShowArgs["show_arguments"]
        ShowLocals["show_locals"]
        Compact["compact"]
        Align["align"]
        Sort["sort"]
        
        StackConfig --> ShowArgs
        StackConfig --> ShowLocals
        StackConfig --> Compact
        StackConfig --> Align
        StackConfig --> Sort
    end
    
    subgraph "Variables Module Config"
        VarConfig["Variables Module Configuration"]
        VarArgs["show_arguments"]
        VarLocals["show_locals"]
        VarCompact["compact"]
        VarAlign["align"]
        VarSort["sort"]
        
        VarConfig --> VarArgs
        VarConfig --> VarLocals
        VarConfig --> VarCompact
        VarConfig --> VarAlign
        VarConfig --> VarSort
    end
    
    FormatFrame -->|"Parameters"| VarArgs
    FormatFrame -->|"Parameters"| VarLocals
    FormatFrame -->|"Parameters"| VarCompact
    FormatFrame -->|"Parameters"| VarAlign
    FormatFrame -->|"Parameters"| VarSort
```

Sources: [.gdbinit:1603-1633](), [.gdbinit:1758-1761]()

## Usage Examples

In compact mode (default), variables appear like this:
```
[Variables]
arg val1 = 42, arg val2 = "hello"
loc i = 0, loc sum = 84, loc result = 0x7fffffffdc30
```

In expanded mode (`dashboard variables -style compact False`):
```
[Variables]
arg val1 = 42
arg val2 = "hello"
loc i = 0
loc sum = 84
loc result = 0x7fffffffdc30: {count=5, data="test"}
```

With alignment (`dashboard variables -style align True`):
```
[Variables]
arg val1   = 42
arg val2   = "hello"
loc i      = 0
loc sum    = 84
loc result = 0x7fffffffdc30: {count=5, data="test"}
```

Sources: [.gdbinit:1616-1633](), [.gdbinit:1635-1648]()

## Behind the Scenes

The Variables Module leverages several GDB Python API components to retrieve and display variable information:

1. `gdb.selected_frame()` - Gets the currently selected frame in the debugger
2. `gdb.FrameDecorator` - Provides a clean interface to access frame information
3. `frame_args()` and `frame_locals()` - Methods that return the arguments and local variables

When formatting variables, the module also relies on dashboard utility functions like `format_value()` to handle different variable types appropriately, including proper display of pointers, references, and complex objects.

Sources: [.gdbinit:1603-1648](), [.gdbinit:294-321]()

## Related Modules

- [Stack Module](#4.4) - Shows the call stack and can display variables for each frame
- [Expressions Module](#4.9) - Allows watching custom expressions and variables
- [Memory Module](#4.6) - Shows memory contents, useful for examining what pointers reference

For information about the overall module system architecture, see [Module System](#3.1).

---

# Page: Stack Module

# Stack Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



## Purpose and Overview

The Stack Module is responsible for displaying the current call stack during a debugging session. It shows the function call hierarchy, including function names, arguments, file locations, and optionally local variables. This module helps developers understand the execution path that led to the current program state.

The Stack Module provides a visual representation of the call stack, with the ability to highlight the selected frame, show memory addresses, and expand frame information with arguments and local variables. It serves as a fundamental navigation tool during debugging sessions.

Sources: [.gdbinit:1650-1789]()

## Architecture

The Stack Module is implemented as a class that inherits from the Dashboard Module base class. It integrates with other modules, particularly the Variables Module for displaying frame arguments and local variables.

### Class Structure Diagram

```mermaid
classDiagram
    Dashboard.Module <|-- Stack
    Stack -- Variables : uses
    
    class Dashboard.Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class Stack {
        +label()
        +lines(term_width, term_height, style_changed)
        +attributes()
        -get_frame_lines(number, frame, selected)
        +static format_line(prefix, line)
        +static get_pc_line(frame, style)
    }
    
    class Variables {
        +static format_frame(frame, show_arguments, show_locals, compact, align, sort)
    }
```

Sources: [.gdbinit:1650-1652](), [.gdbinit:1657-1658](), [.gdbinit:1750-1789]()

## Configurable Attributes

The Stack Module provides several customizable attributes that control its appearance and behavior:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | int | 10 | Maximum number of displayed frames (0 means no limit) |
| `arguments` | bool | False | Whether to show function arguments in each frame |
| `locals` | bool | False | Whether to show local variables in each frame |
| `compact` | bool | False | Display arguments and locals in a single line |
| `align` | bool | False | Align variables in columns (only if not compact) |
| `sort` | bool | False | Sort variables by name alphabetically |

These attributes can be configured using the GDB command interface:
```
dashboard stack -style limit 15       # Show up to 15 frames
dashboard stack -style arguments on   # Show function arguments 
dashboard stack -style locals on      # Show local variables
```

Sources: [.gdbinit:1714-1748]()

## Stack Frame Collection Algorithm

The Stack Module uses a "zigzag" algorithm to collect frames. It starts at the selected frame and alternates between gathering older frames (going down the stack) and newer frames (going up the stack). This approach prioritizes frames near the selected one.

### Frame Collection Diagram

```mermaid
flowchart TD
    Start["Start at selected frame"] --> GetSelected["Get selected frame"]
    GetSelected --> AddSelected["Add to frames list"]
    AddSelected --> InitDir["Set direction = down"]
    InitDir --> CheckLimit{"Reached\nlimit?"}
    
    CheckLimit -- "Yes" --> End["End collection"]
    CheckLimit -- "No" --> CheckDirection{"Direction?"}
    
    CheckDirection -- "Down" --> GetOlder["Get older frame"]
    CheckDirection -- "Up" --> GetNewer["Get newer frame"]
    
    GetOlder --> OlderExists{"Frame exists?"}
    OlderExists -- "Yes" --> AddOlder["Add frame"]
    OlderExists -- "No" --> TryNewer["Try newer frame"]
    AddOlder --> FlipDir1["Flip direction"]
    TryNewer --> NewerExists2{"Frame exists?"}
    NewerExists2 -- "Yes" --> AddNewer2["Add frame"]
    NewerExists2 -- "No" --> End
    AddNewer2 --> FlipDir2["Flip direction"]
    
    GetNewer --> NewerExists{"Frame exists?"}
    NewerExists -- "Yes" --> AddNewer["Add frame"]
    NewerExists -- "No" --> TryOlder["Try older frame"]
    AddNewer --> FlipDir3["Flip direction"]
    TryOlder --> OlderExists2{"Frame exists?"}
    OlderExists2 -- "Yes" --> AddOlder2["Add frame"]
    OlderExists2 -- "No" --> End
    AddOlder2 --> FlipDir4["Flip direction"]
    
    FlipDir1 --> CheckLimit
    FlipDir2 --> CheckLimit
    FlipDir3 --> CheckLimit
    FlipDir4 --> CheckLimit
```

Sources: [.gdbinit:1670-1703]()

## Stack Frame Presentation

Each stack frame is presented with several key pieces of information:

1. **Frame number**: Shown in brackets with special highlighting for the selected frame
2. **Memory address**: The program counter location in hexadecimal
3. **Function name**: The name of the function for this frame
4. **Location**: Source file and line number information when available
5. **Arguments and locals**: Optional display of function arguments and local variables

### Output Example

```
[0] from 0x00005555555551f2 in main+50 at example.c:15
arg argv = 0x7fffffffe0b8
loc result = 5
[1] from 0x00007ffff7df1083 in __libc_start_main+243 at libc-start.c:287
```

Sources: [.gdbinit:1750-1762]()

## Frame Information Workflow

The following diagram shows how the Stack Module processes frame information:

```mermaid
sequenceDiagram
    participant Dashboard as "Dashboard"
    participant StackModule as "Stack Module"
    participant GDBFrames as "GDB Frames API"
    participant Variables as "Variables Module"
    
    Dashboard->>StackModule: Request content (lines())
    StackModule->>GDBFrames: Check if thread is stopped
    alt Thread is stopped
        StackModule->>GDBFrames: Find selected frame level
        GDBFrames-->>StackModule: Return level
        StackModule->>GDBFrames: Gather frames using zigzag
        GDBFrames-->>StackModule: Return frame info
        
        loop For each frame
            StackModule->>StackModule: get_frame_lines()
            
            alt frame is selected
                StackModule->>StackModule: Apply selected style
            end
            
            StackModule->>StackModule: get_pc_line()
            
            alt arguments or locals enabled
                StackModule->>Variables: format_frame()
                Variables-->>StackModule: Return formatted variables
            end
        end
    end
    StackModule-->>Dashboard: Return formatted stack trace
```

Sources: [.gdbinit:1659-1712](), [.gdbinit:1750-1762]()

## Integration with Variables Module

The Stack Module leverages the Variables Module for displaying function arguments and local variables. When either the `arguments` or `locals` attributes are enabled, the Stack Module calls `Variables.format_frame()` to format the variable information.

The integration follows this pattern:
1. Stack module collects frame information
2. For each frame, if arguments/locals are enabled:
   - Call `Variables.format_frame()` with appropriate settings
   - Format the variables with appropriate prefixes ('arg' or 'loc')
3. Combine this with the frame information

Sources: [.gdbinit:1758-1762](), [.gdbinit:1622-1633]()

## Usage Examples

### Basic Stack View

The default Stack Module configuration shows frame numbers, memory addresses, function names, and source locations without variables:

```
[0] from 0x00005555555551f2 in main+50 at example.c:15
[1] from 0x00007ffff7df1083 in __libc_start_main+243 at libc-start.c:287
```

### Enhanced Stack View with Variables

With arguments and locals enabled:

```
[0] from 0x00005555555551f2 in main+50 at example.c:15
arg argc = 1
arg argv = 0x7fffffffe0b8
loc result = 5
[1] from 0x00007ffff7df1083 in __libc_start_main+243 at libc-start.c:287
arg main = 0x555555555190 <main>
```

### Compact Variables View

With `compact` enabled, arguments and locals appear on a single line:

```
[0] from 0x00005555555551f2 in main+50 at example.c:15
arg argc = 1, argv = 0x7fffffffe0b8
loc result = 5
```

Sources: [.gdbinit:1758-1762]()

## Detailed Stack Information

The Stack Module extracts detailed information about each frame using GDB's Python API:

### Stack Frame Program Counter Information

For each frame, the module extracts:

1. Program counter value (`frame.pc()`)
2. Function name when available (`frame.function()`)
3. Function offset calculation when possible
4. Source file and line information from symbol tables

```mermaid
flowchart TD
    Start["get_pc_line(frame, style)"] --> A["Get frame.pc()"]
    A --> B["Format PC address"]
    B --> C{"frame.function()\navailable?"}
    
    C -- "Yes" --> D["Get function name"]
    C -- "No" --> E{"frame.name()\navailable?"}
    
    D --> F["Calculate offset from function start"]
    F --> G["Format 'in function+offset'"]
    
    E -- "Yes" --> H["Format 'in name'"]
    E -- "No" --> I["Skip function info"]
    
    G --> J{"sal information\navailable?"}
    H --> J
    I --> J
    
    J -- "Yes" --> K["Format 'at filename:line'"]
    J -- "No" --> L["Skip file/line info"]
    
    K --> M["Return formatted info string"]
    L --> M
```

Sources: [.gdbinit:1769-1789]()

## Conclusion

The Stack Module provides a comprehensive view of the program's call stack during debugging. Its customizable options allow developers to balance between a concise overview and detailed inspection of function arguments and local variables. The module works with the Variables Module to ensure consistent formatting and display of variable information.

For more information on how this module integrates with the rest of the GDB Dashboard, see [Dashboard Architecture](#3).

---

# Page: History Module

# History Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The History Module in GDB Dashboard displays recent entries from GDB's value history system. It provides a convenient way to track and reference previously evaluated expressions, allowing users to recall and reuse past results during debugging sessions.

## Overview

The History Module presents a compact list of recent values from GDB's built-in value history, which automatically records the results of expressions evaluated during a debugging session. Each history entry is displayed with its value history reference number (in the format `$$n`) and the corresponding value.

Sources: [.gdbinit:1791-1819]()

## Architecture

### Position in the Dashboard System

The History Module is one of several modules available in the GDB Dashboard framework. It inherits from the abstract `Dashboard.Module` class and implements the required interface methods.

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class History {
        +label()
        +lines(width, height, style_changed)
        +attributes()
    }
    
    Module <|-- History
```

Sources: [.gdbinit:1092-1167](), [.gdbinit:1791-1819]()

### Data Flow

The History Module retrieves and formats GDB's value history entries when the dashboard is displayed:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant History as "History Module"
    participant Dashboard as "Dashboard System"
    
    User->>GDB: Execute command that produces values
    GDB->>GDB: Store result in value history
    Dashboard->>History: Call lines(width, height, style_changed)
    History->>GDB: Request history entries (gdb.history())
    GDB-->>History: Return value history entries
    History->>History: Format entries with identifiers
    History-->>Dashboard: Return formatted lines
    Dashboard->>User: Display dashboard with history module
```

Sources: [.gdbinit:1797-1809]()

## Implementation Details

### Core Functionality

The History Module's main functionality is implemented in its `lines()` method, which:

1. Retrieves the most recent entries from GDB's value history using `gdb.history(i)` where `i` is a negative index
2. Formats each entry with:
   - A value history reference identifier (`$$n`) styled with the high-emphasis style
   - An equals sign styled with low-emphasis style
   - The formatted value of the history entry
3. Handles cases where history entries might not exist by catching GDB errors

The module's implementation is relatively simple compared to other dashboard modules as it doesn't maintain its own state or offer additional commands.

Sources: [.gdbinit:1797-1809]()

### Value History Access

The module accesses GDB's built-in value history using the Python GDB API's `gdb.history()` function. The history entries are numbered starting from index 0 (most recent entry) and going backward with negative indices. For example:

- `gdb.history(-1)` - The second most recent value
- `gdb.history(-2)` - The third most recent value

The module displays these entries in reverse order, showing the most recent entries first, up to the configured limit.

Sources: [.gdbinit:1797-1809]()

### Value Formatting

Values retrieved from GDB's history are formatted using the dashboard's `format_value()` utility function. This ensures consistent display of values across different modules and applies the dashboard's value formatting settings (such as truncation of long values).

Sources: [.gdbinit:1802](), [.gdbinit:294-321]()

## Configuration

The History Module has a single configurable attribute:

| Attribute | Description | Default | Type |
|-----------|-------------|---------|------|
| `limit`   | Maximum number of history values to show | 3 | Integer > 0 |

This attribute can be configured using the dashboard style command:

```
dashboard history -style limit <value>
```

Sources: [.gdbinit:1811-1819]()

## Visual Representation

The History Module displays value history entries in a simple list format:

```
[History]
[$$1] = <most recent value>
[$$2] = <second most recent value>
[$$3] = <third most recent value>
```

Each entry is formatted with:
- The value history reference identifier (`$$n`) in a highlighted style
- An equals sign (`=`) in a muted style
- The formatted value

The number of entries shown is controlled by the `limit` attribute.

Sources: [.gdbinit:1797-1809]()

## Usage Examples

### Basic Usage

When you evaluate expressions in GDB, the results are automatically stored in the value history. The History Module displays these recent values:

```
(gdb) print 42
$1 = 42
(gdb) print "hello"
$2 = "hello"
(gdb) dashboard
...
[History]
[$$1] = 42
[$$2] = "hello"
...
```

### Referencing History Values

The value history references shown by the module (`$$1`, `$$2`, etc.) can be used directly in GDB commands to refer to these values:

```
(gdb) print $$1 + 10
$3 = 52
```

### Configuring the Display Limit

To change the number of history entries displayed:

```
(gdb) dashboard history -style limit 5
```

This would show the five most recent history entries instead of the default three.

Sources: [.gdbinit:1811-1819]()

## Integration with Dashboard System

Like all dashboard modules, the History Module can be:

1. Enabled or disabled in the dashboard layout
2. Positioned within the dashboard display
3. Configured through the dashboard's command interface

The module doesn't provide any module-specific commands beyond the standard configuration options available to all modules.

Sources: [.gdbinit:725-786]()

## Summary

The History Module provides a simple yet useful view of GDB's value history, making it easier to track and reuse the results of previously evaluated expressions during debugging sessions. While it has minimal configuration options, it serves as an important reference tool that complements other dashboard modules in providing a comprehensive debugging interface.

---

# Page: Memory Module

# Memory Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Memory Module provides functionality to inspect and track memory regions during a debugging session. It allows users to monitor specific areas of memory, visualize their contents in both hexadecimal and ASCII representations, and highlight changes between debugging stops.

## Module Overview

The Memory Module enables debugging sessions to watch specific memory regions and track changes over time. It's particularly useful for:

- Monitoring data structures in memory
- Tracking buffer contents
- Observing memory modifications during program execution
- Identifying memory corruption issues

### Architecture

```mermaid
classDiagram
    class Dashboard {
        +modules
        +render()
    }
    
    class Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class Memory {
        +table
        +watch(arg)
        +unwatch(arg)
        +clear(arg)
        +format_byte(byte)
        +get_per_line(term_width)
    }
    
    class Region {
        +expression
        +length
        +module
        +original
        +latest
        +reset()
        +format(per_line)
    }
    
    Dashboard o-- Module : contains
    Module <|-- Memory : extends
    Memory *-- Region : contains
```

Sources: [.gdbinit:1821-1985]()

The Memory Module is implemented as a subclass of the `Dashboard.Module` base class. It manages memory regions through the `Region` inner class, which handles memory content retrieval, formatting, and change tracking.

### Memory Region Representation

```mermaid
graph TD
    subgraph "Memory Module"
        MemoryTable["Memory.table (Dictionary)"]
        Watch["watch() command"]
        Unwatch["unwatch() command"]
        Clear["clear() command"]
    end
    
    subgraph "Memory Region"
        RegionExpression["expression (memory address or pointer)"]
        RegionLength["length (bytes to display)"]
        RegionOriginal["original (first memory snapshot)"]
        RegionLatest["latest (most recent memory snapshot)"]
        FormatMethod["format() method"]
    end
    
    MemoryTable -->|"contains"| RegionExpression
    Watch -->|"creates/updates"| RegionExpression
    Unwatch -->|"removes"| RegionExpression
    Clear -->|"removes all"| MemoryTable
    RegionOriginal -->|"compared with"| RegionLatest
    RegionExpression -->|"evaluated as"| Address["Memory Address"]
    Address -->|"read into"| RegionOriginal
    Address -->|"read into"| RegionLatest
    FormatMethod -->|"formats"| Output["Hexadecimal and ASCII Display"]
```

Sources: [.gdbinit:1826-1887](), [.gdbinit:1931-1964]()

## Module Commands

The Memory Module provides three commands for interacting with memory regions:

| Command | Description | Usage |
|---------|-------------|-------|
| `watch` | Watch a memory region by expression and length | `dashboard memory watch <expression> [length]` |
| `unwatch` | Stop watching a memory region by expression | `dashboard memory unwatch <expression>` |
| `clear` | Clear all the watched regions | `dashboard memory clear` |

### Watch Command

The `watch` command adds a new memory region to watch or resets an existing one:

```mermaid
sequenceDiagram
    participant User
    participant DashboardMemory as "Dashboard Memory Module"
    participant Region as "Memory.Region"
    participant GDB as "GDB Python API"
    
    User->>DashboardMemory: dashboard memory watch <expression> [length]
    DashboardMemory->>DashboardMemory: parse arguments
    
    alt No expression provided
        DashboardMemory-->>User: Error: Specify a memory location
    else Expression exists in table, no length provided
        DashboardMemory->>Region: reset()
        Region->>Region: original = None, latest = None
    else Expression doesn't exist or length provided
        DashboardMemory->>Region: create new Region(expression, length)
        DashboardMemory->>DashboardMemory: add to table
    end
    
    DashboardMemory->>GDB: redisplay dashboard
    GDB->>User: Display updated dashboard
```

Sources: [.gdbinit:1904-1919](), [.gdbinit:1941-1951]()

## Module Attributes

The Memory Module provides three configurable attributes to customize its behavior:

| Attribute | Description | Default | Type |
|-----------|-------------|---------|------|
| `cumulative` | Highlight changes cumulatively, watch again to reset | `False` | Boolean |
| `full` | Take the whole horizontal space | `False` | Boolean |
| `placeholder` | Character used for missing items and unprintable characters | `·` | String |

### Setting Attributes

Attributes can be configured using the `dashboard memory -style` command:

```
dashboard memory -style cumulative on    # Enable cumulative highlighting
dashboard memory -style full on          # Use full terminal width
dashboard memory -style placeholder ·    # Set placeholder character
```

Sources: [.gdbinit:1923-1938]()

## Memory Visualization Process

The Memory Module displays memory content in both hexadecimal and ASCII representations.

```mermaid
flowchart TD
    Start["Memory Region Request"]
    -->ParseAddr["Parse expression to address"]
    -->ReadMem["Read memory from inferior"]
    -->CheckOrig{"Original snapshot exists?"}
    
    CheckOrig-->|"No"|SetOrig["Set original snapshot"]-->Format
    CheckOrig-->|"Yes"|Format["Format memory content"]
    
    Format-->FormatLoop["For each line of memory"]
    FormatLoop-->HexText["Format hex and text representation"]
    HexText-->CheckChanges{"Check for changes"}
    
    CheckChanges-->|"Latest changes"|HighlightLatest["Highlight with style_selected_1"]
    CheckChanges-->|"Cumulative changes"|HighlightCumulative["Highlight with style_selected_2"]
    CheckChanges-->|"No changes"|HighlightNormal["Normal styling"]
    
    HighlightLatest-->FormatLine["Format line with address, hex and text"]
    HighlightCumulative-->FormatLine
    HighlightNormal-->FormatLine
    
    FormatLine-->MoreLines{"More lines?"}
    MoreLines-->|"Yes"|FormatLoop
    MoreLines-->|"No"|UpdateLatest["Update latest snapshot"]-->End["Return formatted output"]
```

Sources: [.gdbinit:1838-1887]()

## Memory Display Format

The Memory Module displays each memory region with the following elements:

1. A divider showing the expression being watched
2. Memory content in the format:
   ```
   <address>  <hex bytes>  <ASCII representation>
   ```

Example output:
```
─── my_var ───
0x7fff5fbff9c0  01 02 03 04 05 06 07 08  ........
0x7fff5fbff9c8  41 42 43 44 45 46 47 48  ABCDEFGH
```

The number of bytes per line is determined by:
- Default: 16 bytes per line
- When `full` is enabled: Calculated to use the full terminal width

Sources: [.gdbinit:1838-1887](), [.gdbinit:1966-1978]()

## Change Detection

The Memory Module can highlight changes between memory snapshots:

1. **Latest Changes**: Changes between the current and previous memory state
   - Highlighted with `style_selected_1` (bright green by default)

2. **Cumulative Changes**: When the `cumulative` option is enabled
   - Highlights all changes since the first memory snapshot
   - Highlighted with `style_selected_2` (normal green by default)

The changes are highlighted in both the hexadecimal and ASCII representations for easy identification.

Sources: [.gdbinit:1858-1873]()

## Usage Examples

### Basic Memory Watching

To watch a variable in memory:
```
dashboard memory watch my_var
```

To watch a specific memory address:
```
dashboard memory watch 0x7fffffffe000
```

To watch a specific memory region with a custom length:
```
dashboard memory watch my_buffer 64   # Watch 64 bytes starting at my_buffer
```

### Working with Multiple Regions

You can watch multiple memory regions simultaneously:
```
dashboard memory watch my_var1
dashboard memory watch my_var2
```

To stop watching a specific region:
```
dashboard memory unwatch my_var1
```

To clear all watched regions:
```
dashboard memory clear
```

### Customizing Display

To enable cumulative change highlighting:
```
dashboard memory -style cumulative on
```

To use the full terminal width:
```
dashboard memory -style full on
```

To change the placeholder character:
```
dashboard memory -style placeholder ?
```

## Integration with Other Modules

The Memory Module works well in conjunction with other Dashboard modules:

- Use with **Expressions Module** ([Expressions Module](#4.9)) to evaluate complex expressions
- Combine with **Variables Module** to monitor variable values alongside memory contents
- Use with **Breakpoints Module** to observe memory at specific program points

Sources: [.gdbinit:1821-1985]()

---

# Page: Registers Module

# Registers Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Registers Module displays CPU registers and their values in a formatted tabular layout during debugging sessions. It highlights registers that have changed values since the last update, making it easy to track register changes while stepping through code.

## Module Overview

The Registers Module is implemented as a class that inherits from the `Dashboard.Module` base class, providing the standard interface required by the GDB Dashboard system. It displays register names alongside their current values and automatically highlights any registers whose values have changed since the previous debug step.

```mermaid
classDiagram
    class "Dashboard.Module" {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class "Registers" {
        -table: dict
        +label()
        +lines(term_width, term_height, style_changed)
        +attributes()
        +format_value(value)
        +fetch_register_list(*match_groups)
    }
    
    "Dashboard.Module" <|-- "Registers"
    
    note for "Registers" "Shows CPU registers and their values\nHighlights changes since last update"
```

Sources: [.gdbinit:1986-2108]()

## Key Features

- Displays registers in a formatted tabular layout
- Highlights registers whose values have changed since the last update
- Configurable to show registers in rows or columns
- Allows filtering specific registers to display
- Automatically formats register values based on their types
- Adapts to terminal width to optimize display

## How Register Data is Processed

```mermaid
flowchart TD
    A["GDB Command Execution"] --> B["Register Fetch"]
    B --> C["Register Filtering"]
    C --> D["Value Formatting"]
    D --> E["Layout Calculation"]
    E --> F["Display Generation"]
    
    subgraph "Register Processing"
        B
        C
        D
    end
    
    subgraph "Layout Processing"
        E
        F
    end
    
    G["Terminal Width"] --> E
    H["User Preferences"] --> C
    H --> E
```

Sources: [.gdbinit:1995-2062]()

## Register Value Formatting

The module formats register values differently depending on their type:

- **Integer registers**: Displayed in hexadecimal format (e.g., `0x00000001`)
- **Pointer registers**: Displayed in hexadecimal format with appropriate width based on architecture
- **Other types**: Use their default string representation

The formatting logic is implemented in the `format_value` static method.

Sources: [.gdbinit:2082-2092]()

## Module Display Layout

The Registers Module automatically arranges registers in a matrix layout, optimizing for the available terminal width. It can display registers in either row-major or column-major order (configurable through the module attributes).

The display layout calculation takes into account:

1. The terminal width
2. The maximum length of register names
3. The maximum length of register values
4. Whether to use row-major or column-major arrangement

```mermaid
graph TB
    R["RegistersModule.lines()"] --> C["Calculate Layout Dimensions"]
    C --> M["Create Register Matrix"]
    M --> F["Format Register Values"]
    F --> D["Generate Display Lines"]
    
    subgraph "Matrix Generation"
        C1["Calculate Maximum Widths"]
        C2["Determine Number of Columns"]
        C3["Determine Number of Rows"]
        C --> C1
        C1 --> C2
        C2 --> C3
    end
    
    subgraph "Display Formatting"
        F1["Apply Highlighting"]
        F2["Apply Padding"]
        F3["Arrange in Columns"]
        F --> F1
        F1 --> F2
        F2 --> F3
    end
```

Sources: [.gdbinit:1995-2062]()

## Register Change Detection

The module tracks register values between updates to detect changes. Changed registers are highlighted to make them easy to spot.

This is implemented by storing register values in a dictionary (the `table` instance variable) and comparing current values with the stored values during each update.

Sources: [.gdbinit:2017-2018]()

## Configuration Options

The Registers Module provides the following configuration options:

| Attribute | Description | Default | Type |
|-----------|-------------|---------|------|
| `column-major` | Display registers in columns instead of rows | `False` | Boolean |
| `list` | Space-separated list of register names to display | `""` (empty string, showing all registers) | String |

Sources: [.gdbinit:2064-2080]()

### Column-Major Display

When `column-major` is set to `True`, registers are arranged vertically (column by column). When set to `False` (default), registers are arranged horizontally (row by row).

### Register Filtering

The `list` attribute allows you to specify which registers to display:

- Empty string (default): Shows all available registers
- Space-separated list: Shows only the specified registers

This is particularly useful for architectures with many registers where you only want to focus on a subset of them.

Sources: [.gdbinit:2072-2079]()

## Automatic Register Discovery

For architectures where the default register list isn't sufficient, the module includes a static method `fetch_register_list()` that extracts available register names from GDB's internal register groups.

By default, this method returns all registers in the "general" group, but it can be customized to fetch registers from other groups.

Sources: [.gdbinit:2094-2108]()

## Integration with GDB Dashboard

The Registers Module integrates with the GDB Dashboard through three key interface methods:

1. `label()`: Returns the module label ("Registers")
2. `lines()`: Generates the content to display based on current register values
3. `attributes()`: Defines the customizable attributes

When the dashboard is rendered, it calls these methods to get the content to display.

```mermaid
sequenceDiagram
    participant Dashboard
    participant RegistersModule
    participant GDB
    
    Dashboard->>RegistersModule: lines(width, height, style_changed)
    RegistersModule->>GDB: parse_and_eval('$register')
    GDB-->>RegistersModule: Register values
    RegistersModule->>RegistersModule: Detect changes
    RegistersModule->>RegistersModule: Format values
    RegistersModule->>RegistersModule: Calculate layout
    RegistersModule-->>Dashboard: Formatted display lines
    Dashboard->>Dashboard: Render output
```

Sources: [.gdbinit:1995-2062](), [.gdbinit:1986-1994]()

## Example Usage

To customize the Registers Module display, you can use the following commands:

```
dashboard registers -style column-major True  # Display registers in columns
dashboard registers -style list "rax rbx rcx rdx"  # Show only these registers
```

To return to the default configuration:

```
dashboard registers -style column-major False  # Display registers in rows
dashboard registers -style list ""  # Show all registers
```

Sources: [.gdbinit:1023-1080]()

---

# Page: Threads Module

# Threads Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Threads Module provides a comprehensive view of all threads in the program being debugged. It displays thread identifiers, names, and current execution points, making it easier to track and manage execution in multi-threaded applications during debugging sessions.

## Overview

This module lists all available threads in the current debugging session, highlighting the active thread and showing the execution point for each thread. It can be configured to show threads from all inferiors (target programs) and to skip running threads when in non-stop mode.

![Threads Module Integration](https://github.com/cyrus-and/gdb-dashboard/raw/master/doc/thead-example.png)

## Architecture

The Threads Module fits into the Dashboard Module system as follows:

```mermaid
classDiagram
    class Dashboard {
        +render()
        +redisplay()
    }

    class Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
    }

    class Threads {
        +label()
        +lines(width, height, style_changed)
        +attributes()
    }

    Dashboard o-- "1..n" Module : contains
    Module <|-- Threads : implements
```

Sources: [.gdbinit:2110-2172]()

## Module Workflow

The Threads Module's operation follows this sequence when generating its display:

```mermaid
sequenceDiagram
    participant Dashboard as "Dashboard"
    participant ThreadsModule as "Threads Module"
    participant GDB as "GDB Python API"
    
    Dashboard->>ThreadsModule: lines(width, height, style_changed)
    ThreadsModule->>GDB: selected_thread()
    GDB-->>ThreadsModule: Return selected thread
    Note right of ThreadsModule: Store current thread/frame
    ThreadsModule->>GDB: Get inferiors and threads
    GDB-->>ThreadsModule: Return thread list
    
    loop For each thread
        alt Thread matches filter criteria
            ThreadsModule->>GDB: thread.switch()
            GDB-->>ThreadsModule: Switch context
            ThreadsModule->>GDB: newest_frame()
            GDB-->>ThreadsModule: Return frame
            ThreadsModule->>ThreadsModule: Format thread info with Stack.get_pc_line()
        else Thread is running or filtered out
            ThreadsModule->>ThreadsModule: Format basic thread info
        end
    end
    
    ThreadsModule->>GDB: Restore original thread/frame
    ThreadsModule-->>Dashboard: Return formatted lines
```

Sources: [.gdbinit:2116-2155]()

## Key Implementation Details

The `lines()` method of the Threads Module is responsible for generating the output that shows thread information. It performs several key operations:

1. Captures the selected thread and frame (to restore them later)
2. Retrieves the list of threads from one or all inferiors based on configuration
3. For each thread:
   - Formats basic information (ID, name)
   - Optionally switches to the thread to obtain current execution point
   - Uses the Stack module's utility function to format location information
4. Restores the original thread and frame selection

The thread selection is preserved during the generation of the module's output, which allows examining all threads without disrupting the user's context.

Sources: [.gdbinit:2116-2155]()

## Thread Information Display

Each line in the module output contains the following information:

| Information | Description | Format |
|-------------|-------------|--------|
| Thread Number | The thread number (or inferior.thread if showing all inferiors) | [N] or [I.N] |
| Thread ID | Native thread identifier | id NNNN |
| Thread Name | Optional thread name (if available) | name XXXX |
| Location | Current execution point (function, file, line) | Same as Stack module |
| Status | For running threads (in non-stop mode) | (running) |

The selected thread is highlighted with a different style to make it easily identifiable.

Sources: [.gdbinit:2132-2150]()

## Configuration Options

The Threads Module provides the following configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| skip-running | False | When set to True, running threads will not be displayed. Useful in non-stop debugging mode where some threads may continue running while others are stopped. |
| all-inferiors | False | When set to True, threads from all inferiors (target programs) will be displayed, not just the selected inferior. Thread numbers will be displayed as "inferior.thread". |

These options can be configured using the standard dashboard command syntax:

```
dashboard threads -style skip-running on
dashboard threads -style all-inferiors on
```

Sources: [.gdbinit:2157-2171]()

## Integration with Other Modules

The Threads Module makes use of the Stack module's `get_pc_line()` function to format the current execution point in a consistent way with the Stack module:

```mermaid
graph TD
    ThreadsModule["Threads Module"]
    StackModule["Stack Module"]
    ThreadsModule -- "calls" --> StackModule
    StackModule -- "get_pc_line()" --> ThreadFormatting["Thread Location Formatting"]
```

This ensures that thread locations are displayed in the same format as in the Stack module, providing a consistent user experience across the dashboard.

Sources: [.gdbinit:2147](), [.gdbinit:1764-1789]()

## Technical Implementation Details

### Thread Selection Safety

The module takes care to preserve the user's selected thread and frame by:
1. Storing the current thread and frame before examining other threads
2. Switching back to the original thread and frame after generating the output
3. Only restoring the frame if the thread is stopped (preventing errors)

This ensures that using the Threads Module doesn't disrupt the debugging session.

Sources: [.gdbinit:2117-2122](), [.gdbinit:2152-2154]()

### Thread Display Formatting

Thread information is formatted with ANSI color codes (when enabled) to highlight:
- The selected thread (using `R.style_selected_1`)
- Other threads (using `R.style_selected_2`)

The module respects the global ANSI setting (`R.ansi`) for terminals that don't support color.

Sources: [.gdbinit:2133-2142]()

## Example Use Cases

The Threads Module is particularly useful in these debugging scenarios:

1. **Multi-threaded application debugging**: Quickly see all active threads and their current execution points
2. **Deadlock investigation**: Identify where different threads are blocked
3. **Race condition analysis**: Monitor thread positions during execution
4. **Thread prioritization**: Identify which threads are running vs. stopped in non-stop mode

## Related Modules

For other aspects of execution context:
- For call stack information, see [Stack Module](#4.4)
- For CPU register values, see [Registers Module](#4.7)

---

# Page: Expressions Module

# Expressions Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Expressions Module provides a way to monitor and display the value of user-defined expressions while debugging with GDB. It allows users to add, remove, and manage a list of expressions that are evaluated and displayed in the dashboard. This feature is particularly useful for tracking specific variables or complex expressions throughout program execution without needing to repeatedly evaluate them manually.

## Overview

The Expressions Module is one of several modules provided by the GDB Dashboard system. It maintains a list of expressions that users can watch during debugging sessions. Each time the dashboard refreshes, these expressions are evaluated and their current values are displayed.

**Key features:**
- Watch arbitrary GDB expressions
- Specify custom display radix for numeric values
- Align expressions for better readability
- Simple management interface (add, remove, clear)

**Module Class Structure**

```mermaid
classDiagram
    class Dashboard_Module {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class Expressions {
        -table[] : list
        -align : bool
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
        +watch(arg)
        +unwatch(arg)
        +clear(arg)
        +get_default_radix()
    }
    
    Dashboard_Module <|-- Expressions
```

Sources: [.gdbinit:2173-2267]()

## Module Architecture

The Expressions Module stores watched expressions in a simple list (`self.table`) and provides methods to add, remove, and display them. When the dashboard is refreshed, each expression is evaluated using GDB's expression evaluation system, and the results are formatted and displayed.

**Expression Evaluation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant ExpressionsModule
    participant GDB
    
    User->>Dashboard: "dashboard expressions watch <expression>"
    Dashboard->>ExpressionsModule: "watch(expression)"
    ExpressionsModule->>ExpressionsModule: "Add to table"
    
    User->>Dashboard: "Trigger display (stop event)"
    Dashboard->>ExpressionsModule: "lines(width, height, style_changed)"
    loop "For each expression"
        ExpressionsModule->>GDB: "parse_and_eval(expression)"
        GDB-->>ExpressionsModule: "Return value"
        ExpressionsModule->>ExpressionsModule: "Format value"
    end
    ExpressionsModule-->>Dashboard: "Return formatted lines"
    Dashboard-->>User: "Display dashboard"
    
    User->>Dashboard: "dashboard expressions unwatch <index>"
    Dashboard->>ExpressionsModule: "unwatch(index)"
    ExpressionsModule->>ExpressionsModule: "Remove from table"
    
    User->>Dashboard: "dashboard expressions clear"
    Dashboard->>ExpressionsModule: "clear()"
    ExpressionsModule->>ExpressionsModule: "Clear table"
```

Sources: [.gdbinit:2173-2179](), [.gdbinit:2208-2257]()

## Module Configuration

The Expressions Module has one configurable attribute:

| Attribute | Default | Type | Description |
|-----------|---------|------|-------------|
| `align`   | `False` | bool | When `True`, expressions are aligned in a column format for better readability |

To configure this attribute, use:
```
dashboard expressions -style align on
```

Sources: [.gdbinit:2225-2231]()

## Commands

The Expressions Module provides three commands to manage the watched expressions:

### watch

```
dashboard expressions watch [/<radix>] <expression>
```

Adds a new expression to the watch list. If the expression is preceded by a slash and a number (e.g., `/16`), that number is used as the radix (base) for displaying the result.

Example:
```
dashboard expressions watch ptr
dashboard expressions watch /16 value
```

### unwatch

```
dashboard expressions unwatch <index>
```

Removes an expression from the watch list based on its index as shown in the dashboard.

Example:
```
dashboard expressions unwatch 1
```

### clear

```
dashboard expressions clear
```

Removes all expressions from the watch list.

Sources: [.gdbinit:2208-2257]()

## Expression Display Process

The Expressions Module formats and displays each watched expression when the dashboard is refreshed. The display includes an index number, the expression itself, and its evaluated value.

**Expression Processing Flow**

```mermaid
flowchart TD
    A["Trigger dashboard display"] --> B["Call Expressions.lines()"]
    B --> C["Get default radix"]
    C --> D["For each expression in table"]
    D --> E{"Expression has /RADIX prefix?"}
    E -- "Yes" --> F["Parse radix and expression"]
    E -- "No" --> G["Use default radix"]
    F --> H["Set output-radix temporarily"]
    G --> I["Evaluate expression with GDB"]
    H --> I
    I --> J["Format value"]
    J --> K["Reset output-radix if changed"]
    K --> L["Format display line"]
    L --> M{"More expressions?"}
    M -- "Yes" --> D
    M -- "No" --> N["Return formatted lines"]
```

### Radix Support

The module allows specifying a custom radix (number base) for individual expressions using the format `/<radix> <expression>`. When an expression uses a custom radix:

1. The module temporarily changes GDB's output radix
2. Evaluates the expression
3. Restores the original output radix

This allows displaying different expressions in different numeric bases (decimal, hexadecimal, octal, etc.) simultaneously.

Sources: [.gdbinit:2182-2206](), [.gdbinit:2258-2266]()

## Output Format

The output format for each expression is:

```
[index] expression = value
```

Where:
- `index` is a sequential number starting from 1
- `expression` is the user-provided expression string
- `value` is the evaluated result of the expression

When the `align` attribute is enabled, all expression strings are padded to align the equals signs.

Example output:
```
[1] ptr        = 0x7fffffffe4a0
[2] *ptr       = 42
[3] /16 value  = 0xff
```

Sources: [.gdbinit:2182-2206]()

## Integration with GDB

The Expressions Module integrates with GDB primarily through two mechanisms:

1. **Expression Evaluation**: Uses `gdb.parse_and_eval()` to evaluate each expression in the current context
2. **Output Radix Handling**: Gets and sets GDB's output radix using parameters

The module handles errors during expression evaluation by displaying the error message in place of the value. This prevents dashboard rendering failures when expressions become invalid (e.g., when a variable goes out of scope).

Sources: [.gdbinit:2182-2206](), [.gdbinit:2258-2266]()

## Usage Examples

### Basic Expression Watching

To watch the value of variables:
```
(gdb) dashboard expressions watch i
(gdb) dashboard expressions watch array[i]
(gdb) dashboard expressions watch ptr->field
```

### Using Custom Radix

To display values in different bases:
```
(gdb) dashboard expressions watch /16 value  # Hexadecimal (base 16)
(gdb) dashboard expressions watch /8 mask    # Octal (base 8)
(gdb) dashboard expressions watch /2 flags   # Binary (base 2)
```

### Complex Expressions

The module can evaluate any valid GDB expression:
```
(gdb) dashboard expressions watch ptr + sizeof(int) * i
(gdb) dashboard expressions watch "Hello, " + name + "!"
```

### Managing Expressions

To remove expressions:
```
(gdb) dashboard expressions unwatch 2  # Remove the second expression
(gdb) dashboard expressions clear      # Remove all expressions
```

---

# Page: Breakpoints Module

# Breakpoints Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



The Breakpoints Module displays a comprehensive list of all breakpoints, watchpoints, and catchpoints in the current debugging session. This module provides developers with a visual overview of all execution control points without having to manually run GDB's `info breakpoints` command.

## Purpose and Functionality

This module visually presents breakpoint information including:

- Regular code breakpoints (including multi-location breakpoints)
- Various types of watchpoints (memory watches)
- Catchpoints for exception handling
- Breakpoint status (enabled/disabled)
- Breakpoint conditions and hit counts
- Pending breakpoints (optional)

The module enhances the standard GDB breakpoint list with better formatting, visual indicators for breakpoint states, and a structured layout that makes it easier to understand complex breakpoint setups.

## Module Architecture

**Breakpoints Module Class Structure**

```mermaid
classDiagram
    class "Dashboard.Module" {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    class "Breakpoints" {
        -NAMES: dict
        +label()
        +lines(width, height, style_changed)
        +attributes()
        -show_pending: bool
    }
    
    "Dashboard.Module" <|-- "Breakpoints"
```

Sources: [.gdbinit:2271-2359]()

The Breakpoints module follows the standard Dashboard Module interface pattern, implementing:

- `label()`: Returns the module title "Breakpoints"
- `lines()`: Generates the formatted content for display
- `attributes()`: Defines the configurable `pending` option

## Breakpoint Data Flow

**Breakpoint Processing and Display Flow**

```mermaid
flowchart TD
    A["Dashboard render request"] --> B["Breakpoints.lines() method"]
    B --> C["fetch_breakpoints() utility"]
    C --> D["Parse 'info breakpoints' text output"]
    C --> E["Get breakpoints from GDB Python API"]
    D --> F["Extract basic breakpoint info"]
    E --> G["Create comprehensive breakpoint records"]
    F --> G
    G --> H["Process each breakpoint record"]
    H --> I["Format common breakpoint info"]
    I --> J{"Determine breakpoint type"}
    J -->|"BP_BREAKPOINT"| K["Format code breakpoint"]
    J -->|"BP_CATCHPOINT"| L["Format catchpoint"]
    J -->|"Other types"| M["Format watchpoint"]
    K --> N["Process multiple locations"]
    K & L & M --> O["Add conditions and hit counts"]
    N --> O
    O --> P["Return formatted text lines"]
```

Sources: [.gdbinit:2283-2349](), [.gdbinit:324-400]()

## Breakpoint Types

The module displays different types of breakpoints with distinct labels:

| Type Constant | Display Label | Description |
|---------------|---------------|-------------|
| `BP_BREAKPOINT` | break | Standard code breakpoint |
| `BP_WATCHPOINT` | watch | Generic watchpoint |
| `BP_HARDWARE_WATCHPOINT` | write watch | Hardware-assisted write watchpoint |
| `BP_READ_WATCHPOINT` | read watch | Hardware-assisted read watchpoint |
| `BP_ACCESS_WATCHPOINT` | access watch | Hardware-assisted access watchpoint |
| `BP_CATCHPOINT` | catch | Exception catchpoint |

Sources: [.gdbinit:2274-2281]()

## Breakpoint Information Structure

**Breakpoint Data Structure**

```mermaid
classDiagram
    class "breakpoint" {
        +number: int
        +type: enum
        +enabled: bool
        +location: string
        +expression: string
        +condition: string
        +temporary: bool
        +hit_count: int
        +pending: bool
        +what: string
        +addresses: list[address_info]
    }
    
    class "address_info" {
        +address: int
        +enabled: bool
        +file_name: string
        +file_line: int
    }
    
    "breakpoint" --> "address_info" : contains
```

Sources: [.gdbinit:363-399]()

The module constructs a detailed representation of each breakpoint with:

- Basic breakpoint properties (number, type, enabled status)
- Location information (source code file and line)
- Expression and condition details
- Hit count statistics
- Multiple address locations for template/inline functions

## Implementation Details

The implementation of the Breakpoints module involves several key techniques:

1. **Dual-sourced breakpoint data**: 
   - Uses `gdb.breakpoints()` API for core breakpoint information
   - Parses the textual output of `info breakpoints` command to gather additional details not exposed through the API

2. **Special handling for multi-location breakpoints**:
   - Detects and properly formats breakpoints that map to multiple memory locations
   - Shows each location with its own sub-number (e.g., 1.1, 1.2)

3. **Visual differentiation**:
   - Enabled breakpoints are displayed with `style_selected_1`
   - Disabled breakpoints are displayed with `style_selected_2`
   - Temporary (one-shot) breakpoints are marked with "once"

Sources: [.gdbinit:2283-2349](), [.gdbinit:324-400]()

## Configuration Options

The module provides a single configuration attribute:

| Attribute | Description | Default | Type |
|-----------|-------------|---------|------|
| `pending` | Controls whether pending breakpoints are displayed | `True` | bool |

Pending breakpoints are those set for code that hasn't been loaded yet. They can be toggled with:

```
dashboard breakpoints -style pending false
```

Sources: [.gdbinit:2351-2358]()

## Example Output

When displayed, the Breakpoints module shows entries like:

```
[1] break at 0x555555555160 in main.c:42 for main
[2] write watch for my_variable if my_variable > 10 hit 3 times
[3] catch throw
[4] break at 0x555555555180 in template.cpp:25 for template<int>
[4.1] at 0x555555555200 in template.cpp:25
[4.2] at 0x555555555230 in template.cpp:25
[5] break <PENDING> for function_not_loaded_yet
```

The formatted display includes:
- Breakpoint number and type
- Memory address (when resolved)
- Source location (file and line)
- Conditions (if specified)
- Hit counts (when non-zero)
- Sub-breakpoints for multiple locations

## Integration with GDB Dashboard

The Breakpoints module operates within the GDB Dashboard framework and leverages several common utilities:

- `fetch_breakpoints()`: Retrieves and processes breakpoint information
- `ansi()`: Applies styling to text output
- `format_address()`: Formats memory addresses consistently

The module is automatically loaded and displayed as part of the dashboard layout, with visibility controlled through the dashboard layout command:

```
dashboard -layout [!]breakpoints ...
```

Sources: [.gdbinit:2270-2359](), [.gdbinit:324-400]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



This page provides a comprehensive reference for all commands available in GDB Dashboard. It covers both global commands that apply to the entire dashboard and module-specific commands for controlling individual dashboard modules. For information about the command system architecture, see [Command System](#3.2).

## Command Hierarchy

The GDB Dashboard follows a hierarchical command structure that organizes functionality into logical groups. This hierarchy helps maintain a clean interface while providing access to all dashboard features.

```mermaid
graph TD
    dashboard["`dashboard`"]
    
    subgraph "Global Commands"
        config["`dashboard -configuration`"]
        output["`dashboard -output`"]
        enabled["`dashboard -enabled`"]
        layout["`dashboard -layout`"]
        style["`dashboard -style`"]
    end
    
    subgraph "Module Commands"
        module["`dashboard &lt;module&gt;`"]
        mod_output["`dashboard &lt;module&gt; -output`"]
        mod_style["`dashboard &lt;module&gt; -style`"]
        mod_cmds["`dashboard &lt;module&gt; &lt;command&gt;`"]
    end
    
    dashboard --> config
    dashboard --> output
    dashboard --> enabled
    dashboard --> layout
    dashboard --> style
    
    dashboard --> module
    module --> mod_output
    module --> mod_style
    module --> mod_cmds
```

Sources: [.gdbinit:403-422](), [.gdbinit:726-786](), [.gdbinit:800-1022]()

## Global Commands

These commands affect the entire dashboard and its overall behavior.

### `dashboard`

The main dashboard command that redisplays the dashboard. When invoked without arguments, it refreshes the display.

**Syntax:** `dashboard`

**Examples:**
- `dashboard` - Redisplay the dashboard

Sources: [.gdbinit:790-798]()

### `dashboard -configuration`

Dump or save the dashboard configuration. With an optional argument, it writes the configuration to the specified file.

**Syntax:** `dashboard -configuration [file]`

**Examples:**
- `dashboard -configuration` - Print the current configuration
- `dashboard -configuration ~/.gdbinit.d/init` - Save the configuration to a file

Sources: [.gdbinit:800-861]()

### `dashboard -output`

Set the output file/TTY for the whole dashboard or single modules. Modules that don't specify their own output will be displayed at this location.

**Syntax:** `dashboard -output [file]`

**Examples:**
- `dashboard -output` - Reset output to standard output (default)
- `dashboard -output /tmp/dashboard.out` - Redirect output to a file

Sources: [.gdbinit:862-906]()

### `dashboard -enabled`

Enable or disable the dashboard. Without arguments, it prints the current status.

**Syntax:** `dashboard -enabled [on|off]`

**Examples:**
- `dashboard -enabled` - Show current status
- `dashboard -enabled on` - Enable the dashboard
- `dashboard -enabled off` - Disable the dashboard

Sources: [.gdbinit:908-932]()

### `dashboard -layout`

Set or show the dashboard layout. Accepts a space-separated list of directives to configure which modules are displayed and in what order.

**Syntax:** `dashboard -layout [!]<module> [[!]<module> ...]`

Each directive is in the form `[!]<module>` where the `!` prefix means the module should be disabled by default.

**Examples:**
- `dashboard -layout` - Show current layout
- `dashboard -layout source memory stack` - Show only these three modules in this order
- `dashboard -layout source !memory stack` - Show source and stack, with memory disabled
- `dashboard -layout !` - Reset to original layout

Sources: [.gdbinit:934-1022]()

### `dashboard -style`

Access and modify global stylable attributes.

**Syntax:** `dashboard -style [attribute [value]]`

**Examples:**
- `dashboard -style` - Show all global style attributes
- `dashboard -style syntax_highlighting` - Show the value of a specific attribute
- `dashboard -style syntax_highlighting "monokai"` - Set a style attribute

Sources: [.gdbinit:1023-1090]()

## Module Commands

These commands control specific dashboard modules. Each module has its own set of commands.

### Module Visibility Toggle

The basic module command toggles the visibility of the module.

**Syntax:** `dashboard <module>`

**Examples:**
- `dashboard source` - Toggle the visibility of the Source module
- `dashboard memory` - Toggle the visibility of the Memory module

Sources: [.gdbinit:742-754]()

### `dashboard <module> -output`

Set the output file/TTY for a specific module.

**Syntax:** `dashboard <module> -output [file]`

**Examples:**
- `dashboard source -output` - Reset the Source module output to default
- `dashboard source -output /tmp/source.out` - Redirect Source module to a file

Sources: [.gdbinit:758-759](), [.gdbinit:862-906]()

### `dashboard <module> -style`

Access and modify module-specific stylable attributes.

**Syntax:** `dashboard <module> -style [attribute [value]]`

**Examples:**
- `dashboard source -style` - Show all style attributes for the Source module
- `dashboard source -style tab-size 8` - Set the tab size for the Source module

Sources: [.gdbinit:761-762](), [.gdbinit:1023-1090]()

## Module-Specific Commands

Each module can define its own set of commands. Here's a reference for the module-specific commands available in the standard modules:

```mermaid
graph TD
    dashcmd["`dashboard`"]
    
    subgraph "Module-Specific Commands"
        src["`dashboard source`"]
        mem["`dashboard memory`"]
        expr["`dashboard expressions`"]
        
        src_scroll["`dashboard source scroll [-N|+N]`"]
        
        mem_watch["`dashboard memory watch &lt;expr&gt; [length]`"]
        mem_unwatch["`dashboard memory unwatch &lt;expr&gt;`"]
        mem_clear["`dashboard memory clear`"]
        
        expr_watch["`dashboard expressions watch [/radix] &lt;expr&gt;`"]
        expr_unwatch["`dashboard expressions unwatch &lt;index&gt;`"]
        expr_clear["`dashboard expressions clear`"]
    end
    
    dashcmd --> src
    dashcmd --> mem
    dashcmd --> expr
    
    src --> src_scroll
    
    mem --> mem_watch
    mem --> mem_unwatch
    mem --> mem_clear
    
    expr --> expr_watch
    expr --> expr_unwatch
    expr --> expr_clear
```

Sources: [.gdbinit:1151-1166](), [.gdbinit:1286-1330](), [.gdbinit:1903-1964](), [.gdbinit:2208-2257]()

### Source Module Commands

#### `dashboard source scroll`

Scroll the source view by relative steps or reset the view.

**Syntax:** `dashboard source scroll [steps]`

**Examples:**
- `dashboard source scroll` - Reset the scroll position
- `dashboard source scroll +5` - Scroll down 5 lines
- `dashboard source scroll -3` - Scroll up 3 lines

Sources: [.gdbinit:1286-1330]()

### Memory Module Commands

#### `dashboard memory watch`

Watch a memory region by expression and length.

**Syntax:** `dashboard memory watch <expression> [length]`

**Examples:**
- `dashboard memory watch $sp` - Watch the stack pointer with default length (16 bytes)
- `dashboard memory watch $sp 64` - Watch 64 bytes starting at the stack pointer
- `dashboard memory watch myVar` - Watch memory at the address of myVar

Sources: [.gdbinit:1904-1919]()

#### `dashboard memory unwatch`

Stop watching a memory region by expression.

**Syntax:** `dashboard memory unwatch <expression>`

**Examples:**
- `dashboard memory unwatch $sp` - Stop watching the stack pointer

Sources: [.gdbinit:1911-1916]()

#### `dashboard memory clear`

Clear all the watched memory regions.

**Syntax:** `dashboard memory clear`

Sources: [.gdbinit:1916-1919]()

### Expressions Module Commands

#### `dashboard expressions watch`

Watch an expression. Optionally with a specific radix (base).

**Syntax:** `dashboard expressions watch [/radix] <expression>`

**Examples:**
- `dashboard expressions watch myVar` - Watch the value of myVar
- `dashboard expressions watch $rax` - Watch the value of the RAX register
- `dashboard expressions watch /16 $rax` - Watch the value of RAX in hexadecimal

Sources: [.gdbinit:2209-2213]()

#### `dashboard expressions unwatch`

Stop watching an expression by index.

**Syntax:** `dashboard expressions unwatch <index>`

**Examples:**
- `dashboard expressions unwatch 1` - Stop watching the first expression

Sources: [.gdbinit:2214-2217]()

#### `dashboard expressions clear`

Clear all the watched expressions.

**Syntax:** `dashboard expressions clear`

Sources: [.gdbinit:2218-2221]()

## Command Completion

GDB Dashboard implements command completion for many of its commands, making them easier to use. The following table shows the completion types available for various commands:

| Command | Completion Type |
|---------|----------------|
| `dashboard memory watch` | Expression completion |
| `dashboard memory unwatch` | Expression completion |
| `dashboard expressions watch` | Expression completion |
| `dashboard -enabled` | Fixed list (`on`, `off`) |
| `dashboard -layout` | Module name completion |
| `dashboard -configuration` | Filename completion |
| `dashboard -output` | Filename completion |
| `dashboard <module> -output` | Filename completion |

Sources: [.gdbinit:692-698](), [.gdbinit:932](), [.gdbinit:1019-1021](), [.gdbinit:1908-1909](), [.gdbinit:2211-2212]()

## Command Processing Flow

The following diagram illustrates how commands are processed in GDB Dashboard:

```mermaid
sequenceDiagram
    participant User
    participant GDB as "GDB Command Interface"
    participant Dashboard as "Dashboard Command"
    participant ModuleCommand as "Module Command"
    participant Module as "Module Instance"
    
    User->>GDB: Enters dashboard command
    GDB->>Dashboard: Invokes dashboard command
    
    alt Global command
        Dashboard->>Dashboard: Process global command
        Dashboard->>Dashboard: Update configuration
        Dashboard->>Dashboard: Redisplay if needed
    else Module toggle command
        Dashboard->>ModuleCommand: Pass to module command
        ModuleCommand->>ModuleCommand: Toggle module visibility
        ModuleCommand->>Dashboard: Trigger redisplay
    else Module subcommand
        Dashboard->>ModuleCommand: Pass to module command
        ModuleCommand->>Module: Execute module-specific action
        Module->>Module: Update internal state
        Module->>Dashboard: Trigger redisplay
    end
    
    Dashboard->>User: Display updated dashboard
```

Sources: [.gdbinit:790-798](), [.gdbinit:742-754](), [.gdbinit:768-785]()

## Command Customization

The dashboard command system is designed to be extensible. When developing custom modules, you can define new commands by implementing the `commands()` method in your module class. This method should return a dictionary of commands with their corresponding action functions and documentation.

The command definition structure is:

```
{
    'command_name': {
        'action': function_to_call,
        'doc': 'Documentation for the command',
        'complete': optional_completion_policy
    }
}
```

Sources: [.gdbinit:1150-1166]()

For more information about creating custom modules and adding commands, see [Module System](#3.1).

---

# Page: Global Commands

# Global Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



Global commands in GDB Dashboard are commands that apply to the entire dashboard system rather than to specific modules. These commands control overall dashboard behavior including configuration management, output redirection, enabling/disabling the dashboard, layout customization, and style settings.

For commands specific to individual modules, see [Module-Specific Commands](#5.2).

## Command Overview

The GDB Dashboard provides several global commands that allow you to control the dashboard's behavior and appearance:

```mermaid
flowchart TD
    dashboard["dashboard"]
    
    dashboard --> config["dashboard -configuration"]
    dashboard --> output["dashboard -output"]
    dashboard --> enabled["dashboard -enabled"]
    dashboard --> layout["dashboard -layout"]
    dashboard --> style["dashboard -style"]
    
    class dashboard primary
    class config,output,enabled,layout,style secondary
```

Sources: [.gdbinit:403-415]()

## Command Hierarchy and Execution Flow

The following diagram illustrates how global commands are structured and processed within the dashboard system:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant Command
    
    User->>GDB: Enter global command
    GDB->>Dashboard: Parse and route command
    Dashboard->>Command: Invoke appropriate command handler
    Command->>Dashboard: Apply changes
    Dashboard->>User: Redisplay updated dashboard
    
    Note over Dashboard,Command: Each global command is implemented as a class<br/>that inherits from gdb.Command
```

Sources: [.gdbinit:409-415]()

## Dashboard Configuration Command

The configuration command allows you to dump or save the current dashboard configuration to a file.

### Syntax

```
dashboard -configuration [filename]
```

- Without an argument, displays the current configuration
- With a filename argument, writes the configuration to the specified file

### Example

```
dashboard -configuration ~/.gdbinit.d/init
```

This command saves your current dashboard configuration to the file `~/.gdbinit.d/init`, which will be loaded automatically when GDB starts.

### Implementation Details

The configuration command dumps:
- Current layout (enabled/disabled modules and their order)
- Dashboard and module styles
- Output settings

Sources: [.gdbinit:800-861]()

## Dashboard Output Command

The output command redirects the dashboard's output to a file or terminal.

### Syntax

```
dashboard -output [file]
```

- Without an argument, resets the output to the standard GDB terminal
- With a filename, redirects output to the specified file or terminal device

### Example

```
dashboard -output /dev/pts/2
```

This command redirects the dashboard output to another terminal window.

### Implementation Notes

- If the specified output identifies a terminal, its geometry will be used for display
- Otherwise, the main GDB terminal geometry is used as a fallback
- Modules without specific output settings follow the main dashboard output setting

Sources: [.gdbinit:862-906]()

## Dashboard Enabled Command

This command allows you to enable or disable the entire dashboard.

### Syntax

```
dashboard -enabled [on|off]
```

- Without arguments, displays the current status
- With `on`, enables the dashboard
- With `off`, disables the dashboard

### Implementation Details

When enabled, the dashboard system:
- Connects to GDB events (continue, stop, exit)
- Automatically updates when the program state changes
- Displays modules according to the layout settings

When disabled:
- GDB events are disconnected
- The dashboard is not displayed

Sources: [.gdbinit:908-932]()

## Dashboard Layout Command

The layout command controls which modules are displayed and their order.

### Syntax

```
dashboard -layout [directives]
```

- Without arguments, shows the current layout
- With `!` as a single argument, resets to the original layout
- With directives, sets a new layout

Layout directives are specified as a space-separated list, where each directive is in the form `[!]<module>`. Modules with a `!` prefix are disabled by default.

### Example

```
dashboard -layout source !assembly variables stack
```

This command configures the dashboard to show the source, variables, and stack modules in that order, with the assembly module disabled.

### Layout Management Workflow

```mermaid
flowchart TD
    input["Input: dashboard -layout source !assembly variables"]
    parse["Parse directives"]
    reset["Reset visibility"]
    order["Order modules according to directives"]
    enable["Enable/disable modules"]
    display["Display updated dashboard"]
    
    input --> parse
    parse --> reset
    reset --> order
    order --> enable
    enable --> display
```

Sources: [.gdbinit:934-1022]()

## Dashboard Style Command

The style command controls the visual appearance of the dashboard.

### Syntax

```
dashboard -style [attribute [value]]
```

- Without arguments, lists all available style attributes and their values
- With only an attribute name, shows the current value
- With attribute and value, sets the style attribute to the specified value

### Common Style Attributes

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| ansi | Control ANSI output | True |
| syntax_highlighting | Pygments style for syntax highlighting | 'monokai' |
| discard_scrollback | Discard scrollback buffer at each redraw | True |
| prompt | GDB prompt format | '{status}' |
| divider_fill_char_primary | Filler for primary dividers | '─' |
| divider_fill_style_primary | Style for primary divider fill | '36' |

### Implementation Notes

Style attributes are defined in the `R` class and can be accessed through the style command. Values are parsed as Python literals and converted to the appropriate type.

Sources: [.gdbinit:1023-1090](), [.gdbinit:42-188]()

## Global Attributes System

The dashboard's global attributes system provides a centralized way to configure the appearance and behavior of the dashboard.

```mermaid
classDiagram
    class R {
        +attributes()
        +ansi
        +syntax_highlighting
        +discard_scrollback
        +compact_values
        +max_value_length
        +value_truncation_string
        +dereference
        +prompt
        +prompt_running
        +prompt_not_running
        +divider_fill_char_primary
        +divider_fill_style_primary
        +style_selected_1
        +style_selected_2
        +style_low
        +style_high
        +style_error
        +style_critical
    }
    
    class StyleCommand {
        +invoke(arg, from_tty)
        +add_styles()
    }
    
    R -- StyleCommand : accesses
```

Sources: [.gdbinit:42-188](), [.gdbinit:1023-1090]()

## Command Usage Examples

### Complete Configuration Workflow

Below is a typical workflow for configuring the dashboard:

1. Enable the dashboard:
   ```
   dashboard -enabled on
   ```

2. Customize the layout:
   ```
   dashboard -layout source variables stack !assembly memory
   ```

3. Adjust global styles:
   ```
   dashboard -style syntax_highlighting vim
   dashboard -style divider_fill_char_primary =
   ```

4. Save the configuration:
   ```
   dashboard -configuration ~/.gdbinit.d/custom_dashboard
   ```

5. Optionally redirect output:
   ```
   dashboard -output /dev/pts/3
   ```

### Configuration File Example

When you use `dashboard -configuration`, it generates a file with content similar to:

```
# auto generated by GDB dashboard

dashboard -layout source variables stack !assembly memory
dashboard -style syntax_highlighting 'vim'
dashboard -style divider_fill_char_primary '='
dashboard -output /dev/pts/3
```

## Event Handling System

Global commands interact with the dashboard's event handling system, which manages dashboard updates in response to GDB events.

```mermaid
stateDiagram-v2
    [*] --> Enabled: dashboard -enabled on
    Enabled --> Disabled: dashboard -enabled off
    Disabled --> Enabled: dashboard -enabled on
    
    state Enabled {
        [*] --> Idle
        Idle --> Rendering: Program stops
        Rendering --> Idle: Display complete
        Idle --> OutputMode: Program continues
        OutputMode --> Rendering: Program stops
    }
```

Sources: [.gdbinit:424-474]()

## Implementation Architecture

The global commands are implemented as classes that inherit from the GDB Command class, each handling a specific aspect of the dashboard's functionality.

```mermaid
classDiagram
    class Dashboard {
        +start()
        +on_continue()
        +on_stop()
        +on_exit()
        +redisplay()
        +enable()
        +disable()
    }
    
    class gdb.Command {
        <<interface>>
    }
    
    class ConfigurationCommand {
        +invoke(arg, from_tty)
        +dump(fs)
    }
    
    class OutputCommand {
        +invoke(arg, from_tty)
    }
    
    class EnabledCommand {
        +invoke(arg, from_tty)
        +complete(text, word)
    }
    
    class LayoutCommand {
        +invoke(arg, from_tty)
        +reset()
        +show()
        +layout(directives)
    }
    
    class StyleCommand {
        +invoke(arg, from_tty)
        +add_styles()
    }
    
    Dashboard *-- ConfigurationCommand
    Dashboard *-- OutputCommand
    Dashboard *-- EnabledCommand
    Dashboard *-- LayoutCommand
    Dashboard *-- StyleCommand
    
    gdb.Command <|-- ConfigurationCommand
    gdb.Command <|-- OutputCommand
    gdb.Command <|-- EnabledCommand
    gdb.Command <|-- LayoutCommand
    gdb.Command <|-- StyleCommand
```

Sources: [.gdbinit:800-1090]()

## Global Dashboard Commands vs. Module Commands

It's important to understand the difference between global dashboard commands and module-specific commands:

| Global Commands | Module Commands |
|-----------------|-----------------|
| Apply to the entire dashboard | Apply to a specific module |
| Control dashboard-wide settings | Control module-specific settings |
| Format: `dashboard -command` | Format: `dashboard <module> [command]` |
| Examples: `-configuration`, `-output`, `-enabled`, `-layout`, `-style` | Examples: `source scroll`, `memory watch`, `expressions watch` |

Sources: [.gdbinit:409-415](), [.gdbinit:756-785]()

## Technical Notes

- Global commands are created during the dashboard initialization
- Commands are registered with GDB using the `gdb.Command` interface
- Command handlers use Python's `invoke` method to process user input
- The dashboard is designed to be extensible, with new commands easily added
- Command completion is supported where appropriate (e.g., for the enabled command)

Sources: [.gdbinit:403-1090]()

---

# Page: Module-Specific Commands

# Module-Specific Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



This page documents the commands specific to individual modules in the GDB Dashboard. These commands allow you to interact with and control the behavior of each module separately. For information about global dashboard commands that apply to the entire dashboard, see [Global Commands](#5.1).

## Command Structure

Module-specific commands follow a consistent structure in the GDB Dashboard:

```
dashboard <module> <command> [arguments]
```

Where:
- `<module>` is the lowercase name of the module (e.g., `source`, `memory`, `expressions`)
- `<command>` is the specific command for that module
- `[arguments]` are any optional arguments the command accepts

## Command System Overview

The following diagram illustrates how module-specific commands fit into the overall command hierarchy:

```mermaid
graph TD
    subgraph "Command Hierarchy"
        dash["dashboard command"]
        dash --> global["Global commands<br>dashboard -enabled<br>dashboard -layout<br>etc."]
        dash --> modcmd["Module commands<br>dashboard &lt;module&gt; ...]
        
        modcmd --> modstyle["dashboard &lt;module&gt; -style ..."]
        modcmd --> modoutput["dashboard &lt;module&gt; -output ..."]
        modcmd --> modspecific["dashboard &lt;module&gt; &lt;command&gt; ..."]
    end
    
    subgraph "Module-Specific Commands"
        modspecific --> source["dashboard source scroll ..."]
        modspecific --> memory["dashboard memory watch/unwatch/clear ..."]
        modspecific --> expressions["dashboard expressions watch/unwatch/clear ..."]
    end
```

Sources: [.gdbinit:750-766](), [.gdbinit:765-785]()

## Internal Command Processing

Module-specific commands are processed through a pipeline that handles command registration, invocation, and execution:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant ModuleInfo
    participant Module
    
    User->>GDB: Enter "dashboard <module> <command> [args]"
    GDB->>Dashboard: Pass command to dashboard subsystem
    Dashboard->>ModuleInfo: Find module by name
    ModuleInfo->>Module: Get commands() dictionary
    Module-->>ModuleInfo: Return available commands
    ModuleInfo->>Dashboard: Register commands with GDB
    
    User->>GDB: Invoke module command
    GDB->>ModuleInfo: Execute command
    ModuleInfo->>Module: Call command's action(args)
    Module-->>ModuleInfo: Perform command action
    ModuleInfo->>Dashboard: Request redisplay
    Dashboard->>User: Show updated display
```

Sources: [.gdbinit:764-785]()

## Available Module-Specific Commands

The GDB Dashboard provides module-specific commands for the following modules:

### Source Module Commands

| Command | Description | Arguments |
|---------|-------------|-----------|
| `dashboard source scroll` | Scroll the source code view | Optional numeric argument for relative steps, empty to reset |

Example usage:
```
dashboard source scroll 5     # Scroll down 5 lines
dashboard source scroll -3    # Scroll up 3 lines
dashboard source scroll       # Reset scrolling
```

Sources: [.gdbinit:1286-1329]()

### Memory Module Commands

| Command | Description | Arguments |
|---------|-------------|-----------|
| `dashboard memory watch` | Watch a memory region | `<expression> [length]` - Expression to evaluate, optional length (default 16 bytes) |
| `dashboard memory unwatch` | Stop watching a memory region | `<expression>` - Expression to remove from watch list |
| `dashboard memory clear` | Clear all watched memory regions | None |

Example usage:
```
dashboard memory watch $rsp 32     # Watch 32 bytes at stack pointer
dashboard memory watch 0x7ffff7a4d000    # Watch 16 bytes (default) at address
dashboard memory unwatch $rsp       # Stop watching region
dashboard memory clear              # Clear all watched regions
```

Sources: [.gdbinit:1902-1964]()

### Expressions Module Commands

| Command | Description | Arguments |
|---------|-------------|-----------|
| `dashboard expressions watch` | Watch an expression | `[/<radix>] <expression>` - Optional radix followed by expression to watch |
| `dashboard expressions unwatch` | Stop watching an expression | `<number>` - Index of expression to remove (as shown in the module) |
| `dashboard expressions clear` | Clear all watched expressions | None |

Example usage:
```
dashboard expressions watch $rax          # Watch the value of RAX register
dashboard expressions watch /16 $rax      # Watch RAX displayed in base 16
dashboard expressions unwatch 1           # Remove the first expression
dashboard expressions clear               # Clear all expressions
```

Sources: [.gdbinit:2207-2256]()

## Command Pattern Analysis

Multiple modules share similar command patterns. The following diagram shows this relationship:

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +commands()
    }
    
    class WatchableModule {
        +watch()
        +unwatch()
        +clear()
    }
    
    class ScrollableModule {
        +scroll()
    }
    
    Module <|-- WatchableModule
    Module <|-- ScrollableModule
    
    WatchableModule <|-- Memory
    WatchableModule <|-- Expressions
    
    ScrollableModule <|-- Source
    
    class Memory {
        +watch(expression, length)
        +unwatch(expression)
        +clear()
    }
    
    class Expressions {
        +watch(expression)
        +unwatch(index)
        +clear()
    }
    
    class Source {
        +scroll(steps)
    }
```

Sources: [.gdbinit:1286-1293](), [.gdbinit:1902-1920](), [.gdbinit:2207-2222]()

## Command Implementation Details

Module-specific commands are implemented through Python callback functions defined in each module class. Each module provides a `commands()` method that returns a dictionary of available commands:

```mermaid
graph TD
    mod["Module instance"]
    cmd["commands() method"]
    dict["Dictionary of commands"]
    action["Action callback function"]
    
    mod --> cmd
    cmd --> dict
    dict --> entry["Command entry"]
    entry --> action
    entry --> doc["Documentation string"]
    entry --> complete["Optional completion policy"]
    
    action --> invoke["Invoked when command executed"]
```

Sources: [.gdbinit:1150-1166](), [.gdbinit:764-785]()

## Command Registration Flow

When the dashboard is initialized, module commands are registered with GDB through the following process:

```mermaid
graph TD
    dash["Dashboard.start()"]
    load["dashboard.load_modules(modules)"]
    create["ModuleInfo creation"]
    add["add_subcommands()"]
    reg["Create GDB commands"]
    
    dash --> load
    load --> create
    create --> add
    add --> reg
    
    reg --> prefix["Command with prefix:<br>dashboard &lt;module&gt; &lt;command&gt;"]
    reg --> doc["Command documentation"]
    reg --> invoke["Command invoke function"]
```

Sources: [.gdbinit:735-767](), [.gdbinit:580-602]()

## Example Usage Scenarios

### Debugging a Memory Corruption Issue

1. Set a breakpoint where corruption might occur
2. Run to the breakpoint
3. Use `dashboard memory watch &ptr 32` to watch memory around the pointer
4. Continue execution to the suspected corruption point
5. The Memory module will highlight changed bytes

### Monitoring Expression Values

1. Start debugging your program
2. Use `dashboard expressions watch myVar->counter` to watch a specific variable
3. Add more expressions with `dashboard expressions watch $rax`
4. Step through your code and observe value changes
5. Remove expressions with `dashboard expressions unwatch 1`

### Navigating Source Code

1. Break at a function of interest
2. View the source code in the Source module
3. Use `dashboard source scroll 10` to scroll down 10 lines
4. Use `dashboard source scroll -5` to scroll up 5 lines
5. Use `dashboard source scroll` to reset the view to center on the current execution point

## Technical Implementation Details

Module commands are registered by the dashboard during initialization through the `ModuleInfo` class, which wraps each module instance and handles commands registration:

1. The `add_subcommands` method iterates through each command defined by the module
2. For each command, it creates a GDB command with the appropriate prefix
3. When invoked, commands are verified for module enabled status
4. After execution, the dashboard is redisplayed to show changes

Sources: [.gdbinit:764-785](), [.gdbinit:725-786]()

---

# Page: Customization and Styling

# Customization and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



This page documents the various ways to customize the appearance and behavior of the GDB Dashboard. The dashboard provides extensive customization options, allowing users to modify everything from colors and layouts to module-specific behaviors and output destinations.

For information about available commands, see [Command Reference](#5).

Sources: [.gdbinit:42-188]()

## Style System Overview

The GDB Dashboard uses a flexible styling system that manages both global dashboard attributes and module-specific attributes. All styling is handled through the `R` class which maintains the default values and provides attribute management.

```mermaid
classDiagram
    class Dashboard {
        +redisplay(style_changed)
    }
    class R {
        +attributes()
        +styles
        +ansi: bool
        +syntax_highlighting: string
        +various styling attributes
    }
    class StyleCommand {
        +invoke(arg, from_tty)
        +add_styles()
    }
    class Module {
        +attributes()
    }
    
    Dashboard --> R : uses attributes from
    Dashboard --> StyleCommand : registers
    StyleCommand --> R : modifies attributes in
    Module --> R : inherits style from
    StyleCommand --> Module : modifies attributes in
```

The styling system works by providing attributes at different levels:
- Global attributes affect the entire dashboard appearance
- Module-specific attributes control how individual modules look and behave
- Style changes trigger a redisplay with the `style_changed` flag set to `True`

Sources: [.gdbinit:42-188](), [.gdbinit:1023-1090]()

## Global Style Attributes

Global styles control the overall appearance of the dashboard and apply to all modules. These are defined in the `R.attributes()` method and can be customized using the `dashboard -style` command.

### Common Attributes

| Attribute Group | Example Attributes | Purpose |
|-----------------|-------------------|---------|
| ANSI Output | `ansi`, `syntax_highlighting` | Control use of colors and syntax highlighting |
| Value Display | `compact_values`, `max_value_length`, `dereference` | Control how values are displayed |
| Prompt | `prompt`, `prompt_running`, `prompt_not_running` | Configure the GDB prompt appearance |
| Dividers | `divider_fill_char_primary`, `divider_label_style_on_primary` | Style the separators between modules |
| Common Styles | `style_selected_1`, `style_high`, `style_error` | Color schemes for different elements |

To view all available global styles:

```
dashboard -style
```

To modify a global style attribute:

```
dashboard -style attribute-name value
```

Sources: [.gdbinit:42-188](), [.gdbinit:1023-1090]()

## Style Customization Flow

The dashboard style system follows a specific flow for applying customizations:

```mermaid
flowchart TD
    User["User"] -->|"dashboard -style attribute value"| StyleCmd["StyleCommand"]
    User -->|"dashboard module -style attribute value"| ModStyleCmd["Module StyleCommand"]
    
    StyleCmd -->|"Parse and validate"| AttrVal["Parse attribute value\n(ast.literal_eval)"]
    ModStyleCmd -->|"Parse and validate"| AttrVal
    
    AttrVal -->|"Valid"| Update["Update attribute"]
    AttrVal -->|"Invalid"| Error["Display error"]
    
    Update --> Redisplay["Redisplay dashboard\nwith style_changed=True"]
    
    Config["Configuration file\n(.gdbinit.d)"] -->|"Load at startup"| StyleCmd
    User -->|"dashboard -configuration filename"| SaveCfg["Save configuration"]
    SaveCfg --> Config
```

Sources: [.gdbinit:1023-1090](), [.gdbinit:800-861]()

## Module-Specific Styling

Each module in the GDB Dashboard defines its own set of customizable attributes through the `attributes()` method. These can be modified using the module-specific style command:

```
dashboard module-name -style attribute-name value
```

### Example Module Attributes

| Module | Key Attributes | Description |
|--------|----------------|-------------|
| Source | `height`, `tab-size`, `highlight-line` | Control the source code display |
| Assembly | `height`, `opcodes`, `function`, `highlight-line` | Control assembly code display |
| Memory | `cumulative`, `full`, `placeholder` | Control memory display format |
| Variables | `compact`, `align`, `sort` | Control variable display format |
| Registers | `column-major`, `list` | Control register display |

To see all attributes for a specific module:

```
dashboard module-name -style
```

Sources: [.gdbinit:1173-1323](), [.gdbinit:1331-1559](), [.gdbinit:1822-1978](), [.gdbinit:1562-1648](), [.gdbinit:1986-2108]()

## Style Attributes Hierarchy

```mermaid
classDiagram
    class R {
        +attributes()
        -global style attributes
    }
    
    class Module {
        <<abstract>>
        +attributes()
        -module specific attributes
    }
    
    class SourceModule {
        +attributes()
        -height
        -tab-size
        -path
        -highlight-line
    }
    
    class AssemblyModule {
        +attributes()
        -height
        -opcodes
        -function
        -highlight-line
    }
    
    class MemoryModule {
        +attributes()
        -cumulative
        -full
        -placeholder
    }
    
    R -- Module : provides default styles
    Module <|-- SourceModule : inherits
    Module <|-- AssemblyModule : inherits 
    Module <|-- MemoryModule : inherits
```

Sources: [.gdbinit:1093-1166](), [.gdbinit:1173-1323](), [.gdbinit:1331-1559](), [.gdbinit:1822-1978]()

## Layout Customization

The layout of the dashboard can be fully customized using the `dashboard -layout` command. This allows you to:

1. Change the order of modules
2. Enable or disable specific modules
3. View the current layout configuration

The layout command accepts a space-separated list of module names, with an optional `!` prefix to disable a module.

### Layout Command Usage

```
dashboard -layout [!]module1 [!]module2 ...
```

To view the current layout:

```
dashboard -layout
```

To reset to the default layout:

```
dashboard -layout !
```

### Layout Process Flow

```mermaid
flowchart TD
    User["User"] -->|"dashboard -layout [!]module1 [!]module2 ..."| LayoutCmd["LayoutCommand"]
    
    LayoutCmd -->|"Parse directives"| ValidateModules["Validate module names"]
    ValidateModules -->|"Valid"| ReorderModules["Reorder and enable/disable modules"]
    ValidateModules -->|"Invalid"| Error["Display error message"]
    
    ReorderModules --> Redisplay["Redisplay dashboard"]
    
    User -->|"dashboard -layout"| ShowLayout["Display current layout"]
    User -->|"dashboard -layout !"| ResetLayout["Reset to default layout"]
    
    SaveConfig["dashboard -configuration file"] -->|"Saves layout"| ConfigFile["Configuration file"]
```

Sources: [.gdbinit:934-1022]()

## Output Customization

The dashboard can be configured to output to different terminals or files, providing flexibility in how debug information is displayed. This is particularly useful for multi-monitor setups or when you want to separate different types of debug information.

### Global Output

To set the output for the entire dashboard:

```
dashboard -output [file/tty]
```

Without an argument, this resets to the standard output.

### Module-Specific Output

Individual modules can be directed to specific outputs:

```
dashboard module-name -output [file/tty]
```

When a module doesn't specify its own output, it uses the global dashboard output.

### Output System Architecture

```mermaid
flowchart TD
    Dashboard["Dashboard"] --> GlobalOutput["Global Output Setting"]
    GlobalOutput -->|"Default for"| Modules["Modules without specific output"]
    
    Module1["Module1"] -->|"Can override with"| Module1Output["Module1 Output Setting"]
    Module2["Module2"] -->|"Can override with"| Module2Output["Module2 Output Setting"]
    Module3["Module3"] --> GlobalOutput
    
    Dashboard -->|"render()"| OutputMap["Create output-to-module map"]
    OutputMap -->|"Process each output"| FormatOutput["Format and write to each output"]
    
    FormatOutput -->|"Write to"| TerminalOutput["Terminal outputs"]
    FormatOutput -->|"Write to"| FileOutput["File outputs"]
```

Sources: [.gdbinit:862-907](), [.gdbinit:492-578]()

## Configuration Persistence

The dashboard configuration can be saved to a file for persistence across GDB sessions using the `dashboard -configuration` command.

### Configuration Command Usage

```
dashboard -configuration [filename]
```

When a filename is provided, the configuration is saved to that file. Without a filename, the current configuration is displayed but not saved.

### Configuration Flow

```mermaid
flowchart TD
    User["User"] -->|"dashboard -configuration filename"| ConfigCmd["ConfigurationCommand"]
    
    ConfigCmd -->|"Save to file"| ConfigFile["Configuration file\n(.gdbinit.d/filename)"]
    ConfigFile -->|"Loaded at startup"| Startup["GDB startup"]
    
    ConfigCmd -->|"Dumps"| Layout["Layout configuration"]
    ConfigCmd -->|"Dumps"| GlobalStyles["Global styles"]
    ConfigCmd -->|"Dumps"| ModuleStyles["Module styles"]
    ConfigCmd -->|"Dumps"| Outputs["Output settings"]
```

The configuration is saved in a format that can be sourced by GDB on startup. The dashboard automatically loads configuration files from the following locations (in alphabetical order):

- `/etc/gdb-dashboard`
- `$XDG_CONFIG_HOME/gdb-dashboard` (defaults to `~/.config/gdb-dashboard`)
- `~/Library/Preferences/gdb-dashboard`
- `~/.gdbinit.d`

Sources: [.gdbinit:800-861](), [.gdbinit:640-659]()

## ANSI Color Styling

The dashboard uses ANSI escape codes for styling text. The style values are typically specified as ANSI SGR (Select Graphic Rendition) parameters.

### Common Style Values

| Value | Effect |
|-------|--------|
| 0 | Reset all attributes |
| 1 | Bold/Bright |
| 30-37 | Foreground colors |
| 90-97 | Bright foreground colors |
| 40-47 | Background colors |

The dashboard uses predefined styles that can be customized:

| Style Attribute | Default | Purpose |
|-----------------|---------|---------|
| style_selected_1 | 1;32 | Primary selection highlighting |
| style_selected_2 | 32 | Secondary selection highlighting |
| style_low | 90 | Low emphasis text |
| style_high | 1;37 | High emphasis text |
| style_error | 31 | Error messages |
| style_critical | 0;41 | Critical information |

The `ansi` function [.gdbinit:232-236]() is used to apply these styles to text when ANSI output is enabled.

Sources: [.gdbinit:42-188](), [.gdbinit:232-236]()

## Syntax Highlighting

The dashboard supports syntax highlighting for source code and assembly through the Pygments library. This can be customized using the `syntax_highlighting` attribute.

To enable or change the syntax highlighting style:

```
dashboard -style syntax_highlighting style_name
```

To disable syntax highlighting:

```
dashboard -style syntax_highlighting ""
```

Available styles can be listed with:

```python
python from pygments.styles import *
python for style in get_all_styles(): print(style)
```

The `Beautifier` class [.gdbinit:192-227]() handles the syntax highlighting process, detecting the appropriate lexer based on file type or assembly flavor.

Sources: [.gdbinit:192-227](), [.gdbinit:54-62]()

## Practical Customization Examples

Here are some practical examples of dashboard customization:

### Creating a Custom Color Scheme

```
dashboard -style style_selected_1 "1;36"
dashboard -style style_selected_2 "36"
dashboard -style style_high "1;37"
dashboard -style style_low "90"
dashboard -style divider_fill_style_primary "35"
dashboard -style divider_label_style_on_primary "1;35"
```

### Customizing the Source Module

```
dashboard source -style height 15
dashboard source -style tab-size 2
dashboard source -style highlight-line true
dashboard source -style path true
```

### Customizing the Memory Module

```
dashboard memory -style cumulative true
dashboard memory -style full true
dashboard memory -style placeholder "."
```

### Saving Your Configuration

```
dashboard -configuration ~/.gdbinit.d/my_dashboard_config
```

Sources: [.gdbinit:1023-1090](), [.gdbinit:800-861]()

## Best Practices

1. **Start Simple**: Begin with small customizations and gradually build up.
2. **Use Configuration Files**: Save your configurations to files to persist them across sessions.
3. **Module-Specific Outputs**: For complex debugging, consider sending different modules to different terminals.
4. **Custom Layouts**: Create task-specific layouts (e.g., one for memory analysis, another for source debugging).
5. **Keep ANSI Enabled**: The dashboard looks best with ANSI colors enabled.

Sources: [.gdbinit:42-188](), [.gdbinit:934-1022](), [.gdbinit:862-907]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms of the GDB Dashboard project, including its core components and any dependencies. Understanding the licensing is essential for users who wish to use, modify, or distribute the software.

## Project License

GDB Dashboard is released under the MIT License, one of the most permissive open source licenses available.

### MIT License Terms

The MIT License grants the following permissions to users of GDB Dashboard:

```mermaid
flowchart TD
    License["MIT License"]
    
    subgraph "Rights Granted"
        Use["Right to use<br>without restriction"]
        Modify["Right to modify"]
        Distribute["Right to distribute"]
        Sublicense["Right to sublicense"]
        Sell["Right to sell copies"]
    end
    
    subgraph "Requirements"
        CopyrightNotice["Include copyright notice"]
        Disclaimer["No warranty"]
    end
    
    License --> Use
    License --> Modify
    License --> Distribute
    License --> Sublicense
    License --> Sell
    
    License --> CopyrightNotice
    License --> Disclaimer
```

Sources: [LICENSE:1-19]()

### License Details

The complete license text can be found in the LICENSE file at the root of the project repository. The key components of this license include:

- **Copyright Holder**: Andrea Cardaci (cyrus.and@gmail.com)
- **Copyright Years**: 2015-2024
- **Permissions**: Users are granted permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software.
- **Conditions**: The copyright notice and permission notice must be included in all copies or substantial portions of the software.
- **Disclaimer**: The software is provided "as is" without warranty of any kind.

Sources: [LICENSE:1-19]()

## License Relationship with Components

The following diagram illustrates the license relationship between the GDB Dashboard and its components:

```mermaid
graph TD
    User([User]) --> GDB["GDB<br>(GNU GPL v3)"]
    
    GDB -- loads --> Dashboard["GDB Dashboard<br>(MIT License)"]
    
    Dashboard -- uses --> PythonAPI["GDB Python API<br>(GNU GPL v3)"]
    Dashboard -- optionally uses --> Pygments["Pygments Library<br>(BSD License)"]
    
    Dashboard -- includes --> Modules["Dashboard Modules<br>(MIT License)"]
    
    subgraph "MIT Licensed Components"
        Modules
        Dashboard
    end
```

Sources: [LICENSE:1-19]()

## Third-Party Dependencies

GDB Dashboard has minimal dependencies, but it's important to understand their licensing as well:

| Dependency | License | Requirement |
|------------|---------|-------------|
| GDB | GNU GPL v3 | GDB Dashboard is a GDB extension but doesn't distribute GDB itself |
| Pygments (optional) | BSD License | Optional dependency for syntax highlighting |
| Python | Python Software Foundation License | Required to run GDB Dashboard, but not distributed with it |

### Licensing Compatibility

- The MIT License of GDB Dashboard is compatible with the GNU GPL v3 license of GDB.
- The use of the Pygments library (BSD License) is also compatible with the MIT License.
- While GDB Dashboard connects to GDB through Python API, it remains a separate work under its own MIT License.

Sources: [LICENSE:1-19]()

## Requirements for Redistribution

If you redistribute GDB Dashboard, either modified or unmodified, you must:

1. Include the original copyright notice and MIT License text in your distribution
2. If you've modified GDB Dashboard, clearly indicate the changes you've made
3. Be aware that the MIT License does not grant you copyright to the original code, only permission to use and distribute it

## License Compliance for Users and Contributors

```mermaid
flowchart TD
    User([User]) --> Use["Use GDB Dashboard"]
    User --> Modify["Modify GDB Dashboard"]
    User --> Distribute["Distribute GDB Dashboard"]
    
    Modify --> IncludeLicense["Include original<br>MIT license"]
    Distribute --> IncludeLicense
    
    IncludeLicense --> Compliance["License Compliance"]
    
    subgraph "User Obligations"
        IncludeLicense
    end
    
    subgraph "User Rights"
        Use
        Modify
        Distribute
        CommercialUse["Commercial Use"]
        PrivateUse["Private Use"]
    end
    
    User --> CommercialUse
    User --> PrivateUse
    
    ContributeToDashboard["Contribute to<br>GDB Dashboard"] --> AgreeToMIT["Submit under<br>MIT License"]
    AgreeToMIT --> MaintainerAccepts["Maintainer<br>accepts contribution"]
```

Sources: [LICENSE:1-19]()

## Summary of License Implications

1. **For end users**: You can freely use GDB Dashboard for any purpose, including commercial use, without restrictions.

2. **For developers modifying the code**: You can modify the code for your own use without restrictions, but if you distribute your modifications, you should include the original license.

3. **For redistributors**: If you redistribute GDB Dashboard, you must include the original license and copyright notice.

4. **For commercial users**: Commercial use is permitted without restrictions.

The MIT License's simplicity and permissiveness make GDB Dashboard highly accessible for a wide range of users and use cases, while still providing basic protections for the original author.

Sources: [LICENSE:1-19]()