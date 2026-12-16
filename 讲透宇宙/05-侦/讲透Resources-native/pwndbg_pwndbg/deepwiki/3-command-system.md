<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 3 Command System · fetched 2026-11-16 -->

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/__init__.py](pwndbg/__init__.py)
- [pwndbg/commands/__init__.py](pwndbg/commands/__init__.py)
- [pwndbg/commands/ida.py](pwndbg/commands/ida.py)
- [pwndbg/commands/misc.py](pwndbg/commands/misc.py)
- [pwndbg/commands/start.py](pwndbg/commands/start.py)

</details>



The pwndbg Command System is the core framework that enables pwndbg to register and execute custom commands in the debugger. It provides a structured way to extend GDB/LLDB with new functionality, organize commands into categories, and manage command execution flow. This document explains how the command system works internally and how it interfaces with the debugger.

For information about creating new commands, see [Creating New Commands](#3.1).

## Command Registration

Commands in pwndbg are registered using either the `Command` class or the `ArgparsedCommand` decorator, with the latter being preferred for commands with complex argument parsing needs.

```mermaid
graph TD
    UserFunction["User-defined Function"] --> ArgparsedDecorator["@ArgparsedCommand Decorator"]
    UserFunction --> CommandClass["Command Class"]
    ArgparsedDecorator --> ArgparsedCommandClass["_ArgparsedCommand Class"]
    ArgparsedCommandClass --> CommandClass
    CommandClass --> CommandRegistry["Command Registry"]
    CommandRegistry --> CommandsList["commands List"]
    CommandRegistry --> CommandNamesSet["command_names Set"]
```

The Command Registration Architecture diagram shows how a user-defined function becomes a command in pwndbg. The system works as follows:

1. A user-defined function is decorated with `@ArgparsedCommand` or wrapped with the `Command` class.
2. The `@ArgparsedCommand` decorator internally creates an instance of `_ArgparsedCommand` which extends `Command`.
3. The command is registered in the global `commands` list and its name is added to the `command_names` set.

Sources: [pwndbg/commands/__init__.py:36-37](), [pwndbg/commands/__init__.py:74-201](), [pwndbg/commands/__init__.py:597-654]()

## Command Execution Flow

When a user enters a command in the debugger, the command system processes it through a well-defined execution flow.

```mermaid
graph TD
    UserInput["User Input"] --> DbgCmd["Debugger Command Handler"]
    DbgCmd --> Invoke["Command.invoke(argument, from_tty)"]
    Invoke --> SplitArgs["Command.split_args(argument)"]
    SplitArgs --> CheckRepeat["Command.check_repeated(argument, from_tty)"]
    SplitArgs --> Call["Command.__call__(*args, **kwargs)"]
    Call --> Function["User Function Execution"]
    Call --> ErrorHandling["Error Handling via pwndbg.exception.handle()"]
```

The Command Execution Flow diagram illustrates how a command is processed from user input to function execution:

1. The user enters a command, which is passed to the debugger's command handler.
2. The debugger calls the command's `invoke` method with the raw argument string and a flag indicating whether the command was entered from a terminal.
3. The `invoke` method uses `split_args` to parse the argument string into Python args and kwargs.
4. The command checks if it's being repeated (user pressed Enter to repeat the last command).
5. The command calls its `__call__` method, which executes the user function.
6. Any errors are handled by `pwndbg.exception.handle()`.

Sources: [pwndbg/commands/__init__.py:143-164](), [pwndbg/commands/__init__.py:131-141](), [pwndbg/commands/__init__.py:193-201]()

## Command Categories

Commands in pwndbg are organized into categories defined in the `CommandCategory` enum, which helps users find and understand related commands.

```mermaid
graph TD
    CommandsList["commands List"] --> Categories["CommandCategory Enum"]
    Categories --> StartCat["START"]
    Categories --> NextCat["NEXT/STEP/CONTINUE"]
    Categories --> ContextCat["CONTEXT"]
    Categories --> MemoryCat["MEMORY"]
    Categories --> StackCat["STACK"]
    Categories --> HeapCat["PTMALLOC2/JEMALLOC"]
    Categories --> RegisterCat["REGISTER"]
    Categories --> ProcessCat["PROCESS"]
    Categories --> DisassCat["DISASS"]
    Categories --> MiscCat["MISC"]
    Categories --> WinDbgCat["WINDBG"]
    Categories --> DevCat["DEV"]
```

The Command Categories diagram shows how commands are organized into logical groups. The categories include:

1. **START**: Commands for starting program execution (`start`, `entry`)
2. **CONTEXT**: Commands for displaying execution context
3. **MEMORY**: Commands for examining memory
4. **STACK**: Commands for examining the stack
5. **REGISTER**: Commands for examining registers
6. **DISASS**: Commands for disassembling code
7. **MISC**: Miscellaneous commands
8. And more

Users can view commands by category using the `pwndbg -c CATEGORY` command.

Sources: [pwndbg/commands/__init__.py:40-59](), [pwndbg/commands/misc.py:76-143]()

## Conditional Command Execution

Pwndbg provides a set of decorators that control when commands can be executed, ensuring they're only run in appropriate contexts.

```mermaid
graph TD
    CommandFunction["Command Function"] --> Conditionals["Conditional Decorators"]
    Conditionals --> OnlyWhenRunning["@OnlyWhenRunning"]
    Conditionals --> OnlyWithFile["@OnlyWithFile"]
    Conditionals --> OnlyWhenLocal["@OnlyWhenLocal"]
    Conditionals --> OnlyWithHeap["@OnlyWithResolvedHeapSyms / @OnlyWhenHeapIsInitialized"]
    Conditionals --> OnlyForKernel["@OnlyWhenQemuKernel / @OnlyWhenUserspace"]
    Conditionals --> OtherConditions["Other Conditional Decorators"]
    Conditionals --> ArgparsedCmd["@ArgparsedCommand"]
    ArgparsedCmd --> RegisterCommand["Register Command"]
```

The Conditional Command Execution diagram illustrates how decorators control command execution:

1. **@OnlyWhenRunning**: Command can only be executed when the program is running
2. **@OnlyWithFile**: Command can only be executed when a file is loaded
3. **@OnlyWhenLocal**: Command can only be executed in local debugging sessions
4. **@OnlyWithResolvedHeapSyms**: Command requires resolved heap symbols
5. **@OnlyWhenQemuKernel**: Command is specific to QEMU kernel debugging

Conditional decorators are applied before the `@ArgparsedCommand` decorator, which registers the command.

Sources: [pwndbg/commands/__init__.py:314-556](), [pwndbg/commands/start.py:133-135](), [pwndbg/commands/ida.py:23-25]()

## Command Argument Handling

The command system provides robust argument handling capabilities, particularly through the `ArgparsedCommand` decorator which integrates with Python's `argparse` module.

```mermaid
graph TD
    ArgparseParser["argparse.ArgumentParser"] --> ArgparsedCommand["@ArgparsedCommand"]
    ArgparsedCommand --> _ArgparsedCommand["_ArgparsedCommand Class"]
    _ArgparsedCommand --> SplitArgs["split_args() Method"]
    SplitArgs --> ParseArgs["parser.parse_args()"]
    ParseArgs --> CommandFunction["Command Function"]
    
    FixTypes["Argument Type Fixers"] --> FixFuncs["fix(), fix_int(), fix_reraise()"]
    FixTypes --> ParseArgs
    FixFuncs --> CommandFunction
```

The Command Argument Handling diagram shows how arguments are processed:

1. An `argparse.ArgumentParser` is created to define the command's arguments.
2. The parser is passed to the `@ArgparsedCommand` decorator.
3. The decorator creates an `_ArgparsedCommand` instance which overrides `split_args()`.
4. When the command is invoked, `split_args()` uses the parser to convert the raw argument string to Python args/kwargs.
5. Special "fixer" functions like `fix()`, `fix_int()`, and `fix_reraise()` help convert GDB expressions to Python values.

This powerful argument handling system makes it easy to create commands with complex arguments, options, and help documentation.

Sources: [pwndbg/commands/__init__.py:559-595](), [pwndbg/commands/__init__.py:204-308](), [pwndbg/commands/misc.py:19-29](), [pwndbg/commands/start.py:50-71]()

## Command Listing and Discovery

Pwndbg provides a built-in `pwndbg` command that lists available commands, helping users discover and understand the available functionality.

```mermaid
graph TD
    PwndbgCommand["pwndbg Command"] --> ListFilter["list_and_filter_commands()"]
    ListFilter --> CategoryFilter["Filter by Category"]
    ListFilter --> PatternFilter["Filter by Pattern"]
    ListFilter --> Commands["commands List"]
    ListFilter --> ResultTable["Tabulated Results"]
    CategoryFilter --> DisplayCommands["Display Commands by Category"]
```

The Command Listing and Discovery diagram shows how users can find and explore commands:

1. The `pwndbg` command lists all registered commands.
2. Users can filter commands by category with `pwndbg -c CATEGORY`.
3. Users can filter commands by pattern with `pwndbg PATTERN`.
4. Command aliases are displayed alongside the primary command name.
5. Commands are displayed in a tabulated format with their descriptions.

Examples:
- `pwndbg`: List all pwndbg commands
- `pwndbg -c MEMORY`: List all Memory-related commands
- `pwndbg heap`: List all commands containing "heap"

Sources: [pwndbg/commands/misc.py:99-143](), [pwndbg/commands/misc.py:145-178]()

## Internal Command Registry

Internally, the command system maintains a registry of all commands and prevents duplicate registrations.

| Variable | Type | Purpose |
|----------|------|---------|
| `commands` | List[Command] | Stores all registered command objects |
| `command_names` | Set[str] | Stores all registered command names |
| `builtin_override_whitelist` | Set[str] | GDB built-in commands that pwndbg can override |

When a command is registered:
1. It's checked against `command_names` to prevent duplicates.
2. If it would override a GDB built-in command, it's checked against `builtin_override_whitelist`.
3. The command is added to `commands` and its name to `command_names`.

During a pwndbg reload operation, special handling allows re-registering existing commands.

Sources: [pwndbg/commands/__init__.py:36-37](), [pwndbg/commands/__init__.py:77-87](), [pwndbg/commands/__init__.py:114-124]()

## Command Aliasing

The command system supports command aliases, allowing multiple command names to execute the same function.

```mermaid
graph TD
    CommandFunction["Command Function"] --> MainCommand["Primary Command"]
    CommandFunction --> AliasCommand1["Alias Command 1"]
    CommandFunction --> AliasCommand2["Alias Command 2"]
    MainCommand --> CommandRegistry["Command Registry"]
    AliasCommand1 --> CommandRegistry
    AliasCommand2 --> CommandRegistry
    AliasCommand1 --> IsAlias["is_alias = True"]
    AliasCommand2 --> IsAlias
```

Aliases can be specified when registering a command:

```python
@pwndbg.commands.ArgparsedCommand(
    parser, 
    aliases=["main", "init"],
    category=CommandCategory.START
)
def start(args=None):
    # Command implementation
    pass
```

The `start` command above can also be invoked as `main` or `init`. Aliases are stored in the command object and displayed when listing commands.

Sources: [pwndbg/commands/__init__.py:88-98](), [pwndbg/commands/start.py:77-83]()

## Conclusion

The pwndbg Command System provides a robust framework for extending debugger functionality through custom commands. It handles command registration, argument parsing, conditional execution, and more. Understanding this system is essential for both users who want to make the most of pwndbg's capabilities and developers who want to extend pwndbg with new commands.

---

