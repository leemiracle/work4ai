<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 9 Configuration and Events · fetched 2026-11-16 -->

# Configuration and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/color/syntax_highlight.py](pwndbg/color/syntax_highlight.py)
- [pwndbg/color/theme.py](pwndbg/color/theme.py)
- [pwndbg/commands/config.py](pwndbg/commands/config.py)
- [pwndbg/exception.py](pwndbg/exception.py)
- [pwndbg/gdblib/config.py](pwndbg/gdblib/config.py)
- [pwndbg/gdblib/events.py](pwndbg/gdblib/events.py)
- [pwndbg/lib/config.py](pwndbg/lib/config.py)
- [tests/gdb-tests/tests/test_command_config.py](tests/gdb-tests/tests/test_command_config.py)
- [tests/gdb-tests/tests/test_gdblib_parameter.py](tests/gdb-tests/tests/test_gdblib_parameter.py)

</details>



This document explains pwndbg's configuration system and event handling mechanism. The configuration system allows users to customize pwndbg's behavior, while the events system enables callback registration for various GDB events, allowing pwndbg components to respond to debugger state changes.

## Configuration System Overview

Pwndbg implements a layered configuration system that extends GDB's built-in parameter mechanism. This system allows both users to customize their experience and developers to create configurable components.

```mermaid
graph TD
    User["User"] -->|"set param value"| GDBParam["GDB Parameter System"]
    GDBParam -->|"forwards change"| PwndbgParam["Pwndbg Parameter"]
    PwndbgParam -->|"stores"| InternalValue["Parameter Value"]
    PwndbgParam -->|"notifies"| Triggers["Change Triggers"]
    
    subgraph "Parameter Scopes"
        ConfigScope["Config Scope"]
        ThemeScope["Theme Scope"]
        HeapScope["Heap Scope"]
    end
    
    ConfigScope --> PwndbgParam
    ThemeScope --> PwndbgParam
    HeapScope --> PwndbgParam
    
    subgraph "Parameter Types"
        BoolParam["Boolean Parameters"]
        IntParam["Integer Parameters"]
        StringParam["String Parameters"]
        EnumParam["Enum Parameters"]
        AutoBoolParam["Auto Boolean Parameters"]
    end
    
    BoolParam --> PwndbgParam
    IntParam --> PwndbgParam
    StringParam --> PwndbgParam
    EnumParam --> PwndbgParam
    AutoBoolParam --> PwndbgParam
    
    GDBParam -->|"help display"| HelpText["Parameter Documentation"]
    PwndbgParam -->|"provides"| HelpText
    
    ConfigCmd["config command"] -->|"displays"| PwndbgParam
    ThemeCmd["theme command"] -->|"displays"| PwndbgParam
    HeapConfigCmd["heap-config command"] -->|"displays"| PwndbgParam
    ConfigFileCmd["configfile command"] -->|"generates"| ConfigFile["Configuration File"]
```

Sources: [pwndbg/lib/config.py:42-257](), [pwndbg/gdblib/config.py:42-141](), [pwndbg/commands/config.py:13-112]()

### Parameter Creation and Management

Parameters in pwndbg are managed through the `add_param` function, which creates a configuration point that can be accessed via properties on the config module. Each parameter has a name, default value, documentation, and optionally a parameter class and scope.

```python
# Example of parameter creation
debug = config.add_param("exception-verbose", False, 
                         "print a full stacktrace for exceptions raised in pwndbg commands")
```

Parameters are divided into three scopes:
- **Config** - General configuration parameters
- **Theme** - Visual appearance settings
- **Heap** - Heap analysis specific settings

Sources: [pwndbg/lib/config.py:54-60](), [pwndbg/lib/config.py:219-307]()

### Parameter Types

Pwndbg supports various parameter types mapping to GDB's parameter types:

| Pwndbg Parameter Type | Description | GDB Equivalent |
|---------------------|-------------|----------------|
| PARAM_BOOLEAN | True/False values | gdb.PARAM_BOOLEAN |
| PARAM_ZINTEGER | Signed integers | gdb.PARAM_ZINTEGER |
| PARAM_STRING | String values | gdb.PARAM_STRING |
| PARAM_ENUM | One of predefined values | gdb.PARAM_ENUM |
| PARAM_AUTO_BOOLEAN | True/False/Auto values | gdb.PARAM_AUTO_BOOLEAN |
| PARAM_INTEGER | Non-zero signed integers | gdb.PARAM_INTEGER |
| PARAM_UINTEGER | Non-zero unsigned integers | gdb.PARAM_UINTEGER |

Sources: [pwndbg/lib/config.py:16-37](), [pwndbg/gdblib/config.py:28-39]()

### GDB Integration

Pwndbg integrates its parameter system with GDB's built-in parameter system through the `Parameter` class in `gdblib/config.py`. This class:

1. Registers pwndbg parameters with GDB
2. Translates between pwndbg's internal representation and GDB's representation
3. Handles parameter changes from both pwndbg and GDB sides

```mermaid
graph TD
    subgraph "GDB Parameter System" 
        GDBParam["gdb.Parameter"]
        GDBGetSet["get_set_string()"]
        GDBGetShow["get_show_string()"]
    end
    
    subgraph "Pwndbg Parameter System"
        PwndbgParam["pwndbg.lib.config.Parameter"]
        PwndbgValue["value property"]
        PwndbgTriggers["update_listeners"]
    end
    
    GDBParam -->|"inherits from"| PwndbgAdapter["pwndbg.gdblib.config.Parameter"]
    PwndbgAdapter -->|"wraps"| PwndbgParam
    
    User["User"] -->|"set param value"| GDBParam
    GDBParam -->|"calls"| GDBGetSet
    GDBGetSet -->|"updates"| PwndbgValue
    PwndbgValue -->|"notifies"| PwndbgTriggers
    
    User -->|"show param"| GDBParam
    GDBParam -->|"calls"| GDBGetShow
    GDBGetShow -->|"reads"| PwndbgValue
    
    ChangeListener["Change Listener Functions"] -->|"registered with"| PwndbgTriggers
```

Sources: [pwndbg/gdblib/config.py:42-141](), [pwndbg/lib/config.py:60-217]()

### Configuration Commands

Pwndbg provides several commands to view and manage configuration:

- **`config`** - Displays or filters general configuration parameters
- **`theme`** - Displays or filters theme-related parameters
- **`heap-config`** - Displays or filters heap-specific parameters
- **`configfile`** - Generates a configuration file with current settings
- **`themefile`** - Generates a theme configuration file

Example usage:
```
pwndbg> config
Name                  Documentation                      Value 
-----------------------------------------------------------------
context-code-lines    number of lines to print at the    10 
                      code context 
... [other parameters]

pwndbg> set exception-verbose on
pwndbg> config exception-verbose
Name               Documentation                                Value 
-----------------------------------------------------------------------
exception-verbose  print a full stacktrace for exceptions       on (off) 
                   raised in pwndbg commands
```

Sources: [pwndbg/commands/config.py:63-206]()

## Event System

Pwndbg's event system provides a way to register callbacks for various GDB events. These callbacks are executed when specific events occur in the debugging session.

```mermaid
flowchart TD
    subgraph "GDB Events"
        Stop["gdb.events.stop"]
        Exit["gdb.events.exited"]
        NewObj["gdb.events.new_objfile"]
        Continue["gdb.events.cont"]
        MemChange["gdb.events.memory_changed"]
        RegChange["gdb.events.register_changed"]
        Prompt["gdb.events.before_prompt"]
        Thread["gdb.events.new_thread"]
    end
    
    subgraph "Custom Events"
        StartEvent["gdb.events.start (Custom)"]
    end
    
    subgraph "Event Decorators"
        StopDec["@stop"]
        ExitDec["@exit"]
        NewObjDec["@new_objfile"]
        ContDec["@cont"]
        StartDec["@start"]
        ThreadDec["@thread"]
        PromptDec["@before_prompt"]
        MemChangeDec["@mem_changed"]
        RegChangeDec["@reg_changed"]
    end
    
    subgraph "Handler Priority"
        CacheClear["HandlerPriority.CACHE_CLEAR"]
        LowPriority["HandlerPriority.LOW"]
    end
    
    Function["User Function"] -->|"decorated with"| StopDec
    StopDec -->|"registers with"| Stop
    
    Function -->|"decorated with"| StartDec
    StartDec -->|"registers with"| StartEvent
    
    Stop -->|"can trigger"| StartEvent
    NewObj -->|"can trigger"| StartEvent
    
    Handler["Event Handler"] -->|"prioritized by"| CacheClear
    Handler -->|"or"| LowPriority
    
    EventRegistry["Event Registry"] -->|"contains"| Handler
    
    PauseFunc["pause()"] -->|"pauses"| EventRegistry
    UnpauseFunc["unpause()"] -->|"unpauses"| EventRegistry
```

Sources: [pwndbg/gdblib/events.py:1-384]()

### Event Types

Pwndbg supports the following event types:

| Event Decorator | Description | GDB Event |
|----------------|-------------|-----------|
| `@stop` | When execution stops | gdb.events.stop |
| `@exit` | When the program exits | gdb.events.exited |
| `@cont` | When execution continues | gdb.events.cont |
| `@new_objfile` | When a new object file is loaded | gdb.events.new_objfile |
| `@start` | Custom event when program starts | (custom implementation) |
| `@thread` | When a new thread is created | gdb.events.new_thread |
| `@before_prompt` | Before the GDB prompt is displayed | gdb.events.before_prompt |
| `@mem_changed` | When memory contents change | gdb.events.memory_changed |
| `@reg_changed` | When register values change | gdb.events.register_changed |

Sources: [pwndbg/gdblib/events.py:314-346]()

### Event Registration and Handlers

Registering an event handler is done by decorating a function:

```python
@pwndbg.gdblib.events.stop
def update_on_stop():
    # This function will be called when execution stops
    pass
```

Event handlers can be assigned priorities:
- `HandlerPriority.CACHE_CLEAR` - Highest priority, typically for clearing caches
- `HandlerPriority.LOW` - Lower priority handlers run after cache clearing

Event handlers can be temporarily disabled using the `pause()` and `unpause()` functions:

```python
# Pause all stop event handlers
pwndbg.gdblib.events.pause(gdb.events.stop)

# Unpause them later
pwndbg.gdblib.events.unpause(gdb.events.stop)
```

Sources: [pwndbg/gdblib/events.py:237-308](), [pwndbg/gdblib/events.py:361-369]()

### Custom Start Event

Pwndbg implements a custom `start` event because GDB doesn't provide a built-in event for when a binary is first loaded:

```python
class StartEvent:
    def __init__(self) -> None:
        self.registered: List[Callable[..., Any]] = []
        self.running = False
        
    # Other methods...
```

This event is triggered in response to other events (like `new_objfile` or the first `stop` event after attaching).

Sources: [pwndbg/gdblib/events.py:69-98]()

### GDB Workarounds

The event system includes several workarounds for GDB bugs, including:

- Handling cases where events are fired when threads are still running
- Working around issues with "Remote 'g' packet reply is too long" errors
- Detecting and preventing deadlocks in event handlers
- Safe queuing and execution of event handlers

These workarounds can be configured with the `gdb-workaround-stop-event` parameter, which has three possible values:
- `disabled` - Disables the workaround (default)
- `disabled-deadlock` - Disables only deadlock detection
- `enabled` - Enables asynchronous stop events

Sources: [pwndbg/gdblib/events.py:34-50](), [pwndbg/gdblib/events.py:119-206]()

## Integration with Configuration

The configuration and event systems are integrated in several ways:

```mermaid
graph TD
    subgraph "Configuration System"
        Param["Parameter"]
        Trigger["Trigger Functions"]
        Value["Parameter Value"]
    end
    
    subgraph "Event System"
        EventReg["Event Registration"]
        EventHandler["Event Handler"]
    end
    
    User["User"] -->|"changes"| Param
    Param -->|"updates"| Value
    Value -->|"activates"| Trigger
    
    EventHandler -->|"can change"| Value
    Trigger -->|"can register as"| EventHandler
    
    Config["@config.trigger"] -->|"registers"| Trigger
    EventDeco["@events.stop"] -->|"registers"| EventHandler
```

### Configuration Triggers

The `trigger` decorator allows functions to be automatically called when specific configuration parameters change:

```python
@pwndbg.config.trigger(param1, param2)
def update_on_change():
    # This function will be called when param1 or param2 changes
    pass
```

This mechanism enables components to react to configuration changes without needing to poll for them.

Sources: [pwndbg/lib/config.py:284-292]()

### Exception Handling Configuration

The exception handling system uses configuration parameters to control behavior:

- `exception-verbose` - Whether to print full stack traces for exceptions
- `exception-debugger` - Whether to start a debugger when exceptions occur

```python
verbose = config.add_param(
    "exception-verbose",
    False,
    "print a full stacktrace for exceptions raised in pwndbg commands",
)
debug = config.add_param(
    "exception-debugger", 
    False, 
    "whether to debug exceptions raised in Pwndbg commands"
)
```

Sources: [pwndbg/exception.py:37-44]()

### Syntax Highlighting Configuration

Pwndbg's syntax highlighting is also configurable:

```python
pwndbg.config.add_param("syntax-highlight", True, "source code / assembly syntax highlight")
style = theme.add_param(
    "syntax-highlight-style",
    "monokai",
    "source code / assembly syntax highlight stylename of pygments module",
)
```

The `@pwndbg.config.trigger(style)` decorator is used to update the syntax highlighting formatter when the style changes.

Sources: [pwndbg/color/syntax_highlight.py:20-46]()

## Practical Usage

### Viewing Configuration

To view current configuration:
```
# Show all configuration parameters
pwndbg> config

# Show only parameters matching a pattern
pwndbg> config context

# Show theme settings
pwndbg> theme
```

### Changing Configuration

To change a parameter:
```
# Set a boolean parameter
pwndbg> set exception-verbose on

# Set an integer parameter
pwndbg> set context-code-lines 15

# Set a string parameter
pwndbg> set banner-title "My Debug Session"
```

### Creating Configuration Files

To create configuration files that can be loaded in `.gdbinit`:
```
# Generate configuration file with changed settings
pwndbg> configfile

# Generate theme file with changed settings
pwndbg> themefile

# Show all settings, not just changed ones
pwndbg> configfile --show-all
```

The generated files can be added to your `.gdbinit` after pwndbg is initialized.

Sources: [pwndbg/commands/config.py:183-206]()

### Default Location for Configuration Files

Pwndbg configuration files are not automatically loaded. After generating configuration files with `configfile` or `themefile`, you need to:

1. Save the output to a file
2. Source that file in your `.gdbinit` after pwndbg initialization

This approach allows for selective application of configuration settings.

---

