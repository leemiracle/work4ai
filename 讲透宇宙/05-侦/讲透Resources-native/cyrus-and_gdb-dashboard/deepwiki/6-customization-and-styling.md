<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 6 Customization and Styling · fetched 2026-11-16 -->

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

