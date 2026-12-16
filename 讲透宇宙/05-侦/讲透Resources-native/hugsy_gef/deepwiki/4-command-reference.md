<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 4 Command Reference · fetched 2026-11-16 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots.md](docs/screenshots.md)
- [gef.py](gef.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides a comprehensive overview of GEF's command system, covering 50+ commands organized by functional category. Commands are the primary interface for interacting with GEF's analysis capabilities, ranging from heap inspection to binary security analysis.

For detailed information about specific command categories, see:
- Context display system and panes: [Context Display System](#4.1)
- Heap analysis commands: [Heap Analysis Commands](#4.2)
- Memory inspection commands: [Memory Inspection Commands](#4.3)
- Binary and security analysis: [Binary & Security Analysis Commands](#4.4)
- Execution control: [Execution Control & Tracing](#4.5)

For extending GEF with custom commands, see [Creating Custom Commands](#6.2).

## Command System Architecture

All GEF commands inherit from the `GenericCommand` base class and are registered using the `@register` decorator. Commands are automatically loaded when GEF initializes and become available in the GDB command namespace.

### Command Registration and Invocation Flow

```mermaid
graph TB
    Register["@register decorator<br/>[gef.py:146]"]
    GenericCommand["GenericCommand base class"]
    RegisteredSet["__registered_commands__ set<br/>[gef.py:146]"]
    GDBCommand["gdb.Command"]
    
    Register -->|"decorates"| CommandClass["Command Class<br/>(e.g., HeapCommand)"]
    CommandClass -->|"inherits from"| GenericCommand
    GenericCommand -->|"inherits from"| GDBCommand
    Register -->|"adds to"| RegisteredSet
    
    User["User Input<br/>(gdb) heap chunks"]
    GDBParser["GDB Command Parser"]
    Invoke["Command.invoke()"]
    DoInvoke["Command.do_invoke()"]
    
    User --> GDBParser
    GDBParser -->|"matches command name"| Invoke
    Invoke -->|"calls"| DoInvoke
    DoInvoke -->|"executes command logic"| Output["Output to terminal"]
```

**Sources:** [gef.py:146](), [gef.py:8000-9000]()

### Command Class Structure

Commands implement a consistent interface through the `GenericCommand` base class:

```mermaid
classDiagram
    class GenericCommand {
        +_cmdline_: str
        +_syntax_: str
        +_aliases_: list
        +_example_: str
        +invoke(args, from_tty)
        +do_invoke(argv)
        +pre_load()
        +post_load()
    }
    
    class HeapCommand {
        +_cmdline_: "heap"
        +_syntax_: "heap (chunks|bins|arenas|...)"
        +do_invoke(argv)
    }
    
    class ChecksecCommand {
        +_cmdline_: "checksec"
        +_syntax_: "checksec [FILENAME]"
        +do_invoke(argv)
    }
    
    class ContextCommand {
        +_cmdline_: "context"
        +_syntax_: "context [legend|regs|stack|...]"
        +do_invoke(argv)
    }
    
    GenericCommand <|-- HeapCommand
    GenericCommand <|-- ChecksecCommand
    GenericCommand <|-- ContextCommand
```

**Sources:** [gef.py:8000-9000]()

## Command Categories

GEF commands are organized into six functional categories based on their primary purpose:

```mermaid
graph TB
    GEF["GEF Command System"]
    
    subgraph Memory["Memory Analysis"]
        MEM1["hexdump"]
        MEM2["dereference"]
        MEM3["vmmap"]
        MEM4["scan"]
        MEM5["search-pattern"]
        MEM6["xor-memory"]
        MEM7["memory"]
    end
    
    subgraph Heap["Heap Analysis"]
        HEAP1["heap chunks"]
        HEAP2["heap bins"]
        HEAP3["heap arenas"]
        HEAP4["heap-analysis-helper"]
    end
    
    subgraph Binary["Binary & Security Analysis"]
        BIN1["checksec"]
        BIN2["elf-info"]
        BIN3["got"]
        BIN4["functions"]
        BIN5["canary"]
        BIN6["aslr"]
        BIN7["pie"]
    end
    
    subgraph Exec["Execution Control"]
        EXEC1["entry-break"]
        EXEC2["stepover"]
        EXEC3["skipi"]
        EXEC4["trace-run"]
        EXEC5["stub"]
    end
    
    subgraph UI["UI & Display"]
        UI1["context"]
        UI2["theme"]
        UI3["highlight"]
        UI4["pcustom"]
        UI5["registers"]
    end
    
    subgraph Util["Utilities"]
        UTIL1["pattern"]
        UTIL2["format-string-helper"]
        UTIL3["eval"]
        UTIL4["config"]
        UTIL5["gef-remote"]
    end
    
    GEF --> Memory
    GEF --> Heap
    GEF --> Binary
    GEF --> Exec
    GEF --> UI
    GEF --> Util
```

**Sources:** [gef.py:1-12000](), [mkdocs.yml:26-75]()

## Complete Command List

The following table provides a comprehensive list of all GEF commands, organized by category:

| Category | Command | Description |
|----------|---------|-------------|
| **Memory Analysis** | `hexdump` | Display memory in hexadecimal format with optional highlighting |
| | `dereference` | Recursively dereference pointers from a given address |
| | `vmmap` | Display the entire virtual memory address space layout |
| | `scan` | Search memory for specific patterns or values |
| | `search-pattern` | Search for patterns in memory sections |
| | `xor-memory` | XOR a memory region with a key |
| | `memory` | Manage memory watches and operations |
| | `xinfo` | Display extended information about an address |
| **Heap Analysis** | `heap` | Main heap analysis command with subcommands |
| | `heap chunks` | Display heap chunks in the current arena |
| | `heap bins` | Display heap bins (fastbins, unsorted, small, large) |
| | `heap arenas` | Display all arenas in the process |
| | `heap-analysis-helper` | Runtime heap corruption detection (UaF, double-free) |
| **Binary & Security** | `checksec` | Display binary security protections (NX, PIE, Canary, RelRO) |
| | `elf-info` | Display detailed ELF file structure information |
| | `got` | Display Global Offset Table entries and their targets |
| | `functions` | List all functions in the binary |
| | `canary` | Display stack canary value for the current thread |
| | `aslr` | Check or toggle ASLR status |
| | `pie` | Display or set PIE breakpoints |
| **Execution Control** | `entry-break` | Set a breakpoint at the binary entry point |
| | `stepover` | Step over calls (step until next instruction) |
| | `skipi` | Skip instruction(s) by modifying PC |
| | `trace-run` | Create a runtime trace of function calls |
| | `stub` | Stub out function calls by replacing with nops |
| **UI & Display** | `context` | Display customizable execution context |
| | `theme` | Manage color themes |
| | `highlight` | Add/remove/list custom string highlights |
| | `pcustom` | Create custom display structures |
| | `registers` | Display register values with formatting |
| **Process Management** | `process-search` | Search for processes by name |
| | `process-status` | Display detailed process status information |
| | `gef-remote` | Connect to a remote gdbserver or QEMU instance |
| **Utilities** | `pattern` | Generate/search De Bruijn patterns |
| | `format-string-helper` | Analyze format string vulnerabilities |
| | `eval` | Evaluate expressions in GEF context |
| | `config` | View or modify GEF configuration settings |
| | `arch` | Display or set current architecture |
| | `version` | Display GEF version and system information |
| | `gef` | Main GEF command with various subcommands |
| | `help` | Display help for GEF commands |
| **Code Modification** | `patch` | Patch memory or binary with custom values |
| | `nop` | NOP out instructions at specified address |
| | `edit-flags` | Modify CPU flags interactively |
| **Advanced Features** | `shellcode` | Search for or generate shellcode |
| | `hijack-fd` | Redirect file descriptor operations |
| | `tmux-setup` | Automatically setup tmux layout for GEF |
| | `xfiles` | Display open file descriptors |
| | `aliases` | Manage command aliases |
| | `name-break` | Set named breakpoints |
| | `print-format` | Print values in various formats |
| | `reset-cache` | Clear GEF internal caches |

**Sources:** [mkdocs.yml:26-75](), [gef.py:8000-12000]()

## Command Usage Patterns

### Basic Command Invocation

Commands are invoked directly in GDB with their name and optional arguments:

```
(gdb) heap chunks
(gdb) checksec
(gdb) vmmap /lib/x86_64-linux-gnu/libc.so.6
```

### Commands with Subcommands

Several commands implement subcommand patterns:

```mermaid
graph LR
    heap["heap command"]
    heap --> chunks["chunks<br/>Display heap chunks"]
    heap --> bins["bins<br/>Display bins"]
    heap --> arenas["arenas<br/>Display arenas"]
    
    context["context command"]
    context --> regs["regs<br/>Register pane"]
    context --> stack["stack<br/>Stack pane"]
    context --> code["code<br/>Disassembly pane"]
    
    gef["gef command"]
    gef --> config["config<br/>Configuration"]
    gef --> save["save<br/>Save settings"]
    gef --> restore["restore<br/>Restore settings"]
```

**Sources:** [gef.py:8000-12000]()

### Command Arguments and Parsing

Commands use `argparse` for argument parsing when decorated with `@parse_arguments`:

```
# Command with required positional argument
(gdb) hexdump 0x400000

# Command with optional flags
(gdb) vmmap --binary /bin/ls

# Command with multiple arguments
(gdb) patch byte 0x400000 0x90 0x90 0x90
```

**Sources:** [gef.py:448-503]()

## Command Registration Process

```mermaid
sequenceDiagram
    participant Source as gef.py loaded
    participant Decorator as @register decorator
    participant Registry as __registered_commands__
    participant GDB as GDB Command System
    
    Source->>Decorator: Class definition with @register
    Decorator->>Registry: Add class to __registered_commands__
    Note over Registry: Set contains all command classes
    Source->>GDB: Instantiate command classes
    GDB->>GDB: Register commands in namespace
    Note over GDB: Commands available to user
```

The registration process occurs during GEF initialization:

1. **Decoration Phase**: The `@register` decorator is applied to command classes at import time
2. **Registry Phase**: Classes are added to `__registered_commands__` set [gef.py:146]()
3. **Instantiation Phase**: GEF iterates over registered commands and instantiates them
4. **GDB Registration**: Each command instance registers itself with GDB's command system

**Sources:** [gef.py:146](), [gef.py:8000-9000]()

## Architecture-Specific Commands

Some commands adapt their behavior based on the current architecture:

| Architecture Feature | Affected Commands | Behavior |
|---------------------|------------------|----------|
| Register names | `registers`, `context` | Display architecture-specific registers (e.g., RAX vs R0) |
| Pointer size | `dereference`, `hexdump` | Adjust dereferencing width (32-bit vs 64-bit) |
| Calling convention | `trace-run`, `format-string-helper` | Use correct parameter passing (stack vs registers) |
| Instruction format | `stepover`, `skipi` | Handle variable-length instructions |
| Endianness | All memory operations | Respect architecture byte order |

**Sources:** [gef.py:2800-6000]()

## Command Configuration

All commands support configuration through GEF's configuration system. Settings follow the pattern `command.setting`:

```
(gdb) gef config context.nb_lines_stack 8
(gdb) gef config theme.context_title_line yellow
(gdb) gef config heap.use_malloc_alignment True
```

Configuration settings persist in `~/.gef.rc` when saved with `gef save`.

**Sources:** [gef.py:1100-1400]()

## Command Output and Formatting

Commands use consistent formatting helpers:

| Helper | Purpose | Example |
|--------|---------|---------|
| `Color.colorify()` | Apply ANSI colors | `Color.redify("ERROR")` |
| `format_address()` | Format addresses | `0x00007ffff7a00000` |
| `titlify()` | Create section headers | `═══ Registers ═══` |
| `gef_print()` | Print with buffering | Output control for context |

**Sources:** [gef.py:506-571](), [gef.py:219-227]()

## Related Pages

For detailed information about specific command categories:
- [Context Display System](#4.1) - Comprehensive coverage of the `context` command and custom panes
- [Heap Analysis Commands](#4.2) - In-depth heap analysis techniques and commands
- [Memory Inspection Commands](#4.3) - Memory examination and search capabilities
- [Binary & Security Analysis Commands](#4.4) - Binary format parsing and security checks
- [Execution Control & Tracing](#4.5) - Control flow manipulation and tracing

For extending the command system:
- [Extension API Overview](#6.1) - Core extension mechanisms including command registration
- [Creating Custom Commands](#6.2) - Step-by-step guide for implementing custom commands

---

