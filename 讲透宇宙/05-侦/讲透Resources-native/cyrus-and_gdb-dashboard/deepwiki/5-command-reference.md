<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 5 Command Reference · fetched 2026-11-16 -->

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

