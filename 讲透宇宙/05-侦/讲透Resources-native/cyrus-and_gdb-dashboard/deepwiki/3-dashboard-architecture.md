<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 3 Dashboard Architecture · fetched 2026-11-16 -->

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

