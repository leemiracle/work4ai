<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [gef.py](gef.py)

</details>



This document provides a high-level introduction to GEF (GDB Enhanced Features) and its architectural components. It serves as an entry point for understanding the system's structure, core subsystems, and how they interact.

For detailed information about specific subsystems, refer to:
- Installation procedures: see [Installation & Setup](#2)
- Internal architecture details: see [Core Architecture](#3)
- Command usage: see [Command Reference](#4)
- Extension development: see [Extension System](#6)

## What is GEF?

GEF is a comprehensive GDB extension framework delivered as a single Python script ([gef.py:1-11713]()). It enhances GDB with exploit development and reverse engineering features across multiple CPU architectures. The system provides 50+ specialized commands, architecture abstraction, binary parsing, heap analysis, and a modular context display system.

**Core characteristics:**
- Single-file deployment model ([gef.py:1-11713]())
- Architecture-agnostic design supporting x86-32/64, ARM, AARCH64, MIPS, PowerPC, SPARC, and RISC-V
- Zero external dependencies (battery-included)
- Extension API for community contributions
- Remote debugging support via gdbserver and qemu-user

Sources: [gef.py:1-29](), [docs/index.md:1-16](), [README.md:11-16]()

## System Requirements

| Component | Requirement | Reference |
|-----------|------------|-----------|
| GDB Version | 10.0 or higher | [gef.py:117]() |
| Python Version | 3.10 or higher | [gef.py:118]() |
| Target Systems | Linux (primary), limited support for custom/hardened systems | [gef.py:12-14]() |
| Dependencies | None (uses only Python stdlib and GDB API) | [docs/index.md:18]() |

Sources: [gef.py:117-120](), [docs/index.md:10-11](), [README.md:20]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GDB["GDB Process"]
        CLI["GDB Command Line"]
        REMOTE["gdbserver/qemu-user<br/>Remote Targets"]
    end
    
    subgraph "GEF Core (gef.py)"
        SINGLETON["Gef Singleton<br/>Global State Manager"]
        
        subgraph "Core Subsystems"
            ARCH["gef.arch<br/>Architecture"]
            MEMORY["gef.memory<br/>MemoryManager"]
            HEAP["gef.heap<br/>GlibcHeapManager"]
            UI["gef.ui<br/>GefUi"]
            CONFIG["gef.config<br/>GefSettingsManager"]
            SESSION["gef.session<br/>GefSessionManager"]
            BINARY["gef.binary<br/>FileFormat"]
            LIBC["gef.libc<br/>GefLibcManager"]
        end
        
        SINGLETON --> ARCH
        SINGLETON --> MEMORY
        SINGLETON --> HEAP
        SINGLETON --> UI
        SINGLETON --> CONFIG
        SINGLETON --> SESSION
        SINGLETON --> BINARY
        SINGLETON --> LIBC
    end
    
    subgraph "Command System"
        GENERICCMD["GenericCommand<br/>Base Class"]
        REGISTER["@register<br/>Decorator"]
        COMMANDS["50+ Built-in Commands<br/>heap, context, checksec, etc."]
        
        REGISTER -.->|"registers"| GENERICCMD
        COMMANDS -.->|"inherit from"| GENERICCMD
    end
    
    subgraph "Extension Points"
        EXT_API["Extension API"]
        CUSTOM_CMD["Custom Commands"]
        CUSTOM_PANE["Custom Context Panes"]
        CUSTOM_ARCH["Custom Architectures"]
        GEF_EXTRAS["gef-extras<br/>Community Repository"]
        
        EXT_API --> CUSTOM_CMD
        EXT_API --> CUSTOM_PANE
        EXT_API --> CUSTOM_ARCH
        GEF_EXTRAS -.->|"provides"| CUSTOM_CMD
    end
    
    GDB -->|"sources"| SINGLETON
    CLI -->|"invokes"| COMMANDS
    REMOTE -->|"connects via"| GDB
    COMMANDS -->|"access"| SINGLETON
    CUSTOM_CMD -->|"extend"| COMMANDS
    
    SINGLETON -.->|"registers with"| GDB
```

**Diagram: GEF System Architecture and Component Relationships**

This diagram illustrates how GEF integrates with GDB as a Python extension and exposes multiple subsystems through the `Gef` singleton. All commands access system state through this central object.

Sources: [gef.py:9846-9887](), [gef.py:146-149](), [docs/index.md:23-24]()

## Core Components Mapping

```mermaid
graph TB
    subgraph "Central Singleton Pattern"
        GEF_SINGLETON["gef<br/>Gef instance<br/>line 11704"]
    end
    
    subgraph "Architecture Layer (gef.py:3236-5015)"
        ARCH_BASE["Architecture<br/>Abstract Base Class<br/>line 3236"]
        X86_CLS["X86<br/>line 3549"]
        X86_64_CLS["X86_64<br/>line 3659"]
        ARM_CLS["ARM<br/>line 3820"]
        AARCH64_CLS["AARCH64<br/>line 3969"]
        MIPS_CLS["MIPS<br/>line 4129"]
        PPC_CLS["PowerPC/PowerPC64<br/>line 4396"]
        SPARC_CLS["SPARC/SPARC64<br/>line 4619"]
        RISCV_CLS["RISCV<br/>line 4851"]
        
        ARCH_BASE -.->|"subclass"| X86_CLS
        ARCH_BASE -.->|"subclass"| X86_64_CLS
        ARCH_BASE -.->|"subclass"| ARM_CLS
        ARCH_BASE -.->|"subclass"| AARCH64_CLS
        ARCH_BASE -.->|"subclass"| MIPS_CLS
        ARCH_BASE -.->|"subclass"| PPC_CLS
        ARCH_BASE -.->|"subclass"| SPARC_CLS
        ARCH_BASE -.->|"subclass"| RISCV_CLS
    end
    
    subgraph "Binary Parsing (gef.py:794-1240)"
        FILEFORMAT["FileFormat<br/>Abstract Base<br/>line 794"]
        ELF_CLS["Elf<br/>ELF Parser<br/>line 822"]
        PHDR_CLS["Phdr<br/>Program Headers<br/>line 1053"]
        SHDR_CLS["Shdr<br/>Section Headers<br/>line 1120"]
        
        FILEFORMAT -.->|"subclass"| ELF_CLS
        ELF_CLS --> PHDR_CLS
        ELF_CLS --> SHDR_CLS
    end
    
    subgraph "Command System (gef.py:5017-10923)"
        GENERIC_CMD["GenericCommand<br/>line 5185"]
        CONTEXT_CMD["ContextCommand<br/>line 6896"]
        HEAP_CMD["HeapCommand<br/>line 9060"]
        CHECKSEC_CMD["ChecksecCommand<br/>line 7356"]
        VMMAP_CMD["VMMapCommand<br/>line 8244"]
        HEXDUMP_CMD["HexdumpCommand<br/>line 8109"]
        
        GENERIC_CMD -.->|"subclass"| CONTEXT_CMD
        GENERIC_CMD -.->|"subclass"| HEAP_CMD
        GENERIC_CMD -.->|"subclass"| CHECKSEC_CMD
        GENERIC_CMD -.->|"subclass"| VMMAP_CMD
        GENERIC_CMD -.->|"subclass"| HEXDUMP_CMD
    end
    
    subgraph "Memory Management (gef.py:574-773)"
        ADDRESS_CLS["Address<br/>line 574"]
        PERMISSION_CLS["Permission<br/>line 618"]
        SECTION_CLS["Section<br/>line 668"]
        ZONE_NT["Zone<br/>namedtuple<br/>line 773"]
    end
    
    subgraph "Heap Analysis (gef.py:2550-3183)"
        GLIBC_CHUNK["GlibcChunk<br/>line 2550"]
        GLIBC_ARENA["GlibcArena<br/>line 2847"]
        GLIBC_HEAP_MANAGER["GlibcHeapManager<br/>line 3074"]
    end
    
    GEF_SINGLETON -->|"gef.arch"| ARCH_BASE
    GEF_SINGLETON -->|"gef.binary"| ELF_CLS
    GEF_SINGLETON -->|"gef.heap"| GLIBC_HEAP_MANAGER
    GEF_SINGLETON -->|"gef.memory"| SECTION_CLS
    GENERIC_CMD -->|"accesses"| GEF_SINGLETON
```

**Diagram: Code Entity Mapping - Major Classes and Their Locations**

This diagram maps the conceptual components to their concrete implementations in [gef.py](). Line numbers indicate where each class is defined.

Sources: [gef.py:574-773](), [gef.py:794-1240](), [gef.py:2550-3183](), [gef.py:3236-5015](), [gef.py:5185-5287](), [gef.py:9846-9887]()

## The Gef Singleton Object

The `Gef` class ([gef.py:9846-9887]()) serves as the central access point for all GEF subsystems. A global instance `gef` is created at module load time ([gef.py:11704]()):

| Attribute | Type | Purpose | Line Reference |
|-----------|------|---------|----------------|
| `gef.arch` | `Architecture` | Current CPU architecture abstraction | [gef.py:9854]() |
| `gef.binary` | `FileFormat | None` | Parsed binary file (ELF) | [gef.py:9855]() |
| `gef.config` | `GefSettingsManager` | Configuration settings storage | [gef.py:9857]() |
| `gef.heap` | `GlibcHeapManager` | Heap chunk and arena tracking | [gef.py:9858]() |
| `gef.libc` | `GefLibcManager` | Libc version detection and symbols | [gef.py:9860]() |
| `gef.memory` | `MemoryManager` | Memory map and address operations | [gef.py:9861]() |
| `gef.session` | `GefSessionManager` | Session state (remote, PIDs, etc.) | [gef.py:9856]() |
| `gef.ui` | `GefUi` | Terminal output and coloring | [gef.py:9859]() |

For detailed information about the singleton and its subsystems, see [The Gef Singleton](#3.1).

Sources: [gef.py:9846-9887](), [gef.py:11704]()

## Supported Architectures

GEF implements architecture abstraction through the `Architecture` base class ([gef.py:3236-3372]()). Each architecture provides:
- Register definitions and access methods
- Instruction decoding and analysis (call/ret/branch detection)
- System call handling
- Memory protection operations
- Endianness handling

| Architecture | Class Name | ABI Identifier | Line Reference |
|--------------|-----------|----------------|----------------|
| x86 (32-bit) | `X86` | `Elf.Abi.X86_32` (0x03) | [gef.py:3549-3657]() |
| x86-64 | `X86_64` | `Elf.Abi.X86_64` (0x3e) | [gef.py:3659-3818]() |
| ARM | `ARM` | `Elf.Abi.ARM` (0x28) | [gef.py:3820-3967]() |
| AArch64 | `AARCH64` | `Elf.Abi.AARCH64` (0xb7) | [gef.py:3969-4127]() |
| MIPS (32/64) | `MIPS` | `Elf.Abi.MIPS` (0x08) | [gef.py:4129-4394]() |
| PowerPC (32/64) | `PowerPC`/`PowerPC64` | `Elf.Abi.POWERPC` (0x14/0x15) | [gef.py:4396-4617]() |
| SPARC (32/64) | `SPARC`/`SPARC64` | `Elf.Abi.SPARC` (0x02/0x2b) | [gef.py:4619-4849]() |
| RISC-V | `RISCV` | `Elf.Abi.RISCV` (0xf3) | [gef.py:4851-5013]() |

Architecture detection occurs automatically via GDB's architecture string or by parsing the ELF `e_machine` field ([gef.py:835-847]()).

For detailed architecture information, see [Architecture Abstraction Layer](#3.3).

Sources: [gef.py:3236-3372](), [gef.py:835-847](), [gef.py:3549-5013]()

## Command System Overview

GEF provides 50+ commands organized into functional categories. All commands inherit from `GenericCommand` ([gef.py:5185-5287]()) and register via the `@register` decorator ([gef.py:146]()).

**Command categories:**

| Category | Examples | Purpose |
|----------|----------|---------|
| Context Display | `context`, `registers`, `stack` | Runtime state visualization |
| Heap Analysis | `heap`, `heap-analysis-helper`, `heap-bins` | GlibC malloc debugging |
| Memory Inspection | `hexdump`, `dereference`, `vmmap`, `search-pattern` | Memory examination |
| Binary Analysis | `checksec`, `elf-info`, `got`, `functions` | Binary security checks |
| Execution Control | `entry-break`, `trace-run`, `stepover` | Flow control |
| Remote Debugging | `gef-remote` | gdbserver/qemu connection |

Command registration pattern:
```python
@register
class CustomCommand(GenericCommand):
    _cmdline_ = "command-name"
    _syntax_ = "command-name [args]"
    
    def do_invoke(self, argv):
        # Command implementation
        pass
```

For complete command documentation, see [Command Reference](#4). For command system internals, see [Command System](#3.2).

Sources: [gef.py:5185-5287](), [gef.py:146](), [docs/index.md:22]()

## Extension System

GEF provides three primary extension mechanisms ([gef.py:146-149]()):

1. **Custom Commands**: Inherit from `GenericCommand` and register with `@register`
2. **Custom Context Panes**: Register display panes via `register_external_context_pane()`
3. **Custom Architectures**: Inherit from `Architecture` base class

The [gef-extras](https://github.com/hugsy/gef-extras) repository hosts community-contributed extensions including additional commands, architectures, and context panes.

For extension development details, see [Extension System](#6).

Sources: [gef.py:146-149](), [docs/index.md:32-33]()

## Installation and Deployment

GEF deploys as a single Python script sourced by GDB. Installation options:

**Automated via gef.sh:**
```bash
bash -c "$(curl -fsSL https://gef.blah.cat/sh)"
```

The installation script ([scripts/gef.sh]()) performs:
1. Python 3 availability check
2. Latest release tag fetch from GitHub API
3. Download of `gef.py` to `~/.gdbinit-gef.py` (or `~/.gef-VERSION.py`)
4. Modification of `~/.gdbinit` or `~/.config/gdb/gdbinit` to source GEF

**Manual installation:**
```bash
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/py
echo "source ~/.gdbinit-gef.py" >> ~/.gdbinit
```

Configuration file: `~/.gef.rc` (auto-generated via `gef save` command)

For detailed installation instructions, see [Installation & Setup](#2).

Sources: [README.md:23-33](), [docs/index.md:40-50](), [docs/config.md:1-16]()

## Remote Debugging Support

GEF supports remote debugging through:
- **gdbserver**: Network-based remote debugging ([tests/utils.py:202-242]())
- **qemu-user**: QEMU user-mode emulation ([tests/utils.py:245-279]())

The `gef-remote` command ([gef.py:10681-10923]()) automates connection setup and binary synchronization.

Example workflow:
```bash
# Target system
$ gdbserver 0.0.0.0:1234 /path/to/binary

# Local system  
$ gdb -q
gef➤ gef-remote -t target.ip:1234 -p PID
```

For remote debugging details, see [Remote Debugging](#5).

Sources: [gef.py:10681-10923](), [docs/index.md:61-73]()

## Testing Infrastructure

GEF includes comprehensive testing via pytest and a custom remote testing framework:

- **Test Base**: `RemoteGefUnitTestGeneric` ([tests/base.py:1-271]()) - Uses rpyc for remote GDB introspection
- **Test Utilities**: Helper functions for binary compilation, gdbserver/qemu management ([tests/utils.py:1-295]())
- **Performance Tests**: pytest-benchmark integration ([tests/perf/benchmark.py:1-146]())
- **CI Pipeline**: Automated coverage reporting and validation ([.github/workflows/coverage.yml]())

For testing details, see [Testing Infrastructure](#7).

Sources: [tests/base.py:1-271](), [tests/utils.py:1-295](), [tests/perf/benchmark.py:1-146]()

## Documentation Structure

Documentation is built with MkDocs and auto-deployed to GitHub Pages:

- **User Documentation**: Installation, commands, FAQ ([docs/]())
- **API Documentation**: Generated via lazydocs ([scripts/generate-api-docs.sh]())
- **Settings Documentation**: Auto-generated configuration reference ([scripts/generate-settings-docs.sh]())
- **Coverage Reports**: Test coverage HTML ([scripts/generate-coverage-docs.sh]())

Documentation source: `docs/` directory  
Published site: https://hugsy.github.io/gef/

For documentation system details, see [Documentation System](#9).

Sources: [docs/index.md:1-116](), [README.md:66-72]()

## Related Resources

- **Discord Community**: https://discord.gg/HCS8Hg7 - Setup help and discussions
- **GitHub Issues**: https://github.com/hugsy/gef/issues - Bug reports only (requires debug mode output)
- **gef-extras Repository**: https://github.com/hugsy/gef-extras - Community extensions

Sources: [docs/index.md:76-81](), [README.md:80-84]()

---

