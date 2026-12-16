<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [dist/npm/package.json](dist/npm/package.json)
- [dist/wapm/r2/wapm.toml](dist/wapm/r2/wapm.toml)
- [dist/wapm/rabin2/wapm.toml](dist/wapm/rabin2/wapm.toml)
- [dist/wapm/radiff2/wapm.toml](dist/wapm/radiff2/wapm.toml)
- [dist/wapm/rafind2/wapm.toml](dist/wapm/rafind2/wapm.toml)
- [dist/wapm/ragg2/wapm.toml](dist/wapm/ragg2/wapm.toml)
- [dist/wapm/rahash2/wapm.toml](dist/wapm/rahash2/wapm.toml)
- [dist/wapm/rasm2/wapm.toml](dist/wapm/rasm2/wapm.toml)
- [dist/wapm/rax2/wapm.toml](dist/wapm/rax2/wapm.toml)
- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/util/lib.c](libr/util/lib.c)
- [libr/util/print.c](libr/util/print.c)
- [man/radare2.1](man/radare2.1)
- [meson.build](meson.build)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



## Purpose and Scope

Radare2 is a portable reverse engineering framework and command-line toolset for analyzing binary executables. The system provides facilities for disassembling code, inspecting binary file formats, debugging programs, emulating instruction execution (ESIL), and manipulating binary data through a unified command-line interface and API.

This document introduces the high-level architecture of radare2, focusing on how the major subsystems coordinate via the central orchestrator.

For detailed information about specific infrastructure and architectural layers, see the following child pages:
- [Architecture Overview](#1.1) — Detailed layered design and subsystem interaction.
- [Build System](#1.2) — Build configuration (Meson/ACR), platform support, and dependency management.
- [CI/CD and Testing Infrastructure](#1.3) — Workflows, test suites (r2r), and static analysis.

## System Architecture

The radare2 architecture follows a hub-and-spoke model with `RCore` serving as the central orchestrator. It manages the lifecycle of specialized subsystems, each responsible for a domain-specific aspect of reverse engineering (I/O, analysis, parsing, etc.).

**Core System Coordination**

```mermaid
graph TB
    subgraph "Entry Points"
        Main["libr/main/radare2.c"]
        CLI["r_core_cmd0()"]
    end
    
    subgraph "Core Orchestrator"
        RCore["RCore [struct r_core_t]"]
        Config["RConfig [libr/core/cconfig.c]"]
        CmdParse["libr/core/cmd.c"]
    end
    
    subgraph "Analysis & Code"
        RAnal["RAnal [libr/core/canal.c]"]
        RArch["RArch [Architecture Layer]"]
        RAsm["RAsm [libr/core/disasm.c]"]
    end
    
    subgraph "Data & I/O"
        RBin["RBin [Binary Information]"]
        RIO["RIO [I/O Abstraction]"]
        RFlag["RFlag [Flag System]"]
    end
    
    subgraph "Presentation"
        RCons["RCons [Console Manager]"]
        Visual["RCoreVisual [libr/core/visual.c]"]
        Panels["RPanels [libr/core/panels.c]"]
    end
    
    Main --> RCore
    CLI --> CmdParse
    CmdParse --> RCore
    RCore --> Config
    RCore --> RAnal
    RCore --> RBin
    RCore --> RIO
    RCore --> RFlag
    
    RAnal --> RArch
    RAnal --> RAsm
    
    RCore --> RCons
    RCons --> Visual
    RCons --> Panels
```

Sources: [libr/include/r_core.h:3-33](), [libr/core/core.c:1-55](), [libr/core/cmd.c:1-105](), [libr/main/radare2.c:1-110]()

## Key Components

### RCore - Central Context
The `RCore` structure is the primary state container. It owns the instances of subsystems and tracks the current session state, such as the seek address (`core->addr`) and block size (`core->blocksize`).

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Analysis** | `core->anal` | Static analysis, functions, and basic blocks [libr/core/canal.c:242-255]() |
| **Binary** | `core->bin` | Parsing ELF, PE, Mach-O, etc. [libr/core/core.c:107-118]() |
| **I/O** | `core->io` | Abstraction for files, sockets, and memory [libr/include/r_core.h:11-11]() |
| **Console** | `core->cons` | Screen buffering and user interaction [libr/core/cmd.inc.c:63-76]() |
| **Config** | `core->config` | Global settings and behavior toggles [libr/core/cconfig.c:8-16]() |
| **Flags** | `core->flags` | Named bookmarks and symbol offsets [libr/core/core.c:241-245]() |

Sources: [libr/include/r_core.h:146-300](), [libr/core/core.c:228-245](), [libr/core/cconfig.c:1-50]()

### Command Processing and Dispatch
User input is processed by a recursive descent parser that handles command substitution, temporal seeks, and internal piping before dispatching to specific handlers.

**Command Execution Pipeline**

```mermaid
sequenceDiagram
    participant U as User
    participant C as r_core_cmd()
    participant P as Command Parser (cmd.c)
    participant H as Command Handlers (cmd_*.inc.c)
    participant S as Subsystem (RAnal/RAsm)

    U->>C: "pdf @ sym.main"
    C->>P: Subst special chars (@, ~, |) [libr/core/cmd.c:21-35]()
    Note over P: Temporal seek to sym.main
    P->>H: Dispatch to cmd_print.inc.c [libr/core/cmd.c:104-104]()
    H->>S: Request disassembly [libr/core/disasm.c:79-130]()
    S-->>H: RDisasmState data
    H->>U: Buffered output via RCons
    Note over P: Restore original seek
```

Sources: [libr/core/cmd.c:21-47](), [libr/core/cmd.c:104-105](), [libr/core/disasm.c:79-150]()

## Build and Plugin System

Radare2 is designed to be highly modular. Subsystems like `RArch`, `RBin`, and `RIO` use a plugin-based architecture to support a wide array of formats and architectures.

- **Build Orchestration**: The primary build system is [Meson](https://mesonbuild.com/), which handles cross-compilation and dependency management via `meson.build` [meson.build:1-50]().
- **Plugin Loading**: Plugins can be statically linked into the core or loaded dynamically at runtime via `RLib` [libr/main/radare2.c:195-208]().

| Plugin Category | Interface | Implementation Examples |
|-----------------|-----------|-------------------------|
| **Arch** | `RArchPlugin` | x86, ARM, MIPS, RISC-V |
| **Bin** | `RBinPlugin` | ELF, PE, Mach-O, DEX, Java |
| **I/O** | `RIOPlugin` | file, malloc, gdb, debug, r2pipe |
| **Core** | `RCorePlugin` | External commands and extensions [libr/include/r_core.h:107-112]() |

Sources: [meson.build:1-150](), [libr/main/radare2.c:193-210](), [libr/include/r_core.h:107-112]()

## Interactive Visual Interfaces

Radare2 provides two primary interactive modes built on top of the command system:
1. **Visual Mode (`V`)**: A keyboard-driven interface for navigating disassembly and hex views [libr/core/visual.c:36-93]().
2. **Panels Mode (`!`)**: A windowed interface allowing users to arrange multiple views (disassembly, registers, stack) in a single terminal session [libr/core/panels.c:116-177]().

Sources: [libr/core/visual.c:36-93](), [libr/core/panels.c:116-177](), [libr/core/visual.c:105-120]()

## Subsystem Integration (RCoreBind)
To prevent circular dependencies between the core and its libraries, radare2 uses `RCoreBind`. This structure allows low-level libraries (like `RAnal`) to invoke core-level functionality (like command execution or seeking) through function pointers.

Sources: [libr/include/r_core.h:31-31](), [libr/core/core.c:17-55]()

---

