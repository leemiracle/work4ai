<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/custom_colors.py](plasma/lib/custom_colors.py)
- [plasma/lib/ui/console.py](plasma/lib/ui/console.py)
- [plasma/lib/ui/disasmbox.py](plasma/lib/ui/disasmbox.py)
- [plasma/lib/ui/inlineed.py](plasma/lib/ui/inlineed.py)
- [plasma/lib/ui/listbox.py](plasma/lib/ui/listbox.py)
- [plasma/lib/ui/visual.py](plasma/lib/ui/visual.py)
- [plasma/lib/ui/widget.py](plasma/lib/ui/widget.py)
- [plasma/lib/ui/window.py](plasma/lib/ui/window.py)

</details>



This document provides a comprehensive guide to using PLASMA's interactive interfaces and main entry points. PLASMA offers multiple ways to interact with binary analysis: a command-line console interface, an interactive visual mode, and programmatic access through Python scripting.

For information about installation and setup, see [Installation](#2.1). For details about the core analysis engine, see [Analysis Engine and API](#4.1).

## Interface Overview

PLASMA provides three primary user interfaces that work together:

```mermaid
graph TD
    CLI["`console_entry()
    Command Line Interface`"] --> CONSOLE["`Console()
    Interactive Console`"]
    
    CONSOLE --> VISUAL["`Visual()
    Curses-based Visual Mode`"]
    CONSOLE --> PYTHON["`Python Scripting
    py command`"]
    CONSOLE --> DIRECT["`Direct Commands
    x, dump, hexdump`"]
    
    VISUAL --> DISASMBOX["`Disasmbox
    Assembly/Decompile Display`"]
    VISUAL --> WIDGETS["`Widget System
    Split windows, navigation`"]
    
    DISASMBOX --> LISTBOX["`Listbox
    Text display and navigation`"]
    WIDGETS --> WINDOW["`Window
    Event handling, focus management`"]
```

Sources: [plasma/lib/ui/console.py:215-544](), [plasma/lib/ui/visual.py:31-105](), [plasma/lib/ui/disasmbox.py:46-146]()

## Console Interface

The console interface serves as the primary entry point and command center for PLASMA. It provides a command-line environment with tab completion, history, and access to all analysis functions.

### Starting the Console

The console is initialized through the `Console` class constructor, which sets up the global context, analyzer, and API:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Console` | Main interface controller | `exec_command()`, `push_analyze_symbols()` |
| `Completer` | Tab completion system | `complete()`, `get_history()` |
| `Analyzer` | Background analysis thread | Thread-based analysis execution |
| `Api` | High-level analysis operations | Symbol management, code analysis |

### Core Commands

The console provides commands organized into several categories:

#### Analysis Commands
- `analyzer` - Display analyzer status and queue information
- `push_analyze_symbols` - Force analysis of entry point and symbols
- `x [SYMBOL|0xXXXX|EP]` - Decompile and print pseudo-C output
- `functions` - List all detected functions

#### Navigation and Display
- `v [SYMBOL|0xXXXX|EP|%VISUAL]` - Enter visual mode
- `dump SYMBOL|0xXXXX|EP [NB_LINES]` - Print disassembly
- `hexdump SYMBOL|0xXXXX|EP [NB_LINES]` - Display hex dump
- `xrefs SYMBOL|0xXXXX|EP` - Show cross-references

#### Symbol Management
- `sym [SYMBOL 0xXXXX] [| FILTER]` - List or create symbols
- `rename OLD_SYM NEW_SYM` - Rename symbols
- `jmptable INST_ADDR TABLE_ADDR NB_ENTRIES SIZE_ENTRY` - Create jump tables

```mermaid
graph LR
    USER["`User Input
    Command Line`"] --> PARSER["`shlex.split()
    Argument Parsing`"]
    
    PARSER --> COMMANDS["`COMMANDS Dictionary
    Command Definitions`"]
    
    COMMANDS --> EXEC["`Command.callback_exec
    Function Execution`"]
    
    EXEC --> API["`Api Methods
    Analysis Operations`"]
    EXEC --> ANALYZER["`Analyzer.msg.put()
    Background Analysis`"]
    
    API --> DB["`Database
    Symbol Storage`"]
    ANALYZER --> DB
```

Sources: [plasma/lib/ui/console.py:59-82](), [plasma/lib/ui/console.py:235-504](), [plasma/lib/ui/console.py:629-655]()

## Visual Mode

Visual mode provides an interactive, curses-based interface for navigating and analyzing binaries. It features split windows, real-time navigation, and inline editing capabilities.

### Entering Visual Mode

Visual mode is accessed via the `v` command from the console:
- `v` - Reopen previous visual session
- `v 0xADDRESS` - Open at specific address
- `v SYMBOL` - Open at symbol location
- `v %N` - Reopen saved visual session N

### Visual Mode Architecture

```mermaid
graph TB
    VISUAL["`Visual
    Main visual controller`"] --> SCREEN["`curses.initscr()
    Terminal interface`"]
    
    VISUAL --> WIDGETS["`widgets[]
    List of UI components`"]
    
    WIDGETS --> DISASMBOX["`Disasmbox
    Main display widget`"]
    WIDGETS --> VSEP["`VerticalSep
    Window separators`"]
    
    DISASMBOX --> LISTBOX["`Listbox
    Text navigation base`"]
    DISASMBOX --> OUTPUT["`Output
    Assembly/decompile content`"]
    
    VISUAL --> WINDOW["`Window
    Event handling system`"]
    WINDOW --> MOUSE["`mouse_event()
    Mouse input handling`"]
    WINDOW --> KEYBOARD["`do_key()
    Keyboard mapping`"]
```

Sources: [plasma/lib/ui/visual.py:31-87](), [plasma/lib/ui/window.py:31-196](), [plasma/lib/ui/disasmbox.py:46-84]()

### Navigation Commands

Visual mode provides extensive navigation capabilities:

#### Movement
- `g` / `G` - Go to top/bottom of file
- `{` / `}` - Previous/next paragraph (empty line)
- `%` - Jump to matching bracket
- `z` - Center current line on screen
- `j` - Jump to address or symbol (with input prompt)

#### Display Modes
- `Tab` - Switch between assembly dump and decompilation
- `I` - Cycle instruction output modes (3 modes)
- `M` - Toggle symbol mangling display
- `B` - Toggle byte display

#### Search and Highlighting
- `/` - Binary search (prefix with `!` for hex search)
- `n` / `N` - Next/previous search occurrence
- `Space` - Highlight current word
- `Ctrl+K` - Clear highlighting

### Window Management

Visual mode supports splitting windows for side-by-side analysis:

```mermaid
graph TD
    SPLIT["`| (pipe key)
    Split window command`"] --> COUNT["`Count widgets
    n_dbox, n_sep calculation`"]
    
    COUNT --> RESIZE["`Update widths
    w_dbox = (width - n_sep * 2) / n_dbox`"]
    
    RESIZE --> SEPARATOR["`Add VerticalSep
    Visual separator widget`"]
    
    SEPARATOR --> CLONE["`Clone Disasmbox
    Copy current analysis state`"]
    
    CLONE --> REFRESH["`refresh_all()
    Redraw all widgets`"]
```

Sources: [plasma/lib/ui/window.py:198-267]()

## Analysis and Editing Features

The visual interface provides powerful analysis and editing capabilities through keyboard shortcuts:

### Code Analysis Commands
- `c` - Set current location as code
- `p` - Create function at current location
- `b` / `w` / `d` / `Q` - Set as byte/word/dword/qword data
- `a` - Set as ASCII string
- `o` - Set dword/qword as offset
- `*` - Create array
- `U` - Undefine current location

### Interactive Features
- `r` - Rename symbol or variable
- `;` - Edit inline comment
- `i` - Invert conditional jump (decompilation)
- `x` - Show cross-references
- `F` - List functions

### Navigation Stack
- `Enter` - Follow address/symbol
- `Escape` - Go back in navigation history
- `u` - Re-enter (forward in navigation history)

```mermaid
graph LR
    CURSOR["`get_word_under_cursor()
    Extract symbol at cursor`"] --> CONTEXT["`gctx.get_addr_context()
    Resolve symbol to address`"]
    
    CONTEXT --> STACK["`stack.append()
    Save current position`"]
    
    STACK --> NAVIGATE["`goto_address() or exec_disasm()
    Navigate to target`"]
    
    NAVIGATE --> UPDATE["`reload_asm()
    Refresh display`"]
```

Sources: [plasma/lib/ui/disasmbox.py:797-834](), [plasma/lib/ui/disasmbox.py:869-883](), [plasma/lib/ui/disasmbox.py:452-518]()

## Display Modes and Output

PLASMA supports two primary display modes that can be toggled with `Tab`:

### Assembly Dump Mode (`MODE_DUMP`)
- Shows linear disassembly with addresses
- Supports scrolling through entire binary
- Dynamic loading of assembly content
- Hex byte display (toggleable with `B`)

### Decompilation Mode (`MODE_DECOMPILE`) 
- Shows pseudo-C decompiled output
- Function-based view with control flow
- AST-generated structured code
- Conditional jump inversion support

### Output Formatting Options

| Key | Option | Description |
|-----|--------|-------------|
| `I` | Instruction mode | Cycles through 3 modes: readable mnemonics, analyzed operands, original Capstone |
| `M` | Mangling | Toggle symbol name mangling display |
| `B` | Bytes | Show hex bytes alongside instructions |

```mermaid
graph TD
    MODE{"`Display Mode
    self.mode`"} --> DUMP["`MODE_DUMP
    ctx.dump_asm()`"]
    MODE --> DECOMPILE["`MODE_DECOMPILE
    ctx.decompile()`"]
    
    DUMP --> OUTPUT_DUMP["`OutputAbs
    Linear assembly output`"]
    DECOMPILE --> OUTPUT_AST["`OutputAbs
    Structured pseudo-C`"]
    
    OUTPUT_DUMP --> RENDER["`Listbox.print_line()
    Terminal rendering`"]
    OUTPUT_AST --> RENDER
    
    RENDER --> COLORS["`Custom Colors
    Syntax highlighting`"]
```

Sources: [plasma/lib/ui/disasmbox.py:66-84](), [plasma/lib/ui/disasmbox.py:520-541](), [plasma/lib/ui/listbox.py:191-223]()

## Command Completion and History

The console provides intelligent tab completion and command history:

### Tab Completion System
- Command name completion for all available commands
- Symbol name completion from database
- File path completion for script execution
- Section name completion for navigation

### History Management
- Command history persistent across sessions
- `history` command to view previous commands
- Readline integration for command editing
- History saved with database state

```mermaid
graph LR
    INPUT["`readline.get_line_buffer()
    Current input line`"] --> PARSE["`shlex.split()
    Token parsing`"]
    
    PARSE --> COMPLETE["`Command completion
    COMMANDS_ALPHA matching`"]
    PARSE --> SYMBOLS["`Symbol completion
    db.symbols matching`"]
    
    COMPLETE --> MATCHES["`self.matches[]
    Completion candidates`"]
    SYMBOLS --> MATCHES
    
    MATCHES --> DISPLAY["`Terminal display
    Up to MAX_PRINT_COMPLETE`"]
```

Sources: [plasma/lib/ui/console.py:98-157](), [plasma/lib/ui/console.py:605-627](), [plasma/lib/ui/console.py:533-535]()

## Error Handling and Status

PLASMA provides comprehensive status information and error handling:

### Status Information
- Analyzer queue status via `analyzer` command
- Memory scanning progress during analysis
- Database modification tracking
- Visual session management with numbered sessions

### Error Messages
- Address resolution failures
- Symbol creation conflicts
- Analysis constraint violations
- Terminal compatibility warnings

The user interface system ensures robust operation across different terminal environments while providing rich feedback about system state and analysis progress.

Sources: [plasma/lib/ui/console.py:933-943](), [plasma/lib/ui/console.py:546-551](), [plasma/lib/ui/visual.py:52-60]()

---

