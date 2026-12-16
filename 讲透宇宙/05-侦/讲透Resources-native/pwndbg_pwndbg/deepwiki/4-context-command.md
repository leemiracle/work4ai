<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 4 Context Command · fetched 2026-11-16 -->

# Context Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/commands/context.py](pwndbg/commands/context.py)
- [pwndbg/ui.py](pwndbg/ui.py)
- [tests/gdb-tests/tests/test_context_commands.py](tests/gdb-tests/tests/test_context_commands.py)

</details>



The Context Command is a core feature of pwndbg that displays the current state of execution in a comprehensive and visually structured format. It provides critical information such as register values, disassembly, stack contents, source code, and more in a single view, making it easier to understand the program's state during debugging.

## Overview

The Context Command (often abbreviated as `ctx`) is designed to give debuggers a comprehensive view of program state at a glance. When invoked, it shows multiple sections of information simultaneously, providing a holistic view of the execution environment.

```mermaid
graph TD
    user["User Input"] --> context["context Command"]
    
    context --> collect["Collect Current State"]
    collect --> render["Render Sections"]
    render --> display["Display Output"]
    
    subgraph "Configuration"
        config_params["Configuration Parameters"]
        output_settings["Output Settings"]
        theme["Theme Settings"]
    end
    
    config_params --> context
    output_settings --> render
    theme --> render
    
    subgraph "Context Sections"
        regs["Registers"]
        disasm["Disassembly"]
        stack["Stack"]
        code["Source Code"]
        backtrace["Backtrace"]
        ghidra["Ghidra Decompilation"]
        expressions["Watched Expressions"]
        threads["Threads"]
        heap_tracker["Heap Tracker"]
    end
    
    render --> regs
    render --> disasm
    render --> stack
    render --> code
    render --> backtrace
    render --> ghidra
    render --> expressions
    render --> threads
    render --> heap_tracker
```

Sources: [pwndbg/commands/context.py:689-772]()

## Usage

The basic command syntax is:

```
context [section1 section2 ...] [--on|--off]
```

Where sections can be any of: `regs`, `disasm`, `code`, `ghidra`, `stack`, `backtrace`, `expressions`, `threads`, `heap_tracker`, or `last_signal`.

For example:
- `context` - Shows all enabled sections
- `context regs disasm` - Shows only registers and disassembly
- `context regs --off` - Disables the registers section in subsequent context commands
- `context --on` - Re-enables all sections

Sources: [pwndbg/commands/context.py:665-686]()

## Architecture

The Context Command is implemented as a modular system where each section is rendered by a dedicated function. The main `context` function orchestrates the display by calling the appropriate section renderers based on configuration.

```mermaid
flowchart TD
    context["context()"]
    
    subgraph "Section Renderers"
        context_regs["context_regs()"]
        context_disasm["context_disasm()"]
        context_code["context_code()"]
        context_stack["context_stack()"]
        context_backtrace["context_backtrace()"]
        context_ghidra["context_ghidra()"]
        context_expressions["context_expressions()"]
        context_threads["context_threads()"]
        context_heap_tracker["context_heap_tracker()"]
        context_last_signal["context_last_signal()"]
    end
    
    context --> sections["Parse Requested Sections"]
    sections --> call["Call Section Renderers"]
    call --> context_regs
    call --> context_disasm
    call --> context_code
    call --> context_stack
    call --> context_backtrace
    call --> context_ghidra
    call --> context_expressions
    call --> context_threads
    call --> context_heap_tracker
    call --> context_last_signal
    
    subgraph "Output Handling"
        output["Output Redirection"]
        formatting["Banner & Formatting"]
        screen_control["Screen Control"]
    end
    
    context_regs --> output
    context_disasm --> output
    context_code --> output
    context_stack --> output
    context_backtrace --> output
    context_ghidra --> output
    context_expressions --> output
    context_threads --> output
    context_heap_tracker --> output
    context_last_signal --> output
    
    output --> formatting
    formatting --> screen_control
    screen_control --> display["Display Result"]
```

Sources: [pwndbg/commands/context.py:689-772](), [pwndbg/commands/context.py:1371-1390]()

## Context Sections

### Registers Section

The registers section displays the current values of CPU registers. It can be displayed in either standard or compact format, with color highlighting for registers that have changed since the last context view.

```
[ REGISTERS / show-flags off / show-compact-regs off ]
RAX  0x00000000
RBX  0x00000000
RCX  0x00000000
RDX  0x00000000
...
```

Configuration options:
- `show-flags` - Whether to show flags registers
- `show-compact-regs` - Whether to show registers in a compact, columnar format
- `show-compact-regs-columns` - Number of columns for compact display
- `show-retaddr-reg` - Whether to show return address register

Sources: [pwndbg/commands/context.py:854-865](), [pwndbg/commands/context.py:901-953]()

### Disassembly Section

The disassembly section shows machine code instructions near the current program counter, with annotations for memory references, function calls, and emulated register values.

```
[ DISASM / x86-64 / set emulate on ]
   0x400080 <_start>       mov    eax, 0                 EAX => 0
   0x400085 <_start+5>     mov    edi, 0x1337            EDI => 0x1337
   0x40008a <_start+10>    mov    esi, 0xdeadbeef        ESI => 0xdeadbeef
 ► 0x40008f <_start+15>    syscall  <SYS_read>
        fd:       0x1337
        buf:      0xdeadbeef
        nbytes:   0x10
```

Configuration options:
- `context-disasm-lines` - Number of lines to display
- `emulate` - Whether to show emulated register values

Sources: [pwndbg/commands/context.py:976-1013]()

### Source Code Section

The source code section displays the actual source code of the program if available, highlighting the current line.

```
[ SOURCE (CODE) ]
In file: example.c:42
 41  int main() {
 ►  42      printf("Hello, World!\n");
 43      return 0;
 44  }
```

Configuration options:
- `context-code-lines` - Number of source code lines to display
- `context-code-tabstop` - Number of spaces for tab characters
- `highlight-source` - Whether to highlight the current line
- `code-prefix` - Prefix marker for the current line

Sources: [pwndbg/commands/context.py:1104-1125]()

### Stack Section

The stack section shows memory contents near the stack pointer, with annotations for recognized pointers.

```
[ STACK ]
00:0000│ rsp  0x7fffffffe000 —▸ 0x7ffff7de1000 ◂— 0x10102464c457f
01:0008│      0x7fffffffe008 —▸ 0x7ffff7ffc620 ◂— 0x0
02:0010│      0x7fffffffe010 ◂— 0x0
```

Configuration options:
- `context-stack-lines` - Number of stack entries to display

Sources: [pwndbg/commands/context.py:1133-1141]()

### Backtrace Section

The backtrace section shows the call stack, with frame numbers and function names.

```
[ BACKTRACE ]
 ► 0 0x400080 main
   1 0x7ffff7a3a080 __libc_start_main+240
```

Configuration options:
- `context-backtrace-lines` - Number of backtrace lines to display
- `backtrace-prefix` - Prefix for current frame
- `backtrace-frame-label` - Label for frame numbers

Sources: [pwndbg/commands/context.py:1152-1197]()

### Ghidra Decompilation Section

The Ghidra decompilation section shows the current function decompiled by Ghidra.

```
[ GHIDRA DECOMPILE ]
int main(int argc, char **argv) {
    printf("Hello, World!\n");
    return 0;
}
```

Configuration options:
- `context-ghidra` - When to show Ghidra decompilation (always, never, if-no-source)

Sources: [pwndbg/commands/context.py:637-660]()

### Expressions Section

The expressions section displays the values of user-defined watches.

```
[ EXPRESSIONS ]
1: $rax = 0x0
2: p/x $rbx
$1 = 0x0
```

Sources: [pwndbg/commands/context.py:592-624]()

### Threads Section

The threads section shows information about all program threads, highlighting the current thread.

```
[ THREADS (3 total) ]
 ► 1  "main" running: 0x400080 <main>
   2  "worker" stopped: 0x400100 <worker_function>
   3  "timer" running: 0x400200 <timer_callback>
```

Configuration options:
- `context-max-threads` - Maximum number of threads to display

Sources: [pwndbg/commands/context.py:1234-1319]()

### Heap Tracker Section

The heap tracker section displays information about potential heap issues detected by pwndbg.

```
[ HEAP TRACKER ]
Detected the following potential issue: Double free detected at 0x55555555a000
```

Sources: [pwndbg/commands/context.py:868-883]()

## Configuring Context

The context display can be configured through various parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `context-sections` | Which sections to display and in what order | `set context-sections "regs disasm stack"` |
| `context-clear-screen` | Whether to clear the screen before printing | `set context-clear-screen on` |
| `context-output` | Where to send output (stdout or file) | `set context-output stdout` |
| `context-reserve-lines` | When to reserve lines to reduce screen shake | `set context-reserve-lines if-ctx-fits` |

For each section, there are specific configuration parameters as outlined in the sections above.

Sources: [pwndbg/commands/context.py:93-107](), [pwndbg/commands/context.py:155-165]()

## Context Output Redirection

You can redirect specific context sections to different outputs using the `contextoutput` command:

```
contextoutput <section> <output> <clearing> [<banner>] [<width>]
```

For example:
- `contextoutput regs /tmp/registers.txt True both` - Send register output to a file
- `contextoutput disasm stdout True none` - Send disassembly to stdout with no banner

Sources: [pwndbg/commands/context.py:295-334]()

## Context History

The context command maintains a history of previous context views, which can be navigated using the following commands:

- `contextprev [count]` - Show previous context
- `contextnext [count]` - Show next context
- `contextsearch <string> [section]` - Search for string in context history

The history feature is particularly useful when analyzing program execution over time, as it allows you to go back and see how the program state has changed.

```mermaid
graph LR
    subgraph "Context History Navigation"
        prev["contextprev"] --> history["Context History"]
        next["contextnext"] --> history
        search["contextsearch"] --> history
        
        history --> display["Display Selected Context"]
    end
    
    subgraph "History Storage"
        section1["Registers History"]
        section2["Disassembly History"]
        section3["Stack History"]
        section4["Other Sections"]
    end
    
    history --> section1
    history --> section2
    history --> section3
    history --> section4
```

Sources: [pwndbg/commands/context.py:348-363](), [pwndbg/commands/context.py:431-538]()

## Watches

You can add expressions to be evaluated and displayed in each context view:

- `contextwatch <expression> [cmd]` - Add watch expression (eval or execute)
- `contextunwatch <num>` - Remove watch expression

For example:
- `contextwatch $rax` - Watch the value of RAX register
- `contextwatch execute "info proc"` - Execute GDB command in each context

Sources: [pwndbg/commands/context.py:544-588]()

## Implementation Details

The context command system in pwndbg is implemented with several key components:

1. **Section Renderers**: Functions like `context_regs()`, `context_disasm()`, etc. that generate the content for each section.

2. **Output Handling**: Classes like `StdOutput`, `FileOutput`, and `CallOutput` that handle redirecting output to different destinations.

3. **History Management**: Functions to store and retrieve historical context views.

4. **UI Formatting**: Banner generation, coloring, and formatting functions.

```mermaid
classDiagram
    class context {
        +command()
        +subcontext: list
        +enabled: bool
    }
    
    class OutputHandler {
        +StdOutput
        +FileOutput
        +CallOutput
    }
    
    class SectionRenderers {
        +context_regs()
        +context_disasm()
        +context_stack()
        +context_code()
        +context_backtrace()
        +context_ghidra()
        +context_expressions()
        +context_threads()
        +context_heap_tracker()
        +context_last_signal()
    }
    
    class HistoryManager {
        +context_history: dict
        +selected_history_index: int
        +serve_context_history()
    }
    
    class WatchManager {
        +expressions: list
        +contextwatch()
        +contextunwatch()
    }
    
    context --> OutputHandler
    context --> SectionRenderers
    context --> HistoryManager
    context --> WatchManager
```

Sources: [pwndbg/commands/context.py:210-282](), [pwndbg/commands/context.py:366-412](), [pwndbg/ui.py:32-52]()

## Conclusion

The Context Command is a powerful tool that provides a comprehensive view of program state during debugging. By understanding its components and configuration options, you can customize it to show exactly the information you need and enhance your debugging experience with pwndbg.

---

