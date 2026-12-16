<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [DEVELOPING.md](DEVELOPING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.arch](Dockerfile.arch)
- [Dockerfile.lldb](Dockerfile.lldb)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/install.sh](docs/install.sh)
- [docs/setup.md](docs/setup.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/bundle/nfpm.yaml](nix/bundle/nfpm.yaml)
- [nix/devshell.nix](nix/devshell.nix)
- [nix/overlay/gdb.nix](nix/overlay/gdb.nix)
- [nix/portable.nix](nix/portable.nix)
- [nix/pwndbg.nix](nix/pwndbg.nix)
- [nix/pyenv.nix](nix/pyenv.nix)
- [pwndbg/aglib/heap/jemalloc.py](pwndbg/aglib/heap/jemalloc.py)
- [pwndbg/lib/version.py](pwndbg/lib/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/release.sh](scripts/release.sh)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to pwndbg, a powerful debugger enhancement tool designed for reverse engineers, exploit developers, and low-level software developers. It explains pwndbg's core architecture, key features, and how the different components interact.

## What is pwndbg?

Pwndbg (/paʊnˈdiˌbʌɡ/) is a Python-based plug-in for GDB and LLDB that enhances the debugging experience with features specifically tailored for reverse engineering, exploit development, and low-level software analysis. It addresses the limitations of vanilla GDB and LLDB by providing intuitive commands, enhanced displays, and specialized analysis tools.

As described in the repository:

> Pwndbg is a Python module which is loaded directly into GDB or LLDB. It provides a suite of utilities and enhancements that fill the gaps left by these debuggers, smoothing out rough edges and making them more user-friendly.

Sources: [README.md:9-30]()

## Core Architecture

Pwndbg is organized into several interdependent subsystems that work together to enhance the debugging experience. Below is a high-level view of the architecture:

```mermaid
graph TD
    subgraph "Core Architecture"
        User["User"] --> Debugger["GDB/LLDB"]
        Debugger --> Pwndbg["pwndbg"]
        
        Pwndbg --> CommandSystem["Command System"]
        Pwndbg --> ContextDisplay["Context Display"]
        Pwndbg --> MemoryAnalysis["Memory Analysis"]
        Pwndbg --> DebuggerAbstraction["Debugger Abstraction API"]
    end
    
    subgraph "Debugging Interface"
        DebuggerAbstraction --> GDBImpl["GDB Implementation"]
        DebuggerAbstraction --> LLDBImpl["LLDB Implementation"]
    end
    
    subgraph "Configuration System"
        Config["Configuration Parameters"] --> Pwndbg
        Theme["Theming System"] --> Pwndbg
        Events["Event System"] --> Pwndbg
    end
    
    Target["Target Process"] --- Debugger
```

Sources: [README.md:9-30](), [DEVELOPING.md:215-226](), [pyproject.toml:1-32]()

### Key Components

#### 1. Debugger Abstraction Layer

The debugger abstraction layer provides a unified interface to both GDB and LLDB, allowing pwndbg to work seamlessly with either debugger. This layer handles the differences between the two debuggers, providing a consistent API for the rest of pwndbg.

```mermaid
graph TD
    subgraph "Debugger Abstraction Layer"
        DBG["pwndbg.dbg"] --> GDBMod["pwndbg.dbg.gdb"]
        DBG --> LLDBMod["pwndbg.dbg.lldb"]
        DBG --> ProcessAPI["Process API"]
        DBG --> MemoryAPI["Memory Access API"]
        DBG --> RegisterAPI["Register API"]
        DBG --> SymbolAPI["Symbol Resolution"]
        DBG --> EventAPI["Event Handling"]
    end
    
    subgraph "Application Logic"
        AGLIB["pwndbg.aglib"] --> DBG
    end
    
    subgraph "User Interface"
        Commands["pwndbg.commands"] --> AGLIB
    end
```

Sources: [DEVELOPING.md:215-226](), [DEVELOPING.md:239-309]()

#### 2. Command System

The command system allows pwndbg to register custom commands with GDB and LLDB. It handles command registration, parsing, and execution. Commands are implemented as Python functions and are registered with the debugger through decorators.

```mermaid
graph TD
    subgraph "Command Registration"
        Decorator["@ArgparsedCommand"] --> Function["Command Functions"]
        Function --> Register["Command Registry"]
    end
    
    subgraph "Command Execution"
        UserInput["User Input"] --> Parser["Argument Parser"]
        Parser --> Execution["Command Execution"]
        Execution --> Output["Output Formatting"]
    end
    
    Register --> Parser
```

Sources: [DEVELOPING.md:154-173]()

#### 3. Context Display

The context display is one of the most visible features of pwndbg. It shows the current execution state, including register values, disassembly, stack, and memory information. The context display is automatically updated when the program stops.

```mermaid
graph TD
    subgraph "Context Display Components"
        Context["Context Command"] --> Regs["Registers"]
        Context --> Disasm["Disassembly"]
        Context --> Stack["Stack"]
        Context --> Backtrace["Backtrace"]
        Context --> Heap["Heap Information"]
        Context --> Custom["Custom Sections"]
    end
    
    subgraph "Display Triggers"
        Stop["Program Stop"] --> UpdateContext["Update Context"]
        Manual["Manual Invocation"] --> UpdateContext
        UpdateContext --> Context
    end
```

Sources: [DEVELOPING.md:221-221]()

#### 4. Memory Analysis

The memory analysis subsystem provides tools for analyzing memory, including memory mapping, heap analysis, and memory searching. It includes commands like `vmmap`, `heap`, and `search`.

```mermaid
graph TD
    subgraph "Memory Analysis Tools"
        Memory["Memory Module"] --> VMMap["vmmap - Memory Regions"]
        Memory --> Heap["heap - Heap Analysis"]
        Memory --> Search["search - Pattern Matching"]
        Memory --> Telescope["telescope - Pointer Chains"]
        Memory --> Hexdump["hexdump - Memory Content"]
    end
    
    subgraph "Memory Access Layer"
        VMMap --> MemoryAccess["Memory Access API"]
        Heap --> MemoryAccess
        Search --> MemoryAccess
        Telescope --> MemoryAccess
        Hexdump --> MemoryAccess
    end
    
    MemoryAccess --> DebuggerAPI["Debugger API"]
```

Sources: [README.md:13-13]()

## Feature Highlights

Pwndbg offers a wide range of features for debugging and reverse engineering:

### Enhanced Commands

Pwndbg provides a large number of commands that extend GDB and LLDB functionality, including:

| Category | Commands | Description |
|----------|----------|-------------|
| Memory Analysis | `vmmap`, `telescope`, `hexdump` | Visualize memory layout, follow pointer chains, and display memory content |
| Heap Analysis | `heap`, `bins`, `arenas` | Analyze heap structures for exploit development |
| Disassembly | `nearpc`, `pdisas` | Enhanced disassembly with annotations |
| Compatibility | `dd`, `dq`, `dps` | WinDbg-style commands for familiar workflow |
| Code Emulation | `nextret`, `nextcall` | Step through code using emulation |
| Search | `search`, `grep` | Search memory for patterns |

Sources: [README.md:12-14](), [pyproject.toml:8-27]()

### Multi-Debugger Support

Pwndbg is unique in its ability to work seamlessly with both GDB and LLDB, providing a consistent debugging experience regardless of the underlying debugger:

| Use Case | Supported Debugger |
|----------|-------------------|
| Linux binaries/ELF files | GDB, LLDB |
| Mach-O binaries (macOS) | LLDB |
| Linux kernel debugging | GDB, LLDB |
| Linux user-space emulation | GDB |
| Embedded debugging | GDB, LLDB |

Sources: [README.md:51-68]()

### Compatibility Table

| Feature | Supported Version | Notes |
|---------|-------------------|-------|
| pwndbg-gdb | Python 3.10+, GDB 12.1+ | Tested on Ubuntu 22.04/24.04 |
| pwndbg-lldb | Python 3.12+, LLDB 19+ | Experimental/early-stage support |
| qemu-user | QEMU 8.1+ | vFile API needed for vmmap |
| qemu-system | QEMU 6.2+ | Supported version on Ubuntu 22.04+ |

Sources: [README.md:73-78]()

## Internal Architecture

The following diagram shows the internal organization of pwndbg and how the components interact:

```mermaid
graph TD
    subgraph "Dependency Graph"
        Commands["pwndbg.commands"] --> AgLib["pwndbg.aglib"]
        AgLib --> DbgAPI["pwndbg.dbg"]
        Commands --> Config["pwndbg.config"]
        Commands --> UI["pwndbg.ui"]
    end
    
    subgraph "Core Modules"
        DbgAPI --> GDB["GDB Python API"]
        DbgAPI --> LLDB["LLDB Python API"]
        
        AgLib --> Memory["Memory Analysis"]
        AgLib --> Proc["Process Info"]
        AgLib --> Disasm["Disassembly"]
        AgLib --> Heap["Heap Analysis"]
        AgLib --> ELF["ELF Analysis"]
        
        Config --> Theme["Theme System"]
        Config --> Events["Event System"]
        
        UI --> Color["Color Management"]
        UI --> Banner["Banner Display"]
    end
```

Sources: [pyproject.toml:8-27](), [DEVELOPING.md:209-226]()

## Installation Methods

Pwndbg can be installed in several ways:

1. **Source Installation**:
   ```
   git clone https://github.com/pwndbg/pwndbg
   cd pwndbg
   ./setup.sh
   ```

2. **Nix Package Manager**:
   ```
   nix shell github:pwndbg/pwndbg
   pwndbg ./your-binary
   ```

3. **Portable Installation**:
   Download pre-built packages from the [releases page](https://github.com/pwndbg/pwndbg/releases)
   
4. **Package Installation**:
   Available for various Linux distributions including Debian, RPM-based systems, Alpine, and Arch Linux

Sources: [README.md:82-205](), [docs/setup.md:8-86]()

## Usage Examples

To start debugging with pwndbg, simply launch GDB or LLDB with the pwndbg wrapper:

- GDB: `pwndbg ./your-binary`
- LLDB: `pwndbg-lldb ./your-binary`

Once inside the debugger, you can use all standard debugger commands along with pwndbg's enhanced commands.

For example, the `context` command provides a comprehensive view of the current execution state:

```
pwndbg> context
```

This will display registers, disassembly, stack, and other relevant information based on your configuration.

Sources: [README.md:90-100](), [README.md:206-208]()

## Configuration

Pwndbg is highly configurable through its configuration system. You can view and modify configuration parameters using the `config` command:

```
pwndbg> config
```

Theme settings can be adjusted using the `theme` command:

```
pwndbg> theme
```

Configuration changes persist across sessions and can be set in your `.gdbinit` or `.lldbinit` file.

Sources: [DEVELOPING.md:177-193]()

## Further Resources

- For detailed command documentation, see [Command System](#3)
- For information about the context display, see [Context Command](#4)
- For memory analysis capabilities, see [Memory Analysis](#5)
- For heap analysis, see [Heap Analysis](#5.2)
- For command creation and extension, see [Adding a Command](#3.1)

Sources: [README.md:13-13]()

---

