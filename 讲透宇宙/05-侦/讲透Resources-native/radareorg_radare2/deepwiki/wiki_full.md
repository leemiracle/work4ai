# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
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
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/meson.build](libr/meson.build)
- [libr/util/lib.c](libr/util/lib.c)
- [libr/util/print.c](libr/util/print.c)
- [man/radare2.1](man/radare2.1)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



Radare2 implements a layered architecture with `RCore` as the central orchestrator. Subsystems communicate through C API functions and callback mechanisms, with dependencies flowing upward from utilities to user interfaces.

## Layered Design Philosophy

The architecture consists of six layers. Lower layers provide services to higher layers but never call upward, enabling modularity and testability.

**Layer Dependencies and Key Functions**

```mermaid
graph BT
    subgraph Layer_1["Layer 1: Foundation"]
        RUtil["RUtil<br/>libr/util/"]
        RUtilFuncs["r_str_newf()<br/>r_list_append()<br/>r_vec_push()"]
        Sdb["Sdb<br/>libr/sdb/"]
        SdbFuncs["sdb_new()<br/>sdb_set()<br/>sdb_get()"]
    end
    
    subgraph Layer_2["Layer 2: Core Services"]
        RIO["RIO<br/>libr/io/"]
        RIOFuncs["r_io_read_at()<br/>r_io_write_at()"]
        RReg["RReg<br/>libr/reg/"]
        RRegFuncs["r_reg_getv()<br/>r_reg_setv()"]
        RFlag["RFlag<br/>libr/flag/"]
        RFlagFuncs["r_flag_set()<br/>r_flag_get_in()"]
    end
    
    subgraph Layer_3["Layer 3: Binary Analysis"]
        RBin["RBin<br/>libr/bin/"]
        RBinFuncs["r_bin_open()<br/>r_bin_get_relocs()"]
        RArch["RArch<br/>libr/arch/"]
        RArchFuncs["r_arch_decode()"]
        RAnal["RAnal<br/>libr/anal/"]
        RAnalFuncs["r_anal_function_new()<br/>r_anal_op()"]
    end
    
    subgraph Layer_4["Layer 4: High-Level Services"]
        RDebug["RDebug<br/>libr/debug/"]
        RDebugFuncs["r_debug_step()<br/>r_debug_attach()"]
    end
    
    subgraph Layer_5["Layer 5: Orchestration"]
        RCore["RCore<br/>libr/core/"]
        RCoreFuncs["r_core_cmd()<br/>r_core_cmd0()"]
        RCons["RCons<br/>libr/cons/"]
        RConsFuncs["r_cons_printf()<br/>r_cons_flush()"]
        RConfig["RConfig<br/>libr/config/"]
        RConfigFuncs["r_config_set()<br/>r_config_get()"]
    end
    
    subgraph Layer_6["Layer 6: User Interface"]
        CLIMain["r_main_radare2()<br/>libr/main/radare2.c"]
        Visual["r_core_visual()<br/>libr/core/visual.c"]
        Panels["r_core_panels_root()<br/>libr/core/panels.c"]
    end
    
    RIO --> RUtil
    RReg --> RUtil
    RFlag --> RUtil
    RBin --> RIO
    RArch --> RUtil
    RAnal --> RArch
    RAnal --> RReg
    RAnal --> RFlag
    RDebug --> RIO
    RDebug --> RAnal
    RCore --> RBin
    RCore --> RAnal
    RCore --> RIO
    RCore --> RDebug
    RCons --> RUtil
    RConfig --> RUtil
    RCore --> RCons
    RCore --> RConfig
    CLIMain --> RCore
    Visual --> RCore
    Panels --> RCore
```

Sources: [libr/core/core.c:8-100](), [libr/include/r_core.h:192-366](), [libr/main/radare2.c:84-116](), [libr/core/visual.c:22-93]()

**Architectural Principles**

| Principle | Implementation | Example |
|-----------|----------------|---------|
| **Bottom-up dependencies** | Higher layers call lower layers, never reverse | `RCore` calls `r_bin_get_relocs()`, `RBin` never calls `RCore` |
| **Plugin system** | `RLib` loads plugins at runtime | `RBin`, `RArch`, `RIO`, `RDebug` plugins defined in `libr/meson.build` |
| **Configuration callbacks** | `RConfig` triggers callbacks on value changes | `cb_diff_sort` propagates sorting logic to `RAnal` [libr/core/cconfig.c:117-142]() |
| **Buffered output** | All output goes through `r_cons_printf()` to buffer | Enables filtering (`~`), paging, colors [libr/core/disasm.c:13-16]() |
| **Context preservation** | Temporal operations via seek stack, undo/redo | `@` modifier and `r_core_seek` [libr/core/core.c:17-55]() |

## RCore: Central Orchestrator

The `RCore` struct (defined in [libr/include/r_core.h:192-366]()) owns all subsystem instances and maintains global state. Every operation flows through `RCore` functions.

**RCore Struct Fields (Partial)**

```mermaid
graph TB
    RCore["RCore struct<br/>libr/include/r_core.h:192"]
    
    subgraph Subsystems["Subsystem Pointers - libr/include/r_core.h:200-240"]
        config["RConfig *config"]
        anal["RAnal *anal"]
        rasm["RAsm *rasm"]
        bin["RBin *bin"]
        io["RIO *io"]
        cons["RCons *cons"]
        dbg["RDebug *dbg"]
        rcmd["RCmd *rcmd"]
        flags["RFlag *flags"]
        print["RPrint *print"]
    end
    
    subgraph State["State Variables - libr/include/r_core.h:250-280"]
        addr["ut64 addr<br/>Current virtual address"]
        blocksize["ut32 blocksize<br/>Read/display block size"]
    end
    
    subgraph History["History & Visual - libr/include/r_core.h:285-320"]
        undos["RList *undos<br/>Command undo list"]
        visual["RCoreVisual visual<br/>Visual mode context"]
    end
    
    RCore --> config
    RCore --> anal
    RCore --> rasm
    RCore --> bin
    RCore --> io
    RCore --> cons
    RCore --> dbg
    RCore --> rcmd
    RCore --> flags
    RCore --> print
    RCore --> addr
    RCore --> blocksize
    RCore --> undos
    RCore --> visual
```

Sources: [libr/include/r_core.h:192-366](), [libr/core/core.c:1-55]()

**RCore Lifecycle Callbacks**

The `RCore` instance coordinates subsystem events through specific callbacks, such as function creation or deletion, which can trigger user-defined commands.

| Callback Function | Triggered By | Behavior |
|-------------------|--------------|----------|
| `on_fcn_new` | `RAnal` function creation | Runs `cmd.fcn.new` [libr/core/core.c:17-28]() |
| `on_fcn_delete` | `RAnal` function removal | Runs `cmd.fcn.delete` [libr/core/core.c:30-41]() |
| `on_fcn_rename` | `RAnal` function renaming | Runs `cmd.fcn.rename` [libr/core/core.c:43-55]() |
| `r_core_debug_breakpoint_hit` | `RDebug` trap | Runs `cmd.bp` and `bpi->data` [libr/core/core.c:57-77]() |

## Major Subsystems and Their Interactions

### RAnal: Code Analysis Engine

`RAnal` is responsible for instruction decoding (via `RArch`), basic block identification, and function recovery. It interacts heavily with `RFlag` for naming and `RReg` for emulation state.

**Analysis Data Flow**

```mermaid
graph LR
    RCore["RCore"] --> RAnal["RAnal<br/>libr/anal/"]
    RAnal --> RArch["RArch<br/>libr/arch/"]
    RArch --> DecodedOp["RAnalOp<br/>Instruction Metadata"]
    DecodedOp --> FcnRecovery["r_anal_function_new()<br/>libr/anal/anal.c"]
    FcnRecovery --> Flags["RFlag<br/>Naming Functions"]
```

Sources: [libr/include/r_anal.h:1-276](), [libr/core/canal.c:135-153]()

### RCons and Visual Mode

`RCons` provides the abstraction for terminal output, while `RCoreVisual` manages interactive modes like the hex editor or disassembler view.

**Visual Mode Interaction**

```mermaid
graph TD
    Visual["r_core_visual()<br/>libr/core/visual.c"] --> KeyHandler["Process Keypress<br/>libr/core/visual.c:36-93"]
    KeyHandler --> CmdExec["r_core_cmd0()<br/>libr/core/cmd.c"]
    CmdExec --> ConsBuffer["r_cons_printf()<br/>libr/cons/"]
    ConsBuffer --> VisualRefresh["visual_refresh()<br/>libr/core/visual.c:13"]
```

Sources: [libr/core/visual.c:13-111](), [libr/core/cmd.c:24-47]()

## Command Execution Flow

Commands in radare2 are processed through a sophisticated pipeline that handles aliases, temporal seeks, and output filtering.

**Command Parse and Dispatch**

```mermaid
graph TD
    Input["User Input: 'pd 10 @ 0x1000 ~{}'"] --> Subst["r_core_cmd_subst_i()<br/>libr/core/cmd.c:58"]
    Subst --> ParseSpecial["Handle '@', ';', '~', '\|'<br/>SPECIAL_CHARS: libr/core/cmd.c:21"]
    ParseSpecial --> Dispatch["r_core_cmd()<br/>libr/core/cmd.c"]
    Dispatch --> Includes["libr/core/cmd_*.inc.c<br/>Subsystem Handlers"]
    Includes --> AnalCmd["cmd_anal.inc.c<br/>Analysis Commands (a)"]
    Includes --> PrintCmd["cmd_print.inc.c<br/>Print Commands (p)"]
```

Sources: [libr/core/cmd.c:21-105](), [libr/core/cmd_anal.inc.c:28-57](), [libr/core/cmd_print.inc.c:20-174]()

## Plugin System and Build Configuration

The modularity of radare2 is managed via `libr/meson.build`, which defines which plugins are compiled into the core or loaded dynamically.

**Plugin Categories in libr/meson.build**

| Plugin Type | Variable | Default Examples |
|-------------|----------|------------------|
| Analysis | `anal_plugins` | `autoname`, `a2f`, `tcc` [libr/meson.build:11]() |
| I/O | `io_plugins` | `malloc`, `fd`, `r2pipe` [libr/meson.build:17]() |
| Architecture| `arch_plugins`| `x86_cs`, `arm_cs`, `wasm` [libr/meson.build:78-102]() |
| Binary | `bin_plugins` | `elf`, `pe`, `mach0`, `dex` [libr/meson.build:127-130]() |

Sources: [libr/meson.build:1-350](), [libr/main/radare2.c:193-209]()

## Summary

Radare2's architecture centers on `RCore` as an orchestrator managing specialized subsystems. The layered design ensures that utility functions remain at the bottom, while complex orchestration and user interfaces sit at the top. Communication is facilitated by a robust command dispatch system and a configuration engine (`RConfig`) that keeps all subsystems synchronized through callbacks. This modularity allows radare2 to scale from a simple command-line hex editor to a comprehensive binary analysis framework.

Sources: [libr/core/core.c:1-55](), [libr/include/r_core.h:192-366](), [libr/core/cconfig.c:1-51]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [binr/r2pm/Makefile](binr/r2pm/Makefile)
- [binr/r2pm/meson.build](binr/r2pm/meson.build)
- [config-user.mk.acr](config-user.mk.acr)
- [configure](configure)
- [configure-plugins](configure-plugins)
- [configure.acr](configure.acr)
- [dist/npm/package.json](dist/npm/package.json)
- [dist/plugins-cfg/plugins.android.cfg](dist/plugins-cfg/plugins.android.cfg)
- [dist/plugins-cfg/plugins.bin.cfg](dist/plugins-cfg/plugins.bin.cfg)
- [dist/plugins-cfg/plugins.emscripten.cfg](dist/plugins-cfg/plugins.emscripten.cfg)
- [dist/plugins-cfg/plugins.ios-store.cfg](dist/plugins-cfg/plugins.ios-store.cfg)
- [dist/plugins-cfg/plugins.ios.cfg](dist/plugins-cfg/plugins.ios.cfg)
- [dist/plugins-cfg/plugins.wasi.cfg](dist/plugins-cfg/plugins.wasi.cfg)
- [dist/tarball/Makefile](dist/tarball/Makefile)
- [dist/wapm/r2/wapm.toml](dist/wapm/r2/wapm.toml)
- [dist/wapm/rabin2/wapm.toml](dist/wapm/rabin2/wapm.toml)
- [dist/wapm/radiff2/wapm.toml](dist/wapm/radiff2/wapm.toml)
- [dist/wapm/rafind2/wapm.toml](dist/wapm/rafind2/wapm.toml)
- [dist/wapm/ragg2/wapm.toml](dist/wapm/ragg2/wapm.toml)
- [dist/wapm/rahash2/wapm.toml](dist/wapm/rahash2/wapm.toml)
- [dist/wapm/rasm2/wapm.toml](dist/wapm/rasm2/wapm.toml)
- [dist/wapm/rax2/wapm.toml](dist/wapm/rax2/wapm.toml)
- [libr/Makefile](libr/Makefile)
- [libr/anal/class.c](libr/anal/class.c)
- [libr/arch/Makefile](libr/arch/Makefile)
- [libr/arch/p/riscv_cs/plugin.c](libr/arch/p/riscv_cs/plugin.c)
- [libr/cons/Makefile](libr/cons/Makefile)
- [libr/cons/meson.build](libr/cons/meson.build)
- [libr/core/fortune.c](libr/core/fortune.c)
- [libr/core/prompt.c](libr/core/prompt.c)
- [libr/core/zdiff.c](libr/core/zdiff.c)
- [libr/include/r_userconf.h.acr](libr/include/r_userconf.h.acr)
- [libr/io/meson.build](libr/io/meson.build)
- [libr/lang/p/spp_r2.inc.c](libr/lang/p/spp_r2.inc.c)
- [libr/search/tire.c](libr/search/tire.c)
- [libr/socket/meson.build](libr/socket/meson.build)
- [libr/util/xdg.c](libr/util/xdg.c)
- [libr/util/zip.c](libr/util/zip.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [mk/emscripten.mk](mk/emscripten.mk)
- [mk/meson.mk](mk/meson.mk)
- [mk/wasi.mk](mk/wasi.mk)
- [mk/wasm.mk](mk/wasm.mk)
- [preconfigure](preconfigure)
- [shlr/Makefile](shlr/Makefile)
- [shlr/meson.build](shlr/meson.build)
- [shlr/qjs/deps.mk](shlr/qjs/deps.mk)
- [subprojects/Makefile](subprojects/Makefile)
- [subprojects/autogen.sh](subprojects/autogen.sh)
- [subprojects/binaryninja.mk](subprojects/binaryninja.mk)
- [subprojects/binaryninja.wrap](subprojects/binaryninja.wrap)
- [subprojects/capstone-next.mk](subprojects/capstone-next.mk)
- [subprojects/capstone-next.wrap](subprojects/capstone-next.wrap)
- [subprojects/capstone-v4.mk](subprojects/capstone-v4.mk)
- [subprojects/capstone-v5.mk](subprojects/capstone-v5.mk)
- [subprojects/capstone-v5.wrap](subprojects/capstone-v5.wrap)
- [subprojects/otezip.mk](subprojects/otezip.mk)
- [subprojects/otezip.wrap](subprojects/otezip.wrap)
- [subprojects/packagefiles/capstone-next/meson.build](subprojects/packagefiles/capstone-next/meson.build)
- [subprojects/packagefiles/qjs/meson.build](subprojects/packagefiles/qjs/meson.build)
- [subprojects/qjs.mk](subprojects/qjs.mk)
- [subprojects/qjs.wrap](subprojects/qjs.wrap)
- [subprojects/sdb.mk](subprojects/sdb.mk)
- [subprojects/sdb.wrap](subprojects/sdb.wrap)
- [sys/android-ndk-install.sh](sys/android-ndk-install.sh)
- [sys/build.sh](sys/build.sh)
- [sys/debian.sh](sys/debian.sh)
- [sys/emscripten.sh](sys/emscripten.sh)
- [sys/filc.sh](sys/filc.sh)
- [sys/install-rev.sh](sys/install-rev.sh)
- [sys/install.sh](sys/install.sh)
- [sys/lint-assert.sh](sys/lint-assert.sh)
- [sys/meson.py](sys/meson.py)
- [sys/mingw32.sh](sys/mingw32.sh)
- [sys/mingw64.sh](sys/mingw64.sh)
- [sys/r2vm](sys/r2vm)
- [sys/tarball.sh](sys/tarball.sh)
- [sys/termux.sh](sys/termux.sh)
- [sys/user-uninstall.sh](sys/user-uninstall.sh)
- [sys/user.sh](sys/user.sh)
- [sys/wasi-api.sh](sys/wasi-api.sh)
- [sys/wasi-browser.sh](sys/wasi-browser.sh)
- [sys/wasi-common.sh](sys/wasi-common.sh)
- [sys/wasi-env.sh](sys/wasi-env.sh)
- [sys/wasi.sh](sys/wasi.sh)
- [sys/zig.sh](sys/zig.sh)
- [test/db/cmd/cmd_foreach](test/db/cmd/cmd_foreach)
- [test/fuzz/fix.sh](test/fuzz/fix.sh)
- [test/fuzz/fuzz.sh](test/fuzz/fuzz.sh)
- [test/fuzz/fuzz_asn1_parse.c](test/fuzz/fuzz_asn1_parse.c)
- [test/fuzz/fuzz_axml_decode.c](test/fuzz/fuzz_axml_decode.c)
- [test/fuzz/fuzz_pdb_parse.c](test/fuzz/fuzz_pdb_parse.c)

</details>



## Purpose and Scope

This document describes radare2's build system infrastructure, including the dual build system (Meson and ACR), configuration management, plugin compilation, dependency handling, and cross-platform build support. It covers the management of bundled libraries in `shlr/`, subproject wraps, and the various scripts used for platform-specific installation.

## Build System Architecture

Radare2 uses a dual build system approach with Meson as the primary modern build system and ACR (Auto Config Rules) as the traditional configure-based system. Both systems produce the same build outputs but serve different integration purposes.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        ConfigureACR["configure.acr<br/>ACR Source"]
        ConfigureScript["configure<br/>Generated Shell Script"]
        MesonBuild["meson.build<br/>Primary Build Definition"]
    end
    
    subgraph "Configuration Phase"
        ACRParse["ACR Parser<br/>Generates configure script"]
        ConfigExec["./configure<br/>Platform Detection<br/>Dependency Checks"]
        MesonSetup["meson setup build<br/>Configuration"]
        UserOptions["User Options<br/>--with-X, --enable-Y"]
    end
    
    subgraph "Plugin Configuration"
        PluginDef["plugins.cfg<br/>Plugin Selection"]
        PluginReg["Static Plugin Registration<br/>r_userconf.h generation"]
    end
    
    subgraph "Build Execution"
        MesonCompile["ninja -C build<br/>Compilation"]
        MakeCompile["make<br/>Legacy Build"]
    end
    
    subgraph "Build Outputs"
        Libraries["Core Libraries<br/>libr_*.so / .dll"]
        Binaries["Tool Binaries<br/>radare2, rabin2, etc."]
        Plugins["Plugin Libraries<br/>.so/.dll"]
        DataFiles["Data Files<br/>sdb, themes, etc."]
    end
    
    ConfigureACR --> ACRParse
    ACRParse --> ConfigureScript
    ConfigureScript --> ConfigExec
    ConfigExec --> MakeCompile
    
    MesonBuild --> MesonSetup
    UserOptions --> ConfigExec
    UserOptions --> MesonSetup
    
    PluginDef --> MesonSetup
    PluginDef --> PluginReg
    
    MesonSetup --> MesonCompile
    
    MesonCompile --> Libraries
    MesonCompile --> Binaries
    MesonCompile --> Plugins
    MesonCompile --> DataFiles
    
    MakeCompile --> Libraries
    MakeCompile --> Binaries
```

**Sources:** [meson.build:1-42](), [configure:1-100](), [configure.acr:1-15](), [Makefile:50-59]()

### Meson Build System

Meson is the primary and recommended build system. It provides:
- Fast incremental builds via Ninja backend.
- Cross-platform support (Linux, macOS, Windows, BSD, WASI, etc.).
- Subproject management for dependencies (capstone, sdb, qjs) using `.wrap` files.
- Built-in testing support.

The main build file declares the project and minimum version at [meson.build:1](). It handles global compiler arguments for different toolchains like `msvc` [meson.build:17-23]() and `clang-cl` [meson.build:25-30]().

**Sources:** [meson.build:1-30](), [subprojects/sdb.wrap:1-6]()

### ACR Build System

ACR (Auto Config Rules) generates traditional `configure` scripts from a higher-level `.acr` specification. The system provides:
- Autoconf-like configure scripts without the `m4` complexity.
- Platform detection (CPU and OS normalization) via `guess_os` [configure:104-130]().
- Feature checking for libraries (atomic, magic, zlib) and functions (sigaction, clock_gettime).

The ACR source defines all configuration options and checks [configure.acr:1-300](), which are compiled into the shell script at [configure:1-212]().

**Sources:** [configure.acr:1-50](), [configure:1-130]()

## Version Management

The build system tracks multiple version identifiers to provide detailed information in `r2 -v`.

| Version Type | Source / Implementation | Usage |
|--------------|--------------------------|-------|
| `r2_version` | `meson.project_version()` [meson.build:44]() | Project version (6.1.9) |
| `version_commit` | `git rev-list --all --count` [meson.build:72]() | Total commit count |
| `gittap` | `git describe --tags` [meson.build:81]() | Most recent version tag |
| `gittip` | `git rev-parse HEAD` [meson.build:87]() | Current commit hash |
| `r2birth` | `date` or `SOURCE_DATE_EPOCH` [meson.build:118-124]() | Build timestamp |

These are written to `libr/include/r_version.h` by the Makefile [Makefile:79-93]() or Meson logic.

**Sources:** [meson.build:43-132](), [Makefile:60-93]()

## Dependency Management

### Bundled Libraries (shlr/)

Radare2 bundles several critical libraries in the `shlr/` directory to ensure consistent behavior and ease of cross-compilation.

*   **sdb**: String Database core, managed as a subproject [shlr/Makefile:75-80]().
*   **capstone**: Disassembly engine. The build system supports multiple versions (v4, v5, next) [shlr/Makefile:22-33]().
*   **zip**: Handled via `shlr/zip` [shlr/Makefile:43]().
*   **qjs**: QuickJS JavaScript engine integration [shlr/meson.build:173-194]().
*   **gdb/winkd/qnx**: Remote debugging protocol implementations [shlr/Makefile:45]().
*   **bochs**: Bochs emulator integration for x86 [shlr/meson.build:30-45]().

### Subprojects and Wraps

Meson uses `.wrap` files in the `subprojects/` directory to fetch and manage external dependencies when they are not found on the system.
*   **sdb**: [subprojects/sdb.wrap:1-6]()
*   **capstone**: Managed via version-specific wraps (e.g., `capstone-v5.wrap`).
*   **qjs**: QuickJS engine wrap.

**Sources:** [shlr/Makefile:12-45](), [shlr/meson.build:1-27](), [subprojects/sdb.wrap:1-6]()

## Platform and Toolchain Support

### Platform Support

The build system detects and configures dependencies based on the host machine system.

| Platform | Dependencies / Flags |
|----------|----------------------|
| **Windows** | Requires `psapi`, `ws2_32`, and `wininet` [meson.build:146-149](). |
| **Linux** | Requires `libdl` for dynamic loading [meson.build:135](). |
| **macOS** | Uses `mth` (`-lm`) and platform-specific I/O plugins. |
| **UEFI** | Enables `-DR2_UEFI=1` [meson.build:160-162](). |

### Build and Install Scripts

Radare2 provides several scripts in `sys/` to automate the build process across different environments.

*   **sys/install.sh**: The recommended installation script. It handles `git pull`, `configure`, `make`, and `sudo` elevation [sys/install.sh:32-37](). It supports a `--install` flag to use `cp` instead of symlinks [sys/install.sh:54-56]().
*   **sys/build.sh**: Core build logic called by `install.sh`.
*   **sys/termux.sh**: Specialized setup for the Android Termux environment [sys/install.sh:95-100]().
*   **preconfigure.bat**: Windows setup for Python, Meson, and Ninja [README.md:56]().

**Sources:** [sys/install.sh:1-100](), [meson.build:134-162](), [README.md:53-60]()

## Data and Plugin Layout

The build system organizes installation paths for libraries, plugins, and data files (SDB, themes, HUD).

```mermaid
graph LR
    subgraph "Code Entities to Filesystem"
        RCore["RCore / Binaries"] -- "bin/" --> R2Bin["radare2.exe"]
        RUtil["RUtil / Libraries"] -- "lib/" --> R2Lib["libr_util.so"]
        RCons["RCons / Themes"] -- "share/radare2/cons/" --> Themes["grayscale.r2"]
        RSyscall["RSyscall / SDB"] -- "share/radare2/syscall/" --> SDBFiles["x86.sdb"]
        RBin["RBin / Formats"] -- "share/radare2/format/" --> BinFormats["pe32"]
    end
```

On Windows, the prefix is local (`.`), while on Unix-like systems it follows the standard `/usr/local` or user-defined prefix [meson.build:164-235]().

**Sources:** [meson.build:164-246](), [Makefile:140-180]()

## Plugin Configuration

Plugins are configured via `plugins.cfg`, which is generated by `configure-plugins` [Makefile:96-99](). This file determines which plugins are compiled statically into the core libraries versus loaded dynamically.

*   **ACR/Make**: Uses `ARG_WITH` and `ARG_DISABLE` in `configure.acr` to toggle features like `debugger`, `qjs`, and `capstone` [configure.acr:9-56]().
*   **Meson**: Uses `meson_options.txt` to define build-time toggles.

**Sources:** [Makefile:96-100](), [configure.acr:9-72]()

---

# Page: CI/CD and Testing Infrastructure

# CI/CD and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/qemu.yml](.github/workflows/qemu.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/tcc.yml](.github/workflows/tcc.yml)
- [binr/r2r/load.c](binr/r2r/load.c)
- [binr/r2r/r2r.c](binr/r2r/r2r.c)
- [binr/r2r/r2r.h](binr/r2r/r2r.h)
- [binr/r2r/run.c](binr/r2r/run.c)
- [man/r2r.1](man/r2r.1)
- [sys/lint.sh](sys/lint.sh)
- [test/fuzz/Makefile](test/fuzz/Makefile)
- [test/fuzz/README.md](test/fuzz/README.md)
- [test/fuzz/config.mk](test/fuzz/config.mk)
- [test/fuzz/fuzz_anal.c](test/fuzz/fuzz_anal.c)
- [test/fuzz/fuzz_bin.c](test/fuzz/fuzz_bin.c)
- [test/fuzz/fuzz_bin2.c](test/fuzz/fuzz_bin2.c)
- [test/fuzz/fuzz_bplist_parse.c](test/fuzz/fuzz_bplist_parse.c)
- [test/fuzz/fuzz_cmd.c](test/fuzz/fuzz_cmd.c)
- [test/fuzz/fuzz_common.h](test/fuzz/fuzz_common.h)
- [test/fuzz/fuzz_dwarf.c](test/fuzz/fuzz_dwarf.c)
- [test/fuzz/fuzz_fs.c](test/fuzz/fuzz_fs.c)
- [test/fuzz/fuzz_ia.c](test/fuzz/fuzz_ia.c)
- [test/fuzz/fuzz_pkcs7_parse.c](test/fuzz/fuzz_pkcs7_parse.c)
- [test/fuzz/fuzz_run_parseline.c](test/fuzz/fuzz_run_parseline.c)
- [test/fuzz/fuzz_types_parser.c](test/fuzz/fuzz_types_parser.c)
- [test/fuzz/meson.build](test/fuzz/meson.build)
- [test/unit/test_r2r.c](test/unit/test_r2r.c)

</details>



## Purpose and Scope

This document describes the automated testing, building, and release infrastructure for radare2. The CI/CD pipeline is implemented using GitHub Actions and encompasses continuous integration testing across multiple platforms, security scanning, build artifact generation, and automated release creation. For information about the build system itself (Meson configuration and compilation), see [Build System (1.2)](). For information about the R2R test framework structure, see [Testing Framework (8.4)]().

## Overview

The radare2 CI/CD pipeline consists of multiple GitHub Actions workflows that run on push events to the `master` branch and on pull requests. The pipeline performs the following key functions:

- **Continuous Integration**: Runs test suites across Linux, macOS, and Windows.
- **Multi-platform Builds**: Creates distributable packages for 15+ platforms and architectures.
- **Security Analysis**: Performs static analysis using CodeQL, Coverity, and Semgrep.
- **Memory Safety Testing**: Runs AddressSanitizer (ASAN) and Valgrind checks.
- **Automated Releases**: Generates and publishes release artifacts when tags are pushed.

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to master"]
        PR["Pull Request"]
        Schedule["Scheduled Runs"]
        Tag["Tag Push (5.*)"]
    end
    
    subgraph "Primary Workflows"
        CI[".github/workflows/ci.yml<br/>Main CI Testing"]
        Build[".github/workflows/build.yml<br/>Package Generation"]
        TCC[".github/workflows/tcc.yml<br/>TinyCC Builds"]
        CodeQL[".github/workflows/codeql-analysis.yml<br/>Security Scanning"]
        Coverity[".github/workflows/coverity-scan.yml<br/>Static Analysis"]
        Semgrep[".github/workflows/semgrep.yml<br/>Security Rules"]
        QEMU[".github/workflows/qemu.yml<br/>Arch-specific Builds"]
    end
    
    subgraph "CI Jobs"
        LinuxTest["linux-test"]
        MacTest["macos-test"]
        WinTest["w64-make"]
        ASANTest["linux-asan-fuzz"]
        TinyASAN["linux-tinyasan-fuzz"]
    end
    
    subgraph "Build Jobs"
        StaticBuild["linux-static"]
        DebBuild["linux-acr-deb"]
        RPMBuild["linux-acr-rpm-64"]
        MacBuild["macos-acr"]
        WinBuild["w64-meson / w32-meson"]
        IOSBuild["ios-cydia"]
        AndroidBuild["android-acr"]
        WASIBuild["linux-wasi"]
    end
    
    subgraph "Release Process"
        CheckRelease["check_release"]
        CreateRelease["release"]
        UploadArtifacts["Upload Artifacts"]
    end
    
    Push --> CI
    Push --> Build
    Push --> TCC
    Push --> CodeQL
    Push --> Coverity
    PR --> CI
    PR --> Build
    Schedule --> CodeQL
    Schedule --> Coverity
    Schedule --> Semgrep
    Tag --> QEMU
    
    CI --> LinuxTest
    CI --> MacTest
    CI --> WinTest
    CI --> ASANTest
    CI --> TinyASAN
    
    Build --> StaticBuild
    Build --> DebBuild
    Build --> RPMBuild
    Build --> MacBuild
    Build --> WinBuild
    Build --> IOSBuild
    Build --> AndroidBuild
    Build --> WASIBuild
    
    Build --> CheckRelease
    CheckRelease -->|"Tag Detected"| CreateRelease
    CreateRelease --> UploadArtifacts
```

Sources: [.github/workflows/ci.yml:1-13](), [.github/workflows/build.yml:1-12](), [.github/workflows/tcc.yml:1-11](), [.github/workflows/codeql-analysis.yml:1-10](), [.github/workflows/coverity-scan.yml:1-4](), [.github/workflows/semgrep.yml:1-22](), [.github/workflows/qemu.yml:1-73]()

## Main CI Workflow

The primary continuous integration workflow is defined in `.github/workflows/ci.yml`. This workflow runs on every push to master and on all pull requests, executing a comprehensive test suite across multiple configurations.

### CI Job Matrix

| Job Name | Runner | Purpose | Key Features |
|----------|--------|---------|--------------|
| `linux-test` | ubuntu-22.04 | Main test suite | Runs full R2R tests, uploads `results.json` [.github/workflows/ci.yml:130-149]() |
| `macos-test` | macos-15-intel | macOS compatibility | Tests on Intel-based macOS [.github/workflows/ci.yml:188-202]() |
| `build-nocs` | ubuntu-22.04 | Build without Capstone | Tests with/without system libmagic [.github/workflows/ci.yml:45-86]() |
| `build-acr-gperf` | ubuntu-22.04 | ACR build with gperf | Tests symlink installation [.github/workflows/ci.yml:87-108]() |
| `build-syscapstone-resymlink` | ubuntu-22.04 | System Capstone v5 | Ensures system library integration [.github/workflows/ci.yml:110-129]() |
| `linux-static-meson` | ubuntu-22.04 | Meson static build | Tests musl-tools and nogpl build [.github/workflows/ci.yml:166-187]() |
| `build-rpath-linux` | ubuntu-22.04 | Linux RPATH test | Verifies binaries find libraries via rpath [.github/workflows/ci.yml:203-219]() |

Sources: [.github/workflows/ci.yml:15-219]()

### Test Execution Pipeline

The `r2r` utility ([binr/r2r/r2r.c:1-42]()) is the primary driver for regressions. It manages parallel execution using a `R2RState` structure to track progress and results [.binr/r2r/r2r.c:26-42]().

```mermaid
graph LR
    subgraph "Build Phase"
        Checkout["actions/checkout@v7"]
        InstallDeps["Install Dependencies<br/>pip, r2pipe, gperf"]
        Configure["./configure or sys/install.sh"]
        Compile["make -j"]
        Install["sudo make install"]
    end
    
    subgraph "Test Execution"
        R2R["r2r Test Runner (binr/r2r/r2r.c)"]
        UnitTests["make tests / make -C test"]
        FuzzTests["make -C test fuzz-tests"]
        CommandTests["test/db/cmd/*"]
    end
    
    subgraph "Test Environment"
        R2RTimeout["R2R_TIMEOUT=3600"]
        R2RShallow["R2R_SHALLOW=0"]
        R2RSkip["R2R_SKIP_ARCHOS=1"]
    end
    
    subgraph "Artifact Upload"
        ResultsJSON["results.json"]
        R2RJSON["r2r.json"]
        UploadAction["actions/upload-artifact@v7"]
    end
    
    Checkout --> InstallDeps
    InstallDeps --> Configure
    Configure --> Compile
    Compile --> Install
    
    Install --> R2R
    Install --> UnitTests
    Install --> FuzzTests
    
    R2RTimeout --> R2R
    R2RShallow --> R2R
    R2RSkip --> R2R
    
    R2R --> CommandTests
    CommandTests --> ResultsJSON
    UnitTests --> ResultsJSON
    FuzzTests --> R2RJSON
    
    ResultsJSON --> UploadAction
    R2RJSON --> UploadAction
```

Sources: [.github/workflows/ci.yml:130-149](), [binr/r2r/r2r.c:88-105](), [binr/r2r/r2r.c:203-214]()

### Specialized CI Builds

- **build-oldlibs**: Validates that the build system handles conflicting library names by creating dummy files in `/tmp/fakelibs` and ensuring `sys/install.sh` completes correctly [.github/workflows/ci.yml:30-44]().
- **build-nocs**: Builds r2 without Capstone (`--without-capstone`) and compares performance of `c/m` (magic) commands using internal vs system `libmagic` [.github/workflows/ci.yml:45-86]().
- **Linting**: The `sys/lint.sh` script is executed in the `build-nocs` job to enforce coding standards, such as preventing `++i` in loop headers and ensuring C++ compatibility in headers [.github/workflows/ci.yml:51-52](), [sys/lint.sh:1-118]().

## Build Workflow

The `.github/workflows/build.yml` workflow generates distributable packages for multiple platforms.

### Platform Build Matrix

**Linux Static Builds** ([.github/workflows/build.yml:146-191]()):
- Uses `musl-tools` for static compilation on `amd64` [.github/workflows/build.yml:165-169]().
- For `i386`, uses `gcc-multilib` and `-m32` flags [.github/workflows/build.yml:170-182]().
- Uses `dist/plugins-cfg/plugins.static.nogpl.cfg` to exclude GPL components [.github/workflows/build.yml:177]().
- Executes `sys/static.sh` and builds `binr/blob` [.github/workflows/build.yml:183-184]().

**Debian Package Builds** ([.github/workflows/build.yml:206-234]()):
- Supports `amd64`, `i386`, and `arm64` [.github/workflows/build.yml:211-217]().
- Uses `make -C dist/debian` to generate `.deb` files [.github/workflows/build.yml:230]().

**WASI (WebAssembly) Builds** ([.github/workflows/build.yml:14-84]()):
- Builds three variants: standard `wasi`, `wasi-api`, and `wasi-browser`.
- Uses a cached WASI SDK and dedicated scripts: `sys/wasi.sh`, `sys/wasi-api.sh`, and `sys/wasi-browser.sh` [.github/workflows/build.yml:28,53,79]().

**Other Platforms**:
- **RPM**: Builds via `make -C dist/rpm` [.github/workflows/build.yml:192-205]().
- **Filc**: A specialized build using the Filc safe C compiler via `sys/filc.sh` [.github/workflows/build.yml:122-144]().
- **Tarball**: Generates standard source tarballs using `sys/tarball.sh` and verifies compilation from the generated archive [.github/workflows/build.yml:101-121]().

Sources: [.github/workflows/build.yml:14-234]()

## TinyCC Testing

The `.github/workflows/tcc.yml` workflow validates radare2 compilation with the TinyCC compiler.

- **Standard Build**: Tests `./configure --with-compiler=tcc` [.github/workflows/tcc.yml:44-46]().
- **No Debugger**: Tests TCC built without its own debugger integration via `--without-debugger` [.github/workflows/tcc.yml:82]().
- **System Libraries**: Tests r2 built with TCC using system-provided `libxxhash`, `liblz4`, `libzip`, `libmagic`, and `libcapstone` [.github/workflows/tcc.yml:179-186]().
- **r2pm-tcc**: Validates that `r2pm` can install packages like `samurai` and `muon` using an r2 built with TCC [.github/workflows/tcc.yml:134-148]().
- **Leak Check**: Runs `valgrind` against r2 built with TCC on the `test/db/leak` suite [.github/workflows/tcc.yml:226]().

Sources: [.github/workflows/tcc.yml:1-230]()

## Subprocess Management for Testing

The `r2r` test runner uses a platform-abstracted subprocess API defined in `binr/r2r/run.c` to execute radare2 commands and capture output.

```mermaid
graph TD
    subgraph "r2r (Code Entity Space)"
        R2R_START["r2r_subprocess_start (binr/r2r/run.c)"]
        R2R_PROC["struct r2r_subprocess_t (binr/r2r/run.c)"]
        R2R_WAIT["r2r_subprocess_wait (binr/r2r/run.c)"]
    end

    subgraph "OS Execution"
        WIN_PIPE["CreateNamedPipeA (Windows API)"]
        WIN_PROC["CreateProcessA (Windows API)"]
        UNIX_PIPE["pipe() (POSIX)"]
        UNIX_FORK["fork() / execvp() (POSIX)"]
    end

    R2R_START --> R2R_PROC
    R2R_PROC --> WIN_PIPE
    R2R_PROC --> WIN_PROC
    R2R_PROC --> UNIX_PIPE
    R2R_PROC --> UNIX_FORK
    R2R_WAIT --> R2R_PROC
```

- **Windows Implementation**: Uses `CreateNamedPipeA` with `PIPE_ACCESS_INBOUND` and `OVERLAPPED` I/O for stdout/stderr capture [binr/r2r/run.c:65-81](). Environment variables are handled via `override_env` to manage Windows-specific environment blocks [binr/r2r/run.c:111-222]().
- **Unix Implementation**: Relies on standard `pipe()`, `fork()`, and `execvp()` abstractions, though WASI environments provide stubs for these operations [binr/r2r/run.c:26-45]().

Sources: [binr/r2r/run.c:20-279](), [binr/r2r/r2r.h:224-232]()

## Release Process

Release artifacts are automatically collected from build jobs when a tag is pushed.

1. **Check Release**: The `check_release` job verifies if the current commit matches a tag using `git describe --exact-match --tags`.
2. **Artifact Collection**: All artifacts from the build matrix (WASI zips, static tarballs, deb/rpm packages) are uploaded as GitHub Action artifacts using `actions/upload-artifact@v7` [.github/workflows/build.yml:29,117,140,187]().
3. **Publishing**: The `release` job downloads these artifacts and publishes them to the GitHub Release page.

Sources: [.github/workflows/build.yml:1-234]()

## Static Analysis and Security

- **CodeQL**: Performs semantic analysis on every push to master and weekly on Mondays [.github/workflows/codeql-analysis.yml:1-53]().
- **Coverity**: Manual or scheduled runs using the `cov-build` tool to submit analysis to Coverity Scan [.github/workflows/coverity-scan.yml:1-48]().
- **Semgrep**: Daily runs to identify security patterns using Semgrep rules [.github/workflows/semgrep.yml:1-22]().
- **Fuzzing**: libFuzzer targets are defined in `test/fuzz/meson.build` for various subsystems including `anal`, `bin`, `fs`, and `json_parse` [test/fuzz/meson.build:1-44]().

Sources: [.github/workflows/codeql-analysis.yml:1-53](), [.github/workflows/coverity-scan.yml:1-48](), [.github/workflows/semgrep.yml:1-22](), [test/fuzz/meson.build:1-44]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



The Core Framework provides the foundational infrastructure that integrates all radare2 subsystems into a unified reverse engineering platform. It manages the central `RCore` context, processes user commands, handles configuration, manages console I/O, and coordinates plugin loading across analysis, binary parsing, I/O, and debugging subsystems.

For information about specific subsystems like binary analysis, see [Binary Analysis Pipeline](#3). For debugging functionality, see the relevant sections in the architecture overview.

## Architecture Overview

The Core Framework consists of five primary components working together to provide a cohesive user experience:

```mermaid
graph TB
    subgraph "Core Framework Components"
        RCore["RCore<br/>Central Context"]
        CmdDispatch["Command Dispatcher<br/>libr/core/cmd.c"]
        RConfig["RConfig<br/>Configuration Manager"]
        RCons["RCons<br/>Console & Output"]
        RLib["RLib<br/>Plugin Loader"]
    end
    
    subgraph "Subsystems"
        RAnal["RAnal<br/>Analysis Engine"]
        RBin["RBin<br/>Binary Parser"]
        RIO["RIO<br/>I/O System"]
        RDebug["RDebug<br/>Debugger"]
        RAsm["RAsm<br/>Assembler"]
    end
    
    subgraph "User Interaction"
        CLI["Command Line Input"]
        VisualMode["Visual Modes"]
        WebUI["HTTP Server"]
    end
    
    CLI --> CmdDispatch
    VisualMode --> CmdDispatch
    WebUI --> CmdDispatch
    
    CmdDispatch --> RCore
    RCore --> RConfig
    RCore --> RCons
    RCore --> RLib
    
    RCore --> RAnal
    RCore --> RBin
    RCore --> RIO
    RCore --> RDebug
    RCore --> RAsm
    
    RConfig -.configuration callbacks.-> RAnal
    RConfig -.configuration callbacks.-> RBin
    RConfig -.configuration callbacks.-> RIO
    
    RLib -.loads plugins for.-> RAnal
    RLib -.loads plugins for.-> RBin
    RLib -.loads plugins for.-> RIO
```

Sources: [libr/include/r_core.h:1-400](), [libr/core/core.c:1-100]()

## RCore Structure

The `RCore` structure serves as the central context containing all subsystem instances and maintaining global state:

```mermaid
graph LR
    subgraph "RCore Data Structure"
        Core["RCore"]
        
        subgraph "Subsystem Instances"
            anal["RAnal *anal"]
            bin["RBin *bin"]
            io["RIO *io"]
            dbg["RDebug *dbg"]
            rasm["RAsm *rasm"]
            cons["RCons *cons"]
            config["RConfig *config"]
            flags["RFlag *flags"]
        end
        
        subgraph "State Management"
            addr["ut64 addr<br/>current offset"]
            blocksize["int blocksize"]
            block["ut8 *block"]
            visual["RCoreVisual visual"]
            tasks["RCoreTaskScheduler tasks"]
        end
        
        subgraph "Command System"
            rcmd["RCmd *rcmd"]
            lastcmd["char *lastcmd"]
            cmdrepeat["bool cmdrepeat"]
        end
    end
    
    Core --> anal
    Core --> bin
    Core --> io
    Core --> dbg
    Core --> rasm
    Core --> cons
    Core --> config
    Core --> flags
    
    Core --> addr
    Core --> blocksize
    Core --> block
    Core --> visual
    Core --> tasks
    
    Core --> rcmd
    Core --> lastcmd
    Core --> cmdrepeat
```

Sources: [libr/include/r_core.h:286-600]()

### RCore Initialization

The `r_core_new()` and `r_core_init()` functions establish the core context and initialize all subsystems:

| Initialization Phase | Function | Key Operations |
|---------------------|----------|----------------|
| **Allocation** | `r_core_new()` | Allocate RCore structure |
| **Subsystem Setup** | `r_core_init()` | Initialize anal, bin, io, debug, etc. |
| **Configuration** | `r_core_config_init()` | Set up configuration variables with callbacks |
| **Binding** | `r_core_bind()` | Establish subsystem cross-references |
| **Event Registration** | `on_fcn_new()`, `on_fcn_delete()` | Register analysis event callbacks |

Sources: [libr/core/core.c:387-600](), [libr/core/cconfig.c:1-100]()

### RCoreBind: Subsystem Integration

The `RCoreBind` structure provides function pointers that allow subsystems to call back into core functionality without direct dependencies:

```mermaid
graph TB
    subgraph "RCoreBind Interface"
        Bind["RCoreBind"]
        
        subgraph "Command Execution"
            cmd["cmd(char *cmdstr)"]
            cmdf["cmdf(const char *fmt, ...)"]
            cmdStr["cmdStr(char *cmd)"]
            callAt["callAt(ut64 addr, char *cmd)"]
        end
        
        subgraph "Configuration Access"
            cfgGetB["cfgGetB(const char *key)"]
            cfgGetI["cfgGetI(const char *key)"]
            cfgGet["cfgGet(const char *key)"]
        end
        
        subgraph "Utility Functions"
            getName["getName(ut64 addr)"]
            getNameDelta["getNameDelta(ut64 addr)"]
            numGet["numGet(const char *expr)"]
            isMapped["isMapped(ut64 addr, int perm)"]
        end
    end
    
    Bind --> cmd
    Bind --> cmdf
    Bind --> cmdStr
    Bind --> callAt
    
    Bind --> cfgGetB
    Bind --> cfgGetI
    Bind --> cfgGet
    
    Bind --> getName
    Bind --> getNameDelta
    Bind --> numGet
    Bind --> isMapped
```

Sources: [libr/core/core.c:335-358](), [libr/include/r_bind.h]()

## Command Processing System

Commands flow through a multi-stage processing pipeline that handles special characters, temporal seeks, output filters, and command chaining:

```mermaid
graph TD
    Input["User Input"]
    Parser["r_core_cmd0()"]
    
    subgraph "Special Character Processing"
        Quote["Quote Handler<br/>\" or '"]
        TmpSeek["Temporal Seek<br/>@ modifier"]
        Grep["Grep Filter<br/>~ operator"]
        Pipe["Shell Pipe<br/>| operator"]
        Chain["Command Chain<br/>; separator"]
    end
    
    subgraph "Command Dispatch"
        CmdTable["Command Table Lookup"]
        CmdFile["cmd.c dispatch"]
        
        subgraph "Command Modules"
            CmdAnal["cmd_anal.inc.c<br/>analysis commands"]
            CmdPrint["cmd_print.inc.c<br/>print commands"]
            CmdDebug["cmd_debug.inc.c<br/>debug commands"]
            CmdWrite["cmd_write.inc.c<br/>write commands"]
            CmdOther["20+ other modules"]
        end
    end
    
    subgraph "Execution"
        SubCmd["Execute Subsystem<br/>Function"]
        Output["Buffer Output<br/>in RCons"]
    end
    
    Input --> Parser
    Parser --> Quote
    Quote --> TmpSeek
    TmpSeek --> CmdTable
    CmdTable --> CmdFile
    
    CmdFile --> CmdAnal
    CmdFile --> CmdPrint
    CmdFile --> CmdDebug
    CmdFile --> CmdWrite
    CmdFile --> CmdOther
    
    CmdAnal --> SubCmd
    CmdPrint --> SubCmd
    CmdDebug --> SubCmd
    CmdWrite --> SubCmd
    CmdOther --> SubCmd
    
    SubCmd --> Output
    Output --> Grep
    Grep --> Pipe
    Pipe --> Chain
```

Sources: [libr/core/cmd.c:1-200](), [libr/core/cmd.c:21-46]()

### Command Special Characters

The command parser recognizes several special character sequences with specific semantics defined in [libr/core/cmd.c:21-22]():

| Operator | Syntax | Function | Implementation |
|----------|--------|----------|----------------|
| **Temporal Seek** | `cmd @ addr` | Execute command at address, restore offset | `r_core_cmd_subst_i()` |
| **Grep Filter** | `cmd ~ pattern` | Filter output through internal grep | Applied in RCons after execution |
| **Shell Pipe** | `cmd \| program` | Pipe output to external command | `r_cons_flush()` to pipe |
| **Command Chain** | `cmd1 ; cmd2` | Execute multiple commands sequentially | Split and execute in loop |
| **Quote Protection** | `"cmd"` or `'cmd'` | Prevent special character evaluation | Parse as literal string |
| **Numeric Repeat** | `3cmd` | Repeat command N times | Parse prefix number |

Sources: [libr/core/cmd.c:21-46](), [libr/core/cmd.c:56-120]()

### Command Module Architecture

Commands are organized into separate `.inc.c` files included into `cmd.c`, each handling a specific subsystem:

```mermaid
graph TB
    CmdMain["libr/core/cmd.c<br/>Main Dispatcher"]
    
    subgraph "Included Command Modules"
        CmdQuit["cmd_quit.inc.c<br/>q - quit"]
        CmdHash["cmd_hash.inc.c<br/># - hashing"]
        CmdDebugInc["cmd_debug.inc.c<br/>d - debugging"]
        CmdLog["cmd_log.inc.c<br/>log commands"]
        CmdFlag["cmd_flag.inc.c<br/>f - flags"]
        CmdWrite["cmd_write.inc.c<br/>w - write"]
        CmdEval["cmd_eval.inc.c<br/>e - eval"]
        CmdAnal["cmd_anal.inc.c<br/>a - analysis"]
        CmdOpen["cmd_open.inc.c<br/>o - open"]
        CmdPrint["cmd_print.inc.c<br/>p - print"]
        CmdSeek["cmd_seek.inc.c<br/>s - seek"]
        CmdSearch["cmd_search.inc.c<br/>/ - search"]
    end
    
    CmdMain --> CmdQuit
    CmdMain --> CmdHash
    CmdMain --> CmdDebugInc
    CmdMain --> CmdLog
    CmdMain --> CmdFlag
    CmdMain --> CmdWrite
    CmdMain --> CmdEval
    CmdMain --> CmdAnal
    CmdMain --> CmdOpen
    CmdMain --> CmdPrint
    CmdMain --> CmdSeek
    CmdMain --> CmdSearch
```

Sources: [libr/core/cmd.c:79-105]()

## Configuration System (RConfig)

The `RConfig` subsystem manages all configuration variables using a key-value store with type-aware setters, getters, and callback mechanisms:

```mermaid
graph TB
    subgraph "RConfig Architecture"
        Config["RConfig"]
        
        subgraph "Storage"
            HT["RHashTable<br/>config variables"]
            Node["RConfigNode<br/>individual settings"]
        end
        
        subgraph "Node Properties"
            Name["char *name"]
            Value["char *value"]
            IValue["ut64 i_value"]
            Callback["RConfigCallback setter"]
            Getter["RConfigCallback getter"]
            Options["RList *options<br/>valid values"]
            Desc["char *desc"]
        end
        
        subgraph "Common Callbacks"
            CBAnalArch["cb_analarch()<br/>switch analysis arch"]
            CBAsmBits["cb_asmbits()<br/>set instruction bits"]
            CBColor["cb_color()<br/>enable/disable color"]
            CBDebug["cb_debug_*()<br/>debug settings"]
        end
    end
    
    Config --> HT
    HT --> Node
    
    Node --> Name
    Node --> Value
    Node --> IValue
    Node --> Callback
    Node --> Getter
    Node --> Options
    Node --> Desc
    
    Callback --> CBAnalArch
    Callback --> CBAsmBits
    Callback --> CBColor
    Callback --> CBDebug
```

Sources: [libr/core/cconfig.c:8-25](), [libr/include/r_config.h]()

### Configuration Callbacks

Configuration callbacks enable reactive updates across subsystems when settings change:

| Callback Function | Configuration Variable | Action Performed |
|------------------|------------------------|------------------|
| `cb_analarch()` | `anal.arch` | Switch analysis architecture plugin |
| `cb_asmarch()` | `asm.arch` | Change assembler architecture |
| `cb_asmbits()` | `asm.bits` | Update instruction bit width |
| `cb_archbits()` | `arch.bits` | Set RArch bit configuration |
| `cb_analvars()` | `anal.vars` | Enable/disable variable analysis |
| `cb_debug_hitinfo()` | `debug.hitinfo` | Configure breakpoint hit info |

Sources: [libr/core/cconfig.c:236-246](), [libr/core/cconfig.c:91-116]()

## Console and Output System (RCons)

`RCons` manages all console I/O, including buffered output, color palettes, interactive input, and output filtering. It uses a context-based system defined in `RConsContext` [libr/include/r_cons.h:351]().

### Color Palette System

The console maintains a comprehensive color palette for syntax highlighting via the `RConsPalette` structure [libr/include/r_cons.h:163-239]().

| Palette Entry | Purpose | Configuration Variable |
|--------------|---------|----------------------|
| `pal.comment` | Comments in disassembly | `scr.color.comment` |
| `pal.jmp` | Jump instructions | `scr.color.jmp` |
| `pal.call` | Call instructions | `scr.color.call` |
| `pal.push` | Stack push operations | `scr.color.push` |
| `pal.trap` | Trap/interrupt instructions | `scr.color.trap` |
| `pal.ret` | Return instructions | `scr.color.ret` |
| `pal.flag` | Flag names | `scr.color.flag` |
| `pal.addr` | Address offsets | `scr.color.addr` |
| `pal.num` | Numeric literals | `scr.color.num` |
| `pal.reg` | Register names | `scr.color.reg` |

Sources: [libr/include/r_cons.h:163-239](), [libr/core/disasm.c:227-266]()

## Plugin System Integration

The Core Framework integrates plugins through the `RLib` and `RLibStore` architectures [libr/include/r_lib.h:128-156]().

### Core Command Plugins

Core plugins extend radare2's command namespace with custom functionality:

```mermaid
graph LR
    subgraph "RCorePlugin Structure"
        Plugin["RCorePlugin"]
        Meta["RPluginMeta<br/>name, version, license"]
        Init["init(RCorePluginSession)"]
        Fini["fini(RCorePluginSession)"]
        Call["call(RCorePluginSession, input)"]
    end
    
    Plugin --> Meta
    Plugin --> Init
    Plugin --> Fini
    Plugin --> Call
    
    subgraph "Plugin Session"
        Session["RCorePluginSession"]
        CoreRef["RCore *core"]
        PluginRef["RCorePlugin *plugin"]
        Data["void *data<br/>plugin state"]
    end
    
    Session --> CoreRef
    Session --> PluginRef
    Session --> Data
```

Sources: [libr/include/r_core.h:107-112]()

## Visual Modes and UI

The Core Framework provides several visual modes for interactive exploration:

| Visual Mode | Entry Command | Description | Implementation |
|------------|---------------|-------------|----------------|
| **Visual Mode** | `V` | Hex/disasm browser | [libr/core/visual.c]() |
| **Visual Panels** | `V!` or `!` in visual | Multi-panel layout | [libr/core/panels.c]() |
| **Visual Graph** | `VV` or `agfv` | Interactive CFG | [libr/core/agraph.c]() |

Sources: [libr/core/visual.c:22-93](), [libr/core/panels.c:119-180]()

### Visual State Management

The `RCoreVisual` structure maintains visual mode state [libr/include/r_core.h:240-290]().

```mermaid
graph TB
    subgraph "RCoreVisual State"
        Visual["RCoreVisual"]
        
        subgraph "Mode Configuration"
            PrintIdx["printidx<br/>print mode"]
            DisMode["disMode<br/>disassembly mode"]
            HexMode["hexMode<br/>hex display format"]
        end
        
        subgraph "Layout State"
            Tabs["RList *tabs<br/>visual tabs"]
            SplitView["splitView<br/>split screen"]
            SplitPtr["splitPtr<br/>split offset"]
        end
        
        subgraph "Display Config"
            Blocksize["blocksize"]
            AutoBlockSize["autoblocksize"]
            SnowMode["snowMode"]
        end
    end
    
    Visual --> PrintIdx
    Visual --> DisMode
    Visual --> HexMode
    Visual --> Tabs
    Visual --> SplitView
    Visual --> SplitPtr
    Visual --> Blocksize
    Visual --> AutoBlockSize
    Visual --> SnowMode
```

Sources: [libr/include/r_core.h:240-290]()

## Summary

The Core Framework provides:

1. **Central Context**: `RCore` structure integrating all subsystems.
2. **Command Processing**: Multi-stage pipeline with special character handling via `cmd_*.inc.c` modules.
3. **Configuration**: Reactive key-value system (`RConfig`) with callbacks for cross-subsystem propagation.
4. **Console I/O**: Buffered output (`RCons`) with syntax highlighting via `RConsPalette`.
5. **Plugin Integration**: Dynamic loading of core command plugins through `RLib`.
6. **Visual Modes**: Interactive exploration interfaces including Panels and Visual modes.

Sources: [libr/core/cmd.c:1-105](), [libr/core/core.c:1-200](), [libr/core/cconfig.c:1-116](), [libr/include/r_core.h:1-300]()

---

# Page: RCore - Central Orchestrator

# RCore - Central Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



**Purpose**: RCore serves as the central orchestration point for all radare2 operations. It owns and coordinates all major subsystems (analysis, binary parsing, I/O, console, debugging), manages global state (current offset, blocksize, configuration), and provides the entry point for command execution and inter-subsystem communication.

**Scope**: This page documents the `RCore` structure, its initialization lifecycle, component ownership model, and coordination mechanisms. For command processing details, see [2.2](). For configuration management, see [2.3](). For console and output handling, see [2.4]().

---

## Core Structure and Components

The `RCore` structure is defined in [libr/include/r_core.h:323-596]() and serves as the container for all radare2 subsystems and global state.

### Primary Subsystem References

```mermaid
graph TB
    RCore["RCore<br/>(Central State)"]
    
    RCore --> anal["RAnal *anal<br/>(Analysis Engine)"]
    RCore --> bin["RBin *bin<br/>(Binary Parser)"]
    RCore --> io["RIO *io<br/>(I/O System)"]
    RCore --> cons["RCons *cons<br/>(Console/Output)"]
    RCore --> dbg["RDebug *dbg<br/>(Debugger)"]
    RCore --> config["RConfig *config<br/>(Configuration)"]
    RCore --> flags["RFlag *flags<br/>(Flag/Symbol Management)"]
    RCore --> rasm["RAsm *rasm<br/>(Assembler)"]
    RCore --> egg["REgg *egg<br/>(Shellcode Gen)"]
    RCore --> lang["RLang *lang<br/>(Scripting)"]
    RCore --> rcmd["RCmd *rcmd<br/>(Command System)"]
    RCore --> search["RSearch *search<br/>(Search Engine)"]
    RCore --> fs["RFS *fs<br/>(Filesystem)"]
    RCore --> print["RPrint *print<br/>(Print Utilities)"]
    
    style RCore stroke-width:3px
```

**Sources**: [libr/include/r_core.h:323-400]()

### Global State Fields

| Field | Type | Purpose |
|-------|------|---------|
| `addr` | `ut64` | Current seek offset [libr/include/r_core.h:323]() |
| `blocksize` | `ut32` | Current block size for operations [libr/include/r_core.h:324]() |
| `num` | `RNum *` | Number/expression evaluator [libr/include/r_core.h:331]() |
| `offset` | `ut64` | Saved offset for temporary seeks [libr/include/r_core.h:325]() |
| `visual` | `RCoreVisual` | Visual mode state [libr/include/r_core.h:508]() |
| `lastcmd` | `char *` | Last executed command string [libr/include/r_core.h:425]() |
| `cur_cmd_depth` | `int` | Current command recursion depth [libr/include/r_core.h:430]() |

**Sources**: [libr/include/r_core.h:323-596]()

---

## Initialization Lifecycle

### Core Creation and Setup

```mermaid
sequenceDiagram
    participant App as Application
    participant Core as "r_core_new()"
    participant Init as "r_core_init()"
    participant Subsys as Subsystems
    participant Bind as "r_core_bind()"

    App->>Core: Call r_core_new
    Core->>Core: R_NEW0(RCore)
    Core->>Init: Call r_core_init(c)
    
    Init->>Subsys: r_io_new()
    Init->>Subsys: r_anal_new()
    Init->>Subsys: r_bin_new()
    Init->>Subsys: r_cons_new()
    Init->>Subsys: r_config_new()
    Init->>Subsys: r_flag_new()
    Init->>Subsys: r_asm_new()
    Init->>Subsys: r_debug_new()
    
    Init->>Init: Register config options (r_core_config_init)
    Init->>Bind: r_core_bind(&bnd)
    
    Init-->>Core: Initialized RCore
    Core-->>App: Return RCore instance
```

The initialization sequence is implemented in [libr/core/core.c](). Key steps include:

1. **Memory Allocation**: `RCore *c = R_NEW0(RCore)` allocates the zero-initialized structure.
2. **Subsystem Creation**: Each major subsystem is instantiated with its respective `_new()` constructor.
3. **Callback Registration**: Analysis events such as function creation or deletion are registered to trigger user-defined commands.
4. **Configuration Setup**: The `RConfig` system is populated via `r_core_config_init()` in [libr/core/cconfig.c]().
5. **Binding Creation**: `r_core_bind()` populates a function pointer table for inter-subsystem access [libr/core/core.c:335-358]().

**Sources**: [libr/core/core.c:1-200](), [libr/core/cconfig.c:1-100]()

### Callback Registration

RCore registers callbacks to respond to analysis events:

*   `on_fcn_new()`: Executes `cmd.fcn.new` [libr/core/core.c:17-28]().
*   `on_fcn_delete()`: Executes `cmd.fcn.delete` [libr/core/core.c:30-41]().
*   `on_fcn_rename()`: Executes `cmd.fcn.rename` [libr/core/core.c:43-55]().

**Sources**: [libr/core/core.c:17-55]()

---

## Component Ownership and Lifecycle

### Lifecycle Management

RCore follows a strict ownership model where the central structure is responsible for the allocation and deallocation of all its members.

| Phase | Code Entity | Action |
|-------|-------------|--------|
| **Allocation** | `r_core_new()` | `R_NEW0(RCore)` [libr/core/core.c:8]() |
| **Subsystem Init** | `r_core_init()` | Calls `r_io_new`, `r_anal_new`, etc. |
| **Cleanup** | `r_core_free()` | Calls `r_io_free`, `r_anal_free`, etc. |

**Sources**: [libr/core/core.c:1-100](), [libr/include/r_core.h:323-596]()

### Cross-Subsystem Dependencies

RCore manages dependencies by setting up shared references between subsystems:

*   **Analysis and I/O**: `core->anal` uses `core->io` for reading bytes during analysis [libr/core/core.c:5-20]().
*   **Debugger and Analysis**: `core->dbg` uses `core->anal` for function information during breakpoints [libr/core/core.c:57-75]().
*   **Print and Registers**: `core->print` access registers via `core->anal->reg` [libr/core/cconfig.c:236-241]().

**Sources**: [libr/core/core.c:1-100](), [libr/core/cconfig.c:1-300]()

---

## Binding Interface (RCoreBind)

RCore exposes its functionality to subsystems through the `RCoreBind` structure [libr/include/r_core.h:31](). This allows plugins and subsystems to call core functions without direct linking.

```mermaid
graph TB
    subgraph "RCoreBind (Code Entity Space)"
        RCB["RCoreBind struct"]
        RCB --> cmd["cmd: r_core_cmd0"]
        RCB --> cmdf["cmdf: r_core_cmdf"]
        RCB --> cmdStr["cmdStr: r_core_cmd_str"]
        RCB --> getName["getName: getName"]
        RCB --> cfgGetI["cfgGetI: cfggeti"]
    end
    
    Subsys["Subsystems (RAnal/RBin)"] --> RCB
    RCB --> Core["RCore (Implementation)"]
```

The binding is populated in `r_core_bind()`:
*   `bnd->cmd` maps to `r_core_cmd0` [libr/core/core.c:335-358]().
*   `bnd->getName` maps to `getName` [libr/core/core.c:239-281]().

**Sources**: [libr/core/core.c:335-358](), [libr/include/r_core.h:31]()

---

## State Management

### Seek Operations

RCore maintains the current offset (`core->addr`) and provides seek operations that update this state and trigger dependent updates.

*   `r_core_seek()`: Primary seek function.
*   `r_core_add_asmqjmp()`: Manages address shortcuts for quick navigation [libr/core/core.c:159-198]().
*   `r_core_get_asmqjmps()`: Resolves navigation shortcuts [libr/core/core.c:123-153]().

**Sources**: [libr/core/core.c:123-224]()

### Block Size Management

The block size (`core->blocksize`) determines how many bytes are read for operations.
*   Default block size is `0x100` [libr/include/r_core.h:44]().
*   Maximum allowed block size is `0x3200000` (32MB) [libr/include/r_core.h:45]().
*   `r_core_readblock()`: Reads `core->blocksize` bytes at `core->addr` into a new buffer [libr/core/cmd.c:68-77]().

**Sources**: [libr/include/r_core.h:44-45](), [libr/core/cmd.c:68-77]()

---

## Command Integration

RCore coordinates the execution of commands by dispatching them to the appropriate subsystem handlers defined in `cmd_*.inc.c` files.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Dispatch as "r_core_cmd()"
    participant SubHandler as "cmd_anal.inc.c / cmd_print.inc.c"
    participant Subsys as "RAnal / RPrint"

    User->>Dispatch: "af" (Analyze Function)
    Dispatch->>SubHandler: Call cmd_anal()
    SubHandler->>Subsys: r_anal_function_new()
    Subsys-->>Dispatch: Result
    Dispatch-->>User: Console Output
```

### Entry Points

| Function | Purpose | Location |
|----------|---------|----------|
| `r_core_cmd0()` | Executes a command string | [libr/core/cmd.c:1-100]() |
| `r_core_cmd_str()` | Executes a command and returns output as string | [libr/main/radare2.c:62-82]() |
| `r_core_readblock()` | Reads bytes based on core state | [libr/core/cmd.c:68-77]() |

**Sources**: [libr/core/cmd.c:1-105](), [libr/main/radare2.c:62-82]()

---

## Subsystem Coordination

### Architecture and Configuration Sync

When configuration variables change, `RConfig` callbacks in `cconfig.c` ensure all subsystems are updated.

*   **Architecture Change**: `cb_asmarch` updates `asm.arch` and synchronizes with `RAnal` and `RAsm` [libr/core/cconfig.c:231-234]().
*   **Debug Synchronization**: If `cfg.debug` is enabled, RCore coordinates between `RIO` and `RDebug` maps [libr/core/canal.c:242-255]().
*   **Visual Mode Integration**: `RCoreVisual` manages interactive state, toggling decompiler views or disassembly formats via `r_core_visual_toggle_decompiler_disasm()` [libr/core/visual.c:172-201]().

**Sources**: [libr/core/cconfig.c:1-300](), [libr/core/canal.c:242-260](), [libr/core/visual.c:172-201]()

### Visual Mode Coordination

Visual mode (`RCoreVisual`) and Panels mode (`RPanels`) are high-level orchestrators that rely on `RCore` for data.
*   `r_core_panels_root()`: Entry point for panels mode coordination [libr/core/panels.c:116-177]().
*   `r_core_visual()`: Entry point for visual mode coordination [libr/core/visual.c:1-100]().

**Sources**: [libr/core/panels.c:116-177](), [libr/core/visual.c:1-100]()

---

# Page: Command Processing and Dispatch System

# Command Processing and Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_api.c](libr/core/cmd_api.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_cmd.h](libr/include/r_cmd.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_core_priv.h](libr/include/r_core_priv.h)
- [libr/include/r_util.h](libr/include/r_util.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/include/r_util/r_trie.h](libr/include/r_util/r_trie.h)
- [libr/util/Makefile](libr/util/Makefile)
- [libr/util/meson.build](libr/util/meson.build)
- [libr/util/print.c](libr/util/print.c)
- [libr/util/trie.c](libr/util/trie.c)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/meson.build](test/unit/meson.build)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_cmd_api.c](test/unit/test_cmd_api.c)
- [test/unit/test_trie.c](test/unit/test_trie.c)

</details>



## Purpose and Scope

This document describes radare2's command processing and dispatch system, which handles the complete lifecycle of user commands from input to execution. The system parses command strings, processes special modifiers, routes commands to appropriate handlers, and manages output. This is distinct from the console output system ([2.4]()) and the configuration system ([2.3]()), though it integrates with both.

The command processing system is the primary interface through which users interact with radare2, whether through the interactive shell, visual modes, or scripting.

## Command Processing Pipeline

The command system processes user input through several stages, starting from the central `RCore` dispatcher and branching into specialized handlers.

```mermaid
graph TB
    Input["User Input<br/>Command String"]
    Parser["r_core_cmd_subst_i()"]
    SpecialChar["Special Character Handler<br/>SPECIAL_CHARS"]
    Dispatcher["r_core_cmd0()"]
    Handlers["cmd_*.inc.c Handlers"]
    Output["RCons Output Buffers"]
    
    Input --> Parser
    Parser --> SpecialChar
    SpecialChar --> Dispatcher
    Dispatcher --> Handlers
    Handlers --> Output
    
    SpecialChar -.temporal seek.-> SeekOps["@ modifier"]
    SpecialChar -.filter.-> GrepOps["~ modifier"]
    SpecialChar -.pipe.-> PipeOps["| modifier"]
    SpecialChar -.chain.-> ChainOps["; modifier"]
```

**Sources:** [libr/core/cmd.c:1-106](), [libr/core/cmd.c:58]()

## Special Character Processing

The command parser recognizes and processes special characters that modify command behavior. These are defined in the `SPECIAL_CHARS` constant in `cmd.c`.

```mermaid
graph LR
    subgraph "SPECIAL_CHARS (@;~$#|`\"'()<>"
        At["@ - Temporal Seek"]
        Tilde["~ - Internal Grep"]
        Pipe["| - Shell Pipe"]
        Semi["; - Command Chain"]
        Quote["' or \" - Quote/Escape"]
        Dollar["$ - Alias"]
        Paren["() - Macro"]
        Hash["# - Comment"]
    end
    
    At --> SeekLogic["r_core_seek() temporal"]
    Tilde --> GrepLogic["r_cons_grep()"]
    Pipe --> PipeLogic["r_sandbox_system()"]
    Semi --> ChainLogic["r_core_cmd() split"]
    Quote --> QuoteLogic["r_core_cmd_subst_i() bypass"]
```

**Sources:** [libr/core/cmd.c:21](), [libr/core/cmd.c:24-47](), [libr/core/cmd.c:156-165]()

### Special Character Details

| Character | Purpose | Example | Implementation |
|-----------|---------|---------|----------------|
| `@` | Temporal seek | `pd 10 @ 0x400000` | Saves current offset, seeks, executes, restores [libr/core/cmd.c:30]() |
| `~` | Internal grep | `pdf~call` | Buffers command output, applies regex filter [libr/core/cmd.c:31]() |
| `|` | Shell pipe | `pdf | less` | Buffers output, pipes to external command [libr/core/cmd.c:31]() |
| `;` | Command chain | `s 0x400000; pd 10` | Splits and executes each command [libr/core/cmd.c:32]() |
| `'` or `"` | Quote | `"?e hello world"` | Treats entire string as literal command [libr/core/cmd.c:29]() |
| `$` | Alias | `$dis` | Expands to stored command or data alias [libr/core/cmd.c:119-139]() |
| `()` | Macro | `.(macro arg1)` | Executes stored macro with arguments [libr/core/cmd.c:33]() |
| `#` | Comment | `# this is ignored` | Skipped by parser [libr/core/cmd.c:21]() |

**Sources:** [libr/core/cmd.c:24-47](), [libr/core/cmd.c:119-138](), [libr/core/cmd.c:156-165]()

## Command Dispatcher Architecture

The dispatcher routes commands to appropriate handlers based on the command prefix. The core of this system resides in `libr/core/cmd.c`, which includes multiple `.inc.c` files containing the actual logic for each command family.

```mermaid
graph TB
    Dispatch["r_core_cmd0()"]
    
    Dispatch --> AnalCmd["cmd_anal.inc.c (a*)"]
    Dispatch --> PrintCmd["cmd_print.inc.c (p*)"]
    Dispatch --> DebugCmd["cmd_debug.inc.c (d*)"]
    Dispatch --> SeekCmd["cmd_seek.inc.c (s*)"]
    Dispatch --> SearchCmd["cmd_search.inc.c (/*)"]
    Dispatch --> EvalCmd["cmd_eval.inc.c (e*)"]
    Dispatch --> WriteCmd["cmd_write.inc.c (w*)"]
    Dispatch --> InfoCmd["cmd_info.inc.c (i*)"]
    Dispatch --> FlagCmd["cmd_flag.inc.c (f*)"]
    Dispatch --> OpenCmd["cmd_open.inc.c (o*)"]
    
    AnalCmd --> AnalFunc["af (Analyze Function)"]
    AnalCmd --> AnalAll["aa (Analyze All)"]
    AnalCmd --> AnalXrefs["ax (Analyze Xrefs)"]
    
    PrintCmd --> PrintDisasm["pd (Print Disasm)"]
    PrintCmd --> PrintHex["px (Print Hex)"]
    PrintCmd --> PrintFormat["pf (Print Format)"]
```

**Sources:** [libr/core/cmd.c:79-105](), [libr/core/cmd_anal.inc.c:28-57]()

### Command Handler Organization

The `cmd_*.inc.c` architecture allows for a modular command set while maintaining a single compilation unit for performance.

| File | Command Prefix | Purpose |
|------|----------------|---------|
| `cmd_anal.inc.c` | `a` | Analysis: functions, basic blocks, xrefs [libr/core/cmd_anal.inc.c:28-57]() |
| `cmd_print.inc.c` | `p` | Print: disassembly, hexdump, formats [libr/core/cmd_print.inc.c:20-174]() |
| `cmd_debug.inc.c` | `d` | Debug: registers, memory, breakpoints [libr/core/cmd.c:82]() |
| `cmd_seek.inc.c` | `s` | Seek: navigation, history [libr/core/cmd.c:101]() |
| `cmd_write.inc.c` | `w` | Write: modify memory, assembly [libr/core/cmd.c:89]() |
| `cmd_eval.inc.c` | `e` | Eval: configuration variables [libr/core/cmd.c:91]() |
| `cmd_flag.inc.c` | `f` | Flags: symbols, labels [libr/core/cmd.c:86]() |
| `cmd_search.inc.c` | `/` | Search: strings, patterns, ROP [libr/core/cmd.c:102]() |
| `cmd_info.inc.c` | `i` | Info: binary information [libr/core/cmd.c:97]() |
| `cmd_open.inc.c` | `o` | Open: files, I/O descriptors [libr/core/cmd.c:94]() |
| `cmd_type.inc.c` | `t` | Types: type definitions [libr/core/cmd.c:92]() |
| `cmd_zign.inc.c` | `z` | Signatures: pattern matching [libr/core/cmd.c:87]() |

**Sources:** [libr/core/cmd.c:80-105]()

## Command Execution Context

Commands execute within the `RCore` context, which acts as the central hub for all subsystem states.

| Field | Type | Purpose |
|-------|------|---------|
| `core->addr` | `ut64` | Current seek offset [libr/include/r_core.h:218]() |
| `core->blocksize` | `ut32` | Current block size [libr/include/r_core.h:249]() |
| `core->cons` | `RCons*` | Console for output and grep filtering [libr/include/r_core.h:19]() |
| `core->config` | `RConfig*` | Configuration variables (RConfig) [libr/include/r_core.h:24]() |
| `core->anal` | `RAnal*` | Analysis engine and metadata [libr/include/r_core.h:17]() |
| `core->io` | `RIO*` | I/O system abstraction [libr/include/r_core.h:11]() |
| `core->bin` | `RBin*` | Binary format information [libr/include/r_core.h:25]() |
| `core->flags` | `RFlag*` | Symbol and flag database [libr/include/r_core.h:23]() |
| `core->dbg` | `RDebug*` | Native/Remote debugger state [libr/include/r_core.h:22]() |

**Sources:** [libr/include/r_core.h:1-333](), [libr/core/cmd.c:68-77]()

## Command Aliases and Macros

The system supports command aliases and macros to allow users to define complex workflows.

**Alias System (`$`)**:
Aliases can store either command strings or raw data.
- `$dis=pdf`: Alias `$dis` to run the `pdf` command [libr/core/cmd.c:133]().
- `$hello world`: Alias to the string "hello world" [libr/core/cmd.c:129]().
- `$foo:=123`: Alias for `f foo=123` (flag definition) [libr/core/cmd.c:124]().

**Sources:** [libr/core/cmd.c:119-139]()

## Help System Integration

Commands use a structured help message system defined by the `RCoreHelpMessage` structure. This allows for consistent formatting across the shell and JSON output.

```c
static RCoreHelpMessage help_msg_plus = {
	"Usage:", "+", "seek forward, same as s+X (see s? and -? for more help)",
	"+", "8", "seek 8 bytes forward, same as s+8",
	"++", "", "seek one block forward. Same as s++ (see `b` command)",
	NULL
};
```

**Sources:** [libr/core/cmd.c:167-172](), [libr/core/cmd_anal.inc.c:28-57]()

## Command Repeat and History

The system tracks command history and provides specialized repeat behavior for different command families.

- **Repeat Logic**: Chained commands or single commands can be repeated using `INTERACTIVE_MAX_REP` [libr/core/cmd.c:3]().
- **Seek Advance**: Print commands advance the current seek (`core->addr`) by the block size when repeated [libr/core/cmd.c:170]().
- **Visual Mode History**: Visual modes maintain their own history and tabs through `RCoreVisualTab` [libr/include/r_core.h:216-237]().

**Sources:** [libr/core/cmd.c:3](), [libr/core/cmd.c:170-171](), [libr/include/r_core.h:216-237]()

## Command Callbacks and Events

`RCore` can trigger commands automatically based on internal events, such as analysis or debugging milestones.

- **Function Events**: `cmd.fcn.new`, `cmd.fcn.delete`, and `cmd.fcn.rename` configuration variables allow running commands when functions are modified [libr/core/core.c:19](), [libr/core/core.c:32](), [libr/core/core.c:45]().
- **Breakpoint Hits**: `cmd.bp` and per-breakpoint commands (`bpi->data`) are executed when a debugger hit occurs [libr/core/core.c:58-69]().
- **Syscall Hits**: `cmd.syscall.enter` is triggered when a syscall is intercepted [libr/core/core.c:80]().

**Sources:** [libr/core/core.c:17-28](), [libr/core/core.c:30-41](), [libr/core/core.c:57-75](), [libr/core/core.c:77-83]()

## Visual Mode and Panels Integration

Command processing is tightly integrated with the visual (`V`) and panels (`!`) modes. In these modes, keypresses are often mapped to core commands or used to open a command prompt (`:`).

- **Visual Command Prompt**: Pressing `:` in visual mode calls the radare command handler [libr/core/visual.c:56]().
- **Panel Commands**: Panels execute commands stored in `panel->model->cmd` to refresh their content [libr/core/panels.c:39]().
- **Mode Persistence**: The `scr.layout` configuration can save and restore panel arrangements [libr/core/panels.c:143-146]().

**Sources:** [libr/core/visual.c:56](), [libr/core/panels.c:38-48](), [libr/core/panels.c:146-149]()

---

# Page: Configuration System (RConfig)

# Configuration System (RConfig)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/print.c](libr/util/print.c)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



## Purpose and Scope

The Configuration System (RConfig) implements a callback-based key-value store that manages radare2's runtime settings. Changes to configuration variables trigger callback functions that propagate updates throughout the system, maintaining consistency between the configuration state and actual subsystem behavior. This document explains the `RConfigNode` structure, callback registration and execution, and the relationship between configuration variables and system state.

For command-line interfaces to configuration, see [Command Processing System](2.2). For subsystem-specific configuration behavior, see [Analysis Engine (RAnal)](4.1), [Architecture Management (RArch)](4.2), and other subsystem documentation.

## System Architecture

RConfig maintains a hash table of `RConfigNode` structures, each containing a configuration value and associated callback functions. When `r_config_set()` modifies a value, RConfig invokes the node's setter callback, which updates the corresponding fields in subsystem structures (`RAnal`, `RAsm`, `RDebug`, etc.).

**RConfig Integration in radare2**

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Commands<br/>(e, e?, eco)"]
        Script["Script Files<br/>(.radare2rc)"]
        API["C API<br/>(r_config_set)"]
    end
    
    subgraph "RConfig Core"
        Store["RConfig Database<br/>(HtPP hash table)"]
        Node["RConfigNode<br/>value, type, callbacks"]
        Validate["Validation Logic<br/>options, ranges"]
    end
    
    subgraph "Callback System"
        CB["Config Callbacks<br/>(cb_*, setter functions)"]
        Prop["Propagation Logic<br/>subsystem updates"]
    end
    
    subgraph "Affected Subsystems"
        RAnal["RAnal<br/>anal.*"]
        RAsm["RAsm/RArch<br/>asm.*, arch.*"]
        RDebug["RDebug<br/>dbg.*"]
        RIO["RIO<br/>io.*"]
        RCons["RCons<br/>scr.*"]
        Others["Other Subsystems<br/>cfg.*, cmd.*, hex.*"]
    end
    
    CLI --> Store
    Script --> Store
    API --> Store
    
    Store --> Node
    Node --> Validate
    Node --> CB
    CB --> Prop
    
    Prop --> RAnal
    Prop --> RAsm
    Prop --> RDebug
    Prop --> RIO
    Prop --> RCons
    Prop --> Others
    
    RAnal -.notify.-> CB
    RAsm -.notify.-> CB
```

**Configuration Propagation Flow**

```mermaid
graph TB
    r_config_set["r_config_set(cfg, name, val)"]
    r_config_set_i["r_config_set_i(cfg, name, ival)"]
    cmd_eval["cmd_eval(core, input)<br/>[cmd_eval.inc.c]"]
    
    subgraph "RConfig Core [libr/config/config.c]"
        ht_pp_find["ht_pp_find(cfg->ht, name)<br/>returns RConfigNode*"]
        save_old["oldval = node->value"]
        update_val["node->value = strdup(val)<br/>node->i_value = r_num_math()"]
        check_setter{"node->setter<br/>!= NULL?"}
    end
    
    subgraph "Callback Execution"
        invoke_setter["ret = node->setter<br/>(cfg->user, node)"]
        check_ret{"ret == false?"}
        revert["free(node->value)<br/>node->value = oldval<br/>return false"]
        commit["free(oldval)<br/>return true"]
    end
    
    subgraph "Subsystem Updates [cconfig.c callbacks]"
        cb_analdepth["cb_analdepth()<br/>core->anal->opt.depth = i_value"]
        cb_asmarch["cb_asmarch()<br/>r_asm_use(core->rasm, value)<br/>r_config_set(cfg, anal.arch, value)"]
        cb_asmbits["cb_asmbits()<br/>r_asm_set_bits(core->rasm, i_value)<br/>r_anal_set_bits(core->anal, i_value)"]
        cb_dbgbpsize["cb_dbgbpsize()<br/>core->dbg->bpsize = i_value"]
    end
    
    cmd_eval --> r_config_set
    r_config_set --> ht_pp_find
    r_config_set_i --> ht_pp_find
    ht_pp_find --> save_old
    save_old --> update_val
    update_val --> check_setter
    check_setter -->|yes| invoke_setter
    check_setter -->|no| commit
    invoke_setter --> check_ret
    check_ret -->|yes| revert
    check_ret -->|no| commit
    
    invoke_setter -.example.-> cb_analdepth
    invoke_setter -.example.-> cb_asmarch
    invoke_setter -.example.-> cb_asmbits
    invoke_setter -.example.-> cb_dbgbpsize
```

Sources: `[libr/core/cconfig.c:1-100]()`, `[libr/core/cmd_eval.inc.c:1-50]()`

## RConfigNode Structure

Each configuration variable is represented by an `RConfigNode` stored in `RConfig->ht` (HtPP hash table). The structure is defined in `[libr/include/r_config.h]()` and instantiated during `r_core_config_init()` in `[libr/core/cconfig.c]()`.

**RConfigNode Structure Definition**

```c
typedef struct r_config_node_t {
    char *name;                      // Configuration key (e.g., "asm.arch")
    char *value;                     // Current string value
    ut64 i_value;                    // Cached integer representation
    int flags;                       // R_CONFIG_NODE_FLAG_*
    char *desc;                      // Human-readable description
    RList *options;                  // Valid values (for enumerations)
    RConfigCallback setter;          // Called when value changes
    RConfigCallback getter;          // Called when value is read
    void *user;                      // User data (typically RCore*)
} RConfigNode;
```

**Storage in RConfig**

```c
typedef struct r_config_t {
    HtPP *ht;                        // Hash table: char* key -> RConfigNode*
    RList *nodes;                    // Ordered list of all nodes
    PrintfCallback printf;           // Output function
    void *user;                      // User context (RCore*)
} RConfig;
```

Sources: `[libr/include/r_core.h:24-24]()`, `[libr/core/cconfig.c:1-50]()`

## Configuration Namespaces

Configuration variables are organized by prefix to group related settings:

| Namespace | Subsystem | Example Variables | Primary Callbacks |
|-----------|-----------|-------------------|-------------------|
| `asm.*` | RAsm | `asm.arch`, `asm.bits`, `asm.syntax` | `cb_asmarch()` |
| `anal.*` | RAnal | `anal.depth`, `anal.vars`, `anal.arch` | `cb_analdepth()` |
| `arch.*` | RArch | `arch.decoder`, `arch.bits` | `cb_archdecoder()` |
| `dbg.*` | RDebug | `dbg.bpsize`, `dbg.hitinfo` | `cb_dbgbpsize()` |
| `io.*` | RIO | `io.cache`, `io.va` | - |
| `scr.*` | RCons | `scr.color`, `scr.utf8` | `cb_scr_vi()` |
| `cfg.*` | Core | `cfg.debug`, `cfg.bigendian` | - |
| `hex.*` | Print | `hex.compact`, `hex.comments` | - |
| `cmd.*` | Hooks | `cmd.fcn.new`, `cmd.bp` | `cb_cmd_syscall_enter()` |

Sources: `[libr/core/cconfig.c:27-52]()`, `[libr/core/visual.c:149-170]()`

## Configuration Initialization

Configuration nodes are created and registered during `r_core_config_init()`, called from `r_core_init()`. The initialization uses preprocessor macros to reduce boilerplate and ensure consistent callback registration.

**Initialization Call Chain**

```mermaid
graph TB
    r_core_new["r_core_new()<br/>[core.c:387]"]
    r_core_init["r_core_init(core)<br/>[core.c]"]
    config_new["core->config = r_config_new(core)"]
    r_core_config_init["r_core_config_init(core)<br/>[cconfig.c]"]
    
    subgraph "Macro-Based Registration [cconfig.c:8-16]"
        NODECB["NODECB(w,x,y)<br/>=r_config_set_cb(cfg,w,x,y)"]
        NODEICB["NODEICB(w,x,y)<br/>=r_config_set_i_cb(cfg,w,x,y)"]
        SETDESC["SETDESC(x,y)<br/>=r_config_node_desc(x,y)"]
    end
    
    subgraph "Actual Configuration Registration"
        line_278["SETICB(cfg, anal.depth, 16,<br/>cb_analdepth, ...)"]
        line_739["SETCB(cfg, asm.arch, x86,<br/>cb_asmarch, ...)"]
    end
    
    r_core_new --> r_core_init
    r_core_init --> config_new
    config_new --> r_core_config_init
    
    r_core_config_init --> NODECB
    r_core_config_init --> NODEICB
```

**Initialization Macro Definitions**

The following macros defined at `[libr/core/cconfig.c:8-16]()` simplify configuration node creation:

```c
#define NODECB(w, x, y) r_config_set_cb(cfg, w, x, y)
#define NODEICB(w, x, y) r_config_set_i_cb(cfg, w, x, y)
#define SETDESC(x, y) r_config_node_desc(x, y)
#define SETI(x, y, z) SETDESC(r_config_set_i(cfg, x, y), z)
#define SETICB(w, x, y, z) SETDESC(NODEICB(w, x, y), z)
#define SETS(x, y, z) SETDESC(r_config_set(cfg, x, y), z)
#define SETCB(w, x, y, z) SETDESC(NODECB(w, x, y), z)
#define SETB(x, y, z) SETDESC(NODECB(x, y, boolify_var_cb), z)
```

Sources: `[libr/core/cconfig.c:8-16]()`, `[libr/core/cconfig.c:18-25]()`

## Key Callback Implementations

Configuration callbacks directly manipulate subsystem structures to propagate changes.

### Debug Hook Callbacks

Location: `[libr/core/cconfig.c:27-51]()`

Callbacks like `cb_cmd_syscall_enter` and `cb_cmd_syscall_leave` update the `RDebug` options within the core.

```c
static bool cb_cmd_syscall_enter(void *user, void *data) {
    RCore *core = (RCore *)user;
    RConfigNode *node = (RConfigNode *)data;
    free (core->dbg->options.cmd_syscall_enter);
    core->dbg->options.cmd_syscall_enter = strdup (node->value);
    return true;
}
```

### Visual Mode Configuration

Location: `[libr/core/visual.c:149-170]()`

The function `applyHexMode` synchronizes configuration variables like `hex.compact` and `hex.comments` based on the current visual state.

Sources: `[libr/core/cconfig.c:37-43]()`, `[libr/core/visual.c:168-169]()`

## Command Interface (e Commands)

Configuration is primarily accessed through the `e` command. These commands invoke `r_config_set()` and `r_config_get()`.

**Command Processing Flow**

```mermaid
graph TB
    user_input["User Input: e asm.arch=arm"]
    cmd_eval["cmd_eval(core, input)<br/>[cmd_eval.inc.c]"]
    
    subgraph "Set Operation"
        r_config_set["r_config_set(cfg, key, val)"]
        setter_check{"node->setter<br/>!= NULL?"}
        call_setter["ret = node->setter(cfg->user, node)"]
        commit["node->value = val"]
    end
    
    user_input --> cmd_eval
    cmd_eval --> r_config_set
    r_config_set --> setter_check
    setter_check -->|yes| call_setter
    setter_check -->|no| commit
```

Sources: `[libr/core/cmd.c:91-91]()`, `[libr/core/cmd.c:36-37]()`

## Configuration Persistence and Scoping

### RConfigHold - Temporary Scoping

`RConfigHold` provides a mechanism for temporarily overriding configuration, often used in visual mode to hide metadata or change rendering styles.

**Example: Visual Mode Decompiler**
Location: `[libr/core/visual.c:172-201]()`

```c
R_API void r_core_visual_toggle_decompiler_disasm(RCore *core, bool for_graph, bool reset) {
    // ...
    core->visual.hold = r_config_hold_new (core->config);
    r_config_hold (core->visual.hold, "asm.hint.pos", "asm.cmt.col", "asm.addr", "asm.lines",
    "asm.indent", "asm.bytes", "asm.comments", "asm.dwarf", "asm.cmt.user", "asm.instr", NULL);
    // ... apply temporary settings ...
}
```

Sources: `[libr/core/visual.c:182-184]()`, `[libr/include/r_core.h:267-267]()`

## Summary

RConfig provides a robust, centralized configuration system that:
- Stores typed configuration variables in a hash table.
- Propagates changes via setter callbacks to affected subsystems.
- Maintains consistency across `RAsm`, `RAnal`, `RDebug`, and other components.
- Supports temporary scoping via `RConfigHold` for complex UI transitions.

Sources: `[libr/core/cconfig.c:1-51]()`, `[libr/core/visual.c:172-201]()`, `[libr/include/r_core.h:24-24]()`

---

# Page: Console and Output System (RCons)

# Console and Output System (RCons)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pager.c](libr/cons/pager.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/private.h](libr/cons/private.h)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/core/corelog.c](libr/core/corelog.c)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [libr/include/r_util/r_bloom.h](libr/include/r_util/r_bloom.h)
- [libr/include/r_util/r_log.h](libr/include/r_util/r_log.h)
- [libr/include/r_util/r_strpool.h](libr/include/r_util/r_strpool.h)
- [libr/util/bloom.c](libr/util/bloom.c)
- [libr/util/log.c](libr/util/log.c)
- [libr/util/strpool.c](libr/util/strpool.c)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/unit/legacy_unit/util/test_str.c](test/unit/legacy_unit/util/test_str.c)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



## Purpose and Scope

The Console and Output System (RCons) manages console I/O, output buffering, color rendering, and text filtering in radare2. RCons provides a platform-abstracted layer for terminal operations including:

- **Output buffering and flushing** - accumulates output in memory before rendering.
- **Color management** - palette system with ANSI escape sequence generation.
- **Grep filtering** - the `~` operator for filtering, sorting, and transforming output.
- **Interactive Input** - `RLine` (dietline) for command history, completion, and vi-mode.
- **Paging** - automatic and manual paging for long output via internal or external pagers.

RCons is used by all subsystems that produce output. For command processing that generates output via RCons, see [Command Processing and Dispatch System](#2.2).

Sources: [libr/cons/cons.c:1-5]()

## Architecture Overview

```mermaid
graph TB
    subgraph "RCons Core Structure"
        RCons["RCons Instance<br/>(libr/cons/cons.c)"]
        RConsContext["RConsContext<br/>(context stack)"]
        InputState["InputState<br/>(readbuffer)"]
        RLine["RLine<br/>(line editing)"]
    end
    
    subgraph "Output System"
        Buffer["Output Buffer<br/>(ctx->buffer)"]
        ConsGrep["RConsGrep<br/>(filter state)"]
        Pager["Pager/Less<br/>(libr/cons/pager.c)"]
        FlushOp["r_cons_flush<br/>(libr/cons/cons.c)"]
    end
    
    subgraph "Input System"
        ReadChar["r_cons_readchar<br/>(libr/cons/input.c)"]
        ArrowConvert["r_cons_arrow_to_hjkl<br/>(libr/cons/input.c:182)"]
        Dietline["dietline<br/>(libr/cons/dietline.c)"]
        MouseEvents["Mouse Events<br/>(libr/cons/input.c:21)"]
    end
    
    subgraph "Color & Theme System"
        RConsPalette["RConsPalette<br/>(libr/cons/pal.c)"]
        RConsPrintablePalette["RConsPrintablePalette<br/>(ANSI strings)"]
        ThemeLoader["r_cons_pal_init<br/>(libr/cons/pal.c)"]
        RgbStr["r_cons_rgb_str_mode<br/>(libr/cons/rgb.c:150)"]
    end
    
    RCons --> RConsContext
    RCons --> InputState
    RCons --> RLine
    RCons --> RConsPalette
    
    RConsContext --> Buffer
    RConsContext --> ConsGrep
    RConsContext --> RConsPrintablePalette
    
    Buffer --> ConsGrep
    ConsGrep --> FlushOp
    FlushOp --> Pager
    
    InputState --> ReadChar
    ReadChar --> ArrowConvert
    ReadChar --> MouseEvents
    RLine --> Dietline
    
    RConsPalette --> ThemeLoader
    ThemeLoader --> RConsPrintablePalette
    RConsPrintablePalette --> RgbStr
```

**RCons System Architecture**

The console system is organized around the `RCons` instance which manages multiple contexts, input state, and subsystems for output, input, colors, and interactive features.

Sources: [libr/include/r_cons.h:488-573](), [libr/cons/cons.c:239-248]()

## Core Data Structures

### RCons Instance

The `RCons` structure is the main console handle, typically accessed as a singleton `I` in `cons.c`.

| Field | Type | Purpose |
|-------|------|---------|
| `context` | `RConsContext*` | Current active context (buffer, grep, palette) [libr/include/r_cons.h:605]() |
| `ctx_stack` | `RList*` | Stack of pushed contexts for isolation [libr/include/r_cons.h:606]() |
| `line` | `RLine*` | Line editing and interactive input [libr/include/r_cons.h:607]() |
| `lock` | `RThreadLock*` | Thread safety lock for buffer operations [libr/include/r_cons.h:614]() |
| `rows`, `columns` | `int` | Terminal dimensions cached from OS [libr/include/r_cons.h:592]() |
| `pager` | `const char*` | External pager command (e.g., `less -R`) [libr/include/r_cons.h:609]() |

Sources: [libr/include/r_cons.h:577-662](), [libr/cons/cons.c:239-250]()

### RConsContext

Each context maintains isolated state for buffer, filtering, and colors. Multiple contexts can be stacked to isolate output operations.

| Field | Type | Purpose |
|-------|------|---------|
| `buffer` | `char*` | Output accumulation buffer [libr/include/r_cons.h:519]() |
| `buffer_len` | `size_t` | Current bytes used in buffer [libr/include/r_cons.h:521]() |
| `buffer_sz` | `size_t` | Total capacity of allocated buffer [libr/include/r_cons.h:520]() |
| `grep` | `RConsGrep` | Active `~` filter state [libr/include/r_cons.h:522]() |
| `pal` | `RConsPrintablePalette` | Pre-rendered ANSI color strings [libr/include/r_cons.h:549]() |
| `color_mode` | `int` | Current mode (0=off, 1=16, 2=256, 3=16M) [libr/include/r_cons.h:550]() |
| `breaked` | `bool` | Ctrl-C break flag for current context [libr/include/r_cons.h:533]() |

Sources: [libr/include/r_cons.h:513-561](), [libr/cons/cons.c:194-224]()

## Output Flow and Buffering

Output is accumulated in the context buffer before being flushed to the terminal. This allows efficient processing of grep filters and paging.

```mermaid
graph LR
    Write["r_cons_write<br/>(libr/cons/cons.c)"]
    Print["r_cons_printf<br/>(libr/cons/cons.c)"]
    Buffer["Context Buffer<br/>(cons_palloc)"]
    Filter["r_cons_filter<br/>(libr/cons/cons.c)"]
    Grep["r_cons_grepbuf<br/>(libr/cons/grep.c)"]
    Flush["r_cons_flush<br/>(libr/cons/cons.c)"]
    Output["Terminal Output<br/>(write)"]
    
    Print --> Write
    Write --> Buffer
    Buffer --> Filter
    Filter --> Grep
    Grep --> Flush
    Flush --> Output
```

**Output Processing Pipeline**

1. **Accumulation**: `r_cons_printf()` appends to the buffer via `r_cons_write()`.
2. **Growth**: `cons_palloc()` grows the buffer exponentially using a `MOAR` (32KB) increment [libr/cons/cons.c:71-106]().
3. **Filtering**: `r_cons_filter()` applies grep patterns and sorting.
4. **Flushing**: `r_cons_flush()` renders the buffer, invokes the pager if necessary, and clears the buffer.

Sources: [libr/cons/cons.c:69-106](), [libr/cons/cons.c:194-224]()

## Grep and Filtering System

The `~` operator (grep) is handled by the `RConsGrep` subsystem. It supports line matching, column extraction, and sorting.

### Grep Expression Syntax
Grep expressions are parsed in `r_cons_grep_expression()` [libr/cons/grep.c:112-408]().

| Syntax | Description |
|--------|-------------|
| `~word` | Match lines containing "word" [libr/cons/grep.c:29]() |
| `~!word` | Negative match [libr/cons/grep.c:42]() |
| `~[n]` | Show only column `n` [libr/cons/grep.c:67]() |
| `~:n` | Show only line `n` [libr/cons/grep.c:73]() |
| `~$` | Sort output [libr/cons/grep.c:33]() |
| `~{}` | JSON indentation [libr/cons/grep.c:59]() |
| `~...` | HUD interactive filter [libr/cons/grep.c:49]() |

### Implementation
The core filtering logic resides in `r_cons_grepbuf()`. It splits the buffer into lines, applies inclusion/exclusion patterns, extracts columns based on `grep->tokens`, and performs sorting.

Sources: [libr/cons/grep.c:112-408](), [libr/include/r_cons.h:114-143]()

## Input System (RLine)

RLine (implemented in `dietline.c`) provides an interactive command-line interface with history and completion.

### Character Processing
`r_cons_readchar()` handles raw terminal input. Special keys are converted to internal representations in `r_cons_arrow_to_hjkl()` [libr/cons/input.c:182-362]().

### Line Editing Features
- **Vi Mode**: Supports vi-style motions and editing commands [libr/cons/dietline.c:211-235]().
- **History**: Navigated via history command functions in `dietline.c`.
- **HUD**: `r_cons_hud()` provides a real-time interactive selection menu [libr/cons/hud.c:187-370]().

Sources: [libr/cons/dietline.c:1-100](), [libr/cons/input.c:182-362](), [libr/cons/hud.c:187-370]()

## Color Management (RConsPalette)

The color system manages both raw RGB values (`RColor`) and pre-rendered ANSI strings.

### Palette Synchronization
The `RConsPalette` structure defines semantic color keys (e.g., `comment`, `jmp`, `reg`) [libr/include/r_cons.h:165-241](). 
1. `r_cons_pal_init()` sets default RGB values.
2. `pal_refresh()` converts these RGB values into ANSI escape sequences based on the current `color_mode` (16, 256, or 16M) [libr/cons/pal.c:165-198]().
3. The resulting strings are stored in `RConsPrintablePalette` for direct insertion into the output buffer [libr/include/r_cons.h:243-321]().

### Terminal Detection
`rcons_update_color_limit_from_term()` inspects the `TERM` environment variable to determine the terminal's color capabilities (e.g., disabling color for `dumb` or `vt100`) [libr/cons/cons.c:166-192]().

Sources: [libr/cons/pal.c:9-96](), [libr/cons/cons.c:166-192](), [libr/include/r_cons.h:153-321](), [libr/cons/rgb.c:150-176]()

## Context Management and Interruption

### Context Stacking
RCons supports nested output capturing via `r_cons_push()` and `r_cons_pop()`. This is used to isolate command output [libr/include/r_cons.h:606]().

### Break Handling
The system manages a `break_stack` to handle Ctrl-C interruptions [libr/cons/cons.c:198-206](). 
- `__break_signal()` triggers context breaks [libr/cons/cons.c:19-25]().
- Long-running operations check `ctx->breaked` to abort gracefully [libr/include/r_cons.h:533]().

Sources: [libr/cons/cons.c:19-38](), [libr/cons/cons.c:194-224](), [libr/include/r_cons.h:533]()

---

# Page: Plugin System (RLib)

# Plugin System (RLib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/meson.build](libr/meson.build)
- [libr/util/lib.c](libr/util/lib.c)
- [man/radare2.1](man/radare2.1)

</details>



The Plugin System (RLib) provides radare2's dynamic extensibility infrastructure, enabling subsystems to load and manage plugins either statically (compiled into the binary) or dynamically (loaded at runtime from shared libraries). RLib handles plugin discovery, ABI validation, lifecycle management, and provides a uniform interface for plugin registration across all subsystems.

For information about specific plugin types and their APIs, see:
- Analysis plugins: [Code Analysis and Understanding](#4)
- Binary format plugins: [Binary Format Plugin Architecture](#3.2)
- Architecture plugins: [Architecture Abstraction (RArch)](#4.2)
- I/O plugins: [I/O Plugins and Backends](#5.3)

## Core Architecture

The plugin system consists of four primary data structures that work together to manage the plugin lifecycle:

Title: RLib Data Flow and Relationships
```mermaid
graph TB
    RLib["RLib<br/>Central Plugin Manager"]
    RLibHandler["RLibHandler<br/>Per-Type Constructor/Destructor"]
    RLibPlugin["RLibPlugin<br/>Loaded Plugin Instance"]
    RLibStruct["RLibStruct<br/>Plugin Metadata from .so"]
    
    RLib -->|"handlers: RList*"| RLibHandler
    RLib -->|"plugins: RList*"| RLibPlugin
    RLib -->|"handlers_bytype[R_LIB_TYPE_LAST]"| RLibHandler
    
    RLibPlugin -->|"handler: RLibHandler*"| RLibHandler
    RLibPlugin -->|"dl_handler: void*"| DLHandle["dlopen() handle"]
    RLibPlugin -->|"data: void*"| PluginData["Subsystem Plugin Struct<br/>(RAnalPlugin, RArchPlugin, etc)"]
    
    RLibStruct -->|"type: int"| PluginType["R_LIB_TYPE_*"]
    RLibStruct -->|"data: void*"| PluginData
    RLibStruct -->|"abiversion: ut32"| ABI["R2_ABIVERSION (124)"]
    
    DLHandle -.->|"r_lib_dl_sym('radare_plugin')"| RLibStruct
```

**Sources:** [libr/include/r_lib.h:129-144](), [libr/include/r_lib.h:64-72](), [libr/include/r_lib.h:77-83](), [libr/include/r_lib.h:87-94]()

### RLib Structure

The `RLib` structure is the central plugin manager that maintains all plugin state:

| Field | Type | Purpose |
|-------|------|---------|
| `symname` | `char*` | Symbol name to look up in .so files (default: "radare_plugin") [libr/include/r_lib.h:20]() |
| `symnamefunc` | `char*` | Alternative function symbol name ("radare_plugin_function") [libr/include/r_lib.h:21]() |
| `plugins` | `RList*` | All loaded plugin instances (`RLibPlugin`) |
| `handlers` | `RList*` | All registered handlers (`RLibHandler`) |
| `handlers_bytype[]` | `RLibHandler*[R_LIB_TYPE_LAST]` | Fast lookup array for handlers by plugin type |
| `ignore_version` | `bool` | Skip version string checks |
| `ignore_abiversion` | `bool` | Skip ABI version checks |
| `safe_loading` | `bool` | Enable 2-step loading (no constructors on initial load) |
| `plugins_ht[]` | `HtPP*[R_LIB_TYPE_LAST]` | Hash tables for plugin name lookup per type |
| `abiversion` | `ut32` | Current ABI version (124 as of `R2_ABIVERSION`) [libr/include/r_lib.h:26]() |

**Sources:** [libr/include/r_lib.h:129-144]()

### RLibPlugin Structure

Each loaded plugin is represented by an `RLibPlugin` instance:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `int` | Plugin type (R_LIB_TYPE_IO, R_LIB_TYPE_ANAL, etc.) |
| `file` | `char*` | Path to the .so file (NULL for static plugins) |
| `data` | `void*` | Pointer to subsystem-specific plugin struct |
| `handler` | `RLibHandler*` | Handler that manages this plugin |
| `dl_handler` | `void*` | Handle from `dlopen()` (NULL for static plugins) |
| `free` | `void (*)(void*)` | Cleanup callback from plugin |
| `name` | `char*` | Plugin name from `RPluginMeta` |

**Sources:** [libr/include/r_lib.h:64-72]()

### RLibHandler Structure

Handlers are registered by subsystems to manage their specific plugin types:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `int` | Plugin type this handler manages |
| `desc` | `char[128]` | Human-readable description |
| `user` | `void*` | User pointer (typically points to subsystem instance) |
| `constructor` | `RLibCallback` | Called when plugin is added |
| `destructor` | `RLibCallback` | Called when plugin is removed |

The callback signature is: `bool (*RLibCallback)(RLibPlugin *plugin, void *user, void *data)` [libr/include/r_lib.h:74]()

**Sources:** [libr/include/r_lib.h:77-83]()

### RLibStruct Structure

The `RLibStruct` is exported by plugin shared libraries via the `radare_plugin` symbol:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `int` | Plugin type |
| `data` | `void*` | Pointer to plugin descriptor (e.g., `RAnalPlugin*`) |
| `version` | `const char*` | Radare2 version string |
| `free` | `void (*)(void*)` | Optional cleanup callback |
| `pkgname` | `const char*` | Package name associated with this plugin |
| `abiversion` | `ut32` | ABI version for compatibility check |

**Sources:** [libr/include/r_lib.h:87-94]()

## Plugin Types

RLib supports multiple plugin types, each corresponding to a major subsystem:

Title: Subsystem Plugin Categories
```mermaid
graph LR
    subgraph "Core Subsystems"
        IO["R_LIB_TYPE_IO (0)<br/>I/O Backends"]
        DBG["R_LIB_TYPE_DBG (1)<br/>Debuggers"]
        LANG["R_LIB_TYPE_LANG (2)<br/>Scripting Languages"]
    end
    
    subgraph "Analysis & Assembly"
        ASM["R_LIB_TYPE_ASM (3)<br/>Assembly Parsers"]
        ANAL["R_LIB_TYPE_ANAL (4)<br/>Analysis Plugins"]
        ARCH["R_LIB_TYPE_ARCH (16)<br/>Architecture Plugins"]
    end
    
    subgraph "Binary Formats"
        BIN["R_LIB_TYPE_BIN (5)<br/>Binary Parsers"]
        BIN_XTR["R_LIB_TYPE_BIN_XTR (6)<br/>Extractors"]
        BIN_LDR["R_LIB_TYPE_BIN_LDR (7)<br/>Loaders"]
    end
    
    subgraph "Other"
        BP["R_LIB_TYPE_BP (8)<br/>Breakpoints"]
        SYSCALL["R_LIB_TYPE_SYSCALL (9)<br/>Syscalls"]
        CORE["R_LIB_TYPE_CORE (12)<br/>Core Commands"]
        EGG["R_LIB_TYPE_EGG (13)<br/>Shellcode Gen"]
        FS["R_LIB_TYPE_FS (14)<br/>Filesystems"]
        ESIL["R_LIB_TYPE_ESIL (15)<br/>ESIL Extensions"]
        MUTA["R_LIB_TYPE_MUTA (17)<br/>Crypto/Hashing/Mutators"]
        DEMANGLE["R_LIB_TYPE_BIN_DEMANGLE (18)<br/>Symbol Demanglers"]
    end
```

**Sources:** [libr/include/r_lib.h:100-121]()

## Plugin Loading Flow

### Dynamic Plugin Loading

Dynamic plugins are loaded from shared libraries (`.so`, `.dylib`, or `.dll`) using `r_lib_open`.

Title: Dynamic Plugin Loading Sequence
```mermaid
sequenceDiagram
    participant User
    participant RLib as RLib (r_lib_open)
    participant DL as r_lib_dl_open
    participant SYM as r_lib_dl_sym
    participant Handler as RLibHandler
    
    User->>RLib: r_lib_open(lib, "/path/to/plugin.so")
    RLib->>DL: r_lib_dl_open(path, safe_mode)
    
    alt Unix System
        DL->>DL: dlopen(path, RTLD_LAZY | RTLD_LOCAL)
    else Windows
        DL->>DL: LoadLibrary(path)
    end
    
    DL-->>RLib: dl_handler
    
    RLib->>SYM: r_lib_dl_sym(handler, "radare_plugin")
    SYM-->>RLib: RLibStruct*
    
    RLib->>RLib: r_lib_validate_plugin(lib, file, stru)
    Note over RLib: Check version string<br/>Check abiversion == 124
    
    RLib->>RLib: r_lib_open_ptr(lib, file, dl_handler, stru)
    
    RLib->>Handler: handler->constructor(plugin, user, data)
    Note over Handler: Subsystem registers plugin<br/>(e.g., r_anal_plugin_add)
    
    Handler-->>RLib: true/false
    
    alt Constructor Success
        RLib->>RLib: Add plugin to lib->plugins
    else Constructor Failure
        RLib->>DL: r_lib_dl_close(handler)
    end
```

**Sources:** [libr/include/r_lib.h:182](), [libr/include/r_lib.h:185](), [libr/include/r_lib.h:173-175](), [libr/include/r_lib.h:180]()

### Static Plugin Registration

Static plugins are compiled into the binary. The build system defines which plugins are static via configuration files such as `dist/plugins-cfg/plugins.def.cfg` [dist/plugins-cfg/plugins.def.cfg:1-390](). These are registered during initialization using `r_lib_open_ptr` with a `NULL` file path.

**Sources:** [libr/include/r_lib.h:184](), [dist/plugins-cfg/plugins.def.cfg:1]()

## Plugin Metadata and Registration

### Plugin Metadata Structure

All plugin types share a common metadata header via `RPluginMeta`:

```c
typedef struct r_plugin_meta_t {
	char *name;
	char *desc;
	char *author;
	char *version;
	char *license;
	char *contact; // email/mastodon/addr
	char *copyright; // 2024-2025 ..?
	RPluginStatus status;
} RPluginMeta;
```

**Sources:** [libr/include/r_lib.h:52-61]()

### Subsystem-Specific Plugin Structures

Each subsystem defines its own plugin structure that includes `RPluginMeta` and function pointers. For example, `RArchPlugin` provides the interface for architecture-specific operations:

```c
typedef struct r_arch_plugin_t {
	RPluginMeta meta;
	char *arch;
	char *cpus;
	ut32 endian;
	RSysBits bits;
	// ... callbacks ...
	const RArchPluginDecodeCallback decode;
	const RArchPluginEncodeCallback encode;
} RArchPlugin;
```

**Sources:** [libr/include/r_arch.h:158-179]()

## ABI Versioning

RLib enforces ABI compatibility to prevent crashes from loading incompatible plugins.

### ABI Version Check

```c
#define R2_ABIVERSION 124
#define R2_ABIVERSION_STRING STRINGIFY(R2_ABIVERSION)
```

Plugins must export an `RLibStruct` where `abiversion` matches the core's version. This is validated in `r_lib_validate_plugin`. During startup, radare2 also verifies that all linked libraries match the core's ABI version [libr/main/radare2.c:84-116]().

**Sources:** [libr/include/r_lib.h:26-27](), [libr/include/r_lib.h:185](), [libr/main/radare2.c:87]()

## Plugin Discovery and Loading

### Directory Scanning

RLib can scan directories for plugins at runtime using `r_lib_opendir` [libr/include/r_lib.h:183](). The core orchestrator uses `r_core_loadlibs` to populate the plugin lists from standard locations [libr/main/radare2.c:195]().

**Sources:** [libr/include/r_lib.h:183](), [libr/main/radare2.c:195]()

### Standard Plugin Paths

The system searches for plugins in paths defined by `RLibLoadMask`:
- `R_LIB_LOAD_ENV`: Path from `R2_LIBR_PLUGINS` environment variable [libr/include/r_lib.h:29]()
- `R_LIB_LOAD_HOME`: User-specific home directory (~/.local/share/radare2/plugins)
- `R_LIB_LOAD_SYSTEM`: System-wide installation directory

**Sources:** [libr/include/r_lib.h:161-168](), [libr/include/r_lib.h:193-194]()

## RLibStore: Plugin Storage Management

`RLibStore` is a higher-level abstraction used by subsystems (like `RAnal` and `RArch`) to manage their internal lists of plugins, including static and dynamic ones.

Title: RLibStore Management
```mermaid
graph TD
    Store["RLibStore"]
    Store -->|"plugins"| PList["RList (Plugins)"]
    Store -->|"static_plugins"| SArray["Static Plugin Array"]
    Store -->|"load()"| LoadCB["RLibStoreLoadCallback"]
    
    Store -.->|"r_libstore_load()"| Trigger["Initialize/Load Plugins"]
```

**Sources:** [libr/include/r_lib.h:146-158](), [libr/include/r_lib.h:208]()

## Summary of Key APIs

### Core RLib APIs

| Function | Purpose |
|----------|---------|
| `r_lib_new` | Create new RLib instance |
| `r_lib_free` | Free RLib and all plugins |
| `r_lib_add_handler` | Register subsystem handler |
| `r_lib_open` | Load dynamic plugin from file |
| `r_lib_open_ptr` | Register static or manual plugin |
| `r_lib_opendir` | Load all plugins in directory |
| `r_lib_validate_plugin` | Check version/ABI compatibility |

**Sources:** [libr/include/r_lib.h:178-185]()

### Dynamic Library Wrappers

| Function | Purpose |
|----------|---------|
| `r_lib_dl_open` | Platform-independent `dlopen` |
| `r_lib_dl_sym` | Platform-independent `dlsym` |
| `r_lib_dl_close` | Platform-independent `dlclose` |

**Sources:** [libr/include/r_lib.h:173-175]()

---

**Sources:** [libr/include/r_lib.h](), [libr/include/r_arch.h](), [libr/main/radare2.c]()

---

# Page: Binary Analysis Pipeline

# Binary Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/Makefile](libr/bin/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/blang.c](libr/bin/blang.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/demangle.c](libr/bin/demangle.c)
- [libr/bin/i/private.h](libr/bin/i/private.h)
- [libr/bin/mangling/cxx.c](libr/bin/mangling/cxx.c)
- [libr/bin/mangling/cxx2/cxx2.c](libr/bin/mangling/cxx2/cxx2.c)
- [libr/bin/mangling/cxx2/cxx2.h](libr/bin/mangling/cxx2/cxx2.h)
- [libr/bin/mangling/cxx2/dlang.c](libr/bin/mangling/cxx2/dlang.c)
- [libr/bin/mangling/cxx2/rust.c](libr/bin/mangling/cxx2/rust.c)
- [libr/bin/meson.build](libr/bin/meson.build)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [man/rabin2.1](man/rabin2.1)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mangling/dlang](test/db/formats/mangling/dlang)
- [test/db/formats/mangling/mangling](test/db/formats/mangling/mangling)
- [test/db/formats/mangling/rust](test/db/formats/mangling/rust)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)

</details>



## Purpose and Scope

The Binary Analysis Pipeline encompasses the complete flow of loading, parsing, and extracting information from binary files in radare2. This document covers the stages from opening a file to populating the internal data model with symbols, sections, imports, and other metadata. The pipeline is the foundation for all binary analysis operations in radare2.

For information about the command-level interaction with binaries, see [Core Framework](#2). For details about specific binary format implementations, see subsections [ELF Format Support](#3.3), [Mach-O and Apple Formats](#3.4), and [Other Binary Formats](#3.5). For the plugin architecture that enables format support, see [Binary Format Plugin Architecture](#3.2).

## Pipeline Architecture Overview

The binary analysis pipeline operates through several interconnected stages, coordinated by the `RBin` subsystem. The pipeline transforms raw file data into a structured `RBinObject` containing parsed metadata, symbols, sections, and other binary information.

**Pipeline Flow Diagram**

```mermaid
graph LR
    subgraph "Input Layer"
        FileInput["File Path"]
        BufferInput["RBuffer"]
        IOInput["RIO Descriptor"]
    end
    
    subgraph "Opening Stage"
        OpenFunc["r_bin_open()"]
        OpenIO["r_bin_open_io()"]
        OpenBuf["r_bin_open_buf()"]
    end
    
    subgraph "Detection Stage"
        XtrCheck["Extractor Check<br/>xtr->check()"]
        BinCheck["Binary Check<br/>plugin->check()"]
        FormatDetect["Format Detection"]
    end
    
    subgraph "Loading Stage"
        FileNew["r_bin_file_new_from_buffer()"]
        PluginLoad["plugin->load()"]
        ObjectCreate["RBinObject Creation"]
    end
    
    subgraph "Parsing Stage"
        HeaderParse["Header Parsing"]
        SectionParse["Section Parsing"]
        SymbolParse["Symbol Parsing"]
        ImportParse["Import Parsing"]
        RelocParse["Relocation Parsing"]
    end
    
    subgraph "Output Layer"
        BinObject["RBinObject<br/>(Populated)"]
        BinFile["RBinFile<br/>(Active)"]
    end
    
    FileInput --> OpenFunc
    IOInput --> OpenIO
    BufferInput --> OpenBuf
    
    OpenFunc --> OpenBuf
    OpenIO --> OpenBuf
    
    OpenBuf --> XtrCheck
    XtrCheck -->|"No Extraction"| BinCheck
    XtrCheck -->|"Extracted"| FileNew
    BinCheck --> FileNew
    
    FileNew --> PluginLoad
    PluginLoad --> ObjectCreate
    
    ObjectCreate --> HeaderParse
    HeaderParse --> SectionParse
    SectionParse --> SymbolParse
    SymbolParse --> ImportParse
    ImportParse --> RelocParse
    
    RelocParse --> BinObject
    BinObject --> BinFile
```

Sources: `r_bin_open` is defined in [libr/bin/bin.c:269-320](), while `RBinFile` management occurs in [libr/bin/bfile.c:784-842](). Context definitions are found in [libr/include/r_bin.h:537-567]().

## Core Data Structures

The pipeline operates on three primary data structures that form a hierarchy:

**Data Structure Hierarchy**

```mermaid
graph TB
    RBin["RBin<br/>Context & Configuration"]
    BinFile["RBinFile<br/>File Handle & Buffer"]
    BinObject["RBinObject<br/>Parsed Metadata"]
    Plugin["RBinPlugin<br/>Format Handler"]
    Buffer["RBuffer<br/>Data Source"]
    
    RBin -->|"binfiles list"| BinFile
    RBin -->|"cur pointer"| BinFile
    RBin -->|"plugins list"| Plugin
    
    BinFile -->|"bo pointer"| BinObject
    BinFile -->|"buf pointer"| Buffer
    BinFile -->|"uses"| Plugin
    
    BinObject -->|"plugin pointer"| Plugin
    BinObject -->|"contains"| Symbols["symbols_vec<br/>RVecRBinSymbol"]
    BinObject -->|"contains"| Imports["imports_vec<br/>RVecRBinImport"]
    BinObject -->|"contains"| Sections["sections_vec<br/>RVecRBinSection"]
    BinObject -->|"contains"| Relocs["relocs<br/>RRBTree"]
    BinObject -->|"contains"| Info["info<br/>RBinInfo"]
```

Sources: [libr/include/r_bin.h:389-429](), [libr/include/r_bin.h:473-504](), [libr/include/r_bin.h:537-567]().

### RBin Structure

`RBin` is the top-level context managing all binary analysis operations. It maintains configuration options, plugin registries, and a list of open binary files.

Key fields:
- `binfiles` (RList): Collection of `RBinFile` instances [libr/include/r_bin.h:541]().
- `cur` (RBinFile*): Currently active binary file [libr/include/r_bin.h:540]().
- `plugins` (RList): Registered binary format plugins [libr/include/r_bin.h:542]().
- `binxtrs` (RList): Extractor plugins for container formats [libr/include/r_bin.h:543]().
- `options` (RBinOptions): Configuration (minstrlen, maxstrlen, etc.) [libr/include/r_bin.h:553]().

Sources: [libr/include/r_bin.h:537-567]().

### RBinFile Structure

`RBinFile` represents an opened binary file with its associated buffer and parsed object. Each file has a unique ID and may contain multiple objects (e.g., from fat binaries).

Key fields:
- `buf` (RBuffer*): Data buffer [libr/include/r_bin.h:482]().
- `bo` (RBinObject*): Main parsed object [libr/include/r_bin.h:486]().
- `sdb` (Sdb*): Metadata storage [libr/include/r_bin.h:490]().

Sources: [libr/include/r_bin.h:473-504]().

### RBinObject Structure

`RBinObject` contains all parsed metadata extracted from the binary, including symbols, imports, sections, relocations, and other information.

Key fields:
- `symbols_vec` (RVecRBinSymbol): Vector of symbols [libr/include/r_bin.h:410]().
- `imports_vec` (RVecRBinImport): Vector of imports [libr/include/r_bin.h:411]().
- `sections_vec` (RVecRBinSection): Vector of sections [libr/include/r_bin.h:412]().
- `info` (RBinInfo*): Binary information (arch, bits, OS, etc.) [libr/include/r_bin.h:392]().
- `bin_obj` (void*): Format-specific internal object [libr/include/r_bin.h:425]().

Sources: [libr/include/r_bin.h:389-429]().

## Pipeline Stages

### Stage 1: File Opening and Buffer Creation

The pipeline begins by creating an `RBuffer` from various input sources. The opening functions establish the data source and prepare it for format detection.

**Opening Entry Points**

```mermaid
graph TD
    UserCode["User Code"]
    
    OpenPath["r_bin_open()<br/>file path"]
    OpenIO["r_bin_open_io()<br/>RIODesc fd"]
    OpenBuf["r_bin_open_buf()<br/>RBuffer"]
    
    CreateBuf["Buffer Creation"]
    SliceOps["Slice Operations<br/>baseaddr, loadaddr"]
    DetectStage["Format Detection"]
    
    UserCode --> OpenPath
    UserCode --> OpenIO
    UserCode --> OpenBuf
    
    OpenPath -->|"open fd"| OpenIO
    OpenIO -->|"r_buf_new_with_io()"| CreateBuf
    OpenBuf --> CreateBuf
    
    CreateBuf --> SliceOps
    SliceOps --> DetectStage
```

The `r_bin_open()` function [libr/bin/bin.c:269-320]() handles file paths by opening them through the I/O layer and delegating to buffer-based loading. The `r_bin_file_options_init()` [libr/bin/bin.c:134-141]() helper sets up the parameters for loading.

Sources: [libr/bin/bin.c:269-320](), [libr/bin/bin.c:134-141]().

### Stage 2: Format Detection

Format detection occurs in two phases: extractor detection for container formats (fat binaries, archives), followed by binary format detection.

The detection process iterates through registered plugins, calling each plugin's `check()` function until one returns true. Extractor plugins (`binxtrs`) are checked first if enabled, allowing formats like FAT Mach-O or DYLD caches to extract individual binaries before format-specific parsing. Static plugins are loaded during initialization [libr/bin/bin.c:29-32]().

Sources: [libr/bin/bin.c:29-32](), [libr/bin/bin.c:41-51]().

### Stage 3: Binary Loading and Parsing

Once the format is detected, the plugin's `load()` function is called to parse the binary structure. This stage creates the `RBinObject` and populates it with format-specific data.

The `load()` function performs format-specific parsing, typically creating an internal representation (e.g., `RBinDexObj` for DEX files) stored in `bo->bin_obj`.

For example:
- **DEX**: `getstr` [libr/bin/p/bin_dex.c:115-156]() retrieves strings using the `RBinDexObj` internal structure.
- **Mach-O**: Internal structures are mapped to the generic `RBinObject`.

Sources: [libr/bin/p/bin_dex.c:115-156](), [libr/include/r_bin.h:636-686]().

### Stage 4: Metadata Extraction

After loading, the pipeline extracts structured metadata through plugin-specific functions. Each extraction function populates a corresponding field in `RBinObject`.

**Metadata Extraction Functions**

```mermaid
graph TD
    BinObject["RBinObject"]
    
    InfoCall["plugin->info(bf)"]
    SymCall["plugin->symbols_vec(bf)"]
    ImpCall["plugin->imports_vec(bf)"]
    SecCall["plugin->sections_vec(bf)"]
    
    InfoData["bo->info<br/>RBinInfo"]
    SymData["bo->symbols_vec<br/>RVecRBinSymbol"]
    ImpData["bo->imports_vec<br/>RVecRBinImport"]
    SecData["bo->sections_vec<br/>RVecRBinSection"]
    
    BinObject --> InfoCall
    BinObject --> SymCall
    BinObject --> ImpCall
    BinObject --> SecCall
    
    InfoCall --> InfoData
    SymCall --> SymData
    ImpCall --> ImpData
    SecCall --> SecData
```

Modern plugins implement the `_vec()` variants (e.g., `symbols_vec()`) which populate the vector fields directly in `RBinObject` for better memory efficiency. Post-processing includes syncing class methods to the main symbol vector [libr/bin/bobj.c:129-160]().

Sources: [libr/include/r_bin.h:636-686](), [libr/bin/bobj.c:129-160]().

### Stage 5: Information Access

The final stage provides access to the parsed information through the RBin API and Core commands.

**Command Mapping**

| Command | Subsystem Call | Purpose |
|---------|----------------|---------|
| `i` | `r_core_bin_info()` | Binary metadata |
| `is` | `r_bin_get_symbols()` | Symbol list |
| `ii` | `r_bin_get_imports()` | Import list |
| `iS` | `r_bin_get_sections()` | Section list |
| `ie` | `r_bin_get_entries()` | Entry points |
| `iz` | `r_bin_get_strings()` | String extraction |

Sources: [libr/core/cmd_info.inc.c:143-160](), [libr/core/cbin.c:116-253]().

## Specialized Pipeline Flows

### Mach-O and Apple Formats
Mach-O parsing involves complex load command processing and Objective-C metadata extraction.
For details, see [Mach-O and Apple Formats](#3.4).

### ELF Format Support
ELF parsing handles section headers, program headers, and dynamic relocations.
For details, see [ELF Format Support](#3.3).

### String Extraction Pipeline
String extraction can operate in two modes:
1. **Plugin mode**: Uses format-specific string sections.
2. **Raw mode**: Scans the entire binary using `string_scan_range()` [libr/bin/bfile.c:116-406]().

The scanner implements automatic encoding detection (ASCII, UTF-8, UTF-16, UTF-32) and supports custom charsets via `RABIN2_CHARSET` [libr/bin/bfile.c:172-202]().

Sources: [libr/bin/bfile.c:116-406](), [libr/bin/bfile.c:172-202]().

## Common Pipeline Operations

### Exporting Info to RCore
The function `r_core_bin_export_info()` [libr/core/cbin.c:116-253]() iterates through the SDB "info" namespace of the current binary file to set flags, types, and print formats within the core environment.

Sources: [libr/core/cbin.c:116-253]().

### Plugin Integration Points
The pipeline relies on the `RBinPlugin` interface [libr/include/r_bin.h:636-686](). Key integration points include:
- `load`: Initial parsing [libr/include/r_bin.h:640]().
- `destroy`: Cleanup [libr/include/r_bin.h:641]().
- `baddr`: Base address calculation [libr/include/r_bin.h:642]().
- `symbols_vec`: Symbol extraction [libr/include/r_bin.h:646]().

Sources: [libr/include/r_bin.h:636-686]().

---

The binary analysis pipeline forms the foundation of radare2's ability to understand diverse binary formats. Its plugin-based architecture and staged extraction model enable support for dozens of file formats while maintaining consistent APIs for accessing binary metadata.

---

# Page: Binary Information System (RBin)

# Binary Information System (RBin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/Makefile](libr/bin/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/blang.c](libr/bin/blang.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/demangle.c](libr/bin/demangle.c)
- [libr/bin/i/private.h](libr/bin/i/private.h)
- [libr/bin/mangling/cxx.c](libr/bin/mangling/cxx.c)
- [libr/bin/mangling/cxx2/cxx2.c](libr/bin/mangling/cxx2/cxx2.c)
- [libr/bin/mangling/cxx2/cxx2.h](libr/bin/mangling/cxx2/cxx2.h)
- [libr/bin/mangling/cxx2/dlang.c](libr/bin/mangling/cxx2/dlang.c)
- [libr/bin/mangling/cxx2/rust.c](libr/bin/mangling/cxx2/rust.c)
- [libr/bin/meson.build](libr/bin/meson.build)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [man/rabin2.1](man/rabin2.1)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mangling/dlang](test/db/formats/mangling/dlang)
- [test/db/formats/mangling/mangling](test/db/formats/mangling/mangling)
- [test/db/formats/mangling/rust](test/db/formats/mangling/rust)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)

</details>



## Purpose and Scope

The Binary Information System (RBin) is radare2's subsystem responsible for parsing binary file formats and managing the parsed metadata. This page focuses on RBin's internal architecture, particularly the `RBinFile`/`RBinObject` data model, caching strategies for performance optimization, and the relationship between binary file descriptors and I/O memory maps.

RBin maintains a separation between file-level concerns (`RBinFile`) and parsed binary objects (`RBinObject`), enabling efficient handling of multiple open files and format-specific parsing through a plugin architecture. Caching mechanisms optimize repeated access to symbols, imports, and strings, while the relationship between `RBinFile` descriptors and `RIO` maps enables virtual address translation.

## Architecture Overview

RBin operates as a three-layer system separating context management, file representation, and parsed metadata:

Title: RBin Three-Layer Architecture
```mermaid
graph TB
    subgraph RBin["RBin Context (r_bin_t)"]
        direction TB
        binfiles["binfiles: RList<RBinFile*>"]
        cur["cur: RBinFile*"]
        ids["ids: RIDStorage*"]
        plugins["plugins: RList<RBinPlugin*>"]
        iob["iob: RIOBind"]
    end
    
    subgraph RBinFile["RBinFile (File Layer)"]
        direction TB
        fd["fd: int"]
        buf["buf: RBuffer*"]
        bo["bo: RBinObject*"]
        xtr_obj["xtr_obj: void*"]
        options["options: RBinFileOptions"]
        sdb["sdb: Sdb*"]
        addrline["addrline: RBinAddrLineStore"]
    end
    
    subgraph RBinObject["RBinObject (Parsed Data)"]
        direction TB
        info["info: RBinInfo*"]
        symbols["symbols_vec: RVecRBinSymbol"]
        imports["imports_vec: RVecRBinImport"]
        sections["sections_vec: RVecRBinSection"]
        relocs["relocs: RRBTree*"]
        plugin["plugin: RBinPlugin*"]
        bin_obj["bin_obj: void*"]
        import_name_ht["import_name_ht: HtPP*"]
        strings_db["strings_db: HtUP*"]
    end
    
    RBin --> binfiles
    RBin --> cur
    RBin --> ids
    RBin --> plugins
    binfiles --> RBinFile
    cur --> RBinFile
    RBinFile --> buf
    RBinFile --> bo
    bo --> RBinObject
    RBinObject --> info
    RBinObject --> symbols
    RBinObject --> bin_obj
```

The architecture enforces separation of concerns:
- **RBin**: Manages multiple open files, plugin registry, and I/O binding [libr/include/r_bin.h:526-556]().
- **RBinFile**: Represents an open file with its buffer, options, and parsed object [libr/include/r_bin.h:465-494]().
- **RBinObject**: Contains parsed metadata with plugin-specific data and caches [libr/include/r_bin.h:387-424]().

Sources: [libr/include/r_bin.h:387-424](), [libr/include/r_bin.h:465-494](), [libr/include/r_bin.h:526-556]()

## RBinFile/RBinObject Data Model

### RBinFile Structure

`RBinFile` represents an open binary file, bridging the raw file descriptor to parsed metadata. It maintains the `fd` for I/O operations and an `RBuffer` for content access [libr/include/r_bin.h:465-494]().

Key roles of `RBinFile`:
1. **File Handle**: Maintains the link to `RIO` via `fd`.
2. **Address Configuration**: Tracks `loadaddr` (physical start) and `baseaddr` (virtual base) for address translation [libr/include/r_bin.h:482-483]().
3. **Object Container**: Links to `bo` for parsed binary metadata [libr/include/r_bin.h:469-469]().

### RBinObject Structure

`RBinObject` contains the parsed binary metadata after successful format detection. It holds pointers to the specific `RBinPlugin` used and the opaque `bin_obj` which contains format-specific structures [libr/include/r_bin.h:387-424]().

Metadata stored includes:
- **Symbols**: Stored in `symbols_vec` (a vector of `RBinSymbol`) [libr/include/r_bin.h:397-397]().
- **Sections**: Vector of `RBinSection` objects [libr/include/r_bin.h:393-393]().
- **Imports**: Vector of `RBinImport` objects [libr/include/r_bin.h:392-392]().
- **Classes**: List of `RBinClass` objects [libr/include/r_bin.h:400-400]().

Sources: [libr/include/r_bin.h:387-424](), [libr/include/r_bin.h:465-494](), [libr/bin/bobj.c:201-240]()

## Caching Strategies

RBin implements caching layers to optimize repeated access to binary metadata, particularly for strings and imports.

### Import and Symbol Caching
Lookups are optimized through hash tables in `RBinObject`:
- `import_name_ht`: Maps import names to `RBinImport` pointers [libr/include/r_bin.h:404-404]().
- `import_addr_ht`: Maps virtual addresses to `RBinImport` pointers [libr/include/r_bin.h:405-405]().
- `symbol_addr_ht`: Maps addresses to `RBinSymbol` pointers [libr/include/r_bin.h:407-407]().

### String Caching
String extraction results are cached in `strings_db` (an `HtUP` mapping address to string metadata) to avoid repeated scanning of binary sections [libr/include/r_bin.h:406-406](). The function `string_scan_range` handles the heavy lifting of scanning buffers for printable sequences [libr/bin/bfile.c:116-279]().

Title: String Extraction and Caching Data Flow
```mermaid
graph TD
    subgraph RCore_Cmd["Core Command (iz)"]
        cmd_iz["bin_strings()"]
    end

    subgraph RBin_API["RBin API"]
        get_strings["r_bin_file_get_strings()"]
        scan_range["string_scan_range()"]
    end

    subgraph RBin_Storage["RBinObject Storage"]
        strings_db["strings_db (HtUP*)"]
        strings_vec["strings (RVecRBinString)"]
    end

    cmd_iz --> get_strings
    get_strings -->|Check Cache| strings_db
    strings_db -->|Miss| scan_range
    scan_range -->|Scan Buffer| RBuffer["RBuffer (File Content)"]
    scan_range -->|Populate| strings_db
    scan_range -->|Populate| strings_vec
```

Sources: [libr/include/r_bin.h:404-406](), [libr/bin/bfile.c:116-279](), [libr/core/cmd_info.inc.c:10-11]()

## Descriptor and Map Relationships

RBin coordinates with the I/O subsystem (`RIO`) to establish the relationship between binary file descriptors and memory maps.

### Virtual Address Translation
The function `rva` (Relative Virtual Address) translates between physical file offsets (`paddr`) and virtual memory addresses (`vaddr`) based on whether virtual addressing is enabled [libr/core/cbin.c:101-106]().

### Address Alignment and Normalization
RBin uses `r_bin_get_vaddr` to compute the final virtual address by applying the base address and section deltas [libr/core/cbin.c:103-103](). During string scanning, `string_set_addrs` is used to calculate both physical and virtual addresses for discovered strings [libr/bin/bfile.c:103-113]().

Title: From Binary Section to I/O Map
```mermaid
graph LR
    subgraph RBin_Plugin["Binary Plugin (e.g. bin_elf.c)"]
        get_segs["plugin->sections()"]
    end

    subgraph RBin_Model["Binary Model"]
        RBSection["RBinSection"]
    end

    subgraph RIO_System["RIO Subsystem"]
        RIOMap["RIOMap"]
        RIODesc["RIODesc (fd)"]
    end

    get_segs --> RBSection
    RBSection -->|vaddr/paddr/size| RIOMap
    RIOMap -->|refers to| RIODesc
```

Sources: [libr/core/cbin.c:101-106](), [libr/bin/bfile.c:103-113](), [libr/include/r_bin.h:340-359]()

## Metadata Extraction and SDB Integration

RBin utilizes SDB (Simple Database) to store and export format-specific information.

### SDB Info Export
The function `r_core_bin_export_info` iterates through an SDB database associated with a binary file to export metadata such as structure formats, offsets, and C-parsed types [libr/core/cbin.c:116-253](). This allows radare2 to automatically apply `pf` (print format) definitions and `td` (type definition) commands based on the binary format [libr/core/cbin.c:157-174]().

### Flag and Symbol Synchronization
RBin synchronizes class methods into the global symbol vector via `sync_class_methods_to_symbols_vec` to ensure that metadata discovered by high-level language parsers (like Objective-C or Java) is available to standard symbol consumers [libr/bin/bobj.c:129-160]().

Title: SDB Metadata Export Flow
```mermaid
graph TD
    subgraph SDB_Storage["SDB (bf->sdb)"]
        info_ns["'info' namespace"]
    end

    subgraph Core_Export["r_core_bin_export_info"]
        foreach["sdb_foreach_list"]
        match_fmt["match .format"]
        match_td["match .cparse"]
    end

    subgraph Target_Subsystems["Subsystem Updates"]
        PrintFmt["sdb_set (core->print->formats)"]
        AnalType["r_anal_save_parsed_type (td)"]
    end

    info_ns --> foreach
    foreach --> match_fmt
    foreach --> match_td
    match_fmt --> PrintFmt
    match_td --> AnalType
```

Sources: [libr/core/cbin.c:116-253](), [libr/bin/bobj.c:129-160]()

## Binary Information Commands

The `i` command family in RCore provides access to RBin information:

| Command | Function | Description |
| :--- | :--- | :--- |
| `i` | `r_core_bin_info` | General binary information [libr/core/cmd_info.inc.c:143-146]() |
| `is` | `bin_symbols` | List symbols from current selected binary [libr/core/cmd_info.inc.c:30-38]() |
| `ii` | `bin_imports` | List/edit imports [libr/core/cmd_info.inc.c:62-73]() |
| `iS` | `bin_sections` | List sections and segments [libr/core/cmd_info.inc.c:110-122]() |
| `iz` | `bin_strings` | List strings in data sections [libr/core/cmd_info.inc.c:81-100]() |
| `ic` | `bin_classes` | Display class information [libr/core/cmd_info.inc.c:40-60]() |
| `id` | `bin_dwarf` | Show DWARF source lines information [libr/core/cmd_info.inc.c:151-151]() |

Sources: [libr/core/cmd_info.inc.c:14-165]()

---

# Page: Binary Format Plugin Architecture

# Binary Format Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/Makefile](libr/anal/Makefile)
- [libr/anal/anplugs.c](libr/anal/anplugs.c)
- [libr/anal/d/meson.build](libr/anal/d/meson.build)
- [libr/anal/d/types-jni.sdb.txt](libr/anal/d/types-jni.sdb.txt)
- [libr/bin/Makefile](libr/bin/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/blang.c](libr/bin/blang.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/d/Makefile](libr/bin/d/Makefile)
- [libr/bin/d/dll/meson.build](libr/bin/d/dll/meson.build)
- [libr/bin/d/meson.build](libr/bin/d/meson.build)
- [libr/bin/d/symclass.sdb.txt](libr/bin/d/symclass.sdb.txt)
- [libr/bin/demangle.c](libr/bin/demangle.c)
- [libr/bin/i/private.h](libr/bin/i/private.h)
- [libr/bin/mangling/cxx.c](libr/bin/mangling/cxx.c)
- [libr/bin/mangling/cxx2/cxx2.c](libr/bin/mangling/cxx2/cxx2.c)
- [libr/bin/mangling/cxx2/cxx2.h](libr/bin/mangling/cxx2/cxx2.h)
- [libr/bin/mangling/cxx2/dlang.c](libr/bin/mangling/cxx2/dlang.c)
- [libr/bin/mangling/cxx2/rust.c](libr/bin/mangling/cxx2/rust.c)
- [libr/bin/meson.build](libr/bin/meson.build)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/fs/d/meson.build](libr/fs/d/meson.build)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [libr/rules.mk](libr/rules.mk)
- [libr/syscall/meson.build](libr/syscall/meson.build)
- [man/rabin2.1](man/rabin2.1)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/jni](test/db/formats/jni)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mangling/dlang](test/db/formats/mangling/dlang)
- [test/db/formats/mangling/mangling](test/db/formats/mangling/mangling)
- [test/db/formats/mangling/rust](test/db/formats/mangling/rust)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)

</details>



## Purpose and Scope

This document describes the plugin architecture used by radare2's `RBin` subsystem to support multiple binary file formats (ELF, PE, Mach-O, DEX, etc.). It covers the plugin interface definitions, format detection mechanisms, loading lifecycle, and the three types of binary plugins: format parsers (`RBinPlugin`), archive extractors (`RBinXtrPlugin`), and binary loaders (`RBinLdrPlugin`).

For the higher-level RBin subsystem integration and data models, see [Binary Information System (RBin)](3.1).

## Plugin System Overview

The `RBin` subsystem uses a modular plugin architecture to support different binary formats. Plugins are organized into three categories, each serving a distinct purpose in the binary loading pipeline. All plugins are managed via `RLibStore` and registered in the `RBin` context.

### System-to-Code Map: RBin Plugin Management
Title: RBin Plugin Management Structures
```mermaid
graph TB
    subgraph "Plugin Types"
        RBinPlugin["RBinPlugin<br/>Format Parsers"]
        RBinXtrPlugin["RBinXtrPlugin<br/>Archive Extractors"]
        RBinLdrPlugin["RBinLdrPlugin<br/>Binary Loaders"]
        RBinDemanglePlugin["RBinDemanglePlugin<br/>Symbol Demanglers"]
    end
    
    subgraph "Core RBin Structures"
        RBin["RBin (libr/include/r_bin.h)"]
        RBinFile["RBinFile (libr/include/r_bin.h)"]
        RBinObject["RBinObject (libr/include/r_bin.h)"]
    end
    
    subgraph "Plugin Registries (libr/bin/bin.c)"
        StaticPlugins["bin_static_plugins[]"]
        XtrStatic["bin_xtr_static_plugins[]"]
        LdrStatic["bin_ldr_static_plugins[]"]
        DemangleStatic["bin_demangle_static_plugins[]"]
    end
    
    RBin --> StaticPlugins
    RBin --> XtrStatic
    RBin --> LdrStatic
    RBin --> DemangleStatic
    
    RBinFile --> RBinPlugin
    RBinFile --> RBinXtrPlugin
    RBinObject --> RBinPlugin
```
Sources: [libr/include/r_bin.h:15-16](), [libr/bin/bin.c:29-32](), [libr/bin/bin.c:41-51]()

## Plugin Types

### RBinPlugin - Format Parsers

`RBinPlugin` is the core plugin type for parsing binary file formats. Each plugin implements callbacks to extract specific information from a binary file.

### System-to-Code Map: RBinPlugin Interface
Title: RBinPlugin Callback Architecture
```mermaid
graph LR
    subgraph "RBinPlugin (libr/include/r_bin.h)"
        Meta["RPluginMeta .name, .desc"]
        Check["check(bf, buf)"]
        Load["load(bf, buf, laddr)"]
        Info["info(bf)"]
        
        subgraph "Vector Callbacks (Preferred)"
            Sections["sections_vec(bf)"]
            Symbols["symbols_vec(bf)"]
            Imports["imports_vec(bf)"]
        end
        
        subgraph "Standard Callbacks"
            Entries["entries(bf)"]
            Relocs["relocs(bf)"]
            Strings["strings(bf)"]
        end
    end
    
    Meta --> Check
    Check --> Load
    Load --> Info
    Info --> Sections
    Info --> Symbols
    Info --> Imports
    Load --> Entries
    Load --> Relocs
```
Sources: [libr/include/r_bin.h:625-676](), [libr/bin/bin.c:54-83]()

| Callback | Requirement | Purpose |
|----------|-------------|---------|
| `check()` | **Required** | Detect if buffer matches this format (magic bytes) [libr/include/r_bin.h:628]() |
| `load()` | **Required** | Parse binary file and populate `RBinObject` [libr/include/r_bin.h:629]() |
| `info()` | **Required** | Return `RBinInfo` with metadata (arch, bits, OS) [libr/include/r_bin.h:633]() |
| `sections_vec()` | Preferred | Extract section definitions into a vector [libr/include/r_bin.h:637]() |
| `symbols_vec()` | Preferred | Extract symbols into a vector [libr/include/r_bin.h:639]() |
| `imports_vec()` | Preferred | Extract external imports into a vector [libr/include/r_bin.h:641]() |
| `get_name()` | Optional | Resolve name for a specific type and index [libr/bin/bin.c:63-72]() |
| `get_offset()` | Optional | Resolve offset for a specific type and index [libr/bin/bin.c:54-61]() |

### RBinXtrPlugin - Archive Extractors

`RBinXtrPlugin` handles archive formats and fat/universal binaries that contain multiple sub-binaries (e.g., FAT Mach-O, dyld cache, or Android asset archives).

*   **check()**: Validates if the buffer is a container format [libr/include/r_bin.h:585]().
*   **extract()**: Extracts a specific sub-binary as `RBinXtrData` [libr/include/r_bin.h:586]().
*   **RBinXtrData**: Contains the extracted `RBuffer`, offset, size, and metadata [libr/bin/bin.c:86-96]().

Sources: [libr/include/r_bin.h:583-600](), [libr/bin/bin.c:86-96]()

### RBinLdrPlugin - Binary Loaders

`RBinLdrPlugin` provides specialized loading functionality for certain binary types that require custom initialization of the `RBin` state beyond simple parsing, often used for platform-specific loading logic (e.g., Linux loader) [libr/include/r_bin.h:602-605]().

## Format Detection and Loading Lifecycle

When a file is opened, radare2 follows a priority-based detection process:

1.  **Static/Dynamic Registration**: Plugins are loaded into the `RBin` context via `bin_load_plugins` [libr/bin/bin.c:41-51]().
2.  **Plugin Probing**: `RBin` iterates through registered plugins, calling their `check()` callback with the initial buffer [libr/include/r_bin.h:628]().
3.  **Object Initialization**: Once a plugin is selected, `r_bin_object_new` (via `load()`) initializes the `RBinObject` and its associated data structures like `symbols_vec`, `sections_vec`, and `imports_vec` [libr/bin/bobj.c:215-217]().
4.  **Information Extraction**: The core analyzes the binary using the plugin's callbacks to populate metadata, strings, and entry points.

### Metadata Extraction (RBinInfo)
The `info()` callback populates an `RBinInfo` structure, which includes:
*   Architecture and Bits (`arch`, `bits`) [libr/include/r_bin.h:345-346]()
*   OS and Subsystem (`os`, `subsystem`) [libr/include/r_bin.h:352, 357]()
*   Binary Type and Class (`type`, `bclass`) [libr/include/r_bin.h:358, 347]()

Sources: [libr/include/r_bin.h:342-365](), [libr/bin/bin.c:157-184]()

## SDB Integration and Information Export

Plugins often store format-specific metadata in SDB namespaces. The `RCore` bin system can export this information to other subsystems.

*   **SDB Foreach**: `r_core_bin_export_info` iterates through the `info` SDB namespace of a binary [libr/core/cbin.c:123-140]().
*   **C-Parsing**: If an SDB key contains `.cparse`, the core uses `r_anal_cparse` to register types derived from the binary format (e.g., header structures) [libr/core/cbin.c:157-174]().
*   **Format Registration**: Keys with `.format` are registered in the print format system (`pf`), allowing radare2 to display structured data [libr/core/cbin.c:182-193]().

Sources: [libr/core/cbin.c:116-253](), [libr/include/r_bin.h:448-450]()

## String Scanning Architecture

While plugins can provide format-specific string extraction via the `strings()` callback, `RBin` also implements a generic `string_scan_range` for raw string detection.

*   **Detection**: Supports ASCII, UTF8, UTF16 (Wide), and UTF32 [libr/bin/bfile.c:152-157]().
*   **Encoding**: Uses `r_utf8_decode` and handles endianness for wide characters [libr/bin/bfile.c:218, 239]().
*   **Filtering**: Can filter strings based on minimum length (`minstr`) and alignment [libr/bin/bfile.c:124-131]().

Sources: [libr/bin/bfile.c:116-206](), [libr/core/cmd_info.inc.c:81-100]()

## Integration with Core Commands

The `RBinPlugin` architecture directly powers the `i` (Information) command family in `RCore`.

| Command | RCore Handler | RBin/Plugin Callback |
|---------|---------------|----------------------|
| `i` | `r_core_bin_export_info` | `info()` [libr/core/cbin.c:116]() |
| `is` | `help_msg_is` | `symbols_vec()` [libr/core/cmd_info.inc.c:30]() |
| `iS` | `help_msg_iS` | `sections_vec()` [libr/core/cmd_info.inc.c:110]() |
| `ii` | `help_msg_ii` | `imports_vec()` [libr/core/cmd_info.inc.c:62]() |
| `iz` | `help_msg_iz` | `strings()` / `string_scan_range()` [libr/core/cmd_info.inc.c:81]() |
| `ic` | `help_msg_ic` | `classes()` [libr/core/cmd_info.inc.c:40]() |

Sources: [libr/core/cmd_info.inc.c:14-143](), [libr/core/cbin.c:108-114]()

---

# Page: ELF Format Support

# ELF Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/sbpf_cs.mk](libr/arch/p/sbpf_cs.mk)
- [libr/bin/d/elf_enums.r2](libr/bin/d/elf_enums.r2)
- [libr/bin/format/elf/elf.c](libr/bin/format/elf/elf.c)
- [libr/bin/format/elf/elf.h](libr/bin/format/elf/elf.h)
- [libr/bin/format/elf/glibc_elf.h](libr/bin/format/elf/glibc_elf.h)
- [libr/bin/p/bin_cgc.c](libr/bin/p/bin_cgc.c)
- [libr/bin/p/bin_elf.c](libr/bin/p/bin_elf.c)
- [libr/bin/p/bin_elf.inc.c](libr/bin/p/bin_elf.inc.c)
- [libr/bin/p/bin_elf64.c](libr/bin/p/bin_elf64.c)
- [libr/core/cio.c](libr/core/cio.c)
- [test/db/cmd/cmd_ie](test/db/cmd/cmd_ie)
- [test/db/formats/elf/main](test/db/formats/elf/main)
- [test/db/formats/elf/mips](test/db/formats/elf/mips)
- [test/db/formats/elf/ppc64v1-etrel](test/db/formats/elf/ppc64v1-etrel)
- [test/db/formats/elf/ppc64v1-opd](test/db/formats/elf/ppc64v1-opd)
- [test/db/formats/elf/ppc64v1-plt](test/db/formats/elf/ppc64v1-plt)
- [test/db/formats/elf/ppc64v1-relocs](test/db/formats/elf/ppc64v1-relocs)
- [test/db/formats/elf/qnx-nx-note](test/db/formats/elf/qnx-nx-note)
- [test/db/formats/elf/relro](test/db/formats/elf/relro)
- [test/db/io/write](test/db/io/write)

</details>



## Purpose and Scope

This document details radare2's implementation of the Executable and Linkable Format (ELF) parser, which handles loading, parsing, and extracting information from ELF binary files. The implementation supports both ELF32 and ELF64 formats across multiple architectures including x86, ARM, MIPS, PowerPC, SPARC, and others.

For information about the binary plugin architecture that ELF support integrates with, see [Binary Format Plugin Architecture](#3.2). For general binary analysis concepts, see [Binary Information System (RBin)](#3.1).

---

## ELF Object Structure

The ELF parser is built around the `ELFOBJ` structure (aliased as `struct Elf_(obj_t)`), which encapsulates all parsed data and state for an ELF file.

### Core Components

```mermaid
graph TB
    subgraph "ELFOBJ Structure (struct Elf_(obj_t))"
        ELFOBJ["ELFOBJ"]
        
        subgraph "Headers"
            EHDR["ehdr (Elf_(Ehdr))"]
            PHDR["phdr[] (Elf_(Phdr)*)"]
            SHDR["shdr[] (Elf_(Shdr)*)"]
        end
        
        subgraph "String Tables"
            STRTAB["strtab (Section strings)"]
            SHSTRTAB["shstrtab (Section header strings)"]
            DYNSTR["dynstr (Dynamic strings)"]
        end
        
        subgraph "Dynamic Info"
            DYNINFO["dyn_info (RBinElfDynamicInfo)"]
            VERINFO["version_info[] (Versioning data)"]
        end
        
        subgraph "Parsed Data Vectors"
            SYMBOLS["g_symbols_vec (RVecRBinElfSymbol)"]
            IMPORTS["g_imports_vec (RVecRBinElfSymbol)"]
            RELOCS["g_relocs (RVecRBinElfReloc)"]
            SECTIONS["g_sections (RVecRBinElfSection)"]
            LIBS["g_libs (RVecRBinElfLib)"]
        end
        
        subgraph "Caches"
            SYMCACHE["symbols_cache (RVecRBinSymbol)"]
            IMPCACHE["imports_cache (RVecRBinImport)"]
            RELCACHE["rel_cache (HtUU*)"]
        end
        
        ELFOBJ --> EHDR
        ELFOBJ --> PHDR
        ELFOBJ --> SHDR
        ELFOBJ --> STRTAB
        ELFOBJ --> SHSTRTAB
        ELFOBJ --> DYNSTR
        ELFOBJ --> DYNINFO
        ELFOBJ --> VERINFO
        ELFOBJ --> SYMBOLS
        ELFOBJ --> IMPORTS
        ELFOBJ --> RELOCS
        ELFOBJ --> SECTIONS
        ELFOBJ --> LIBS
        ELFOBJ --> SYMCACHE
        ELFOBJ --> IMPCACHE
        ELFOBJ --> RELCACHE
    end
```

**Key Data Structures**

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Elf32_Ehdr` / `Elf64_Ehdr` | ELF file header (type, machine, entry point) | [libr/bin/format/elf/glibc_elf.h:69-101]() |
| `Elf_(Phdr)` | Program header (segments, loading info) | [libr/bin/format/elf/elf.h:135]() |
| `Elf_(Shdr)` | Section header (sections, offsets, sizes) | [libr/bin/format/elf/elf.h:137]() |
| `RBinElfDynamicInfo` | Dynamic section entries (DT_* tags) | [libr/bin/format/elf/elf.h:88-120]() |
| `RBinElfSection` | Parsed section metadata | [libr/bin/format/elf/elf.h:43-53]() |
| `RBinElfSymbol` | Parsed symbol information | [libr/bin/format/elf/elf.h:55-67]() |
| `RBinElfReloc` | Parsed relocation entry | [libr/bin/format/elf/elf.h:69-79]() |

Sources: [libr/bin/format/elf/elf.h:133-201](), [libr/bin/format/elf/elf.h:43-79](), [libr/bin/format/elf/elf.h:88-120](), [libr/bin/format/elf/glibc_elf.h:69-101]()

---

## Loading and Initialization

ELF files are loaded through a multi-stage initialization process that parses headers, extracts metadata, and builds internal data structures.

### Initialization Flow

```mermaid
sequenceDiagram
    participant BF as RBinFile
    participant Plugin as bin_elf Plugin (bin_elf.inc.c)
    participant EO as ELFOBJ (elf.c)
    participant Init as Initialization Logic
    
    BF->>Plugin: load(buf, user_baddr)
    Plugin->>EO: Elf_(new_buf)(buf, baddr, verbose)
    
    EO->>Init: init_ehdr()
    Note over Init: Parse ELF header<br/>e_ident, e_type, e_machine
    Init-->>EO: ehdr populated
    
    EO->>Init: read_phdr()
    Note over Init: Parse program headers<br/>PT_LOAD, PT_DYNAMIC, etc.
    Init-->>EO: phdr[] allocated
    
    EO->>Init: read_shdr()
    Note over Init: Parse section headers<br/>sections metadata
    Init-->>EO: shdr[] allocated
    
    EO->>Init: init_strtab()
    Note over Init: Load string tables<br/>section names
    Init-->>EO: shstrtab loaded
    
    EO->>Init: init_dynamic_section()
    Note over Init: Parse PT_DYNAMIC<br/>DT_* entries
    Init-->>EO: dyn_info populated
    
    EO-->>Plugin: ELFOBJ initialized
    Plugin-->>BF: bo->bin_obj = ELFOBJ
```

**Initialization Functions**

The initialization sequence follows a strict order to handle dependencies between sections:

1. **`init_ehdr()`** - Reads and validates the ELF header magic, class, endianness, and basic metadata. [libr/bin/format/elf/elf.c:140-189]()
2. **`read_phdr()`** - Allocates and reads program headers, including a Linux kernel hack for misaligned phdr offsets. [libr/bin/format/elf/elf.c:223-296]()
3. **`load` (Plugin)** - The entry point for `RBin` to create a new ELF object instance. [libr/bin/p/bin_elf.inc.c:42-52]()

Sources: [libr/bin/format/elf/elf.c:140-189](), [libr/bin/format/elf/elf.c:223-296](), [libr/bin/p/bin_elf.inc.c:42-52]()

---

## Header Parsing

### ELF Header (Ehdr)

The ELF header is parsed by `init_ehdr()` and contains essential file metadata:

- **Magic validation**: Checks for `\177ELF` (`ELFMAG`) or `\177CGC` (`CGCMAG`) variant. [libr/bin/format/elf/elf.c:135-138]()
- **Endianness detection**: Extracts from `e_ident[EI_DATA]` field. [libr/bin/format/elf/elf.c:154]()
- **Architecture and type**: `e_machine` and `e_type` fields. [libr/bin/format/elf/elf.c:166-167]()
- **Entry point**: `e_entry` virtual address. [libr/bin/format/elf/elf.c:170]()
- **Header offsets**: `e_phoff` (program headers), `e_shoff` (section headers). [libr/bin/format/elf/elf.c:171-172]()

Sources: [libr/bin/format/elf/elf.c:140-189]()

### Program Headers (Phdr)

Program headers define segments for loading and execution. The `read_phdr()` function handles:

**Special Linux Kernel Hack**

For x86_64 ELF files larger than 128KB, radare2 implements a workaround for a Linux kernel bug (found in versions between 2005-2022) where `AT_PHDR` is incorrectly calculated relative to the load address of the first `PT_LOAD` segment. [libr/bin/format/elf/elf.c:228-239]()

Sources: [libr/bin/format/elf/elf.c:223-296]()

---

## Dynamic Section Processing

The `PT_DYNAMIC` segment contains crucial linking and runtime information stored as an array of dynamic entries.

### Dynamic Info Structure

The `RBinElfDynamicInfo` structure holds references to major dynamic linking tables. [libr/bin/format/elf/elf.h:88-120]()

| Field | Purpose |
|-----|---------|
| `dt_strtab` | Dynamic string table address |
| `dt_symtab` | Dynamic symbol table address |
| `dt_rel` / `dt_rela` | Relocation table addresses |
| `dt_jmprel` | PLT relocation table (JMPREL) |
| `dt_pltgot` | GOT/PLT address |
| `dt_needed` | Vector of required shared libraries (`DT_NEEDED`) |

Sources: [libr/bin/format/elf/elf.h:88-120]()

---

## Symbol and Import Extraction

Symbol extraction processes both static (`.symtab`) and dynamic (`.dynsym`) symbol tables.

### Symbol Processing Pipeline

Symbols are classified as imports or exports based on the section index (`SHN_UNDEF` indicates an import) and binding types.

```mermaid
graph TB
    subgraph "Symbol Loading Flow"
        Load["Elf_(load_symbols)"]
        FindSym["Find .symtab/.dynsym<br/>sections"]
        ParseSym["Parse symbol entries"]
        Classify["Classify:<br/>IMPORT vs SYMBOL"]
        Cache["Cache to g_symbols_vec<br/>g_imports_vec"]
        Convert["symbols_vec() / imports_vec()"]
        Transfer["Transfer to RBinFile->bo"]
        
        Load --> FindSym
        FindSym --> ParseSym
        ParseSym --> Classify
        Classify --> Cache
        Cache --> Convert
        Convert --> Transfer
    end
```

The `symbols_vec` function in the plugin interface converts cached ELF symbols to `RBinSymbol` structures for the core framework. [libr/bin/p/bin_elf.inc.c:96-116]()

Sources: [libr/bin/p/bin_elf.inc.c:96-116](), [libr/bin/p/bin_elf.inc.c:227-270]()

---

## Relocation Processing

Relocation handling is architecture-specific and manages how addresses are patched at load time.

### Relocation Application

When `bin.relocs.apply=true`, radare2 applies relocations by calculating the target address and writing the result to the buffer. 

The `process_constructors` function specifically handles initialization and termination arrays (`.init_array`, `.fini_array`, `.preinit_array`) by extracting function pointers and creating entry points. [libr/bin/p/bin_elf.inc.c:147-212]()

Sources: [libr/bin/p/bin_elf.inc.c:147-212]()

---

## Architecture-Specific Handling

### ARM/Thumb Support

ARM binaries require special handling for Thumb mode:

- **Entry point adjustment**: If `bits == 16` and the address is odd, the address is decremented for alignment. [libr/bin/p/bin_elf.inc.c:138-143]()
- **Symbol addresses**: Odd addresses in ARM binaries indicate Thumb functions and are realigned. [libr/bin/p/bin_elf.inc.c:85-91]()

### MIPS and Other Offsets

Specific architectures define PLT offsets for resolution:

| Architecture | PLT Offset | PLT Entry Size |
|--------------|------------|----------------|
| MIPS | `0x20` | - |
| RISC-V | `0x20` | `0x10` |
| LoongArch | `0x20` | `0x10` |
| x86 | - | `0x10` |

Sources: [libr/bin/format/elf/elf.c:14-21](), [libr/bin/p/bin_elf.inc.c:138-143]()

### Architecture Detection

The parser identifies specific ABI variants such as MIPS O32, N32, and MicroMIPS using the `e_flags` field in the ELF header. [libr/bin/format/elf/elf.c:76-107]()

---

## Plugin Registration

The ELF parser is exposed through multiple plugin variants (ELF32, ELF64, CGC) using a shared implementation.

### Plugin Architecture

```mermaid
graph LR
    subgraph "ELF Plugins"
        ELF32["r_bin_plugin_elf (bin_elf.c)"]
        ELF64["r_bin_plugin_elf64 (bin_elf64.c)"]
    end
    
    subgraph "Shared Implementation"
        IncC["bin_elf.inc.c<br/>Common plugin code"]
        ElfC["elf.c<br/>Format parser"]
    end
    
    ELF32 --> IncC
    ELF64 --> IncC
    IncC --> ElfC
```

**Compile-Time Macros**

The same source code is compiled with different configurations:
- `R_BIN_ELF64=0` for 32-bit ELF. [libr/bin/p/bin_elf.c:1-169]()
- `R_BIN_ELF64=1` for 64-bit ELF. [libr/bin/p/bin_elf64.c:1-160]()

Sources: [libr/bin/p/bin_elf.c:1-169](), [libr/bin/p/bin_elf64.c:1-160]()

---

## Key Data Structures

### RBinElfSection

```c
typedef struct r_bin_elf_section_t {
    ut64 offset;
    ut64 rva;
    ut64 size;
    ut64 align;
    ut32 flags;
    ut32 link;
    ut32 info;
    char name[ELF_STRING_LENGTH];
    int type;
} RBinElfSection;
```

Sources: [libr/bin/format/elf/elf.h:43-53]()

### RBinElfSymbol

```c
typedef struct r_bin_elf_symbol_t {
    ut64 offset;
    ut64 size;
    ut32 ordinal;
    const char *bind;
    const char *type;
    char name[ELF_STRING_LENGTH];
    char libname[ELF_STRING_LENGTH];
    bool in_shdr;
    bool is_sht_null;
    bool is_vaddr;
    bool is_imported;
} RBinElfSymbol;
```

Sources: [libr/bin/format/elf/elf.h:55-67]()

---

# Page: Mach-O and Apple Formats

# Mach-O and Apple Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binr/r2r/Makefile](binr/r2r/Makefile)
- [libr/bin/format/mach0/dsc.c](libr/bin/format/mach0/dsc.c)
- [libr/bin/format/mach0/dyldcache.c](libr/bin/format/mach0/dyldcache.c)
- [libr/bin/format/mach0/fatmach0.c](libr/bin/format/mach0/fatmach0.c)
- [libr/bin/format/mach0/fatmach0.h](libr/bin/format/mach0/fatmach0.h)
- [libr/bin/format/mach0/mach0.c](libr/bin/format/mach0/mach0.c)
- [libr/bin/format/mach0/mach0.h](libr/bin/format/mach0/mach0.h)
- [libr/bin/format/mach0/mach0_defines.h](libr/bin/format/mach0/mach0_defines.h)
- [libr/bin/format/mach0/mach0_specs.h](libr/bin/format/mach0/mach0_specs.h)
- [libr/bin/format/objc/mach0_classes.c](libr/bin/format/objc/mach0_classes.c)
- [libr/bin/format/xnu/r_cf_dict.c](libr/bin/format/xnu/r_cf_dict.c)
- [libr/bin/format/xnu/r_cf_dict.h](libr/bin/format/xnu/r_cf_dict.h)
- [libr/bin/mangling/swift-sd.c](libr/bin/mangling/swift-sd.c)
- [libr/bin/p/bin_dyldcache.c](libr/bin/p/bin_dyldcache.c)
- [libr/bin/p/bin_mach0.c](libr/bin/p/bin_mach0.c)
- [libr/bin/p/bin_mach064.c](libr/bin/p/bin_mach064.c)
- [libr/bin/p/bin_xnu_kernelcache.c](libr/bin/p/bin_xnu_kernelcache.c)
- [libr/bin/p/bin_xtr_dyldcache.c](libr/bin/p/bin_xtr_dyldcache.c)
- [libr/bin/p/bin_xtr_xalz.c](libr/bin/p/bin_xtr_xalz.c)
- [libr/bin/p/xtr_xalz.mk](libr/bin/p/xtr_xalz.mk)
- [libr/config.mk.tail](libr/config.mk.tail)
- [libr/fs/p/apfs.mk](libr/fs/p/apfs.mk)
- [libr/fs/p/fs_apfs.c](libr/fs/p/fs_apfs.c)
- [libr/fs/p/fs_apfs.h](libr/fs/p/fs_apfs.h)
- [libr/include/r_hash.h](libr/include/r_hash.h)
- [libr/io/p/io_dsc.c](libr/io/p/io_dsc.c)
- [libr/main/rafs2.c](libr/main/rafs2.c)
- [libr/muta/p/muta_cps2.c](libr/muta/p/muta_cps2.c)
- [libr/util/deps.mk](libr/util/deps.mk)
- [sys/cross.sh](sys/cross.sh)
- [sys/mipsbe.sh](sys/mipsbe.sh)
- [test/db/cmd/classes](test/db/cmd/classes)
- [test/db/cmd/cmd_fs_apfs](test/db/cmd/cmd_fs_apfs)
- [test/db/formats/mach0/fatmach0](test/db/formats/mach0/fatmach0)
- [test/db/formats/mach0/objc](test/db/formats/mach0/objc)
- [test/db/formats/mach0/swift](test/db/formats/mach0/swift)
- [test/db/formats/mangling/swift](test/db/formats/mangling/swift)
- [test/db/io/http](test/db/io/http)

</details>



This document covers radare2's implementation for parsing and analyzing Mach-O binaries, including Objective-C metadata extraction, Swift metadata, dyld shared cache processing, and XNU kernel cache support. Mach-O is the native executable format for macOS, iOS, and other Apple platforms.

## Mach-O File Structure and Parsing

The Mach-O parser is implemented in `libr/bin/format/mach0/` and exposed through the `bin_mach0` and `bin_mach064` plugins. The core parsing logic handles both 32-bit and 64-bit variants through conditional compilation using the `R_BIN_MACH064` macro.

### Core Data Structures

The main Mach-O object is represented by `struct MACH0_(obj_t)`, which contains parsed headers, segments, sections, symbol tables, and caching structures.

**Mach-O Object Architecture**
```mermaid
graph TB
    subgraph "struct MACH0_(obj_t)"
        hdr["hdr: mach_header<br/>Magic, CPU type, file type"]
        segs["segs: segment_command[]<br/>Segment information"]
        sects["sects: section[]<br/>Section information"]
        symtab["symtab: nlist[]<br/>Symbol table"]
        dysymtab["dysymtab: dysymtab_command<br/>Dynamic symbol table"]
        dyld_info["dyld_info: dyld_info_command<br/>Binding and export info"]
        chained["chained_starts[]<br/>Modern fixup chains"]
    end
    
    subgraph "Caching and State"
        cache_buf["cache_buf: RBuffer<br/>File buffer"]
        sections_cache["sections_cache: RVecSection<br/>Parsed sections"]
        symbols_vec["symbols_vec: RVecRBinSymbol<br/>Symbol cache"]
        imports_cache["imports_cache: RVecMach0Import<br/>Import cache"]
        relocs_cache["relocs_cache: RSkipList<br/>Relocations"]
    end
    
    subgraph "Options and Metadata"
        options["options: MACH0_(opts_t)<br/>Parse options"]
        va2pa["va2pa()<br/>Address translation"]
        user["user: void*<br/>User context"]
    end
    
    hdr --> segs
    segs --> sects
    hdr --> symtab
    symtab --> dysymtab
    dyld_info --> chained
```

Sources: [libr/bin/format/mach0/mach0.h:167-251]()

### Parsing Pipeline

The Mach-O parsing pipeline begins with header validation and proceeds through load commands to extract segments, sections, and symbol information. Address translation is handled by `addr_to_offset` and `offset_to_vaddr` which iterate through segments.

**Mach-O Loading Flow**
```mermaid
graph TB
    Start["MACH0_(new_buf)"] --> check_magic["magic_endian()"]
    
    check_magic --> init_hdr["init_hdr()"]
    
    init_hdr --> hdr_fields["Extract:<br/>- cputype<br/>- cpusubtype<br/>- filetype<br/>- ncmds"]
    
    hdr_fields --> load_cmds["Iterate load commands"]
    
    load_cmds --> LC_SEGMENT["LC_SEGMENT/_64<br/>parse_segments()"]
    load_cmds --> LC_SYMTAB["LC_SYMTAB<br/>parse_symtab()"]
    load_cmds --> LC_DYSYMTAB["LC_DYSYMTAB<br/>parse_dysymtab()"]
    load_cmds --> LC_DYLD_INFO["LC_DYLD_INFO"]
    load_cmds --> LC_MAIN["LC_MAIN"]
    load_cmds --> LC_DYLD_CHAINED["LC_DYLD_CHAINED_FIXUPS"]
    
    LC_SEGMENT --> segs_array["segs[] array"]
    segs_array --> sections["sects[] array"]
    
    LC_SYMTAB --> symtab_array["symtab[] array"]
    
    sections --> return_obj["Return MACH0_(obj_t)"]
```

Sources: [libr/bin/format/mach0/mach0.c:147-162](), [libr/bin/format/mach0/mach0.c:176-189](), [libr/bin/format/mach0/mach0.c:191-204]()

### Segment and Section Parsing

The `parse_segments()` function extracts segment information. Each segment contains zero or more sections with additional attributes. Radare2 maps these to `RBinSection` objects. The `sections_vec` function in the plugin interface populates the core's section vector by calling `MACH0_(get_segments_vec)`.

Sources: [libr/bin/p/bin_mach0.c:118-138](), [libr/bin/format/mach0/mach0.c:120-136]()

## Objective-C Metadata Extraction

Radare2 extracts Objective-C runtime metadata from Mach-O binaries, including classes, methods, properties, instance variables (ivars), and protocols. This functionality is implemented in `libr/bin/format/objc/mach0_classes.c`.

### Objective-C Runtime Structures

The Objective-C runtime structures are defined with conditional compilation for 32-bit and 64-bit variants. Data pointers often use `FAST_DATA_MASK` to extract the actual address from tagged pointers.

**Objective-C Metadata Data Model**
```mermaid
graph TB
    subgraph "struct MACH0_(SClass)"
        class_isa["isa: mach0_ut"]
        class_super["superclass: mach0_ut"]
        class_data["data: mach0_ut<br/>→ SClassRoT pointer"]
    end
    
    subgraph "struct MACH0_(SClassRoT)"
        ro_flags["flags: ut32"]
        ro_name["name: mach0_ut<br/>→ class name string"]
        ro_methods["baseMethods: mach0_ut<br/>→ SMethodList"]
        ro_ivars["ivars: mach0_ut<br/>→ SIVarList"]
    end
    
    subgraph "struct MACH0_(SMethodList)"
        ml_entsize["entsize: ut32"]
        ml_count["count: ut32"]
        ml_methods["SMethod entries[]"]
    end
    
    class_data --> ro_name
    class_data --> ro_methods
    class_data --> ro_ivars
    
    ro_methods --> ml_methods
```

Sources: [libr/bin/format/objc/mach0_classes.c:12-22](), [libr/bin/format/objc/mach0_classes.c:122-156]()

### Class Extraction Pipeline

The extraction process begins by locating specific metadata sections like `__objc_classlist` and `__objc_catlist` using `metadata_sections_init`.

| Section | Purpose |
|---------|---------|
| `__objc_classlist` | Array of pointers to all classes defined in the binary |
| `__objc_catlist` | Array of pointers to all categories defined in the binary |
| `__objc_protolist` | Array of pointers to all protocols |
| `__objc_selrefs` | References to selectors |

Sources: [libr/bin/format/objc/mach0_classes.c:107-120]()

### Method List Parsing

The `get_method_list()` function handles both regular and "small" method lists (modern runtime optimization). Small method lists use 32-bit relative offsets instead of absolute pointers.

- `METHOD_LIST_FLAG_IS_SMALL` (0x80000000) indicates the small method format.
- Relative offsets are calculated from the address of the offset field itself.

Sources: [libr/bin/format/objc/mach0_classes.c:18-21](), [libr/bin/format/objc/mach0_classes.c:211-213]()

## Swift Metadata and Demangling

Swift metadata is extracted from sections like `swift5_types` and `swift5_fieldmd`. Radare2 provides a built-in demangler for Swift symbols, though it can also leverage external tools.

### Swift Demangling
The demangler handles Swift's ABI mangling, including standard library abbreviations (e.g., `Sa` for Array, `Si` for Int). It can use three backends:
1. Internal C-based demangler (`swift-sd.c`).
2. System library `libswiftCore` or `libswiftDemangle` via `dlopen`.
3. External `swift-demangle` command-line tool.

Sources: [libr/bin/mangling/swift-sd.c:27-71](), [libr/bin/mangling/swift-sd.c:166-201](), [libr/bin/mangling/swift-sd.c:203-229]()

## dyld Shared Cache

The dyld shared cache bundles system libraries into a single large file. Radare2 supports parsing these caches through the `bin_dyldcache` plugin, which can extract individual dylibs.

### Cache Structure

The cache is managed via `RDyldCache`, which tracks the header, memory maps, and individual binary images.

| Component | Role |
|-----------|------|
| `cache_hdr_t` | Main header containing offsets to images, maps, and local symbols |
| `cache_map_t` | Memory mapping definitions for the cache regions |
| `cache_img_t` | Information about a specific dylib (path, load address) |
| `RDyldLocSym` | Shared symbol table info for all images in the cache |

Sources: [libr/bin/p/bin_dyldcache.c:20-40](), [libr/bin/p/bin_dyldcache.c:42-50]()

### Address Translation and Symbols

The cache uses a unified local symbol table. `symbols_from_locsym` extracts symbols for a specific dylib by indexing into this shared table using the dylib's `nlist_start_index`.

Sources: [libr/bin/p/bin_dyldcache.c:52-69](), [libr/bin/p/bin_dyldcache.c:225-242]()

## XNU Kernel Cache Support

XNU kernel caches bundle the macOS/iOS kernel with kernel extensions (kexts). The `bin_xnu_kernelcache` plugin parses these specialized Mach-O files.

### Kext Discovery

Kexts are identified using several strategies:
1. **Prelink Info**: Parsing the XML plist in `__PRELINK_INFO.__info`.
2. **File Sets**: Modern caches use `LC_FILESET_ENTRY` load commands.
3. **Section Naming**: Identifying sections with names like `com.apple.*` using `KEXT_SHORT_NAME_FROM_SECTION`.

Sources: [libr/bin/p/bin_xnu_kernelcache.c:186-190](), [libr/bin/p/bin_xnu_kernelcache.c:117-136]()

### Pointer Authentication and Rebasing

Kernel caches frequently use Pointer Authentication (PAC) and chained fixups.
- `IS_PTR_AUTH(x)`: Checks if bit 63 is set.
- `IS_PTR_BIND(x)`: Checks if bit 62 is set (indicating a bind rather than a rebase).
- `rebase_buffer()`: Applies fixups to the internal buffer to provide a "clean" view of memory during I/O operations.

Sources: [libr/bin/p/bin_xnu_kernelcache.c:152-153](), [libr/bin/p/bin_xnu_kernelcache.c:181-185]()

### IOKit Class Analysis

The plugin reconstructs IOKit class hierarchies and vtables by scanning for registration patterns and constructor calls.

**IOKit Metadata Representation**
```mermaid
graph LR
    subgraph "RIOKitClass"
        c_name["name: char*"]
        c_meta["meta_va: ut64"]
        c_vt["vt: RIOKitVTables"]
    end
    
    subgraph "RIOKitVTable"
        vt_va["va: ut64"]
        vt_total["slots_total: ut32"]
        vt_own["slots_own: ut32"]
    end
    
    c_vt --> vt_va
```

Sources: [libr/bin/p/bin_xnu_kernelcache.c:98-115](), [libr/bin/p/bin_xnu_kernelcache.c:197-205]()

## Entitlements and Signatures

Radare2 parses the code signature load command (`LC_CODE_SIGNATURE`) to extract entitlements and code directory information.

- `entitlements()`: Extracts the XML plist or DER encoded entitlements from the signature blob.
- `CodeDirectory`: Contains hashes for code pages to ensure integrity.

Sources: [libr/bin/p/bin_mach0.c:38-82](), [libr/bin/format/mach0/mach0.c:63-79]()

## Chained Fixups

Modern Apple binaries use `LC_DYLD_CHAINED_FIXUPS` instead of traditional binding.

1. **Header**: `dyld_chained_fixups_header` points to starts and imports.
2. **Starts**: `dyld_chained_starts_in_image` lists segments with fixups.
3. **Chains**: Fixups are stored as a linked list within the pointers themselves in the data segments.

Sources: [libr/bin/format/mach0/mach0.c:14-17](), [libr/bin/p/bin_mach0.c:94-101]()

---

# Page: Other Binary Formats

# Other Binary Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/cil/plugin.c](libr/arch/p/cil/plugin.c)
- [libr/arch/p/dalvik/plugin.c](libr/arch/p/dalvik/plugin.c)
- [libr/arch/p/java/plugin.c](libr/arch/p/java/plugin.c)
- [libr/arch/p/pyc/opcode.c](libr/arch/p/pyc/opcode.c)
- [libr/arch/p/pyc/opcode_arg_fmt.c](libr/arch/p/pyc/opcode_arg_fmt.c)
- [libr/arch/p/pyc/plugin.c](libr/arch/p/pyc/plugin.c)
- [libr/arch/p/pyc/pyc_dis.c](libr/arch/p/pyc/pyc_dis.c)
- [libr/arch/p/pyc/pyc_dis.h](libr/arch/p/pyc/pyc_dis.h)
- [libr/arch/p/wasm/plugin.c](libr/arch/p/wasm/plugin.c)
- [libr/arch/p/wasm/wasm.c](libr/arch/p/wasm/wasm.c)
- [libr/arch/p/wasm/wasm.h](libr/arch/p/wasm/wasm.h)
- [libr/bin/addrline.c](libr/bin/addrline.c)
- [libr/bin/dwarf.c](libr/bin/dwarf.c)
- [libr/bin/format/bflt/bflt.c](libr/bin/format/bflt/bflt.c)
- [libr/bin/format/bflt/bflt.h](libr/bin/format/bflt/bflt.h)
- [libr/bin/format/coff/coff.c](libr/bin/format/coff/coff.c)
- [libr/bin/format/coff/coff.h](libr/bin/format/coff/coff.h)
- [libr/bin/format/coff/coff_specs.h](libr/bin/format/coff/coff_specs.h)
- [libr/bin/format/coff/xcoff64.c](libr/bin/format/coff/xcoff64.c)
- [libr/bin/format/coff/xcoff64.h](libr/bin/format/coff/xcoff64.h)
- [libr/bin/format/le/le.c](libr/bin/format/le/le.c)
- [libr/bin/format/le/le.h](libr/bin/format/le/le.h)
- [libr/bin/format/le/le_specs.h](libr/bin/format/le/le_specs.h)
- [libr/bin/format/mdmp/mdmp.c](libr/bin/format/mdmp/mdmp.c)
- [libr/bin/format/mdmp/mdmp.h](libr/bin/format/mdmp/mdmp.h)
- [libr/bin/format/mdmp/mdmp_pe.c](libr/bin/format/mdmp/mdmp_pe.c)
- [libr/bin/format/mdmp/mdmp_pe.h](libr/bin/format/mdmp/mdmp_pe.h)
- [libr/bin/format/mz/mz.c](libr/bin/format/mz/mz.c)
- [libr/bin/format/mz/mz.h](libr/bin/format/mz/mz.h)
- [libr/bin/format/mz/mz_specs.h](libr/bin/format/mz/mz_specs.h)
- [libr/bin/format/ne/ne.c](libr/bin/format/ne/ne.c)
- [libr/bin/format/ne/ne.h](libr/bin/format/ne/ne.h)
- [libr/bin/format/p9/p9bin.c](libr/bin/format/p9/p9bin.c)
- [libr/bin/format/p9/p9bin.h](libr/bin/format/p9/p9bin.h)
- [libr/bin/format/pdb/dbi.c](libr/bin/format/pdb/dbi.c)
- [libr/bin/format/pdb/fpo.c](libr/bin/format/pdb/fpo.c)
- [libr/bin/format/pdb/gdata.inc.c](libr/bin/format/pdb/gdata.inc.c)
- [libr/bin/format/pdb/omap.c](libr/bin/format/pdb/omap.c)
- [libr/bin/format/pdb/pdb.c](libr/bin/format/pdb/pdb.c)
- [libr/bin/format/pdb/pdb_downloader.c](libr/bin/format/pdb/pdb_downloader.c)
- [libr/bin/format/pdb/stream_file.c](libr/bin/format/pdb/stream_file.c)
- [libr/bin/format/pdb/stream_file.h](libr/bin/format/pdb/stream_file.h)
- [libr/bin/format/pdb/stream_pe.c](libr/bin/format/pdb/stream_pe.c)
- [libr/bin/format/pdb/tpi.c](libr/bin/format/pdb/tpi.c)
- [libr/bin/format/pdb/types.h](libr/bin/format/pdb/types.h)
- [libr/bin/format/pe/dotnet.c](libr/bin/format/pe/dotnet.c)
- [libr/bin/format/pe/dotnet.h](libr/bin/format/pe/dotnet.h)
- [libr/bin/format/pe/pe.c](libr/bin/format/pe/pe.c)
- [libr/bin/format/pe/pe.h](libr/bin/format/pe/pe.h)
- [libr/bin/format/pe/pe_specs.h](libr/bin/format/pe/pe_specs.h)
- [libr/bin/format/pe/pe_write.c](libr/bin/format/pe/pe_write.c)
- [libr/bin/format/pe/pemixed.c](libr/bin/format/pe/pemixed.c)
- [libr/bin/format/pe/pemixed.h](libr/bin/format/pe/pemixed.h)
- [libr/bin/format/pyc/marshal.c](libr/bin/format/pyc/marshal.c)
- [libr/bin/format/pyc/marshal.h](libr/bin/format/pyc/marshal.h)
- [libr/bin/format/pyc/pyc.c](libr/bin/format/pyc/pyc.c)
- [libr/bin/format/pyc/pyc.h](libr/bin/format/pyc/pyc.h)
- [libr/bin/format/pyc/pyc_magic.h](libr/bin/format/pyc/pyc_magic.h)
- [libr/bin/format/qnx/qnx.h](libr/bin/format/qnx/qnx.h)
- [libr/bin/format/te/te.c](libr/bin/format/te/te.c)
- [libr/bin/format/wasm/wasm.c](libr/bin/format/wasm/wasm.c)
- [libr/bin/format/wasm/wasm.h](libr/bin/format/wasm/wasm.h)
- [libr/bin/p/bin_bflt.c](libr/bin/p/bin_bflt.c)
- [libr/bin/p/bin_coff.c](libr/bin/p/bin_coff.c)
- [libr/bin/p/bin_dol.c](libr/bin/p/bin_dol.c)
- [libr/bin/p/bin_java.c](libr/bin/p/bin_java.c)
- [libr/bin/p/bin_le.c](libr/bin/p/bin_le.c)
- [libr/bin/p/bin_mdmp.c](libr/bin/p/bin_mdmp.c)
- [libr/bin/p/bin_mz.c](libr/bin/p/bin_mz.c)
- [libr/bin/p/bin_ne.c](libr/bin/p/bin_ne.c)
- [libr/bin/p/bin_ninds.c](libr/bin/p/bin_ninds.c)
- [libr/bin/p/bin_nso.c](libr/bin/p/bin_nso.c)
- [libr/bin/p/bin_off.c](libr/bin/p/bin_off.c)
- [libr/bin/p/bin_omf.c](libr/bin/p/bin_omf.c)
- [libr/bin/p/bin_p9.c](libr/bin/p/bin_p9.c)
- [libr/bin/p/bin_pe.c](libr/bin/p/bin_pe.c)
- [libr/bin/p/bin_pe.inc.c](libr/bin/p/bin_pe.inc.c)
- [libr/bin/p/bin_pe64.c](libr/bin/p/bin_pe64.c)
- [libr/bin/p/bin_pef.c](libr/bin/p/bin_pef.c)
- [libr/bin/p/bin_pyc.c](libr/bin/p/bin_pyc.c)
- [libr/bin/p/bin_qnx.c](libr/bin/p/bin_qnx.c)
- [libr/bin/p/bin_rel.c](libr/bin/p/bin_rel.c)
- [libr/bin/p/bin_s390.c](libr/bin/p/bin_s390.c)
- [libr/bin/p/bin_sfc.c](libr/bin/p/bin_sfc.c)
- [libr/bin/p/bin_tic.c](libr/bin/p/bin_tic.c)
- [libr/bin/p/bin_wad.c](libr/bin/p/bin_wad.c)
- [libr/bin/p/bin_wasm.c](libr/bin/p/bin_wasm.c)
- [libr/bin/p/bin_xcoff64.c](libr/bin/p/bin_xcoff64.c)
- [libr/bin/p/bin_xtac.c](libr/bin/p/bin_xtac.c)
- [libr/bin/p/bin_z64.c](libr/bin/p/bin_z64.c)
- [libr/bin/p/p9.mk](libr/bin/p/p9.mk)
- [libr/bin/p/pef.mk](libr/bin/p/pef.mk)
- [libr/include/r_bin_dwarf.h](libr/include/r_bin_dwarf.h)
- [shlr/java/class.c](shlr/java/class.c)
- [shlr/java/class.h](shlr/java/class.h)
- [shlr/java/code.c](shlr/java/code.c)
- [shlr/java/code.h](shlr/java/code.h)
- [test/db/anal/java](test/db/anal/java)
- [test/db/anal/wasm](test/db/anal/wasm)
- [test/db/cmd/cmd_ah](test/db/cmd/cmd_ah)
- [test/db/cmd/cmd_anal_dex_dyncc](test/db/cmd/cmd_anal_dex_dyncc)
- [test/db/cmd/cmd_fnj](test/db/cmd/cmd_fnj)
- [test/db/cmd/cmd_list](test/db/cmd/cmd_list)
- [test/db/cmd/dwarf](test/db/cmd/dwarf)
- [test/db/cmd/feat_astabs](test/db/cmd/feat_astabs)
- [test/db/cmd/tables](test/db/cmd/tables)
- [test/db/formats/coff](test/db/formats/coff)
- [test/db/formats/dex](test/db/formats/dex)
- [test/db/formats/dotnet/hints](test/db/formats/dotnet/hints)
- [test/db/formats/le](test/db/formats/le)
- [test/db/formats/mz/1byte](test/db/formats/mz/1byte)
- [test/db/formats/mz/cblp0](test/db/formats/mz/cblp0)
- [test/db/formats/mz/unzip](test/db/formats/mz/unzip)
- [test/db/formats/pe/tls64](test/db/formats/pe/tls64)
- [test/db/formats/pef](test/db/formats/pef)
- [test/db/formats/pyc](test/db/formats/pyc)
- [test/db/formats/rel](test/db/formats/rel)
- [test/db/formats/web_assembly](test/db/formats/web_assembly)
- [test/db/formats/xcoff](test/db/formats/xcoff)
- [test/db/leak/mdmp](test/db/leak/mdmp)
- [test/unit/test_dwarf.c](test/unit/test_dwarf.c)
- [test/unit/test_dwarf_info.c](test/unit/test_dwarf_info.c)
- [test/unit/test_dwarf_integration.c](test/unit/test_dwarf_integration.c)

</details>



This page documents radare2's support for binary formats beyond ELF and Mach-O, including PE (Windows executables), WASM (WebAssembly), COFF, PDB, and specialized formats like Python bytecode and Java classes. For ELF format details, see [ELF Format Support](#3.3). For Mach-O and Apple formats, see [Mach-O and Apple Formats](#3.4).

## PE Format Support

The PE (Portable Executable) format is the standard for Windows binaries. Radare2 provides extensive support for parsing PE headers, sections, imports, exports, and .NET metadata.

### PE Parsing and MSVC Entrypoint Analysis
Radare2 implements sophisticated heuristics to identify the actual `main` function in PE binaries, particularly for MSVC-compiled code where the entry point is often a runtime library stub.

The function `PE_(check_msvcseh)` in `libr/bin/format/pe/pe.c` [libr/bin/format/pe/pe.c:102-213]() scans for common MSVC startup patterns (SEH initialization, CRT calls) to follow jumps and calls until the user-defined `main` is reached.

```mermaid
graph TD
    subgraph "PE Entrypoint Resolution (pe.c)"
        Entry["PE Entry Point"]
        ReadJump["read_jump()"]
        FollowOff["follow_offset()"]
        Pattern1["Case 1: push ImageBase + call"]
        Pattern2["Case 2: push eax + push [edi] + push [esi]"]
        PatternDebug["MSVC 32bit Debug Pattern"]
        Main["User main() / WinMain()"]
    end

    Entry --> ReadJump
    ReadJump --> FollowOff
    FollowOff --> Pattern1
    FollowOff --> Pattern2
    FollowOff --> PatternDebug
    Pattern1 --> Main
    Pattern2 --> Main
    PatternDebug --> Main
```
Sources: [libr/bin/format/pe/pe.c:74-88](), [libr/bin/format/pe/pe.c:102-213]()

### .NET (CLR) Support
For managed PE files, radare2 parses the Common Language Runtime (CLR) headers. If `pe->clr_hdr->EntryPointToken` is present [libr/bin/p/bin_pe.inc.c:169-195](), the plugin attempts to resolve the .NET entry point via the `DotNetSymbol` table rather than the native machine code entry point.

Sources: [libr/bin/p/bin_pe.inc.c:68-82](), [libr/bin/p/bin_pe.inc.c:169-195]()

## WebAssembly (WASM) Support

The WASM plugin handles the binary encoding of WebAssembly modules, supporting sections for types, imports, functions, memory, and custom name sections.

### WASM Parsing Architecture
WASM parsing relies on consuming LEB128 encoded integers and length-prefixed strings. The implementation uses a series of "consume" functions [libr/bin/format/wasm/wasm.c:14-132]() to advance through the `RBuffer`.

| Section ID | Name | Purpose |
| :--- | :--- | :--- |
| `0x1` | TYPE | Function signatures (args/returns) |
| `0x2` | IMPORT | External dependencies |
| `0x3` | FUNCTION | Maps functions to type indices |
| `0xa` | CODE | Function bodies (bytecode) |
| `0x0` | CUSTOM | Metadata, specifically the "name" section |

Sources: [libr/bin/format/wasm/wasm.c:14-132](), [libr/bin/format/wasm/wasm.c:221-265]()

### Name Unmangling
WASM names are UTF-8, but radare2 encodes them to be compatible with C-like identifiers by replacing non-alphanumeric characters with hex-encoded strings like `_XX_` [libr/bin/format/wasm/wasm.c:177-219]().

Sources: [libr/bin/format/wasm/wasm.c:177-219]()

## Java Class Files

Radare2 supports parsing Java `.class` files, including the constant pool, field/method descriptors, and attributes like `Code` or `StackMapTable`.

### Constant Pool and Symbol Extraction
The Java parser recursively resolves constant pool items to build method signatures and field types. The `r_bin_java_parse_cp_pool` function [shlr/java/class.c:140-140]() populates the object representation.

```mermaid
graph TD
    subgraph "Java Parsing (class.c)"
        ParsePool["r_bin_java_parse_cp_pool"]
        ParseMethods["r_bin_java_parse_methods"]
        Unmangle["r_bin_java_unmangle_method"]
        BN_New["bn_new (RBinName)"]
    end

    ParsePool --> ParseMethods
    ParseMethods --> Unmangle
    Unmangle --> BN_New
```
Sources: [shlr/java/class.c:8-13](), [shlr/java/class.c:104-104](), [shlr/java/class.c:140-143]()

## COFF and XCOFF

Common Object File Format (COFF) and its variants (BigObj, XCOFF) are supported via `bin_coff`.

### Symbol Table Handling
The COFF plugin maps symbols to `RBinSymbol` objects. It distinguishes between static, external, and function symbols based on the `n_sclass` and `n_type` fields [libr/bin/p/bin_coff.c:137-183]().
*   **XCOFF32**: Uses an indirect entry point mechanism. The `__start` symbol in the loader section points to a descriptor in the `.data` section, which contains the actual entry point address [libr/bin/format/coff/coff.c:180-227]().

Sources: [libr/bin/p/bin_coff.c:84-188](), [libr/bin/format/coff/coff.c:90-149](), [libr/bin/format/coff/coff.c:180-227]()

## Python Bytecode (PYC)

The `bin_pyc` plugin parses Python compiled files. It utilizes a "marshal" unmarshaller to reconstruct Python objects from the binary stream.

### Marshal Object Unmarshalling
The core logic resides in `libr/bin/format/pyc/marshal.c`, which recursively parses types:
*   `TYPE_INT`, `TYPE_STRING`, `TYPE_CODE`, `TYPE_NONE` [libr/bin/format/pyc/marshal.c:90-146]().
*   **Interned Strings**: Uses a table to resolve `TYPE_STRINGREF` entries [libr/bin/format/pyc/marshal.c:216-234]().

Sources: [libr/bin/format/pyc/marshal.c:13-88](), [libr/bin/format/pyc/marshal.c:216-234]()

## Legacy Windows Formats (NE/LE)

Radare2 maintains support for 16-bit and early 32-bit Windows/OS2 formats.

*   **NE (New Executable)**: Used in Windows 3.x. The plugin parses the `NE_image_header`, segment table, and resident/non-resident name tables for symbols [libr/bin/format/ne/ne.c:113-132]().
*   **LE (Linear Executable)**: Used in OS/2 and VxD drivers. It features a complex page-based mapping system [libr/bin/format/le/le.c:122-202]().

Sources: [libr/bin/format/ne/ne.c:113-132](), [libr/bin/format/le/le.c:122-202]()

## Summary of Binary Objects

The following diagram illustrates the relationship between format-specific objects and the generic `RBin` interface.

```mermaid
graph LR
    subgraph "Generic RBin Layer"
        RBinFile["RBinFile"]
        RBinObj["RBinObject"]
    end

    subgraph "Format Specific Objects"
        PEObj["RBinPEObj<br/>(pe.c)"]
        WasmObj["RBinWasmObj<br/>(wasm.c)"]
        CoffObj["RBinCoffObj<br/>(coff.c)"]
        LEObj["RBinLEObj<br/>(le.c)"]
        JavaObj["RBinJavaObj<br/>(class.c)"]
    end

    RBinFile --> RBinObj
    RBinObj -- "bin_obj" --> PEObj
    RBinObj -- "bin_obj" --> WasmObj
    RBinObj -- "bin_obj" --> CoffObj
    RBinObj -- "bin_obj" --> LEObj
    RBinObj -- "bin_obj" --> JavaObj
```
Sources: [libr/bin/p/bin_pe.inc.c:84-95](), [libr/bin/p/bin_coff.c:9-12](), [libr/bin/format/le/le.c:73-79](), [shlr/java/class.c:107-109]()

---

# Page: Code Analysis and Understanding

# Code Analysis and Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/anal.c](libr/anal/anal.c)
- [libr/anal/bb.c](libr/anal/bb.c)
- [libr/anal/block.c](libr/anal/block.c)
- [libr/anal/cc.c](libr/anal/cc.c)
- [libr/anal/fcn.c](libr/anal/fcn.c)
- [libr/anal/function.c](libr/anal/function.c)
- [libr/anal/jmptbl.c](libr/anal/jmptbl.c)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/anal/p/anal_autoname.c](libr/anal/p/anal_autoname.c)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/debug/arg.c](libr/debug/arg.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_anal_priv.h](libr/include/r_anal_priv.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/meson.build](libr/meson.build)
- [test/db/anal/autoname](test/db/anal/autoname)
- [test/db/anal/jmptbl](test/db/anal/jmptbl)
- [test/db/anal/mach0](test/db/anal/mach0)
- [test/db/cmd/cmd_arm64_kernelcache](test/db/cmd/cmd_arm64_kernelcache)
- [test/db/cmd/cmd_tcc](test/db/cmd/cmd_tcc)
- [test/unit/test_anal_cc.c](test/unit/test_anal_cc.c)
- [test/unit/test_anal_function.c](test/unit/test_anal_function.c)

</details>



## Purpose and Scope

This document describes radare2's code analysis and understanding systems, which transform raw binary data into structured, semantic information about executable code. The system decodes instructions, identifies functions and control flow, tracks data references, and provides the foundation for all higher-level analysis operations in radare2.

The code analysis system consists of three primary subsystems working together:

- **RAnal** - The analysis engine that manages functions, basic blocks, variables, and cross-references [libr/include/r_anal.h:454-537]().
- **RArch** - The architecture abstraction layer that decodes instructions into semantic operations [libr/include/r_arch.h:109-118]().
- **RAsm** - The assembly/disassembly layer that handles textual instruction representations [libr/include/r_asm.h:65-84]().

This page provides an overview of how these systems integrate. For detailed information about specific subsystems, see:

- [Analysis Engine (RAnal)](#4.1) — Function analysis, basic blocks, variables, and metadata management.
- [Architecture Abstraction (RArch)](#4.2) — Instruction decoding and architecture-specific operations.
- [Assembly and Disassembly (RAsm)](#4.3) — Assembly/disassembly and pseudo-instruction parsing.
- [Function Analysis and Control Flow](#4.4) — Function detection, basic block construction, and control flow graphs [libr/anal/fcn.c:91-100]().
- [ESIL Emulation System](#4.5) — Instruction emulation using the Evaluable Strings Intermediate Language VM [libr/include/r_anal.h:8-8]().
- [Disassembly Rendering](#4.6) — Output formatting and visualization via `RDisasmState`.

Related subsystems documented elsewhere:
- [Binary Information System (RBin)](#3.1) — Extracts metadata before analysis [libr/include/r_anal.h:16-16]().
- [I/O System Architecture (RIO)](#5.1) — Provides data access for analysis via `iob.read_at` [libr/anal/fcn.c:76-76]().
- [Console and Output System (RCons)](#2.4) — Handles output rendering [libr/include/r_anal.h:6-6]().

## System Architecture

The code analysis system is organized in layers, with each layer building on the capabilities of those below it:

**System Architecture Layers**

```mermaid
graph TB
    subgraph "Input Layer"
        RIO["RIO<br/>Data Access"]
        RBin["RBin<br/>Binary Metadata"]
    end
    
    subgraph "Instruction Decoding Layer"
        RArch["RArch<br/>libr/arch/arch.c"]
        ArchSession["RArchSession<br/>Per-architecture state"]
        ArchPlugin["RArchPlugin<br/>x86_cs, arm_cs, etc."]
        
        RArch --> ArchSession
        ArchSession --> ArchPlugin
    end
    
    subgraph "Assembly Layer"
        RAsm["RAsm<br/>libr/asm/asm.c"]
        AsmSession["RAsmPluginSession"]
        ParsePlugin["RAsmPlugin<br/>Pseudo-op parsers"]
        
        RAsm --> AsmSession
        AsmSession --> ParsePlugin
    end
    
    subgraph "Analysis Engine - RAnal"
        AnalCore["RAnal<br/>libr/anal/anal.c"]
        AnalFunc["RAnalFunction<br/>libr/anal/function.c"]
        AnalBlock["RAnalBlock<br/>libr/anal/bb.c"]
        AnalVar["RAnalVar<br/>libr/anal/var.c"]
        AnalXref["Xref System<br/>libr/anal/xrefs.c"]
        
        AnalCore --> AnalFunc
        AnalFunc --> AnalBlock
        AnalFunc --> AnalVar
        AnalCore --> AnalXref
    end
    
    subgraph "High-Level Analysis"
        FcnRecurse["r_anal_fcn_bb<br/>libr/anal/fcn.c"]
        JmpTable["jmptbl.c<br/>Jump Table Detection"]
        TypeInfer["Type Analysis<br/>libr/anal/type.c"]
    end
    
    RIO --> RArch
    RBin --> AnalCore
    
    RArch --> AnalCore
    RAsm --> AnalCore
    
    AnalBlock --> FcnRecurse
    FcnRecurse --> JmpTable
    AnalVar --> TypeInfer
```
Sources: [libr/anal/anal.c:193-214](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:65-84](), [libr/anal/fcn.c:1-25]()

## Core Components

### Three-Layer Analysis Stack

The analysis system uses a three-layer architecture where each layer has a specific responsibility:

**Analysis Stack Components**

```mermaid
graph TB
    subgraph "Layer 3: Semantic Analysis"
        RAnal["RAnal<br/>libr/include/r_anal.h"]
        Functions["RAnalFunction<br/>Functions & BBs"]
        Variables["RAnalTypeVar<br/>Local variables"]
        Meta["RAnalMetaItem<br/>Comments & strings"]
    end
    
    subgraph "Layer 2: Syntax & Assembly"
        RAsm["RAsm<br/>libr/include/r_asm.h"]
        AsmCode["RAsmCode<br/>Assembly text"]
        Parse["RParse<br/>Pseudo-instructions"]
    end
    
    subgraph "Layer 1: Instruction Decoding"
        RArch["RArch<br/>libr/include/r_arch.h"]
        ArchSession["RArchSession<br/>Active decoder"]
        AnalOp["RAnalOp<br/>Semantic operation"]
        ArchValue["RArchValue<br/>Operand values"]
    end
    
    RAnal --> Functions
    RAnal --> Variables
    RAnal --> Meta
    
    RAsm --> AsmCode
    RAsm --> Parse
    
    RArch --> ArchSession
    ArchSession --> AnalOp
    AnalOp --> ArchValue
    
    RAnal -.uses.-> RAsm
    RAnal -.uses.-> RArch
    RAsm -.uses.-> RArch
```
Sources: [libr/include/r_anal.h:104-116](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:24-39]()

### Key Data Structures

The analysis system centers around these primary structures:

| Structure | File | Purpose |
|-----------|------|---------|
| `RAnal` | [libr/include/r_anal.h:193-214]() | Main analysis engine context, holding state for types, functions, and plugins. |
| `RAnalFunction` | [libr/include/r_anal.h:275-285]() | Represents a function, including its signature, basic blocks, and stack size. |
| `RAnalBlock` | [libr/include/r_anal.h:192-192]() | Basic block in the control flow graph (alias for `struct r_anal_bb_t`). |
| `RAnalOp` | [libr/include/r_arch.h:46-46]() | Decoded instruction containing semantic metadata (defined in `r_anal/op.h`). |
| `RAnalTypeVar` | [libr/include/r_anal.h:104-116]() | Function variable representation (name, scope, size, value). |
| `RArch` | [libr/include/r_arch.h:111-119]() | Global architecture context and plugin management. |
| `RArchSession` | [libr/include/r_arch.h:121-131]() | Per-architecture active session, linking a configuration to a specific plugin. |
| `RAsm` | [libr/include/r_asm.h:65-84]() | Context for assembly/disassembly operations and textual parsing. |

Sources: [libr/include/r_anal.h:104-285](), [libr/include/r_arch.h:111-131](), [libr/include/r_asm.h:65-84]()

## Analysis Execution Flow

Analysis is typically triggered by `RCore` (e.g., the `aa` command), which orchestrates the transition from raw binary data to a structured function graph.

1.  **Entry Point Discovery**: `RCore` identifies entry points and symbols via `RBin` [libr/include/r_anal.h:16-16]().
2.  **Recursive Disassembly**: The analysis engine iterates through instructions, often using bounded recursion [libr/anal/fcn.c:28-29]().
3.  **Instruction Decoding**: For each address, bytes are decoded into an `RAnalOp` using the active `RArchSession` [libr/include/r_arch.h:193-193]().
4.  **Block Construction**: Basic blocks are constructed and their stack pointers tracked [libr/anal/fcn.c:91-100]().
5.  **Metadata Extraction**: Jump tables are detected [libr/anal/fcn.c:14-15]() and calling conventions are resolved [libr/anal/fcn.c:104-126]().

**Decoding Logic Example**
The `r_arch_decode` function [libr/include/r_arch.h:193-193]() is the primary entry point for decoding a single instruction. It utilizes the `RArchSession` [libr/include/r_arch.h:200-200]() which holds the specific `RArchPlugin` [libr/include/r_arch.h:158-179]() for the target architecture (e.g., x86, ARM).

## Architecture and Plugin Integration

Radare2 supports a vast array of architectures through its plugin-based design.

- **Architecture Plugins**: Defined by `RArchPlugin` [libr/include/r_arch.h:158-179](), these provide the core `decode` and `encode` logic.
- **Analysis Plugins**: Some specialized analysis tasks are handled by `anal_plugins` like `autoname`, `callargs`, or `a2f` [libr/meson.build:11-11]().
- **Assembly Plugins**: `RAsmPlugin` handles textual filters and pseudo-instruction parsing [libr/include/r_asm.h:99-107]().

**Plugin Selection**
The system selects plugins based on configuration (e.g., `x86_cs`, `arm_cs`, `dalvik`) [libr/meson.build:77-122](). These are statically or dynamically loaded and managed by `RArch` [libr/include/r_arch.h:118-118]() and `RAnal` [libr/anal/anal.c:12-14]().

Sources: [libr/include/r_arch.h:158-179](), [libr/meson.build:1-122](), [libr/anal/anal.c:12-214]()

---

# Page: Analysis Engine (RAnal)

# Analysis Engine (RAnal)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/anal.c](libr/anal/anal.c)
- [libr/anal/bb.c](libr/anal/bb.c)
- [libr/anal/block.c](libr/anal/block.c)
- [libr/anal/cc.c](libr/anal/cc.c)
- [libr/anal/fcn.c](libr/anal/fcn.c)
- [libr/anal/function.c](libr/anal/function.c)
- [libr/anal/jmptbl.c](libr/anal/jmptbl.c)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/anal/op.c](libr/anal/op.c)
- [libr/anal/p/anal_autoname.c](libr/anal/p/anal_autoname.c)
- [libr/anal/xrefs.c](libr/anal/xrefs.c)
- [libr/arch/arch.c](libr/arch/arch.c)
- [libr/arch/arch_session.c](libr/arch/arch_session.c)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/arch/p/dalvik_ns.mk](libr/arch/p/dalvik_ns.mk)
- [libr/arch/p/dalvik_ns/dalvik.c](libr/arch/p/dalvik_ns/dalvik.c)
- [libr/arch/p/dalvik_ns/dalvik.h](libr/arch/p/dalvik_ns/dalvik.h)
- [libr/arch/p/pic/pic_baseline.c](libr/arch/p/pic/pic_baseline.c)
- [libr/arch/p/pic/pic_pic18.c](libr/arch/p/pic/pic_pic18.c)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/debug/arg.c](libr/debug/arg.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_anal_priv.h](libr/include/r_anal_priv.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_vec.h](libr/include/r_vec.h)
- [libr/io/p/io_ar.c](libr/io/p/io_ar.c)
- [libr/meson.build](libr/meson.build)
- [test/db/anal/autoname](test/db/anal/autoname)
- [test/db/anal/jmptbl](test/db/anal/jmptbl)
- [test/db/anal/mach0](test/db/anal/mach0)
- [test/db/cmd/cmd_arm64_kernelcache](test/db/cmd/cmd_arm64_kernelcache)
- [test/db/cmd/cmd_tcc](test/db/cmd/cmd_tcc)
- [test/unit/test_anal_cc.c](test/unit/test_anal_cc.c)
- [test/unit/test_anal_function.c](test/unit/test_anal_function.c)
- [test/unit/test_vec.c](test/unit/test_vec.c)

</details>



## Purpose and Scope

The Analysis Engine (RAnal) is radare2's subsystem responsible for static code analysis and understanding program structure. It identifies functions, constructs control flow graphs, recovers variables, tracks cross-references, and maintains metadata about the analyzed binary. RAnal operates above the architecture abstraction layer (RArch, see [4.2]()) and coordinates with the binary information system (RBin, see [3.1]()) to build a comprehensive understanding of executable code.

RAnal is distinct from:
- **RArch** ([4.2]()) - which handles architecture-specific instruction decoding and register profiles.
- **RAsm** ([4.3]()) - which handles assembly/disassembly text formatting and parsing.
- **RBin** ([3.1]()) - which handles binary format parsing (ELF, PE, Mach-O) and metadata extraction.

Sources: [libr/include/r_anal.h:1-25](), [libr/anal/anal.c:1-8]()

## Core Architecture

### RAnal Structure

The central `RAnal` structure (defined as `struct r_anal_t` in `r_anal.h`) orchestrates all analysis operations and maintains the state of the analyzed binary.

Title: RAnal Architecture and Data Flow
```mermaid
graph TB
    subgraph "RAnal Core - struct r_anal_t"
        RAnal["r_anal_new()"]
        Config["RArchConfig *config"]
        Arch["RArch *arch"]
        Esil["REsil *esil"]
        Reg["RReg *reg"]
        Syscall["RSyscall *syscall"]
    end
    
    subgraph "Function Storage"
        FcnList["RList *fcns"]
        HtAddr["HtUP *ht_addr_fun"]
        HtName["HtPP *ht_name_fun"]
    end
    
    subgraph "Block Storage"
        BBTree["RIntervalTree *bb_tree"]
    end
    
    subgraph "Metadata & Hints"
        Meta["RIntervalTree meta"]
        AddrHints["HtUP *addr_hints"]
    end
    
    subgraph "Type System"
        SdbTypes["Sdb *sdb_types"]
        SdbCC["Sdb *sdb_fcns"]
        SdbClasses["Sdb *sdb_classes"]
    end
    
    subgraph "Bindings"
        IOB["RIOBind iob"]
        FLB["RFlagBind flb"]
        CoreB["RCoreBind coreb"]
    end
    
    RAnal --> Config
    RAnal --> Arch
    RAnal --> Esil
    RAnal --> Reg
    RAnal --> Syscall
    
    RAnal --> FcnList
    RAnal --> HtAddr
    RAnal --> HtName
    
    RAnal --> BBTree
    
    RAnal --> Meta
    RAnal --> AddrHints
    
    RAnal --> SdbTypes
    RAnal --> SdbCC
    RAnal --> SdbClasses
    
    RAnal --> IOB
    RAnal --> FLB
    RAnal --> CoreB
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `config` | `RArchConfig *` | Architecture configuration (arch, bits, endian) [libr/include/r_anal.h:476]() |
| `arch` | `RArch *` | Architecture abstraction layer for decoding [libr/include/r_anal.h:477]() |
| `fcns` | `RList *` | List of all identified functions [libr/include/r_anal.h:522]() |
| `ht_addr_fun` | `HtUP *` | Hash table: address → function [libr/include/r_anal.h:474]() |
| `ht_name_fun` | `HtPP *` | Hash table: name → function [libr/include/r_anal.h:475]() |
| `bb_tree` | `RIntervalTree *` | Interval tree of all basic blocks [libr/include/r_anal.h:472]() |
| `meta` | `RIntervalTree` | Interval tree storing metadata items [libr/include/r_anal.h:501]() |
| `esil` | `REsil *` | ESIL emulation engine for data flow analysis [libr/include/r_anal.h:510]() |
| `sdb_types` | `Sdb *` | Type database namespace [libr/include/r_anal.h:503]() |

Sources: [libr/include/r_anal.h:454-537](), [libr/anal/anal.c:193-240]()

### Analysis Options

The `RAnalOptions` structure (embedded in `RAnal` as `opt`) controls analysis behavior:

| Option | Type | Purpose |
|--------|------|---------|
| `depth` | `int` | Maximum recursion depth for analysis [libr/include/r_anal.h:383]() |
| `vars` | `bool` | Enable variable analysis [libr/include/r_anal.h:387]() |
| `nonull` | `int` | Threshold for invalid code detection (consecutive 0x00/0xff) [libr/anal/anal.c:65]() |
| `nopskip` | `bool` | Skip NOP instructions during analysis [libr/anal/anal.c:210]() |
| `vars_maxbbsize` | `int` | Max block size for variable recovery [libr/anal/anal.c:212]() |

Sources: [libr/include/r_anal.h:382-426](), [libr/anal/anal.c:193-220]()

## Function Analysis

### RAnalFunction Structure

Functions are represented by `RAnalFunction` (defined as `struct r_anal_function_t`), which encapsulates the control flow, variables, and metadata of a code routine.

Title: RAnalFunction Code Entity Mapping
```mermaid
graph TB
    subgraph "Code Entity Space"
        F["RAnalFunction"]
        B["RAnalBlock"]
        V["RAnalVar"]
    end

    subgraph "Implementation Details"
        F_addr["addr: ut64"]
        F_bbs["bbs: RList*"]
        F_vars["vars: RVecAnalVarPtr"]
        B_jump["jump: ut64"]
        B_fail["fail: ut64"]
        V_delta["delta: int"]
    end

    F -- "contains" --> B
    F -- "defines" --> V
    F --> F_addr
    F --> F_bbs
    F --> F_vars
    B --> B_jump
    B --> B_fail
    V --> V_delta
```

**Function Types** (from `R_ANAL_FCN_TYPE_*` enum):

| Type | Value | Description |
|------|-------|-------------|
| `R_ANAL_FCN_TYPE_FCN` | 1 << 0 | Regular function [libr/include/r_anal.h:183]() |
| `R_ANAL_FCN_TYPE_LOC` | 1 << 1 | Local label/location [libr/include/r_anal.h:184]() |
| `R_ANAL_FCN_TYPE_SYM` | 1 << 2 | Function from symbol [libr/include/r_anal.h:185]() |
| `R_ANAL_FCN_TYPE_IMP` | 1 << 3 | Imported function [libr/include/r_anal.h:186]() |

Sources: [libr/include/r_anal.h:181-190](), [libr/anal/fcn.c:35-46]()

### Analysis Logic and Calling Conventions

The function analysis logic in `libr/anal/fcn.c` handles recursive descent and calling convention resolution.

- **Calling Convention (CC)**: `r_anal_function_cc` resolves the concrete CC for a function, often querying the binary plugin if the CC is set to "dyncc". [libr/anal/fcn.c:104-126]()
- **Stack Analysis**: `r_anal_call_stack_pop` calculates how many bytes are popped from the stack after a call, based on the CC and function signature. [libr/anal/fcn.c:197-216]()
- **Recursive Limits**: Analysis is bounded by `R_ANAL_FCN_RECURSE_STACK_LIMIT` to avoid stack exhaustion. [libr/anal/fcn.c:29]()

Sources: [libr/anal/fcn.c:1-226](), [libr/anal/jmptbl.c:1-50]()

## Basic Block Management

### RAnalBlock Structure

Basic blocks (`RAnalBlock`, aliased from `struct r_anal_bb_t`) are the atomic units of the Control Flow Graph (CFG).

| Field | Type | Description |
|-------|------|-------------|
| `addr` | `ut64` | Start address of the block [libr/include/r_anal.h:649]() |
| `size` | `ut64` | Size in bytes [libr/include/r_anal.h:650]() |
| `jump` | `ut64` | Target address of a branch (e.g. `JMP`, `CALL`) [libr/include/r_anal.h:651]() |
| `fail` | `ut64` | Target address if conditional branch is not taken [libr/include/r_anal.h:652]() |
| `ninstr` | `int` | Number of instructions in the block [libr/include/r_anal.h:661]() |
| `fcns` | `RList *` | List of parent functions [libr/include/r_anal.h:679]() |

Sources: [libr/include/r_anal.h:646-682](), [libr/anal/bb.c:1-100]()

## Variable and Type System

### RAnalVar and RAnalType

RAnal tracks local variables, arguments, and complex types.

- **Variables**: `RAnalVar` structures store the name, scope, and storage location (register, stack, or memory). [libr/include/r_anal.h:104-116]()
- **Base Types**: Managed via `RAnalBaseType`, which represents structs, unions, or enums using a vector of members. [libr/include/r_anal.h:244-254]()
- **Composite Layouts**: Structs and unions share a composite layout defined by `RVecAnalTypeMember`. [libr/include/r_anal.h:236-238]()

Title: Type System Code Entities
```mermaid
graph LR
    subgraph "Natural Language"
        Struct["Structure"]
        Enum["Enumeration"]
        Member["Member"]
    end

    subgraph "Code Entity Space"
        T_Struct["RAnalBaseTypeStruct"]
        T_Enum["RAnalBaseTypeEnum"]
        T_Member["RAnalTypeMember"]
    end

    Struct -- "implements" --> T_Struct
    Enum -- "implements" --> T_Enum
    Member -- "implements" --> T_Member
```

Sources: [libr/include/r_anal.h:205-266](), [libr/anal/var.c:1-50]()

## Metadata and Cross-References

### Metadata Management

RAnal uses an `RIntervalTree` to store metadata (`RAnalMetaItem`) such as comments, data formats, and string markers.

- **Meta Items**: Stored in `anal->meta` tree for efficient address-range lookups. [libr/include/r_anal.h:501]()
- **Spaces**: Metadata and signatures are organized into namespaces (Spaces) to allow multiple analysis layers. [libr/anal/anal.c:84-118]()

### Cross-Reference (XRef) Tracking

Cross-references link code or data source addresses to their targets.

- **Reference Types**: `R_ANAL_REF_TYPE_CODE`, `R_ANAL_REF_TYPE_DATA`, `R_ANAL_REF_TYPE_CALL`, etc. [libr/include/r_anal.h:691-696]()
- **Tracking**: Managed via `libr/anal/xrefs.c`, providing the ability to list references to/from specific addresses.

Sources: [libr/include/r_anal.h:684-718](), [libr/anal/meta.c:1-80](), [libr/anal/xrefs.c:1-42]()

## Instruction Analysis (RAnalOp)

The `r_anal_op()` function is the primary entry point for analyzing a single instruction. It bridges `RAnal` with the underlying `RArch` session.

- **Masking**: `RAnalOpMask` (e.g., `R_ARCH_OP_MASK_ESIL`, `R_ARCH_OP_MASK_VAL`) controls the depth of analysis. [libr/include/r_arch.h:100-109]()
- **Lifecycle**:
    1. `r_anal_op_init(op)` initializes the structure. [libr/anal/op.c:127]()
    2. Architecture bits are adjusted via `anal->coreb.archBits` if available. [libr/anal/op.c:136-138]()
    3. `r_arch_session_decode()` is called to populate the `RAnalOp`. [libr/anal/op.c:162]()
    4. Hints are applied via `r_anal_op_hint()`. [libr/anal/op.c:203]()

Sources: [libr/anal/op.c:125-218](), [libr/include/r_arch.h:111-131]()

---

# Page: Architecture Abstraction (RArch)

# Architecture Abstraction (RArch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binr/r2pm/r2pm.c](binr/r2pm/r2pm.c)
- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [doc/capstone.md](doc/capstone.md)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/anal/op.c](libr/anal/op.c)
- [libr/anal/tid.c](libr/anal/tid.c)
- [libr/arch/arch.c](libr/arch/arch.c)
- [libr/arch/arch_session.c](libr/arch/arch_session.c)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/arch/p/8051/plugin.c](libr/arch/p/8051/plugin.c)
- [libr/arch/p/alpha/plugin.c](libr/arch/p/alpha/plugin.c)
- [libr/arch/p/amd29k/plugin.c](libr/arch/p/amd29k/plugin.c)
- [libr/arch/p/arm/armass.c](libr/arch/p/arm/armass.c)
- [libr/arch/p/arm/armass64.c](libr/arch/p/arm/armass64.c)
- [libr/arch/p/arm/cs_version.h](libr/arch/p/arm/cs_version.h)
- [libr/arch/p/arm/plugin_cs.c](libr/arch/p/arm/plugin_cs.c)
- [libr/arch/p/avr/plugin.c](libr/arch/p/avr/plugin.c)
- [libr/arch/p/bpf/bpfasm.inc.c](libr/arch/p/bpf/bpfasm.inc.c)
- [libr/arch/p/bpf/plugin.c](libr/arch/p/bpf/plugin.c)
- [libr/arch/p/bpf_cs/plugin.c](libr/arch/p/bpf_cs/plugin.c)
- [libr/arch/p/ebc/plugin.c](libr/arch/p/ebc/plugin.c)
- [libr/arch/p/evm/plugin.c](libr/arch/p/evm/plugin.c)
- [libr/arch/p/gb/plugin.c](libr/arch/p/gb/plugin.c)
- [libr/arch/p/lh5801/plugin.c](libr/arch/p/lh5801/plugin.c)
- [libr/arch/p/loongarch/plugin.c](libr/arch/p/loongarch/plugin.c)
- [libr/arch/p/lua/lua53.c](libr/arch/p/lua/lua53.c)
- [libr/arch/p/lua/plugin.c](libr/arch/p/lua/plugin.c)
- [libr/arch/p/m680x_cs/plugin.c](libr/arch/p/m680x_cs/plugin.c)
- [libr/arch/p/m68k_cs/plugin.c](libr/arch/p/m68k_cs/plugin.c)
- [libr/arch/p/nds32.mk](libr/arch/p/nds32.mk)
- [libr/arch/p/nds32/nds32-asm.h](libr/arch/p/nds32/nds32-asm.h)
- [libr/arch/p/nds32/nds32-dis.h](libr/arch/p/nds32/nds32-dis.h)
- [libr/arch/p/nds32/nds32-opc.h](libr/arch/p/nds32/nds32-opc.h)
- [libr/arch/p/nds32/nds32.h](libr/arch/p/nds32/nds32.h)
- [libr/arch/p/nds32/plugin.c](libr/arch/p/nds32/plugin.c)
- [libr/arch/p/nds32/pseudo.c](libr/arch/p/nds32/pseudo.c)
- [libr/arch/p/or1k/plugin.c](libr/arch/p/or1k/plugin.c)
- [libr/arch/p/pickle/dis_helper.inc](libr/arch/p/pickle/dis_helper.inc)
- [libr/arch/p/pickle/plugin.c](libr/arch/p/pickle/plugin.c)
- [libr/arch/p/pickle/pseudo.c](libr/arch/p/pickle/pseudo.c)
- [libr/arch/p/ppc_cs/plugin.c](libr/arch/p/ppc_cs/plugin.c)
- [libr/arch/p/s390/plugin.c](libr/arch/p/s390/plugin.c)
- [libr/arch/p/s390_gnu/plugin.c](libr/arch/p/s390_gnu/plugin.c)
- [libr/arch/p/sh/plugin.c](libr/arch/p/sh/plugin.c)
- [libr/arch/p/sh_cs/plugin.c](libr/arch/p/sh_cs/plugin.c)
- [libr/arch/p/sparc_cs/plugin.c](libr/arch/p/sparc_cs/plugin.c)
- [libr/arch/p/tms320/plugin.c](libr/arch/p/tms320/plugin.c)
- [libr/arch/p/tricore.mk](libr/arch/p/tricore.mk)
- [libr/arch/p/tricore/README.md](libr/arch/p/tricore/README.md)
- [libr/arch/p/tricore/gnu/cpu-tricore.c](libr/arch/p/tricore/gnu/cpu-tricore.c)
- [libr/arch/p/tricore/gnu/tricore-dis.c](libr/arch/p/tricore/gnu/tricore-dis.c)
- [libr/arch/p/tricore/gnu/tricore-opc.c](libr/arch/p/tricore/gnu/tricore-opc.c)
- [libr/arch/p/tricore/tricore.c](libr/arch/p/tricore/tricore.c)
- [libr/arch/p/tricore_cs/plugin.c](libr/arch/p/tricore_cs/plugin.c)
- [libr/arch/p/v850.mk](libr/arch/p/v850.mk)
- [libr/arch/p/v850/opc.inc.c](libr/arch/p/v850/opc.inc.c)
- [libr/arch/p/v850/plugin.c](libr/arch/p/v850/plugin.c)
- [libr/arch/p/v850/v850dis.c](libr/arch/p/v850/v850dis.c)
- [libr/arch/p/v850/v850dis.h](libr/arch/p/v850/v850dis.h)
- [libr/arch/p/v850/v850e0.c](libr/arch/p/v850/v850e0.c)
- [libr/arch/p/v850/v850e0.h](libr/arch/p/v850/v850e0.h)
- [libr/arch/p/x86/plugin_cs.c](libr/arch/p/x86/plugin_cs.c)
- [libr/arch/p/x86_nasm/plugin.c](libr/arch/p/x86_nasm/plugin.c)
- [libr/arch/p/x86_nz/nzasm.c](libr/arch/p/x86_nz/nzasm.c)
- [libr/arch/p/x86_nz/plugin.c](libr/arch/p/x86_nz/plugin.c)
- [libr/arch/p/xcore_cs/plugin.c](libr/arch/p/xcore_cs/plugin.c)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/asm/p/nds32.mk](libr/asm/p/nds32.mk)
- [libr/bin/mangling/pascal.c](libr/bin/mangling/pascal.c)
- [libr/bin/mangling/rust.c](libr/bin/mangling/rust.c)
- [libr/cons/editor.c](libr/cons/editor.c)
- [libr/debug/dsession.c](libr/debug/dsession.c)
- [libr/debug/snap.c](libr/debug/snap.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_reg.h](libr/include/r_reg.h)
- [libr/meson.build](libr/meson.build)
- [libr/muta/p/charset_pokemon.mk](libr/muta/p/charset_pokemon.mk)
- [libr/reg/arena.c](libr/reg/arena.c)
- [libr/reg/double.c](libr/reg/double.c)
- [libr/reg/profile.c](libr/reg/profile.c)
- [libr/reg/rcond.c](libr/reg/rcond.c)
- [libr/reg/reg.c](libr/reg/reg.c)
- [libr/reg/rvalue.c](libr/reg/rvalue.c)
- [libr/socket/socket_proc.c](libr/socket/socket_proc.c)
- [shlr/bochs/include/libbochs.h](shlr/bochs/include/libbochs.h)
- [shlr/bochs/src/libbochs.c](shlr/bochs/src/libbochs.c)
- [sys/rebuild.sh](sys/rebuild.sh)
- [test/db/anal/loongarch](test/db/anal/loongarch)
- [test/db/anal/pickle](test/db/anal/pickle)
- [test/db/anal/ppc](test/db/anal/ppc)
- [test/db/anal/sparc](test/db/anal/sparc)
- [test/db/anal/tricore](test/db/anal/tricore)
- [test/db/anal/v850](test/db/anal/v850)
- [test/db/asm/arm_32](test/db/asm/arm_32)
- [test/db/asm/arm_64](test/db/asm/arm_64)
- [test/db/asm/bpf.mr_32](test/db/asm/bpf.mr_32)
- [test/db/asm/bpf_64](test/db/asm/bpf_64)
- [test/db/asm/nds32](test/db/asm/nds32)
- [test/db/asm/or1k](test/db/asm/or1k)
- [test/db/asm/x86_16](test/db/asm/x86_16)
- [test/db/asm/x86_32](test/db/asm/x86_32)
- [test/db/asm/x86_64](test/db/asm/x86_64)
- [test/db/cmd/cmd_ara](test/db/cmd/cmd_ara)
- [test/db/cmd/cmd_arp](test/db/cmd/cmd_arp)
- [test/db/esil/arm_64](test/db/esil/arm_64)
- [test/db/esil/ppc_32](test/db/esil/ppc_32)
- [test/db/esil/ppc_64](test/db/esil/ppc_64)
- [test/db/formats/elf/ppc64v1-toc](test/db/formats/elf/ppc64v1-toc)
- [test/unit/test_debug_session.c](test/unit/test_debug_session.c)
- [test/unit/test_reg.c](test/unit/test_reg.c)
- [test/unit/test_x86_nz_leak.c](test/unit/test_x86_nz_leak.c)

</details>



## Purpose and Scope

RArch provides a unified abstraction layer for architecture-specific operations in radare2. It decouples the analysis and assembly subsystems from specific CPU architectures by defining a plugin-based interface for instruction decoding, encoding, register profiles, and architecture information queries.

RArch sits between the higher-level analysis and assembly layers:
- **RAnal (Analysis Engine)** - See [Analysis Engine (RAnal)](4.1) for static analysis, function identification, and control flow analysis.
- **RAsm (Assembly/Disassembly)** - See [Assembly and Disassembly (RAsm)](4.3) for text-based assembly and disassembly operations.

While RAnal performs semantic analysis and RAsm handles text formatting, RArch focuses solely on architecture-specific instruction semantics, register definitions, and encoding/decoding operations. This separation allows radare2 to support 80+ CPU architectures through a consistent plugin interface.

**Sources:** [libr/include/r_arch.h:1-213](), [libr/include/r_anal.h:1-100](), [libr/include/r_asm.h:1-100]()

## Core Architecture

The diagram below illustrates the relationship between the abstraction layer and the concrete plugin implementations.

### RArch Entity Mapping
```mermaid
graph TB
    subgraph "Consumers (Natural Language Space)"
        RAnal["RAnal (Analysis Engine)"]
        RAsm["RAsm (Assembly System)"]
    end
    
    subgraph "RArch Layer (Code Entity Space)"
        RArch_T["struct r_arch_t<br/>(Global Context)"]
        RArchConfig["struct r_arch_config_t<br/>(Settings)"]
        RArchSession["struct r_arch_session_t<br/>(Active Instance)"]
    end
    
    subgraph "Plugin Interface"
        RArchPlugin["struct r_arch_plugin_t<br/>(Contract)"]
        Callbacks["Callbacks:<br/>.decode<br/>.encode<br/>.regs<br/>.info"]
    end
    
    subgraph "Implementation (Concrete Plugins)"
        X86CS["libr/arch/p/x86/plugin_cs.c<br/>(Capstone x86)"]
        ArmCS["libr/arch/p/arm/plugin_cs.c<br/>(Capstone ARM)"]
        PpcCS["libr/arch/p/ppc_cs/plugin.c<br/>(Capstone PPC)"]
        RISCV["libr/arch/p/riscv/plugin.c<br/>(Custom RISC-V)"]
    end
    
    RAnal --> RArch_T
    RAsm --> RArch_T
    
    RArch_T --> RArchConfig
    RArch_T --> RArchSession
    
    RArchSession --> RArchPlugin
    RArchPlugin --> Callbacks
    
    RArchSession -.instantiates.-> X86CS
    RArchSession -.instantiates.-> ArmCS
    RArchSession -.instantiates.-> PpcCS
    RArchSession -.instantiates.-> RISCV
```

**Sources:** [libr/include/r_arch.h:111-131](), [libr/include/r_arch.h:158-179](), [libr/arch/p/arm/plugin_cs.c:1-45]()

## RArch Context Structure

The `RArch` structure ([libr/include/r_arch.h:111-119]()) serves as the global context for all architecture operations:

| Field | Type | Purpose |
|-------|------|---------|
| `binb` | `RBinBind` | Binary format bindings (required for java, dalvik, wasm, etc.) |
| `num` | `RNum *` | Number parsing utilities |
| `session` | `RArchSession *` | Current active plugin session |
| `cfg` | `RArchConfig *` | Global / default config |
| `platform` | `char *` | Platform specification string |
| `libstore` | `RLibStore *` | Plugin storage and management |

The `RArch` instance is typically owned by an `RAnal` or `RAsm` context. The `session` field points to the currently active architecture plugin session.

**Key APIs:**
- `r_arch_new()` - Create new RArch context ([libr/arch/arch.c:205]())
- `r_arch_use()` - Switch to a specific architecture plugin ([libr/arch/arch.c:207]())
- `r_arch_find()` - Locate a plugin by name ([libr/arch/arch.c:206]())
- `r_arch_plugin_add()` - Register a new architecture plugin ([libr/arch/arch.c:210]())

**Sources:** [libr/include/r_arch.h:111-119](), [libr/include/r_arch.h:199-212](), [libr/arch/arch.c:1-220]()

## RArchConfig - Configuration Management

The `RArchConfig` structure ([libr/include/r_arch.h:74-96]()) contains architecture-specific settings:

| Field | Type | Purpose |
|-------|------|---------|
| `arch` | `char[16]` | Architecture name (e.g., "x86", "arm") |
| `cpu` | `char *` | CPU variant/model |
| `bits` | `int` | Instruction/Address width (16, 32, 64) |
| `endian` | `ut32` | Byte order (`R_SYS_ENDIAN_BIG` or `LITTLE`) |
| `syntax` | `int` | Assembly syntax style ([libr/include/r_arch.h:64-72]()) |
| `codealign` | `int` | Code alignment requirement |
| `dataalign` | `int` | Data alignment requirement |
| `abi` | `char *` | ABI/calling convention |

**Syntax Constants** ([libr/include/r_arch.h:64-72]()):
- `R_ARCH_SYNTAX_INTEL` - Intel syntax
- `R_ARCH_SYNTAX_ATT` - AT&T syntax
- `R_ARCH_SYNTAX_MASM` - Microsoft Macro Assembler
- `R_ARCH_SYNTAX_REGNUM` - Use numeric register names
- `R_ARCH_SYNTAX_CAMEL` - CamelCase mnemonics (e.g., hermes bytecode)

**Sources:** [libr/include/r_arch.h:74-96](), [libr/include/r_arch.h:64-72](), [libr/include/r_arch.h:98]()

## RArchSession - Plugin Instance Management

The `RArchSession` structure ([libr/include/r_arch.h:121-131]()) represents an active instance of an architecture plugin. This allows multiple plugins or different configurations of the same plugin to coexist.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `char *` | Session name |
| `arch` | `RArch *` | Reference to parent RArch |
| `plugin` | `RArchPlugin *` | Plugin used for decoding/operations |
| `encoder` | `RArchSession *` | Separate session for encoding (if plugin->encode is NULL) |
| `config` | `RArchConfig *` | Session-specific configuration |
| `data` | `void *` | Plugin-specific private data (e.g., Capstone handle) |

**Session Lifecycle:**
1. **Creation**: `r_arch_session()` ([libr/include/r_arch.h:199]()) initializes the session and calls the plugin's `init` callback.
2. **Operation**: Callers use `r_arch_session_decode()` ([libr/include/r_arch.h:200]()) or `r_arch_session_encode()` ([libr/include/r_arch.h:202]()) which delegate to the plugin callbacks.
3. **Reference Counting**: Uses `R_REF_TYPE` ([libr/include/r_arch.h:130]()) for memory management.

**Sources:** [libr/include/r_arch.h:121-131](), [libr/include/r_arch.h:199-206]()

## RArchPlugin Interface

The `RArchPlugin` structure ([libr/include/r_arch.h:158-179]()) defines the contract for architecture support.

### Lifecycle Callbacks
- `init`: Initialize plugin-specific data ([libr/include/r_arch.h:168]()).
- `fini`: Cleanup plugin-specific data ([libr/include/r_arch.h:169]()).

### Core Operations
- `decode`: Decodes instruction bytes into an `RAnalOp` ([libr/include/r_arch.h:173]()).
- `encode`: Encodes an `RAnalOp` (with mnemonic) into bytes ([libr/include/r_arch.h:172]()).
- `patch`: Modifies an instruction (patching) ([libr/include/r_arch.h:174]()).
- `regs`: Returns the register profile string ([libr/include/r_arch.h:171]()).
- `info`: Queries architecture-specific info constants ([libr/include/r_arch.h:170]()).
- `esilcb`: Lifecycle hooks for ESIL emulation ([libr/include/r_arch.h:177]()).

### Architecture Metadata
- `arch`: Architecture name string.
- `cpus`: Supported CPU models.
- `endian`: Supported endianness.
- `bits`: Supported bit widths.

**Sources:** [libr/include/r_arch.h:158-179](), [libr/include/r_arch.h:145-155]()

## Instruction Decoding and Analysis

### Decoding Flow (r_anal_op)
The primary entry point for decoding is `r_anal_op()` ([libr/anal/op.c:125-218]()).

```mermaid
sequenceDiagram
    participant C as RCore/RAnal
    participant A as r_anal_op
    participant S as RArchSession
    participant P as RArchPlugin (e.g. arm_cs)

    C->>A: r_anal_op(addr, data, len, mask)
    A->>A: Check alignment (codealign)
    A->>S: r_arch_session_decode(session, op, mask)
    S->>P: plugin->decode(session, op, mask)
    P-->>S: bool (success)
    S-->>A: bool
    alt failure
        A->>A: Set R_ANAL_OP_TYPE_ILL
    end
    A-->>C: op_size
```

1. **Alignment Check**: If `codealign` is set in `RArchConfig`, it ensures the address is aligned ([libr/anal/op.c:139-158]()).
2. **Session Dispatch**: Calls `r_arch_session_decode()` ([libr/anal/op.c:162]()).
3. **Fallback**: If no RArch session is active, it falls back to legacy `anal->cur->op` ([libr/anal/op.c:177-178]()).
4. **Hint Application**: If `R_ARCH_OP_MASK_HINT` is set, it applies user-defined hints to override analysis results ([libr/anal/op.c:200-206]()).

### RAnalOpMask
The `RAnalOpMask` ([libr/include/r_arch.h:100-109]()) controls the level of detail requested during a `decode` operation:

| Mask | Purpose |
|------|---------|
| `R_ARCH_OP_MASK_BASIC` | Fill basic info: type, size, jump/fail targets. |
| `R_ARCH_OP_MASK_ESIL` | Fill `RAnalOp->esil` string for emulation. |
| `R_ARCH_OP_MASK_VAL` | Fill `RAnalOp->dst/src` operand information. |
| `R_ARCH_OP_MASK_HINT` | Apply analysis hints to the operation. |
| `R_ARCH_OP_MASK_OPEX` | Fill `RAnalOp->opex` for detailed operand info. |
| `R_ARCH_OP_MASK_DISASM` | Fill `RAnalOp->mnemonic` (disassembly). |

**Sources:** [libr/anal/op.c:125-218](), [libr/include/r_arch.h:100-109]()

## Register Profiles

Register profiles define the architecture's register set, their sizes, offsets, and aliases. The `regs()` callback in `RArchPlugin` ([libr/include/r_arch.h:171]()) returns a string that is parsed by the `RReg` subsystem.

### Implementation Example: ARM
In `libr/arch/p/arm/plugin_cs.c`, the register profile is typically included from a generated or static file:
- `arm_regprofile.inc.c` is included to provide the profile string ([libr/arch/p/arm/plugin_cs.c:14]()).
- The `regs` callback returns this string to the `RArch` session.

**Sources:** [libr/include/r_arch.h:171](), [libr/arch/p/arm/plugin_cs.c:1-15]()

## Plugin System and Build Configuration

### Static Plugin Registration
Plugins are defined in configuration files such as `dist/plugins-cfg/plugins.def.cfg` ([dist/plugins-cfg/plugins.def.cfg:24-113]()).
- **Capstone-based**: `arch.x86_cs`, `arch.arm_cs`, `arch.ppc_cs`.
- **GNU-based**: `arch.arm_gnu`, `arch.mips_gnu`, `arch.ppc_gnu`.
- **Custom**: `arch.6502`, `arch.8051`, `arch.avr`, `arch.wasm`, `arch.z80`.

### Build System Integration
The `libr/meson.build` file manages which plugins are included based on build options ([libr/meson.build:12]()).
- Architecture plugins are added to the `arch_plugins` list.
- If no specific plugins are defined, a default set of 80+ architectures is included ([libr/meson.build:135-230]()).
- Dependencies like `capstone` are linked to the `r_arch` library ([libr/anal/meson.build:76]()).

**Sources:** [dist/plugins-cfg/plugins.def.cfg:24-113](), [libr/meson.build:12-230](), [libr/anal/meson.build:69-89]()

## Architecture Information Constants

Plugins provide metadata through the `info()` callback using specific query IDs ([libr/include/r_arch.h:19-30]()).

| Constant | Value | Purpose |
|----------|-------|---------|
| `R_ARCH_INFO_MINOP_SIZE` | 0 | Smallest possible instruction size |
| `R_ARCH_INFO_MAXOP_SIZE` | 1 | Largest possible instruction size |
| `R_ARCH_INFO_INVOP_SIZE` | 2 | Size to skip on an invalid instruction |
| `R_ARCH_INFO_CODE_ALIGN` | 4 | Code alignment requirement |
| `R_ARCH_INFO_DATA_ALIGN` | 8 | Data alignment requirement |
| `R_ARCH_INFO_ISVM` | 512 | Flag indicating if the arch is a VM (e.g., EVM, Dalvik) |

**Sources:** [libr/include/r_arch.h:19-31](), [libr/include/r_arch.h:170]()

---

# Page: Assembly and Disassembly (RAsm)

# Assembly and Disassembly (RAsm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/arm/pseudo.c](libr/arch/p/arm/pseudo.c)
- [libr/arch/p/bpf/pseudo.c](libr/arch/p/bpf/pseudo.c)
- [libr/arch/p/dalvik/pseudo.c](libr/arch/p/dalvik/pseudo.c)
- [libr/arch/p/evm/pseudo.c](libr/arch/p/evm/pseudo.c)
- [libr/arch/p/riscv/pseudo.c](libr/arch/p/riscv/pseudo.c)
- [libr/arch/p/stm8.mk](libr/arch/p/stm8.mk)
- [libr/arch/p/stm8/gmtdisas/asm.c](libr/arch/p/stm8/gmtdisas/asm.c)
- [libr/arch/p/stm8/gmtdisas/ins.inc.c](libr/arch/p/stm8/gmtdisas/ins.inc.c)
- [libr/arch/p/stm8/plugin.c](libr/arch/p/stm8/plugin.c)
- [libr/arch/p/stm8/pseudo.c](libr/arch/p/stm8/pseudo.c)
- [libr/arch/p/tricore/pseudo.c](libr/arch/p/tricore/pseudo.c)
- [libr/arch/p/x86_nz/att2intel.c](libr/arch/p/x86_nz/att2intel.c)
- [libr/arch/p/x86_nz/pseudo.c](libr/arch/p/x86_nz/pseudo.c)
- [libr/asm/asm.c](libr/asm/asm.c)
- [libr/asm/d/stm8.sdb.txt](libr/asm/d/stm8.sdb.txt)
- [libr/asm/parse.c](libr/asm/parse.c)
- [libr/include/r_util/r_cfloat.h](libr/include/r_util/r_cfloat.h)
- [libr/main/rasm2.c](libr/main/rasm2.c)
- [libr/util/cfloat.c](libr/util/cfloat.c)
- [libr/util/print_code.c](libr/util/print_code.c)
- [man/rasm2.1](man/rasm2.1)
- [test/db/anal/snes](test/db/anal/snes)
- [test/db/anal/vars](test/db/anal/vars)
- [test/db/cmd/cmd_pdc](test/db/cmd/cmd_pdc)
- [test/db/cmd/cmd_pseudo_arm64](test/db/cmd/cmd_pseudo_arm64)
- [test/db/cmd/cmd_pseudo_ppc](test/db/cmd/cmd_pseudo_ppc)
- [test/db/cmd/cmd_regs](test/db/cmd/cmd_regs)
- [test/db/cmd/write-float](test/db/cmd/write-float)
- [test/db/formats/elf/riscv](test/db/formats/elf/riscv)
- [test/db/formats/elf/v850](test/db/formats/elf/v850)
- [test/db/tools/rasm2](test/db/tools/rasm2)

</details>



RAsm is radare2's assembly and disassembly subsystem that provides high-level interfaces for converting between machine code and human-readable assembly language. It acts as a wrapper around the RArch layer ([4.2]()), adding pseudo-instruction parsing, output filtering, and text manipulation capabilities. While RArch handles the low-level instruction encoding and decoding, RAsm provides user-facing features like syntax conversion, pseudo-op substitution, and assembler directive processing.

For information about the underlying architecture plugin system that performs actual instruction decoding, see [Architecture Abstraction (RArch)](). For analysis-specific instruction semantics, see [Analysis Engine (RAnal)]().

## Architecture Overview

RAsm sits between the user interface layer and the RArch instruction processing layer, providing assembly/disassembly services with enhanced text processing capabilities:

Title: RAsm System Context and Data Flow
```mermaid
graph TB
    subgraph "User Interface"
        rasm2["rasm2 CLI Tool (libr/main/rasm2.c)"]
        pd["pd/pD Commands (RCore)"]
        wa["wa Command (Assemble)"]
    end
    
    subgraph "RAsm Layer"
        RAsm["RAsm Main Context (libr/asm/asm.c)"]
        RAsmPlugin["RAsmPlugin Interface"]
        RParse["RParse Pseudo Parser"]
        RAsmPluginSession["RAsmPluginSession Plugin State"]
    end
    
    subgraph "Configuration"
        RAsmCode["RAsmCode Assembly Result"]
        RArchConfig["RArchConfig (arch/bits/endian)"]
    end
    
    subgraph "Backend Layer"
        RArch["RArch Instruction Engine"]
        RAnalBind["RAnalBind Analysis Binding"]
        RArchPlugin["RArchPlugin (decode/encode)"]
    end
    
    rasm2 --> RAsm
    pd --> RAsm
    wa --> RAsm
    
    RAsm --> RAsmPlugin
    RAsm --> RParse
    RAsm --> RArchConfig
    RAsm --> RAnalBind
    
    RAsmPlugin --> RAsmPluginSession
    
    RAsm --> RArch
    RAnalBind --> RArch
    RArch --> RArchPlugin
    
    RAsm --> RAsmCode
```
Sources: [libr/asm/asm.c:18-26](), [libr/main/rasm2.c:58-75](), [libr/asm/parse.c:19-23]()

**RAsm Responsibilities:**
- Wrapping RArch encode/decode operations with text processing.
- Managing pseudo-instruction parse plugins via `RAsmPlugin` [libr/asm/asm.c:18-26]().
- Providing assembler directive handling (`.align`, `.string`, `.byte`, etc.) [libr/asm/asm.c:48-254]().
- Filtering and formatting disassembly output via `RParse` [libr/asm/parse.c:8-12]().
- Integration with the architecture-specific pseudo-instruction parsers (e.g., STM8, ARM) [libr/arch/p/stm8/pseudo.c:140-223]().

## Core Data Structures

### RAsm Structure

The main `RAsm` context manages assembly/disassembly state and plugin sessions. It includes an `RAnalBind` to interface with the analysis engine for cross-referencing and register information.

Title: RAsm Structure Membership
```mermaid
graph LR
    RAsm["RAsm (libr/include/r_asm.h)"]
    
    RAsm --> config["RArchConfig* config"]
    RAsm --> arch["RArch* arch"]
    RAsm --> libstore["RLibStore* libstore"]
    RAsm --> cur["RAsmPluginSession* cur"]
    RAsm --> analb["RAnalBind analb"]
    RAsm --> parse["RParse* parse"]
    RAsm --> num["RNum* num"]
```
Sources: [libr/asm/asm.c:18-26](), [libr/main/rasm2.c:58-75]()

### RAsmCode Structure

`RAsmCode` represents the result of assembly operations, including metadata about alignment and code/data separation.

| Field | Type | Description |
|-------|------|-------------|
| `len` | `int` | Length of assembled bytes |
| `bytes` | `ut8*` | Raw assembled machine code |
| `assembly` | `char*` | Assembly text representation |
| `code_align` | `int` | Code alignment requirement set by `.align` [libr/asm/asm.c:57]() |

Sources: [libr/asm/asm.c:48-59]()

## Plugin System

### RAsmPlugin Interface

Parse plugins implement text transformations on assembly output. These are distinct from architecture plugins; they focus on text-to-text transformation (pseudo-ops) and assembler directives.

Title: RAsmPlugin Callback Interface
```mermaid
graph TB
    RAsmPlugin["RAsmPlugin (libr/include/r_asm.h)"]
    
    RAsmPlugin --> parse["parse(RAsmPluginSession*, const char*)"]
    RAsmPlugin --> subvar["subvar(RAsmPluginSession*, RAnalFunction*, ...)"]
    RAsmPlugin --> patch["patch(RAsmPluginSession*, RAnalOp*, const char*)"]
    
    aps["RAsmPluginSession"] --> RAsmPlugin
    aps --> data["void* data (Plugin State)"]
    aps --> rasm["RAsm* rasm"]
```
Sources: [libr/asm/asm.c:18-26](), [libr/asm/parse.c:110-126](), [libr/arch/p/stm8/pseudo.c:225-233]()

### Built-in Parse Plugins

Parse plugins are often located in `libr/arch/p/<arch>/pseudo.c` and focus on converting standard assembly into more readable "pseudo" C-like code using lookup tables and string substitution.

| Plugin Name | Source File | Capability Example |
|-------------|-------------|--------------------|
| `arm` | `libr/arch/p/arm/pseudo.c` | `add r0, r1, r2` -> `r0 = r1 + r2` [libr/arch/p/arm/pseudo.c:18]() |
| `stm8` | `libr/arch/p/stm8/pseudo.c` | `ld a, 0x86` -> `a = [0x86]` [libr/arch/p/stm8/pseudo.c:18]() |
| `riscv` | `libr/arch/p/riscv/pseudo.c` | RISC-V pseudo-ops |

Sources: [libr/arch/p/arm/pseudo.c:5-175](), [libr/arch/p/stm8/pseudo.c:14-85]()

## Disassembly Process

The disassembly process involves the architecture backend (RArch) decoding bytes into an `RAnalOp`, followed by RAsm applying pseudo-op transformations if the `asm.pseudo` configuration is enabled.

Title: Disassembly Logic Sequence
```mermaid
sequenceDiagram
    participant User
    participant RAsm
    participant RArch
    participant RAsmPlugin
    
    User->>RAsm: Request Disassembly
    RAsm->>RArch: stm8_op (decode bytes)
    RArch->>RArch: stm8_disasm (libr/arch/p/stm8/gmtdisas/asm.c)
    RArch-->>RAsm: RAnalOp with mnemonic
    
    alt Pseudo mode enabled
        RAsm->>RAsmPlugin: r_asm_parse_pseudo(mnemonic)
        RAsmPlugin->>RAsmPlugin: replace() based on ops table
        RAsmPlugin-->>RAsm: Pseudo-op string (e.g. "a = [0x86]")
    end
    
    RAsm-->>User: Final mnemonic
```
Sources: [libr/arch/p/stm8/plugin.c:8-53](), [libr/arch/p/stm8/gmtdisas/asm.c:14-248](), [libr/asm/parse.c:19-23]()

## Assembly Process

### Assembler Directives

RAsm implements a variety of pseudo-instructions for embedding data directly into the binary stream. These are handled before or instead of calling the architecture encoder.

| Directive | Function | Behavior |
|-----------|----------|----------|
| `.align N` | `r_asm_pseudo_align` | Sets alignment requirement in `RAsmCode` [libr/asm/asm.c:48-59](). |
| `.string` | `r_asm_pseudo_string` | Unescapes and embeds raw string bytes (optionally null-terminated) [libr/asm/asm.c:61-77](). |
| `.byte` | `r_asm_pseudo_byte` | Parses comma-separated 8-bit integers [libr/asm/asm.c:165-193](). |
| `.intN` | `r_asm_pseudo_intN` | Encodes integers of N bytes (1, 2, 4, 8) respecting endianness [libr/asm/asm.c:79-141](). |
| `.fill` | `r_asm_pseudo_fill` | Repeats a pattern N times [libr/asm/asm.c:195-253](). |
| `.float` | `r_asm_pseudo_float` | Encodes floating point values via `RCFloatProfile` [libr/asm/asm.c:143-163](). |

Sources: [libr/asm/asm.c:48-253]()

## Integration with rasm2

The `rasm2` tool is the primary CLI consumer of the RAsm library. It allows users to test assembly/disassembly, analyze opcodes, and list supported architectures.

- **Initialization**: `rasm_new()` creates the `RAsm` context, binds it to `RAnal`, and loads plugins [libr/main/rasm2.c:58-75]().
- **Analysis Integration**: `showanal()` uses `r_anal_op` to provide ESIL and opcode metadata alongside disassembly [libr/main/rasm2.c:103-156]().
- **Listing**: `rarch2_list()` iterates through `RArchPlugin` entries to display features (encode/decode/pseudo) [libr/main/rasm2.c:211-260]().

Sources: [libr/main/rasm2.c:58-260]()

---

# Page: Function Analysis and Control Flow

# Function Analysis and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/anal.c](libr/anal/anal.c)
- [libr/anal/bb.c](libr/anal/bb.c)
- [libr/anal/block.c](libr/anal/block.c)
- [libr/anal/cc.c](libr/anal/cc.c)
- [libr/anal/cond.c](libr/anal/cond.c)
- [libr/anal/fcn.c](libr/anal/fcn.c)
- [libr/anal/function.c](libr/anal/function.c)
- [libr/anal/hint.c](libr/anal/hint.c)
- [libr/anal/jmptbl.c](libr/anal/jmptbl.c)
- [libr/anal/p/anal_autoname.c](libr/anal/p/anal_autoname.c)
- [libr/anal/pin.c](libr/anal/pin.c)
- [libr/anal/value.c](libr/anal/value.c)
- [libr/anal/var.c](libr/anal/var.c)
- [libr/arch/arch_op.c](libr/arch/arch_op.c)
- [libr/arch/arch_switch.c](libr/arch/arch_switch.c)
- [libr/arch/arch_value.c](libr/arch/arch_value.c)
- [libr/arch/p/msp430/pseudo.c](libr/arch/p/msp430/pseudo.c)
- [libr/asm/filter.c](libr/asm/filter.c)
- [libr/asm/p/msp430.mk](libr/asm/p/msp430.mk)
- [libr/debug/arg.c](libr/debug/arg.c)
- [libr/include/r_anal/hint.h](libr/include/r_anal/hint.h)
- [libr/include/r_anal/op.h](libr/include/r_anal/op.h)
- [libr/include/r_anal_priv.h](libr/include/r_anal_priv.h)
- [test/db/anal/autoname](test/db/anal/autoname)
- [test/db/anal/jmptbl](test/db/anal/jmptbl)
- [test/db/anal/mach0](test/db/anal/mach0)
- [test/db/anal/msp430](test/db/anal/msp430)
- [test/db/anal/x86-midbb](test/db/anal/x86-midbb)
- [test/db/anal/x86_32](test/db/anal/x86_32)
- [test/db/anal/x86_64](test/db/anal/x86_64)
- [test/db/cmd/cmd_aes](test/db/cmd/cmd_aes)
- [test/db/cmd/cmd_af](test/db/cmd/cmd_af)
- [test/db/cmd/cmd_afb](test/db/cmd/cmd_afb)
- [test/db/cmd/cmd_afl](test/db/cmd/cmd_afl)
- [test/db/cmd/cmd_arm64_kernelcache](test/db/cmd/cmd_arm64_kernelcache)
- [test/db/cmd/cmd_tcc](test/db/cmd/cmd_tcc)
- [test/unit/test_anal_cc.c](test/unit/test_anal_cc.c)
- [test/unit/test_anal_function.c](test/unit/test_anal_function.c)

</details>



## Purpose and Scope

This document describes radare2's function analysis and control flow construction system. It covers function identification algorithms, the construction of basic blocks, recursive analysis (including `fcn_recurse`), jump table detection, and variable recovery. This system is primarily implemented in the `RAnal` subsystem and provides the foundation for higher-level analysis operations like decompilation and symbolic execution.

For information about the broader analysis engine architecture, see [Analysis Engine (RAnal)](#4.1). For information about instruction decoding and disassembly, see [Architecture Abstraction (RArch)](#4.2) and [Assembly and Disassembly (RAsm)](#4.3).

## Overview

Function analysis in radare2 transforms raw binary data into structured control flow graphs through a multi-stage pipeline. The process involves identifying entry points, recursively following execution paths, and identifying boundaries of basic blocks.

### Analysis Pipeline
```mermaid
graph TD
    BinInfo["RBin Metadata<br/>(symbols, imports, entries)"]
    FuncIdent["Function Identification<br/>r_anal_create_function()"]
    RecurseAnalysis["Recursive Analysis<br/>fcn_recurse()"]
    BBConstruct["Basic Block Construction<br/>RAnalBlock"]
    CFGBuild["Control Flow Graph<br/>jump/fail edges"]
    JumpTbl["Jump Table Detection<br/>arm64_resolve_dispatch()"]
    VarRecovery["Variable Recovery<br/>r_anal_var_recover_all()"]
    
    BinInfo --> FuncIdent
    FuncIdent --> RecurseAnalysis
    RecurseAnalysis --> BBConstruct
    BBConstruct --> CFGBuild
    RecurseAnalysis --> JumpTbl
    RecurseAnalysis --> VarRecovery
    
    CFGBuild --> Analysis["Complete RAnalFunction"]
    JumpTbl --> Analysis
    VarRecovery --> Analysis
```
**Sources:** [libr/anal/fcn.c:1-30](), [libr/anal/jmptbl.c:40-120]()

## Key Data Structures

### RAnalFunction
The `RAnalFunction` structure represents a complete function with its metadata, basic blocks, and variables. It is initialized via `r_anal_function_new` [libr/anal/function.c:76-98]().

```mermaid
graph LR
    subgraph "Function Entity"
    RAnalFunction["RAnalFunction"]
    end
    
    Meta["Function Metadata"]
    BBList["RList *bbs<br/>(basic blocks)"]
    VarVec["RVecAnalVarPtr vars"]
    Labels["HtUP *labels"]
    
    RAnalFunction --> Meta
    RAnalFunction --> BBList
    RAnalFunction --> VarVec
    RAnalFunction --> Labels
    
    Meta --> Addr["ut64 addr<br/>(entry point)"]
    Meta --> Name["char *name"]
    Meta --> Type["int type"]
    Meta --> CC["const char *callconv"]
    Meta --> Flags["bool is_noreturn<br/>bool bp_frame"]
```
**Sources:** [libr/anal/function.c:76-98](), [libr/include/r_anal/function.h:298-329]()

### RAnalBlock
The `RAnalBlock` structure represents a basic block with control flow edges. It is created via `r_anal_create_block` [libr/anal/block.c:234-246]().

| Field | Description | Source |
|---|---|---|
| `addr` | Start address of the block | [libr/anal/block.c:84]() |
| `size` | Size in bytes | [libr/anal/block.c:85]() |
| `jump` | Destination of the jump branch (e.g., `JMP`, `CJMP` true) | [libr/anal/block.c:88]() |
| `fail` | Destination of the fall-through branch (e.g., `CJMP` false) | [libr/anal/block.c:89]() |
| `ninstr` | Number of instructions in the block | [libr/anal/block.c:24]() |
| `stackptr` | Stack pointer delta at the end of the block | [libr/anal/block.c:96]() |

**Sources:** [libr/anal/block.c:82-104]()

## Function Identification

Functions are identified through symbols, preludes, or cross-references. The primary entry point for creating a function is `r_anal_create_function` [libr/anal/function.c:175-206](), which registers the function in the address (`ht_addr_fun`) and name (`ht_name_fun`) hash tables.

- **Naming**: If no name is provided, radare2 uses `r_anal_choose_fcnprefix` to generate one (e.g., `fcn.0x0804...`) [libr/anal/anal.c:16-48]().
- **Relocation**: Functions can be moved using `r_anal_function_relocate`, which updates the internal hash tables [libr/anal/function.c:229-241]().

**Sources:** [libr/anal/function.c:142-206](), [libr/anal/anal.c:16-48]()

## Recursive Function Analysis

The analysis engine performs depth-limited recursive disassembly to map the control flow of a function.

### Analysis Logic
1. **Instruction Decoding**: Uses `r_anal_op` to decode the instruction and determine its type (e.g., `CALL`, `JMP`, `RET`) [libr/anal/fcn.c:157-186]().
2. **Stack Tracking**: Tracks stack pointer deltas for each instruction via `fcn_stack_delta` [libr/anal/fcn.c:91-99]().
3. **Calling Convention**: Resolves the calling convention for calls to adjust the stack pointer after a return via `r_anal_call_stack_pop` [libr/anal/fcn.c:197-216]().
4. **Recursion Depth**: Analysis is bounded by `R_ANAL_FCN_RECURSE_STACK_LIMIT` (default 192) to prevent stack exhaustion [libr/anal/fcn.c:29]().

**Sources:** [libr/anal/fcn.c:29-216]()

## Jump Table Detection

Jump tables (switches) are detected by analyzing indirect jumps (`UJMP`, `IJMP`) and their preceding instructions.

### Pattern Recognition
- **ARM64 Dispatch**: `arm64_resolve_dispatch` looks back through the instruction stream (default 16 instructions) to find `ADD`, `LOAD`, and `ADRP` patterns that define a jump table base and index [libr/anal/jmptbl.c:40-120]().
- **Validation**: Targets found in jump tables are validated using `check_jmptbl_case_target`. This probes the target address to ensure it contains valid instructions and doesn't immediately trap [libr/anal/jmptbl.c:152-192]().
- **Storage**: Switch metadata (cases, table address, element size) is stored in the `switches` SDB namespace [libr/anal/jmptbl.c:9]().

**Sources:** [libr/anal/jmptbl.c:9-206](), [libr/anal/fcn.c:10-18]()

## Variable Recovery

Variable recovery identifies local variables and function arguments by tracking stack and register accesses.

### Variable Classification
- **`R_ANAL_VAR_KIND_REG`**: Arguments passed in registers [libr/anal/var.c:95]().
- **`R_ANAL_VAR_KIND_BPV`**: Variables relative to the Base Pointer (e.g., `[ebp-0x8]`) [libr/anal/var.c:107]().
- **`R_ANAL_VAR_KIND_SPV`**: Variables relative to the Stack Pointer (e.g., `[esp+0x4]`) [libr/anal/var.c:120]().

### Recovery Flow
1. **Type Resolution**: Uses the SDB type database to associate sizes and formats with variables [libr/anal/var.c:87-93]().
2. **Shadowing**: When a structure or array is identified, `shadow_var_struct_members` removes overlapping variables that would be contained within the larger structure's extent [libr/anal/var.c:199-236]().
3. **Rebasing**: `r_anal_function_rebase_vars` ensures register deltas are updated if the register profile changes [libr/anal/var.c:146-164]().

**Sources:** [libr/anal/var.c:81-246]()

## Basic Block Management

Basic blocks are managed using an augmented Red-Black Tree (`bb_tree`) in the `RAnal` structure. This tree is augmented with `_max_end` to allow for efficient intersection and range queries.

```mermaid
graph TD
    subgraph "Code Entity Space"
    RAnal["RAnal"]
    BBTree["RBNode *bb_tree"]
    Block["RAnalBlock"]
    end

    RAnal --> BBTree
    BBTree --> Block
    
    Block --> Addr["ut64 addr"]
    Block --> MaxEnd["ut64 _max_end<br/>(Augmented Value)"]
    
    Query["r_anal_get_blocks_intersect()"] -.-> BBTree
```

- **Intersection**: `r_anal_blocks_foreach_intersect` uses the `_max_end` augmentation to find all blocks overlapping a specific memory range [libr/anal/block.c:188-223]().
- **Splitting**: When a jump target points to the middle of an existing block, the block is split to maintain the "Single Entry, Single Exit" property of basic blocks.

**Sources:** [libr/anal/block.c:31-58](), [libr/anal/block.c:188-223](), [libr/anal/anal.c:142]()

## Performance Optimizations

- **Read-Ahead Caching**: The analysis engine uses a 1KB cache (`ReadAhead`) to reduce the number of I/O reads during instruction scanning [libr/anal/fcn.c:48-84]().
- **Invalid Code Detection**: `r_anal_is_invalid_code` quickly identifies sequences of null bytes or `0xff` to stop analysis in non-code areas [libr/anal/anal.c:63-70]().

**Sources:** [libr/anal/fcn.c:48-84](), [libr/anal/anal.c:63-70]()

---

# Page: ESIL Emulation System

# ESIL Emulation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/esil.md](doc/esil.md)
- [libr/anal/esil_cfg.c](libr/anal/esil_cfg.c)
- [libr/anal/esil_dfg.c](libr/anal/esil_dfg.c)
- [libr/core/core_esil.c](libr/core/core_esil.c)
- [libr/esil/esil.c](libr/esil/esil.c)
- [libr/esil/esil_compiler.c](libr/esil/esil_compiler.c)
- [libr/esil/esil_handler.c](libr/esil/esil_handler.c)
- [libr/esil/esil_ops.c](libr/esil/esil_ops.c)
- [libr/esil/esil_plugin.c](libr/esil/esil_plugin.c)
- [libr/esil/esil_toc.c](libr/esil/esil_toc.c)
- [libr/esil/esil_trace.c](libr/esil/esil_trace.c)
- [libr/esil/p/esil_dummy.c](libr/esil/p/esil_dummy.c)
- [libr/esil/p/esil_forth.c](libr/esil/p/esil_forth.c)
- [libr/include/r_esil.h](libr/include/r_esil.h)
- [libr/io/io_cache.c](libr/io/io_cache.c)
- [libr/io/ioutils.c](libr/io/ioutils.c)
- [man/3/r_esil.3](man/3/r_esil.3)
- [test/db/anal/arm64-crypto](test/db/anal/arm64-crypto)
- [test/db/anal/thumb](test/db/anal/thumb)
- [test/db/cmd/cmd_json](test/db/cmd/cmd_json)
- [test/db/cmd/cmd_pd_bytes](test/db/cmd/cmd_pd_bytes)
- [test/db/cmd/cmd_pdr](test/db/cmd/cmd_pdr)
- [test/db/cmd/cmd_pf](test/db/cmd/cmd_pf)
- [test/db/cmd/midflags](test/db/cmd/midflags)
- [test/db/cmd/print](test/db/cmd/print)
- [test/db/esil/apple](test/db/esil/apple)
- [test/db/esil/arm_16](test/db/esil/arm_16)
- [test/db/esil/arm_32](test/db/esil/arm_32)
- [test/db/esil/cmd](test/db/esil/cmd)
- [test/db/esil/esil](test/db/esil/esil)
- [test/db/esil/x86_32](test/db/esil/x86_32)
- [test/db/esil/x86_64](test/db/esil/x86_64)
- [test/unit/test_esil.c](test/unit/test_esil.c)
- [test/unit/test_esil_dfg_filter.c](test/unit/test_esil_dfg_filter.c)

</details>



## Purpose and Scope

ESIL (Evaluable Strings Intermediate Language) is radare2's intermediate language for describing and emulating instruction semantics. It provides a unified, Forth-like syntax that expresses how every instruction manipulates registers, memory, and flags across all supported architectures. The ESIL VM enables instruction-level emulation without native execution, supporting dynamic analysis, symbolic execution, and deeper binary understanding.

This document covers the ESIL VM architecture, its integration into `RCore`, command callbacks, and its use in analysis pipelines.

---

## ESIL Integration in RCore

The ESIL VM is integrated into `RCore` via the `RCoreEsil` structure. It coordinates between the analysis engine (`RAnal`), the register system (`RReg`), and the I/O system (`RIO`).

### Core ESIL Structure
The `REsil` structure is the central VM state holder, defined in [libr/include/r_esil.h:236-260]().

**Key Fields in `REsil`**:
- `stack`: A heapless stack for operands, using an append-only arena `stack_buf` [libr/include/r_esil.h:241-244]().
- `ops`: A `HtPP` hash table containing registered operation callbacks [libr/include/r_esil.h:245]().
- `reg_if` / `mem_if`: Interfaces for register and memory access [libr/include/r_esil.h:139-168]().
- `trap` / `trap_code`: State for handling execution exceptions like read/write errors [libr/include/r_esil.h:253-254]().

### RCore Context and Callbacks
In the context of `RCore`, the VM uses specific callbacks to interact with the rest of the framework.

```mermaid
graph TD
    subgraph "Initialization - libr/esil/esil.c"
        A["r_esil_init()"] --> B["esil_stack_alloc()"]
        B --> C["r_esil_setup_ops()"]
        C --> D["r_esil_handlers_init()"]
    end

    subgraph "RCore Binding - libr/core/core_esil.c"
        E["core_esil_reg_read"] --> F["r_reg_get_value()"]
        G["core_esil_mem_read"] --> H["r_io_read_at()"]
        I["core_esil_op_interrupt"] --> J["r_core_cmdf(cmd.intr)"]
    end

    A -.-> E
```
**Sources:** [libr/esil/esil.c:208-246](), [libr/core/core_esil.c:80-89](), [libr/core/core_esil.c:123-143](), [libr/core/core_esil.c:19-30]()

---

## ESIL VM Architecture

The VM follows a stack-based execution model where operands are pushed onto the stack and operators pop them to perform calculations or state updates.

### Data Flow and Interfaces
ESIL abstracts hardware access through a set of function pointers in the `REsilRegInterface` and `REsilMemInterface`.

| Interface | Function | Core Entity Implementation |
|-----------|----------|---------------------------|
| **Register** | Read | `core_esil_reg_read` [libr/core/core_esil.c:80-89]() |
| | Write | `core_esil_reg_write` [libr/core/core_esil.c:91-93]() |
| **Memory** | Read | `core_esil_mem_read` [libr/core/core_esil.c:123-143]() |
| | Write | `core_esil_mem_write` [libr/core/core_esil.c:145-178]() |
| **Utility** | Set Bits | `core_esil_set_bits` [libr/core/core_esil.c:180-183]() |

### The Voyeur System (Hooks)
The "Voyeur" system allows external components to observe VM state changes without modifying the core logic. `RCore` uses this to implement the "Trap Revert" feature, which allows rolling back changes if an instruction fails.

```mermaid
graph LR
    subgraph "ESIL VM Operation"
        OP["Operator Execution"] --> WR["r_esil_reg_write"]
    end

    subgraph "Voyeur Notification - libr/esil/esil.c"
        WR --> VOY["esil->voyeur[R_ESIL_VOYEUR_REG_WRITE]"]
        VOY --> CB["core_esil_voyeur_trap_revert_reg_write"]
    end

    subgraph "RCore Trap Revert - libr/core/core_esil.c"
        CB --> BUF["cesil->sb.revert (RStrBuf)"]
    end
```
**Sources:** [libr/esil/esil.c:41-63](), [libr/core/core_esil.c:185-191](), [libr/include/r_esil.h:204-216]()

---

## ESIL Operators and Flag Handling

ESIL provides a rich set of built-in operators for arithmetic, bitwise logic, and flag calculation.

### Internal Flag Variables
ESIL uses internal state variables (prefixed with `$`) to simplify the expression of complex CPU flags:
- `$z`: Zero flag [libr/esil/esil_ops.c:168-170]().
- `$c`: Carry flag (from a specific bit) [libr/esil/esil_ops.c:173-187]().
- `$b`: Borrow flag [libr/esil/esil_ops.c:190-202]().
- `$p`: Parity flag [libr/esil/esil_ops.c:205-214]().
- `$o`: Overflow flag [libr/esil/esil_ops.c:217-233]().
- `$s`: Sign flag [libr/esil/esil_ops.c:236-252]().

### Operator Categories
Operators are registered using `r_esil_set_op` and categorized by type [libr/esil/esil_ops.c:14-23]().

| Category | Constant | Description |
|----------|----------|-------------|
| **Control Flow** | `R_ESIL_OP_TYPE_CONTROL_FLOW` | `?{`, `GOTO`, `BREAK` |
| **Math** | `R_ESIL_OP_TYPE_MATH` | `+`, `-`, `*`, `/`, `&`, `\|`, `^` |
| **Reg Write** | `R_ESIL_OP_TYPE_REG_WRITE` | `=`, `:=` |
| **Mem Read** | `R_ESIL_OP_TYPE_MEM_READ` | `[1]`, `[2]`, `[4]`, `[8]` |
| **Mem Write** | `R_ESIL_OP_TYPE_MEM_WRITE` | `=[1]`, `=[2]`, `=[4]`, `=[8]` |

**Sources:** [libr/esil/esil_ops.c:14-23](), [libr/include/r_esil.h:30-41]()

---

## Control Flow and Analysis Integration

ESIL is used to build higher-level analysis structures like Control Flow Graphs (CFG) and Data Flow Graphs (DFG).

### CFG Generation
The `RAnalEsilCFG` system parses ESIL expressions to identify basic block boundaries. It uses `EsilCfgScopeCookie` to track `if/else` nesting during graph construction [libr/anal/esil_cfg.c:40-44]().

**Key Functions**:
- `_handle_if_enter`: Creates a new basic block for the "true" branch of a condition [libr/anal/esil_cfg.c:136-166]().
- `_handle_else_enter`: Handles the transition to an "else" block [libr/anal/esil_cfg.c:168-200]().
- `_handle_fi_leave`: Closes the conditional scope [libr/anal/esil_cfg.c:202-210]().

### DFG Generation
The `RAnalEsilDFG` builds a dependency graph of registers and memory locations to track data flow.

**Data Structures**:
- `EsilDFGVar`: Represents a variable (register or memory) within a specific range [libr/anal/esil_dfg.c:12-17]().
- `_edf_reg_set`: Updates the DFG when a register is written [libr/anal/esil_dfg.c:206-247]().
- `_edf_mem_set`: Updates the DFG when memory is written [libr/anal/esil_dfg.c:249-283]().

**Sources:** [libr/anal/esil_cfg.c:9-44](), [libr/anal/esil_dfg.c:7-17](), [libr/anal/esil_dfg.c:206-283]()

---

## ESIL Tracing

The tracing system records every register and memory access during emulation, facilitating features like time-travel debugging.

**Trace Database (`REsilTraceDB`)**:
- `ops`: A vector of `REsilTraceOp` recording executed instruction boundaries [libr/include/r_esil.h:100]().
- `accesses`: A vector of `REsilTraceAccess` recording every R/W operation [libr/include/r_esil.h:101]().

**Hook Implementation**:
Tracing is implemented via hooks that wrap the standard register/memory interfaces:
- `trace_hook_reg_read`: Records register reads into the access vector [libr/esil/esil_trace.c:169-200]().
- `trace_hook_reg_write`: Records register writes and updates the `registers` hash table [libr/esil/esil_trace.c:202-226]().
- `trace_hook_mem_read`: Records memory reads [libr/esil/esil_trace.c:228-235]().

**Sources:** [libr/include/r_esil.h:83-116](), [libr/esil/esil_trace.c:39-86](), [libr/esil/esil_trace.c:169-235]()

---

# Page: Disassembly Rendering

# Disassembly Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/arm/pseudo.c](libr/arch/p/arm/pseudo.c)
- [libr/arch/p/bpf/pseudo.c](libr/arch/p/bpf/pseudo.c)
- [libr/arch/p/dalvik/pseudo.c](libr/arch/p/dalvik/pseudo.c)
- [libr/arch/p/evm/pseudo.c](libr/arch/p/evm/pseudo.c)
- [libr/arch/p/riscv/pseudo.c](libr/arch/p/riscv/pseudo.c)
- [libr/arch/p/stm8.mk](libr/arch/p/stm8.mk)
- [libr/arch/p/stm8/gmtdisas/asm.c](libr/arch/p/stm8/gmtdisas/asm.c)
- [libr/arch/p/stm8/gmtdisas/ins.inc.c](libr/arch/p/stm8/gmtdisas/ins.inc.c)
- [libr/arch/p/stm8/plugin.c](libr/arch/p/stm8/plugin.c)
- [libr/arch/p/stm8/pseudo.c](libr/arch/p/stm8/pseudo.c)
- [libr/arch/p/tricore/pseudo.c](libr/arch/p/tricore/pseudo.c)
- [libr/arch/p/x86_nz/att2intel.c](libr/arch/p/x86_nz/att2intel.c)
- [libr/arch/p/x86_nz/pseudo.c](libr/arch/p/x86_nz/pseudo.c)
- [libr/asm/d/stm8.sdb.txt](libr/asm/d/stm8.sdb.txt)
- [libr/asm/parse.c](libr/asm/parse.c)
- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/casm.c](libr/core/casm.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/axml.c](libr/util/axml.c)
- [libr/util/bplist.c](libr/util/bplist.c)
- [libr/util/print.c](libr/util/print.c)
- [libr/util/print_code.c](libr/util/print_code.c)
- [libr/util/strs_store.c](libr/util/strs_store.c)
- [libr/util/utf16.c](libr/util/utf16.c)
- [test/db/anal/snes](test/db/anal/snes)
- [test/db/anal/vars](test/db/anal/vars)
- [test/db/cmd/cmd_ahi](test/db/cmd/cmd_ahi)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cmd_pd](test/db/cmd/cmd_pd)
- [test/db/cmd/cmd_pd2](test/db/cmd/cmd_pd2)
- [test/db/cmd/cmd_pd_bugs](test/db/cmd/cmd_pd_bugs)
- [test/db/cmd/cmd_pdc](test/db/cmd/cmd_pdc)
- [test/db/cmd/cmd_pdj](test/db/cmd/cmd_pdj)
- [test/db/cmd/cmd_pi](test/db/cmd/cmd_pi)
- [test/db/cmd/cmd_print](test/db/cmd/cmd_print)
- [test/db/cmd/cmd_pseudo_arm64](test/db/cmd/cmd_pseudo_arm64)
- [test/db/cmd/cmd_pseudo_ppc](test/db/cmd/cmd_pseudo_ppc)
- [test/db/cmd/cmd_px](test/db/cmd/cmd_px)
- [test/db/cmd/cmd_search_ad](test/db/cmd/cmd_search_ad)
- [test/db/cmd/midbb](test/db/cmd/midbb)
- [test/db/formats/elf/riscv](test/db/formats/elf/riscv)
- [test/db/formats/elf/v850](test/db/formats/elf/v850)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



This page documents the disassembly rendering system in radare2, which transforms binary instructions into human-readable assembly text with various visual enhancements including colors, comments, flags, cross-references, and control flow indicators. This system is primarily implemented through the `RDisasmState` structure and associated rendering functions.

For information about the underlying disassembly process (instruction decoding), see [Assembly and Disassembly (RAsm)](#4.3). For information about the analysis that provides metadata for rendering, see [Analysis Engine (RAnal)](#4.1).

## Overview and Architecture

The disassembly rendering system is responsible for the visual presentation of disassembled code. It takes decoded instructions from RAsm and metadata from RAnal, then produces formatted output with configurable elements such as offsets, bytes, opcodes, comments, cross-references, and control flow visualization.

### Core Rendering Pipeline

```mermaid
graph TB
    subgraph "InputSources"
        Binary["Binary Data (RIO)"]
        Analysis["Analysis Metadata (RAnal)"]
        Config["Configuration (asm.* evars)"]
    end
    
    subgraph "CoreRenderingEngine"
        DSInit["ds_init()"]
        DSState["RDisasmState (Central State Object)"]
        DSDisasm["ds_disassemble()"]
    end
    
    subgraph "RenderingComponents"
        DSPrintPre["ds_print_pre() (Line Prefix)"]
        DSPrintOffset["ds_print_offset() (Address Display)"]
        DSPrintBytes["ds_print_bytes() (Hex Bytes)"]
        DSPrintOpstr["ds_print_opstr() (Assembly Text)"]
        DSPrintComments["ds_print_comments_right() (Comments)"]
        DSPrintLines["ds_print_lines_left() (Control Flow Lines)"]
    end
    
    subgraph "OutputFormats"
        Console["Console Output (RCons)"]
        JSON["JSON Output (PJ)"]
    end
    
    Binary --> DSDisasm
    Analysis --> DSState
    Config --> DSState
    
    DSInit --> DSState
    DSState --> DSDisasm
    
    DSDisasm --> DSPrintPre
    DSPrintPre --> DSPrintOffset
    DSPrintOffset --> DSPrintBytes
    DSPrintBytes --> DSPrintOpstr
    DSPrintOpstr --> DSPrintComments
    DSPrintComments --> DSPrintLines
    
    DSPrintLines --> Console
    DSState --> JSON
```

Sources: [libr/core/disasm.c:1-336](), [libr/core/disasm.c:666-820](), [libr/core/cmd_print.inc.c:11-17]()

## RDisasmState Structure

The `RDisasmState` structure is the central state object for disassembly rendering. It aggregates all configuration options, cached data, and temporary state needed during the rendering process.

### Key Structure Fields

| Field Category | Examples | Purpose |
|----------------|----------|---------|
| Core References | `core`, `print`, `fcn` | Access to `RCore`, `RPrint`, and current function [libr/core/disasm.c:80-272]() |
| Display Flags | `show_color`, `show_bytes`, `show_comments`, `show_flags` | Control which elements to render [libr/core/disasm.c:85-169]() |
| Color Strings | `color_offset`, `color_call`, `color_jmp` | Store ANSI color codes from palette [libr/core/disasm.c:238-255]() |
| Output Buffers | `line`, `refline`, `comment`, `opstr` | Temporary storage for rendered text [libr/core/disasm.c:286-291]() |
| Analysis Data | `analop`, `asmop`, `hint` | Decoded instruction and metadata [libr/core/disasm.c:271-298]() |
| Position State | `at`, `addr`, `index`, `buf` | Current address and buffer position [libr/core/disasm.c:294-300]() |

```mermaid
graph LR
    subgraph "r_disasm_state_t"
        Core["RCore* core"]
        Print["RPrint* print"]
        
        subgraph "DisplayConfiguration"
            ShowColor["bool show_color"]
            ShowBytes["bool show_bytes"]
            ShowComments["bool show_comments"]
            ShowFlags["bool show_flags"]
            ShowLines["bool show_lines"]
        end
        
        subgraph "OutputBuffers"
            Line["char* line"]
            Refline["char* refline"]
            Comment["char* comment"]
            Opstr["char* opstr"]
        end
        
        subgraph "InstructionData"
            AnalOp["RAnalOp analop"]
            AsmOp["RAsmOp asmop"]
            Hint["RAnalHint* hint"]
        end
        
        subgraph "PositionState"
            At["ut64 at"]
            Index["int index"]
            Buf["const ut8* buf"]
        end
    end
    
    Core --> ShowColor
    Core --> ShowBytes
    ShowColor --> Line
    ShowBytes --> Line
    Line --> AnalOp
    AnalOp --> At
```

Sources: [libr/core/disasm.c:79-336](), [libr/include/r_core.h:216-237]()

## Rendering Pipeline

The disassembly rendering pipeline processes instructions sequentially, building up the output line by line with various decorative elements.

### Pipeline Flow

```mermaid
graph TD
    Start["r_core_print_disasm()"]
    Init["ds_init() (Initialize RDisasmState)"]
    RefInit["ds_reflines_init() (Calculate control flow lines)"]
    
    Loop{"For each instruction"}
    Setup["ds_setup_pre() (Determine line prefix type)"]
    Pre["ds_pre_line() (Show pre-instruction info)"]
    Begin["ds_begin_line() (Start new line)"]
    
    Disasm["ds_disassemble() (Decode instruction)"]
    
    subgraph "PrintSequence"
        PrintPre["ds_print_pre()"]
        PrintOffset["ds_print_offset()"]
        PrintBytes["ds_print_bytes()"]
        PrintOpstr["ds_print_opstr()"]
        PrintComments["ds_print_comments_right()"]
        PrintLines["ds_print_lines_left/right()"]
    end
    
    Newline["ds_newline() (Finalize line)"]
    Post["ds_show_xrefs() (Show xrefs, comments)"]
    
    Flush["r_cons_flush()"]
    Free["ds_free()"]
    
    Start --> Init
    Init --> RefInit
    RefInit --> Loop
    
    Loop -->|Yes| Setup
    Setup --> Pre
    Pre --> Begin
    Begin --> Disasm
    Disasm --> PrintSequence
    
    PrintSequence --> PrintPre
    PrintPre --> PrintOffset
    PrintOffset --> PrintBytes
    PrintBytes --> PrintOpstr
    PrintOpstr --> PrintComments
    PrintComments --> PrintLines
    
    PrintLines --> Newline
    Newline --> Post
    Post --> Loop
    
    Loop -->|No| Flush
    Flush --> Free
```

Sources: [libr/core/disasm.c:666-820](), [libr/core/disasm.c:2400-2600](), [libr/core/disasm.c:3200-3300](), [libr/core/disasm.c:4100-4200]()

### Key Pipeline Functions

*   **Initialization:** `ds_init()` loads configuration from `RConfig` into `RDisasmState` [libr/core/disasm.c:666-820]().
*   **Decoding:** `ds_disassemble()` invokes `r_asm_disassemble()` and `r_anal_op()` to populate the instruction state [libr/core/disasm.c:2400-2600]().
*   **Offset Rendering:** `ds_print_offset()` formats the address according to `asm.offset` and `asm.addr.segment` settings [libr/core/disasm.c:3200-3300]().
*   **Opcode Construction:** `ds_build_op_str()` handles pseudo-instruction transformation, variable substitution, and syntax highlighting [libr/core/disasm.c:1800-2000]().
*   **Output Finalization:** `ds_newline()` flushes the constructed line to `RCons` [libr/core/disasm.c:4100-4200]().

Sources: [libr/core/disasm.c:666-820](), [libr/core/disasm.c:2400-2600](), [libr/core/disasm.c:3200-3300](), [libr/core/disasm.c:4100-4200]()

## Configuration and Customization

Disassembly rendering is highly configurable through the `asm.*` configuration namespace. These settings are loaded into `RDisasmState` during initialization.

### Major Configuration Categories

| Config Prefix | Purpose | Example Variables |
|---------------|---------|-------------------|
| `asm.` | Core assembly display | `asm.bytes`, `asm.pseudo`, `asm.syntax` [libr/core/cconfig.c:231-234]() |
| `asm.cmt.*` | Comment display | `asm.cmt.right`, `asm.cmt.col`, `asm.cmt.esil` [libr/core/disasm.c:183-205]() |
| `asm.emu` | Emulation display | `asm.emu`, `emu.str` [libr/core/disasm.c:133-142]() |
| `asm.flags.*` | Flag display | `asm.flags.offset`, `asm.flags.right` [libr/core/disasm.c:154-157]() |
| `asm.lines.*` | Control flow lines | `asm.lines.jmp`, `asm.lines.call` [libr/core/disasm.c:104-110]() |
| `scr.*` | Screen/color settings | `scr.color`, `scr.utf8` [libr/core/disasm.c:85-214]() |

### Architecture-Specific Formatting

The system detects architectures (e.g., ARM) to adjust rendering, such as segment/offset formatting for 16-bit x86 [libr/core/cconfig.c:231-234](). It uses helpers like `isarm()` to check `asm.arch` [libr/core/disasm.c:22-24]().

Sources: [libr/core/disasm.c:666-820](), [libr/core/cconfig.c:231-234](), [libr/core/disasm.c:22-24]()

## Output Components

### Control Flow Visualization

Radare2 visualizes control flow using ASCII or UTF-8 lines. The characters are selected based on the `scr.utf8` setting.

| Line Type | ASCII (`r_vline_a`) | UTF-8 (`r_vline_u`) |
|-----------|--------------------|--------------------|
| Vertical | `|` | `│` |
| Cross | `|-` | `├` |
| Horizontal| `-` | `─` |
| Arrow R | `->` | `>` |

Sources: [libr/core/disasm.c:26-68]()

### Color Management

The rendering system supports syntax highlighting through ANSI color codes loaded from `RConsPalette`.

```mermaid
graph TB
    subgraph "RConsPalette"
        PalJmp["jmp (Jump instructions)"]
        PalCall["call (Call instructions)"]
        PalReg["reg (Register names)"]
        PalNum["num (Numeric values)"]
        PalComment["comment (Comments)"]
    end
    
    subgraph "RDisasmStateColorCache"
        ColorJmp["ds->color_jmp"]
        ColorCall["ds->color_call"]
        ColorReg["ds->color_reg"]
        ColorNum["ds->color_num"]
        ColorComment["ds->color_comment"]
    end
    
    PalJmp --> ColorJmp
    PalCall --> ColorCall
    PalReg --> ColorReg
    PalNum --> ColorNum
    PalComment --> ColorComment
```

Sources: [libr/core/disasm.c:227-266](), [libr/core/disasm.c:231-260]()

## Integration with Visual Modes

### Visual Mode (RCoreVisual)

Visual mode utilizes the disassembly rendering pipeline to present interactive views. It maintains its own state in `RCoreVisual` [libr/include/r_core.h:240-290]().

*   **Print Modes:** Toggled via `p/P` keys, rotating through hexdump, disassembly, and debugger views [libr/core/visual.c:77-82]().
*   **Decompiler Integration:** Toggled via `#` key using `r_core_visual_toggle_decompiler_disasm`, adjusting `asm.indent`, `asm.comments`, and `asm.instr` [libr/core/visual.c:172-201]().

### Visual Panels (RPanels)

Panels mode allows for multiple simultaneous disassembly views. Each panel can have a unique command (e.g., `pd`, `pdf`) and geometry [libr/core/panels.c:38-48]().

```mermaid
graph LR
    subgraph "RPanelsArchitecture"
        Root["RPanelsRoot"]
        Panels["RPanels"]
        Panel["RPanel"]
        Model["RPanelModel (Command/Title)"]
        View["RPanelView (Geometry)"]
    end
    
    Root --> Panels
    Panels --> Panel
    Panel --> Model
    Panel --> View
    Model --> Rendering["r_core_print_disasm()"]
```

Sources: [libr/core/visual.c:1-210](), [libr/core/panels.c:119-180](), [libr/include/r_core.h:216-290]()

## JSON Rendering

When the `j` modifier is used (e.g., `pdj`), the renderer switches to a JSON-based pipeline using the `PJ` (Print JSON) utility [libr/core/cmd_print.inc.c:65-71]().

Fields included in instruction JSON:
*   `offset`: Address of the instruction.
*   `size`: Length in bytes.
*   `opcode`: Human-readable string.
*   `type`: Analysis type (e.g., `jmp`, `call`, `nop`).
*   `esil`: ESIL representation.

Sources: [libr/core/cmd_print.inc.c:59-71](), [libr/core/disasm.c:4500-4700]()

---

# Page: Memory and I/O System

# Memory and I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/help.c](libr/cons/help.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)

</details>



The Memory and I/O System provides radare2's flexible abstraction layer for accessing data from various sources including files, process memory, remote targets, and in-memory buffers. This system implements virtual address mapping, multi-bank memory management, plugin-based I/O backends, and multi-level caching.

**Related Pages**:
- [I/O System Architecture (RIO)](#5.1) — Detailed look at `RIODesc`, `RIOMap`, and `RIOBank` relationships, and the `RIDPool`/`RIDStorage` management.
- [Memory Banks and Virtual Mapping](#5.2) — Address translation, priority handling via `MapRefs`, and `RIOSubMap` management.
- [I/O Plugins and Backends](#5.3) — URI schemes and the `RIOPlugin` interface for backends like `file://`, `gdb://`, and `malloc://`.
- [Caching and Overlay System](#5.4) — Multi-level caching (`RIOCache`, map overlays, `RIODescCache`) and undo/redo logic.

## Architecture Overview

The I/O system is organized in four major layers that work together to provide flexible data access. It translates virtual addresses into physical offsets within descriptors using a mapping layer.

Title: I/O System Layering and Entity Association
```mermaid
graph TB
    subgraph "Virtual Address Layer (Natural Language Space)"
        Bank0["RIOBank 'default'<br/>bank->submaps (RRBTree)<br/>bank->maprefs (RList)"]
        Bank1["RIOBank 'debug'<br/>bank->submaps<br/>bank->maprefs"]
        BankN["RIOBank N<br/>bank->submaps<br/>bank->maprefs"]
    end
    
    subgraph "Mapping Layer (Code Entity Space)"
        SubMap["RIOSubMap<br/>itv: RInterval<br/>mapref: RIOMapRef"]
        MapStorage["RIDStorage io->maps<br/>stores RIOMap"]
        Map["RIOMap<br/>fd, perm, delta<br/>itv: RInterval<br/>overlay: RRBTree"]
    end
    
    subgraph "Descriptor Layer (Code Entity Space)"
        DescStorage["RIDStorage io->files<br/>stores RIODesc"]
        Desc["RIODesc<br/>fd, uri, perm<br/>plugin: RIOPlugin*<br/>cache: HtUP"]
    end
    
    subgraph "Plugin Layer (Natural Language Space)"
        FilePlugin["r_io_plugin_default<br/>file://"]
        MallocPlugin["r_io_plugin_malloc<br/>malloc://"]
        GDBPlugin["r_io_plugin_gdb<br/>gdb://"]
        DebugPlugin["r_io_plugin_debug<br/>dbg://"]
    end
    
    Bank0 --> SubMap
    Bank1 --> SubMap
    BankN --> SubMap
    
    SubMap -->|"mapref.id"| MapStorage
    MapStorage --> Map
    
    Map -->|"map->fd"| DescStorage
    DescStorage --> Desc
    
    Desc -->|"desc->plugin"| FilePlugin
    Desc --> MallocPlugin
    Desc --> GDBPlugin
    Desc --> DebugPlugin
```
Sources: [libr/include/r_io.h:135-176](), [libr/include/r_io.h:266-298](), [libr/include/r_io.h:178-188]()

## Core RIO Structure

The `RIO` structure in [libr/include/r_io.h:135-176]() is the central context that coordinates all I/O operations. It holds the global seek position, active bank, and the storage for files, maps, and banks.

| Field | Type | Purpose |
|-------|------|---------|
| `off` | `ut64` | Current seek position (virtual or physical) [libr/include/r_io.h:137]() |
| `bank` | `ut32` | Currently active bank ID [libr/include/r_io.h:138]() |
| `va` | `int` | Virtual addressing mode (0=physical, 1=virtual, 2=debug) [libr/include/r_io.h:140]() |
| `files` | `RIDStorage` | File descriptor storage (`RIODesc`) [libr/include/r_io.h:150]() |
| `maps` | `RIDStorage` | Map storage (`RIOMap`) [libr/include/r_io.h:151]() |
| `banks` | `RIDStorage` | Bank storage (`RIOBank`) [libr/include/r_io.h:152]() |
| `cache` | `RIOCache` | Virtual address cache system [libr/include/r_io.h:153]() |

The initialization flow is handled by `r_io_init` [libr/io/io.c:19-36](), which sets up the default `RIOBank` and initializes the underlying ID storage for descriptors and maps.

Sources: [libr/include/r_io.h:135-176](), [libr/io/io.c:13-36]()

## Memory Banks and Virtual Addressing

Memory banks provide separate virtual address spaces. Each `RIOBank` maintains its own address-to-map mappings via an `RRBTree` of `RIOSubMap` objects and a priority-ordered `RList` of `RIOMapRef`. This allows radare2 to handle overlapping maps by using the highest priority map for a given address range.

For details on how priority and address translation work, see [Memory Banks and Virtual Mapping](#5.2).

Title: RIOBank Internal Structure
```mermaid
graph TB
    subgraph "RIOBank [libr/io/io_bank.c]"
        Bank["RIOBank<br/>id: ut32<br/>name: char*"]
        SubMapTree["submaps: RRBTree<br/>(RIOSubMap sorted by vaddr)"]
        MapRefList["maprefs: RList<br/>(RIOMapRef priority order)"]
        LastUsed["last_used: RRBNode*<br/>(cache optimization)"]
    end
    
    Bank --> SubMapTree
    Bank --> MapRefList
    Bank --> LastUsed
```
Sources: [libr/include/r_io.h:289-298](), [libr/io/io_bank.c:5-28]()

## Maps and Descriptors

### RIOMap Structure
The `RIOMap` [libr/include/r_io.h:266-277]() connects virtual addresses to file descriptors. It describes an interval of addresses defined by `itv` and an offset `delta` into the descriptor. Maps are created using `r_io_map_add` [libr/io/io_map.c:168-212]().

**Address Translation Formula**:
`physical_address = virtual_address - map->itv.addr + map->delta`

### RIODesc Structure
The `RIODesc` [libr/include/r_io.h:178-188]() represents an open resource (file, socket, process memory). It is associated with a specific `RIOPlugin` that handles the actual I/O operations. Descriptors are created via `r_io_desc_new` [libr/io/io_desc.c:6-22]().

Sources: [libr/include/r_io.h:266-277](), [libr/include/r_io.h:178-188](), [libr/io/io_map.c:8-27](), [libr/io/io_desc.c:6-22]()

## I/O Plugins

Plugins implement the actual I/O operations for different backends. The `RIOPlugin` structure [libr/include/r_io.h:197-224]() defines the interface for `open`, `read`, `write`, `seek`, and `close`. Plugins are resolved by URI scheme (e.g., `malloc://`, `file://`) during the open process [libr/io/io_desc.c:116-141]().

For a full list of supported backends and the plugin lifecycle, see [I/O Plugins and Backends](#5.3).

Sources: [libr/include/r_io.h:197-224](), [libr/io/io.c:88-114](), [libr/io/io_desc.c:116-141]()

## Multi-Level Caching System

radare2 employs a sophisticated three-level caching system to handle non-destructive writes and performance optimizations:

1.  **Virtual Address Cache (RIOCache)**: Multi-layer undo/redo capability at the virtual address level [libr/include/r_io.h:127-131]().
2.  **Map Overlay**: Per-map write caching using an `RRBTree`, useful for temporary modifications during analysis [libr/include/r_io.h:275]().
3.  **Descriptor Cache**: Physical address caching implemented in `RIODesc` via `HtUP` [libr/include/r_io.h:184]().

For details on how these caches interact and how to commit changes, see [Caching and Overlay System](#5.4).

Sources: [libr/include/r_io.h:106-131](), [libr/include/r_io.h:275](), [libr/include/r_io.h:184]()

## Read/Write Flow

The RIO system abstracts the complexity of virtual-to-physical translation. When `r_io_read_at` is called, it checks if `va` (Virtual Addressing) is enabled and routes the request to either the physical backend or the bank-based virtual mapper.

Title: IO Read Pipeline
```mermaid
graph TD
    A["r_io_read_at [libr/io/io.c:240]"]
    B{"io->va?"}
    C["r_io_vread_at [libr/io/io.c:179]"]
    D["r_io_pread_at [libr/io/io.c:158]"]
    E["r_io_bank_read_at [libr/io/io_bank.c:811]"]
    F["RIOCache / RIOPlugin"]
    
    A --> B
    B -->|"Virtual (va=1)"| C
    B -->|"Physical (va=0)"| D
    C --> E
    E --> F
    D --> F
```
Sources: [libr/io/io.c:240-261](), [libr/io/io.c:179-193](), [libr/io/io.c:158-168](), [libr/io/io_bank.c:811-855]()

---

# Page: I/O System Architecture (RIO)

# I/O System Architecture (RIO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/help.c](libr/cons/help.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)

</details>



## Purpose and Scope

The RIO (Radare I/O) system provides a flexible, multi-layered abstraction for data access in radare2. It decouples virtual address spaces from physical I/O operations, enabling scenarios such as analyzing files, debugging processes, accessing remote targets, and working with in-memory buffers through a unified API.

This document covers the core architecture of RIO including descriptor management, virtual memory mapping, memory banks, plugin infrastructure, and caching mechanisms.

---

## Core Data Structures

### RIO Structure

The `RIO` structure is the central context that owns all I/O state:

```c
typedef struct r_io_t {
    struct r_io_desc_t *desc;  // Current descriptor (weak pointer)
    ut64 off;                   // Current seek position (global seek)
    ut32 bank;                  // Current active bank ID
    int bits;
    int va;                     // Virtual addressing mode (0, 1, or 2)
    bool ff;                    // Fill unmapped bytes
    ut8 Oxff;                   // Fill byte value
    
    RIDStorage files;           // RIODescs accessible by their fd
    RIDStorage maps;            // RIOMaps accessible by their id
    RIDStorage banks;           // RIOBanks accessible by their id
    
    RIOCache cache;             // Multi-layer cache
    RIOUndo undo;               // Seek/write undo stack
    RLibStore *libstore;        // Plugin storage
} RIO;
```

**Sources:** [libr/include/r_io.h:135-176]()

### RIODesc Structure

`RIODesc` represents an open file descriptor, abstracting a URI-based resource:

```c
typedef struct r_io_desc_t {
    int fd;                     // File descriptor ID
    int perm;                   // Permissions (R_PERM_*)
    char *uri;                  // Original URI
    char *name;                 // Display name
    char *referer;              // Referrer URI
    HtUP/*<ut64, RIODescCache *>*/ *cache; // Per-descriptor cache
    void *data;                 // Plugin-specific data
    struct r_io_plugin_t *plugin;
    RIO *io;                    // Back-reference to RIO context
} RIODesc;
```

**Sources:** [libr/include/r_io.h:178-188]()

### RIOMap Structure

`RIOMap` defines a mapping from a virtual address range to a specific file descriptor and offset:

```c
typedef struct r_io_map_t {
    int fd;                     // Target file descriptor
    int perm;                   // Map permissions
    ut32 id;                    // Unique map ID
    ut64 ts;                    // Timestamp for validity checking
    RInterval itv;              // Virtual address range (addr, size)
    ut64 delta;                 // Offset into fd: paddr = vaddr - itv.addr + delta
    RRBTree *overlay;           // Per-map overlay chunks
    char *name;                 // Optional name
    ut32 tie_flags;             // Resizing behavior flags
} RIOMap;
```

**Formula:** `physical_address = virtual_address - itv.addr + delta`

**Sources:** [libr/include/r_io.h:266-277]()

### RIOBank Structure

`RIOBank` represents a separate virtual address space. Multiple banks allow for switching between different views of memory (e.g., physical vs. virtual, or different snapshots).

```c
typedef struct r_io_bank_t {
    char *name;                 // Bank name
    RRBTree *submaps;           // Address-sorted submaps (RIOSubMap)
    RList *maprefs;             // Map references (priority order)
    RQueue *todo;               // Temporary work queue
    RRBNode *last_used;         // Cache for locality
    ut32 id;                    // Bank ID
} RIOBank;
```

**Sources:** [libr/include/r_io.h:289-297]()

---

## Architecture Overview

The RIO system is organized into a layered model where each layer provides a higher level of abstraction.

### Layered Abstraction Model

```mermaid
graph TB
    subgraph "Layer 1: Virtual Address Space"
        Bank0["RIOBank (id=0)<br/>'default'"]
        Bank1["RIOBank (id=1)<br/>'debug'"]
    end
    
    subgraph "Layer 2: Mapping Layer"
        SubMaps["RRBTree of RIOSubMap<br/>(address-sorted)"]
        MapRefs["RList of RIOMapRef<br/>(priority-sorted)"]
        Maps["RIDStorage of RIOMap<br/>(id-indexed)"]
    end
    
    subgraph "Layer 3: Descriptor Layer"
        Descs["RIDStorage of RIODesc<br/>(fd-indexed)"]
        DescCache["HtUP RIODescCache"]
    end
    
    subgraph "Layer 4: Plugin Layer"
        RIOPlugin["RIOPlugin Interface<br/>(open, read, write, seek)"]
    end
    
    subgraph "Layer 5: Physical Resources"
        Files["Files / Sockets / Processes"]
    end
    
    Bank0 --> SubMaps
    Bank1 --> SubMaps
    
    SubMaps --> MapRefs
    MapRefs --> Maps
    
    Maps --> Descs
    Descs --> DescCache
    
    DescCache --> RIOPlugin
    RIOPlugin --> Files
```

**Sources:** [libr/include/r_io.h:135-297](), [libr/io/io.c:19-36]()

---

## ID Management System

RIO uses `RIDStorage` and `RIDPool` for efficient management of file descriptors, map IDs, and bank IDs. This allows O(1) retrieval of objects by their integer identifiers.

### RIDStorage and RIDPool

`RIDPool` manages ID allocation and recycling, while `RIDStorage` maps these IDs to pointers.

| Entity | Storage Field | ID Range | Source |
|--------|---------------|----------|--------|
| Descriptors | `io->files` | 3 to 0x80000000 | [libr/io/io_desc.c:9-22]() |
| Maps | `io->maps` | 1 to UT32_MAX | [libr/io/io_map.c:102-107]() |
| Banks | `io->banks` | 0 to UT32_MAX | [libr/io/io_bank.c:50-54]() |

---

## Descriptor Layer

### Descriptor Operations

Descriptors are the lowest level of the RIO abstraction, directly interacting with `RIOPlugin` implementations.

| Function | Description | Source |
|----------|-------------|--------|
| `r_io_desc_new` | Creates a new descriptor instance | [libr/io/io_desc.c:6-22]() |
| `r_io_desc_open` | Resolves plugin and opens URI | [libr/io/io_desc.c:116-141]() |
| `r_io_desc_read` | Reads from a descriptor at current seek | [libr/io/io_desc.c:196-208]() |
| `r_io_desc_write` | Writes to a descriptor at current seek | [libr/io/io_desc.c:182-193]() |
| `r_io_desc_seek` | Updates the descriptor's internal offset | [libr/io/io_desc.c:210-216]() |

**Sources:** [libr/io/io_desc.c:1-228]()

---

## Mapping System

### Memory Banks and Priority

A `RIOBank` contains `RIOSubMap` objects in an RB-Tree (`submaps`). These submaps represent contiguous, non-overlapping slices of the virtual address space. The `maprefs` list determines priority: if two maps overlap the same virtual range, the one added "top" or with a higher priority index wins via `r_io_bank_map_add_top`.

```mermaid
graph TD
    VRead["r_io_vread_at(vaddr)"]
    FindSM["r_io_bank_get_map_at(bank, vaddr)"]
    GetMap["r_io_map_get(mapid)"]
    CalcPhys["paddr = vaddr - map->itv.addr + map->delta"]
    ReadDesc["r_io_desc_read_at(map->fd, paddr)"]
    
    VRead --> FindSM
    FindSM --> GetMap
    GetMap --> CalcPhys
    CalcPhys --> ReadDesc
```

**Sources:** [libr/io/io_bank.c:202-231](), [libr/io/io_map.c:168-209]()

### Map Overlay System

Each `RIOMap` can have an `overlay` RB-Tree. When `io->overlay` is enabled, writes to a mapped region can be stored in this per-map overlay rather than modifying the underlying file/resource. This is managed via `r_io_bank_write_to_overlay_at`.

**Sources:** [libr/io/io.c:208-219](), [libr/io/io_map.c:39-44]()

---

## Caching System

RIO implements three distinct caching layers:

### 1. I/O Cache (`RIOCache`)
A multi-layered cache for virtual addresses. It supports undo/redo by pushing and popping `RIOCacheLayer` objects. 
- **Read:** `r_io_read_at` checks `io->cache.mode & R_PERM_R`.
- **Write:** Only happens in the top-most (last) layer.

**Sources:** [libr/include/r_io.h:127-132](), [libr/io/io.c:230-232]()

### 2. Descriptor Cache (`RIODescCache`)
A per-descriptor physical address cache. It is useful for high-latency I/O plugins (like remote GDB or slow sockets). It caches data in blocks and is accessed via `r_io_desc_cache_read`.

**Sources:** [libr/include/r_io.h:178-188](), [libr/io/io_desc.c:204-207]()

### 3. Map Overlays
As described above, these store modifications relative to a specific `RIOMap`.

---

## Data Flow: Virtual Read

When `r_io_read_at` is called with `io->va` enabled, the following flow occurs:

```mermaid
graph TD
    A["r_io_read_at(addr, len)"]
    B["r_io_vread_at(addr, len)"]
    C["r_io_bank_read_at(bank, addr, len)"]
    D["Find RIOSubMap in bank->submaps"]
    E["Get RIOMap from io->maps"]
    F["Calculate paddr"]
    G["r_io_desc_read_at(fd, paddr)"]
    H["Apply Map Overlay (if exists)"]
    I["r_io_cache_read_at (Final Layer)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Sources:** [libr/io/io.c:179-193](), [libr/io/io.c:221-234]()

---

## Summary of Key Entities

| Code Entity | Purpose | Storage / Ownership |
|-------------|---------|---------------------|
| `RIO` | Main context | Owned by `RCore` |
| `RIODesc` | Resource handle (File/Socket) | `io->files` (`RIDStorage`) |
| `RIOMap` | Vaddr -> Paddr translation | `io->maps` (`RIDStorage`) |
| `RIOBank` | Virtual address space | `io->banks` (`RIDStorage`) |
| `RIOSubMap` | Segment of a bank | `bank->submaps` (`RRBTree`) |
| `RIOPlugin` | Backend implementation | `io->libstore` |

**Sources:** [libr/include/r_io.h:135-297](), [libr/io/io.c:13-36]()

---

# Page: Memory Banks and Virtual Mapping

# Memory Banks and Virtual Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/help.c](libr/cons/help.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)

</details>



## Purpose and Scope

This page documents the memory banking system and virtual address mapping mechanism in radare2's I/O subsystem. Memory banks provide separate virtual address spaces that can be used for different contexts (debugging, snapshots, emulation), while the mapping system translates virtual addresses to physical file descriptor offsets with priority-based overlapping support through `RIOMap` and `RIOSubMap`.

For information about the overall I/O architecture and descriptors, see [I/O System Architecture (RIO)](5.1). For details on I/O plugins and physical backends, see [I/O Plugins and Backends](5.3). For information about caching, see [Caching and Overlay System](5.4).

## Overview

The RIO subsystem separates virtual address space management into two key concepts:

1.  **Memory Banks**: Named virtual address spaces that can be independently managed and switched between.
2.  **Virtual Mapping**: The mechanism that maps virtual address ranges to physical descriptor offsets with priority handling for overlapping regions.

This design enables multiple concurrent views of memory (e.g., "default", "debug", "snapshot") where each bank maintains its own set of address mappings.

**Sources:** [libr/include/r_io.h:135-176](), [libr/include/r_io.h:289-297]()

## Memory Banks

### Bank Structure

```mermaid
graph TB
    RIO["RIO<br/>ut32 bank (current)<br/>RIDStorage banks"]
    
    Bank0["RIOBank id=0<br/>'default'"]
    Bank1["RIOBank id=1<br/>'debug'"]
    BankN["RIOBank id=N<br/>'snapshot'"]
    
    RIO --> Bank0
    RIO --> Bank1
    RIO --> BankN
    
    Bank0 --> SubMapTree0["submaps: RRBTree<br/>Address-sorted"]
    Bank0 --> MapRefList0["maprefs: RList<br/>Priority-ordered"]
    Bank0 --> Queue0["todo: RQueue<br/>Work queue"]
    Bank0 --> LastUsed0["last_used: RRBNode*<br/>Cache hint"]
    
    SubMapTree0 --> SM1["RIOSubMap<br/>vaddr: 0x1000-0x2000"]
    SubMapTree0 --> SM2["RIOSubMap<br/>vaddr: 0x3000-0x4000"]
    
    MapRefList0 --> MR1["RIOMapRef<br/>id=5, ts=100<br/>(low priority)"]
    MapRefList0 --> MR2["RIOMapRef<br/>id=8, ts=200<br/>(high priority)"]
```

Each `RIOBank` contains:
*   `name`: String identifier for the bank [libr/io/io_bank.c:8]().
*   `id`: Unique bank identifier managed by `RIDStorage` [libr/include/r_io.h:290]().
*   `submaps`: Red-black tree (`RRBTree`) of `RIOSubMap` structures, sorted by virtual address for fast range queries [libr/io/io_bank.c:9]().
*   `maprefs`: Ordered list of `RIOMapRef` structures defining map priority (tail = highest priority) [libr/io/io_bank.c:14]().
*   `todo`: Work queue for internal operations [libr/io/io_bank.c:20]().
*   `last_used`: Cached tree node for read/write optimization [libr/io/io_bank.c:35]().

**Sources:** [libr/include/r_io.h:289-297](), [libr/io/io_bank.c:5-28]()

### Bank Lifecycle Operations

```mermaid
graph LR
    subgraph "Bank Creation"
        A["r_io_bank_new(name)"] --> B["Allocate RIOBank"]
        B --> C["r_crbtree_new(free)"]
        C --> D["r_list_newf(free)"]
        D --> E["r_queue_new(8)"]
    end
    
    subgraph "Bank Registration"
        F["r_io_bank_add(io, bank)"] --> G["namedupchk()"]
        G --> H["r_id_storage_add(&io->banks)"]
        H --> I["Assign bank->id"]
    end
    
    subgraph "Bank Selection"
        J["r_io_bank_use(io, bankid)"] --> K["r_io_bank_get(io, bankid)"]
        K --> L["Set io->bank = bankid"]
    end
    
    A --> F
    F --> J
```

| Function | Purpose |
| :--- | :--- |
| `r_io_bank_new` | Creates a new bank with given name [libr/io/io_bank.c:5]() |
| `r_io_bank_add` | Registers bank in RIO, ensures name uniqueness [libr/io/io_bank.c:132]() |
| `r_io_bank_use` | Switches the current active bank in `io->bank` [libr/io/io_bank.c:104]() |
| `r_io_bank_get` | Retrieves a bank by its ID from storage [libr/io/io_bank.c:68]() |
| `r_io_bank_get_byname` | Searches for a bank by its name string [libr/io/io_bank.c:89]() |
| `r_io_bank_clear` | Clears all mappings and references within a bank [libr/io/io_bank.c:30]() |

**Sources:** [libr/io/io_bank.c:5-142](), [libr/include/r_io.h:444-473]()

## Virtual Address Mapping

### Core Data Structures

```mermaid
classDiagram
    class RIOMap {
        +int fd
        +int perm
        +ut32 id
        +ut64 ts
        +RInterval itv
        +ut64 delta
        +RRBTree* overlay
        +char* name
        +ut32 tie_flags
        +ut32 meta
    }
    
    class RIOMapRef {
        +ut32 id
        +ut64 ts
    }
    
    class RIOSubMap {
        +RIOMapRef mapref
        +RInterval itv
    }
    
    class RInterval {
        +ut64 addr
        +ut64 size
    }
    
    RIOMap *-- RInterval : contains
    RIOSubMap *-- RIOMapRef : references
    RIOSubMap *-- RInterval : contains
    RIOMapRef ..> RIOMap : id+ts lookup
```

#### RIOMap
The `RIOMap` structure represents a mapping between a virtual address range and a region within a file descriptor [libr/include/r_io.h:266-277]():
*   `fd`: File descriptor ID pointing to physical data source.
*   `itv`: Virtual address interval (`addr`, `size`).
*   `delta`: Offset into the file descriptor (`paddr = vaddr - itv.addr + delta`).
*   `ts`: Timestamp used to track map ordering/validity [libr/io/io_map.c:21]().
*   `tie_flags`: Flags determining if map resizes with descriptor or vice versa (`R_IO_MAP_TIE_FLG_BACK`, `R_IO_MAP_TIE_FLG_FORTH`) [libr/include/r_io.h:226-227]().

#### RIOSubMap
Represents a portion of a map's virtual address range that is visible in a bank [libr/include/r_io.h:284-287](). The submap system handles the fragmentation of a map when higher-priority maps overlap it. It contains a `RIOMapRef` to link back to the source map [libr/io/io_submap.c:13]().

**Sources:** [libr/include/r_io.h:226-287](), [libr/io/io_map.c:8-27](), [libr/io/io_submap.c:5-17]()

## Map Priority and Overlap Resolution

### Priority System

When multiple maps overlap at the same virtual address, the bank's `maprefs` list determines which map takes precedence. The list is processed such that elements added later (or moved to the top) have higher priority [libr/io/io_bank.c:203]().

```mermaid
graph TB
    subgraph "MapRef Priority List (Head to Tail)"
        MR1["MapRef id=1<br/>(Lowest Priority)"] --> MR2["MapRef id=2"]
        MR2 --> MR3["MapRef id=3<br/>(Highest Priority)"]
    end
    
    subgraph "Virtual Address Range: 0x1000-0x3000"
        Map1Range["Map 1: 0x1000-0x3000<br/>Full range"]
        Map2Range["Map 2: 0x1500-0x2500<br/>Overlaps"]
        Map3Range["Map 3: 0x2000-0x2800<br/>Overlaps"]
    end
    
    subgraph "Resulting SubMap Tree"
        SM1["0x1000-0x14FF<br/>Map 1 visible"]
        SM2["0x1500-0x1FFF<br/>Map 2 visible"]
        SM3["0x2000-0x27FF<br/>Map 3 visible"]
        SM4["0x2800-0x3000<br/>Map 1 visible"]
    end
    
    MR1 -.-> Map1Range
    MR2 -.-> Map2Range
    MR3 -.-> Map3Range
```

**Sources:** [libr/io/io_bank.c:203-295](), [libr/io/io_bank.c:552-573]()

### Priority Operations

| Function | Effect |
| :--- | :--- |
| `r_io_bank_map_add_top` | Adds map at the end of `maprefs`, giving it highest priority [libr/io/io_bank.c:203]() |
| `r_io_bank_map_add_bottom` | Adds map at the start of `maprefs`, giving it lowest priority [libr/io/io_bank.c:297]() |
| `r_io_bank_map_priorize` | Moves an existing map to the end of the priority list [libr/io/io_bank.c:508]() |

**Sources:** [libr/io/io_bank.c:203-550]()

## Address Translation

### Virtual to Physical Translation

The formula for address translation is handled during read/write operations within a bank [libr/io/io_bank.c:837]():
`paddr = vaddr - submap->itv.addr + map->delta`

```mermaid
flowchart TD
    VADDR["Virtual Address (vaddr)"] --> FIND["Find RIOSubMap in bank->submaps<br/>r_crbtree_find_node()"]
    FIND --> MAP["Get RIOMap via RIOMapRef<br/>r_io_map_get_by_ref()"]
    MAP --> CALC["Calculate paddr:<br/>vaddr - map->itv.addr + map->delta"]
    CALC --> DESC["Call RIODesc operation:<br/>r_io_desc_read_at(map->fd, paddr, ...)"]
```

**Sources:** [libr/io/io_bank.c:811-855](), [libr/io/io.c:179-193]()

### Read Operation Flow

The `r_io_bank_read_at` function implements the virtual read path:
1.  **Locate submap**: Search the bank's submap tree for the virtual address [libr/io/io_bank.c:822]().
2.  **Optimization**: Use the `last_used` node if the address falls within its interval [libr/io/io_bank.c:823]().
3.  **Iterate submaps**: For reads spanning multiple regions, iterate through the tree using `r_rbnode_next` [libr/io/io_bank.c:834]().
4.  **Execute read**: Call `r_io_desc_read_at` on the underlying descriptor [libr/io/io_bank.c:841]().

**Sources:** [libr/io/io_bank.c:811-855](), [libr/io/io.c:221-234]()

## SubMap Tree Management

### Insertion and Splitting

When a new map is added to a bank at the top priority, existing submaps that overlap with it must be truncated or split to maintain the invariant that only the "visible" parts of a map are stored in the tree [libr/io/io_bank.c:246]().

```c
// Example: Splitting an existing submap (bd) when a new one (sm) is inserted in the middle
if (r_io_submap_from (bd) < r_io_submap_from (sm) &&
    r_io_submap_to (sm) < r_io_submap_to (bd)) {
    RIOSubMap *bdsm = R_NEWCOPY (RIOSubMap, bd);
    if (!bdsm) return false;
    // ... insert sm ...
    r_io_submap_set_from (bdsm, r_io_submap_to (sm) + 1);
    r_crbtree_insert (bank->submaps, bdsm, _find_sm_by_from_vaddr_cb, NULL);
}
```

**Sources:** [libr/io/io_bank.c:245-265](), [libr/io/io_bank.c:575-752]()

## Practical Usage Patterns

### Memory Region Metadata

The `meta` field in `RIOMap` stores type information used by the analysis engine to understand the nature of the memory [libr/include/r_io.h:229-240]():
*   `R_IO_MAP_META_TYPE_HEAP`: Heap memory.
*   `R_IO_MAP_META_TYPE_STACK`: Program stack.
*   `R_IO_MAP_META_TYPE_MMAP`: Mapped files or memory.
*   `R_IO_MAP_META_TYPE_BSS`: Zero-paged memory.
*   `R_IO_MAP_META_TYPE_SHARED`: Shared memory/IPC.

**Sources:** [libr/include/r_io.h:229-264](), [libr/io/io_map.c:753-810]()

### Performance Optimizations

*   **Last Used Cache**: `RIOBank` stores a pointer to the last accessed tree node (`last_used`) to speed up sequential access [libr/io/io_bank.c:822]().
*   **Drain Mechanism**: Coalesces adjacent submaps that point to the same map to reduce tree depth [libr/io/io_bank.c:970]().
*   **Work Queue**: The `todo` queue in `RIOBank` is used for managing deferred operations during map boundary updates [libr/io/io_bank.c:20]().

**Sources:** [libr/io/io_bank.c:822-826](), [libr/io/io_bank.c:970-999](), [libr/io/io_bank.c:20-27]()

---

# Page: I/O Plugins and Backends

# I/O Plugins and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/gprobe.md](doc/gprobe.md)
- [libr/anal/c2/t/macho.h](libr/anal/c2/t/macho.h)
- [libr/arch/p/ebc/ebc_disas.c](libr/arch/p/ebc/ebc_disas.c)
- [libr/bin/d/dex.h](libr/bin/d/dex.h)
- [libr/bin/d/jni.h](libr/bin/d/jni.h)
- [libr/bin/format/mach0/dsc.c](libr/bin/format/mach0/dsc.c)
- [libr/bin/format/mach0/dyldcache.c](libr/bin/format/mach0/dyldcache.c)
- [libr/bin/format/mach0/fatmach0.c](libr/bin/format/mach0/fatmach0.c)
- [libr/bin/format/mach0/fatmach0.h](libr/bin/format/mach0/fatmach0.h)
- [libr/bin/p/bin_xtr_dyldcache.c](libr/bin/p/bin_xtr_dyldcache.c)
- [libr/bin/p/bin_xtr_xalz.c](libr/bin/p/bin_xtr_xalz.c)
- [libr/bin/p/xtr_xalz.mk](libr/bin/p/xtr_xalz.mk)
- [libr/fs/Makefile](libr/fs/Makefile)
- [libr/fs/p/apfs.mk](libr/fs/p/apfs.mk)
- [libr/fs/p/fs_apfs.c](libr/fs/p/fs_apfs.c)
- [libr/fs/p/fs_apfs.h](libr/fs/p/fs_apfs.h)
- [libr/fs/p/fs_io.c](libr/fs/p/fs_io.c)
- [libr/fs/p/fs_posix.c](libr/fs/p/fs_posix.c)
- [libr/fs/p/fs_r2.c](libr/fs/p/fs_r2.c)
- [libr/fs/p/fs_zip.c](libr/fs/p/fs_zip.c)
- [libr/fs/p/grub/fs/fat.c](libr/fs/p/grub/fs/fat.c)
- [libr/fs/p/part_dos.c](libr/fs/p/part_dos.c)
- [libr/include/r_socket.h](libr/include/r_socket.h)
- [libr/io/p/io_bochs.c](libr/io/p/io_bochs.c)
- [libr/io/p/io_debug.c](libr/io/p/io_debug.c)
- [libr/io/p/io_default.c](libr/io/p/io_default.c)
- [libr/io/p/io_dsc.c](libr/io/p/io_dsc.c)
- [libr/io/p/io_gdb.c](libr/io/p/io_gdb.c)
- [libr/io/p/io_gprobe.c](libr/io/p/io_gprobe.c)
- [libr/io/p/io_mach.c](libr/io/p/io_mach.c)
- [libr/io/p/io_mmap.c](libr/io/p/io_mmap.c)
- [libr/io/p/io_procpid.c](libr/io/p/io_procpid.c)
- [libr/io/p/io_ptrace.c](libr/io/p/io_ptrace.c)
- [libr/io/p/io_qnx.c](libr/io/p/io_qnx.c)
- [libr/io/p/io_r2k.c](libr/io/p/io_r2k.c)
- [libr/io/p/io_r2k_linux.c](libr/io/p/io_r2k_linux.c)
- [libr/io/p/io_r2pipe.c](libr/io/p/io_r2pipe.c)
- [libr/io/p/io_rap.c](libr/io/p/io_rap.c)
- [libr/io/p/io_rbuf.c](libr/io/p/io_rbuf.c)
- [libr/io/p/io_self.c](libr/io/p/io_self.c)
- [libr/io/p/io_shm.c](libr/io/p/io_shm.c)
- [libr/io/p/io_sparse.c](libr/io/p/io_sparse.c)
- [libr/io/p/io_sysgdb.c](libr/io/p/io_sysgdb.c)
- [libr/io/p/io_w32dbg.c](libr/io/p/io_w32dbg.c)
- [libr/io/p/io_windbg.c](libr/io/p/io_windbg.c)
- [libr/io/p/io_winedbg.c](libr/io/p/io_winedbg.c)
- [libr/io/p/io_zip.c](libr/io/p/io_zip.c)
- [libr/io/undo.c](libr/io/undo.c)
- [libr/main/rafs2.c](libr/main/rafs2.c)
- [libr/main/rarun2.c](libr/main/rarun2.c)
- [libr/muta/p/add.mk](libr/muta/p/add.mk)
- [libr/muta/p/muta_add.c](libr/muta/p/muta_add.c)
- [libr/muta/p/muta_crc.c](libr/muta/p/muta_crc.c)
- [libr/muta/p/muta_sip.c](libr/muta/p/muta_sip.c)
- [libr/socket/r2pipe.c](libr/socket/r2pipe.c)
- [libr/socket/run.c](libr/socket/run.c)
- [libr/socket/socket.c](libr/socket/socket.c)
- [libr/socket/socket_rap_client.c](libr/socket/socket_rap_client.c)
- [libr/socket/socket_rap_server.c](libr/socket/socket_rap_server.c)
- [sys/hex2rapatch.py](sys/hex2rapatch.py)
- [test/db/cmd/cmd_fs](test/db/cmd/cmd_fs)
- [test/db/cmd/cmd_fs_apfs](test/db/cmd/cmd_fs_apfs)
- [test/db/formats/zip](test/db/formats/zip)
- [test/db/io/http](test/db/io/http)
- [test/db/io/zip](test/db/io/zip)
- [test/db/leak/open](test/db/leak/open)

</details>



## Purpose and Scope

This document describes the I/O plugin interface (`RIOPlugin`) and the backend implementations that provide access to diverse data sources in radare2. Plugins abstract different I/O backends (files, memory buffers, remote targets, archives, etc.) behind a uniform interface, enabling transparent access through URI schemes.

For information about the overall I/O system architecture and descriptors, see [I/O System Architecture (RIO)](5.1). For virtual memory mapping and address translation, see [Memory Banks and Virtual Mapping](5.2).

## Plugin Interface Overview

The I/O system uses a plugin architecture where each backend implements the `RIOPlugin` structure. Plugins are identified by URI schemes (e.g., `file://`, `gdb://`, `malloc://`) and provide methods for opening, reading, writing, and manipulating various data sources.

**RIO Architecture and Plugin Interaction**
```mermaid
graph TB
    subgraph "Core I/O Layer"
        RIO["RIO<br/>Central Context"]
        PluginList["SdbList plugins<br/>Registered Plugins"]
        Resolver["r_io_plugin_resolve()<br/>URI Pattern Matching"]
    end
    
    subgraph "Plugin Interface - RIOPlugin"
        Meta["RPluginMeta<br/>name, license, version"]
        URIs["const char *uris<br/>Supported URI patterns"]
        OpenFn["open() / open_many()<br/>Create RIODesc"]
        ReadFn["read() / write()<br/>Data Transfer"]
        SeekFn["seek()<br/>Position Control"]
        SysFn["system()<br/>Backend Commands"]
        CloseFn["close()<br/>Cleanup"]
        CheckFn["check()<br/>URI Validation"]
    end
    
    subgraph "Built-in Implementations"
        FilePlugin["r_io_plugin_default<br/>file://"]
        MallocPlugin["r_io_plugin_malloc<br/>malloc://"]
        GdbPlugin["r_io_plugin_gdb<br/>gdb://"]
        DebugPlugin["r_io_plugin_debug<br/>dbg://"]
        ZipPlugin["r_io_plugin_zip<br/>zip://"]
    end
    
    RIO --> PluginList
    RIO --> Resolver
    Resolver --> CheckFn
    
    PluginList --> FilePlugin
    PluginList --> MallocPlugin
    PluginList --> GdbPlugin
    PluginList --> DebugPlugin
    PluginList --> ZipPlugin
    
    FilePlugin --> Meta
    FilePlugin --> URIs
    FilePlugin --> OpenFn
    FilePlugin --> ReadFn
    FilePlugin --> SeekFn
    
    OpenFn --> RIODesc["RIODesc<br/>File Descriptor"]
```

**Sources:** `libr/io/p/io_default.c:704-718`, `libr/io/p/io_zip.c:486-500`

## RIOPlugin Structure

The `RIOPlugin` structure defines the complete interface that backend implementations must provide. Key fields include:

| Field | Purpose |
|-------|---------|
| `uris` | URI pattern string for matching (e.g., `"file://", "stdio://"`). |
| `open` | Opens a single descriptor for a given URI. |
| `open_many` | Opens multiple descriptors (e.g., for all files in a ZIP archive). |
| `read` / `write` | Core data transfer functions. |
| `seek` | Position control within the backend resource. |
| `system` | Execute backend-specific commands (e.g., `monitor` in GDB). |
| `check` | Fast URI validation before calling `open`. |

**Sources:** `libr/io/p/io_default.c:704-718`, `libr/io/p/io_zip.c:486-500`

## Descriptor Lifecycle

### Opening a Descriptor

When a user calls `r_io_open()`, the system resolves the appropriate plugin based on the URI scheme. For example, the `default` plugin handles `file://`, `stdio://`, and `nocache://` schemes [libr/io/p/io_default.c:255-270]().

**Descriptor Creation Sequence**
```mermaid
sequenceDiagram
    participant User
    participant RIO
    participant Resolver as r_io_plugin_resolve
    participant Plugin as RIOPlugin (e.g., io_default)
    participant Desc as RIODesc
    
    User->>RIO: r_io_open("file://bin.exe")
    RIO->>Resolver: Match URI to plugin
    Resolver->>Plugin: check("file://bin.exe")
    Plugin-->>Resolver: true
    Resolver-->>RIO: RIOPlugin*
    RIO->>Plugin: open("file://bin.exe")
    create participant MMO as RIOMMapFileObj
    Plugin->>MMO: mmap_create()
    Plugin->>Desc: r_io_desc_new()
    Desc-->>Plugin: RIODesc*
    Plugin-->>RIO: RIODesc*
    RIO-->>User: RIODesc*
```

**Sources:** `libr/io/p/io_default.c:227-253`, `libr/io/p/io_default.c:255-270`

### Reading and Writing

Data operations are delegated to the plugin's implementation. For the default file plugin, this involves either `r_buf` (for mmap'd files) or standard `read`/`write` syscalls (for raw I/O) [libr/io/p/io_default.c:272-288]().

**Sources:** `libr/io/p/io_default.c:272-288`, `libr/io/p/io_default.c:290-318`

## Built-in Backend Implementations

### File and Memory Backends
- **Default (File)**: Supports standard files, FIFOs (pipes), and block devices. It uses `mmap` via `r_buf_new_mmap` for performance and falls back to `rawio` (standard syscalls) for huge files or special devices [libr/io/p/io_default.c:167-214]().
- **Malloc**: Provides a purely in-memory buffer using heap allocation.
- **Zip**: Uses `libzip` to treat archive contents as virtual files. It supports URI schemes like `zip://`, `apk://`, `ipa://`, and `jar://` [libr/io/p/io_zip.c:22-37](). It can list and open all files in an archive via `r_io_zip_get_files` [libr/io/p/io_zip.c:163-178]().

### Debugging Backends
- **Ptrace**: Direct native debugging on Linux and BSD using the `ptrace` syscall. It handles process memory via `/proc/pid/mem` where available for better performance [libr/io/p/io_ptrace.c:88-131]().
- **Mach**: Native debugging for macOS and iOS using Mach tasks and thread ports. It uses `task_for_pid` to obtain the task port [libr/io/p/io_mach.c:116-159]().
- **W32Dbg**: Native Windows user-mode debugging using `CreateProcess` with `DEBUG_ONLY_THIS_PROCESS` [libr/io/p/io_debug.c:90-97]().
- **WinDbg**: Integration for Windows kernel debugging.
- **GDB**: Remote debugging via the GDB Serial Protocol.
- **DSC**: A specialized plugin for Apple's DYLD Shared Cache, supporting slice extraction and rebasing [libr/io/p/io_dsc.c:141-209]().

### Specialized Backends
- **Self**: Provides access to the memory of the radare2 process itself by parsing platform-specific memory maps (e.g., `/proc/self/maps` on Linux) [libr/io/p/io_self.c:182-247]().
- **GProbe**: A specialized serial/I2C protocol for interacting with G-Probe hardware [libr/io/p/io_gprobe.c:72-92]().
- **R2Pipe**: Allows I/O operations to be redirected through an r2pipe script or process using environment variables `R2PIPE_IN` and `R2PIPE_OUT` [libr/socket/r2pipe.c:182-208]().
- **Socket**: Native TCP/UDP socket support, including spawning processes over sockets via `r_socket_spawn` [libr/socket/socket.c:201-253]().

## Backend-Specific Data Flow

The following diagram bridges the gap between the high-level URI and the low-level data structures used by specific backends.

**URI to Data Structure Mapping**
```mermaid
graph LR
    subgraph "URI Scheme Space"
        U_FILE["file://path/to/bin"]
        U_ZIP["zip://arch.zip//file.txt"]
        U_PT["ptrace://1234"]
        U_DSC["dsc://path/to/cache"]
    end

    subgraph "Code Entity Space (Data Structs)"
        MMO["RIOMMapFileObj<br/>libr/io/p/io_default.c"]
        ZFO["RIOZipFileObj<br/>libr/io/p/io_zip.c"]
        PTR["RIOPtrace<br/>libr/io/p/io_ptrace.c"]
        DSC["RIODscObject<br/>libr/io/p/io_dsc.c"]
    end

    subgraph "Backend Resources"
        FD["OS File Descriptor"]
        ZA["struct zip* (libzip)"]
        PID["Process ID (ptrace)"]
        SLICE["RIODscSlice"]
    end

    U_FILE --> MMO
    MMO --> FD
    U_ZIP --> ZFO
    ZFO --> ZA
    U_PT --> PTR
    PTR --> PID
    U_DSC --> DSC
    DSC --> SLICE
```

**Sources:** `libr/io/p/io_default.c:20-31`, `libr/io/p/io_zip.c:39-53`, `libr/io/p/io_ptrace.c:17-22`, `libr/io/p/io_dsc.c:112-121`

## Implementation Details

### Default File Plugin (io_default.c)
The default plugin handles local file access. It includes logic to detect block devices by checking if `fstat` returns `S_IFBLK` [libr/io/p/io_default.c:33-55](). It handles FIFOs by "slurping" their content into a memory buffer because pipes cannot be seeked [libr/io/p/io_default.c:57-107]().

### ZIP Plugin (io_zip.c)
The ZIP plugin manages archive access. When a file within a ZIP is opened, it "slurps" the specific entry into an `RBuffer` using `zip_fopen_index` [libr/io/p/io_zip.c:124-161](). Modifications are tracked and can be flushed back to the archive using `zip_replace` or `zip_add` [libr/io/p/io_zip.c:180-214]().

### Ptrace Plugin (io_ptrace.c)
The ptrace backend must handle memory alignment. Since `PTRACE_PEEKTEXT` and `PTRACE_POKEDATA` operate on word-sized boundaries (`ptrace_word`), the plugin performs manual alignment and masking for arbitrary address/size requests [libr/io/p/io_ptrace.c:63-86]().

### R2Pipe Backend (r2pipe.c)
The `R2Pipe` structure facilitates communication with r2 instances. It supports local pipes on Unix and named pipes on Windows (`\\.\pipe\R2PIPE_IN`) [libr/socket/r2pipe.c:167-179](). It also supports HTTP/r2web mode where commands are sent via HTTP POST [libr/socket/r2pipe.c:252-265]().

**Sources:** `libr/io/p/io_default.c:33-107`, `libr/io/p/io_zip.c:124-214`, `libr/io/p/io_ptrace.c:63-86`, `libr/socket/r2pipe.c:167-265`

---

# Page: Caching and Overlay System

# Caching and Overlay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/esil_cfg.c](libr/anal/esil_cfg.c)
- [libr/anal/esil_dfg.c](libr/anal/esil_dfg.c)
- [libr/cons/help.c](libr/cons/help.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/core/core_esil.c](libr/core/core_esil.c)
- [libr/esil/esil.c](libr/esil/esil.c)
- [libr/esil/esil_compiler.c](libr/esil/esil_compiler.c)
- [libr/esil/esil_handler.c](libr/esil/esil_handler.c)
- [libr/esil/esil_ops.c](libr/esil/esil_ops.c)
- [libr/esil/esil_plugin.c](libr/esil/esil_plugin.c)
- [libr/esil/esil_toc.c](libr/esil/esil_toc.c)
- [libr/esil/esil_trace.c](libr/esil/esil_trace.c)
- [libr/esil/p/esil_dummy.c](libr/esil/p/esil_dummy.c)
- [libr/esil/p/esil_forth.c](libr/esil/p/esil_forth.c)
- [libr/include/r_esil.h](libr/include/r_esil.h)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_cache.c](libr/io/io_cache.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [libr/io/ioutils.c](libr/io/ioutils.c)
- [man/3/r_esil.3](man/3/r_esil.3)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/esil/cmd](test/db/esil/cmd)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)
- [test/unit/test_esil.c](test/unit/test_esil.c)
- [test/unit/test_esil_dfg_filter.c](test/unit/test_esil_dfg_filter.c)

</details>



## Purpose and Scope

The radare2 I/O system implements a sophisticated three-level caching and overlay architecture that allows modifications to be stored in memory without altering the underlying data sources. This system provides undo/redo capabilities, supports multiple independent modification layers, and enables non-destructive patching of binary data.

This document covers:
- **RIOCache**: Virtual address multi-layer caching with undo/redo support.
- **Map Overlays**: Per-map modification storage in `RIOMap->overlay`.
- **RIODescCache**: Per-descriptor physical address caching.
- **Undo/Redo System**: History management for seek and write operations.

For information about the I/O system architecture and memory banks, see [I/O System Architecture (5.1)](). For map management, see [Memory Banks and Virtual Mapping (5.2)]().

---

## System Overview

The caching system consists of three independent but complementary mechanisms operating at different abstraction levels:

### Cache Level Hierarchy

| Level | Name | Scope | Key Code Entity |
|-------|------|-------|-----------------|
| 1 | **RIOCache** | Virtual Address Space | `RIOCache` [libr/include/r_io.h:127-131]() |
| 2 | **Map Overlay** | Per RIOMap | `RIOMap->overlay` [libr/include/r_io.h:266-277]() |
| 3 | **Descriptor Cache** | Per RIODesc | `RIODesc->cache` [libr/include/r_io.h:178-188]() |

### Data Flow Diagram

The following diagram illustrates how I/O operations propagate through the various cache layers before reaching the physical storage.

```mermaid
graph TB
    subgraph "User Operations"
        Read["r_io_read_at()"]
        Write["r_io_write_at()"]
    end
    
    subgraph "Cache Level 1: Virtual Address Cache"
        IOCache["RIOCache<br/>Multi-layer cache"]
        CacheLayers["RList of RIOCacheLayer"]
        CacheTree["RRBTree per layer"]
    end
    
    subgraph "Cache Level 2: Map Overlays"
        MapOverlay["RIOMap->overlay<br/>RRBTree"]
        OverlayChunks["MapOverlayChunk"]
    end
    
    subgraph "Cache Level 3: Descriptor Cache"
        DescCache["RIODesc->cache<br/>HtUP hashtable"]
        CacheBlocks["RIODescCache<br/>64-byte blocks"]
    end
    
    subgraph "Physical Storage"
        FD["RIOPlugin Backends"]
    end
    
    Write --> IOCache
    Read --> IOCache
    
    IOCache --> CacheLayers
    CacheLayers --> CacheTree
    
    IOCache --> MapOverlay
    MapOverlay --> OverlayChunks
    
    MapOverlay --> DescCache
    DescCache --> CacheBlocks
    
    DescCache --> FD
```

**Sources:** [libr/include/r_io.h:106-131](), [libr/include/r_io.h:178-188](), [libr/include/r_io.h:266-277](), [libr/io/io.c:221-234]()

---

## Virtual Address Cache (RIOCache)

### Data Structures

The virtual address cache operates on virtual addresses and supports multiple independent layers for undo/redo functionality. It is initialized during `r_io_init` [libr/io/io.c:27]().

| Structure | Purpose | Location |
|-----------|---------|----------|
| `RIOCache` | Top-level cache manager | [libr/include/r_io.h:127-131]() |
| `RIOCacheLayer` | Single cache layer (Tree + Vector) | [libr/include/r_io.h:117-126]() |
| `RIOCacheItem` | Individual cached region | [libr/include/r_io.h:106-112]() |

**Key Code Association:**

```mermaid
classDiagram
    class RIO {
        +RIOCache cache
        +RIOUndo undo
    }
    class RIOCache {
        +RList* layers
        +ut32 mode
        +bool enabled
    }
    class RIOCacheLayer {
        +RRBTree* tree
        +RVecRIOCacheItemPtr* vec
    }
    class RIOCacheItem {
        +RInterval itv
        +ut8* data
        +ut8* odata
        +bool written
    }
    RIO *-- RIOCache
    RIOCache o-- RIOCacheLayer
    RIOCacheLayer *-- RIOCacheItem
```

**Sources:** [libr/include/r_io.h:106-131](), [libr/io/io_cache.c:21-36]()

### Write Operations

Writes always target the last (topmost) layer in `io->cache.layers` [libr/io/io_cache.c:157](). The algorithm handles overlapping cache items by splitting, truncating, or replacing existing entries.

Key algorithm steps from `r_io_cache_write_at` [libr/io/io_cache.c:138-209]():
1. **Creation**: `iocache_item_new` allocates space for both new data (`data`) and original data (`odata`) for undo support [libr/io/io_cache.c:21-36]().
2. **Lookup**: `_find_entry_ci_node` uses the Red-Black tree to find overlapping segments [libr/io/io_cache.c:125-135]().
3. **Truncation/Splitting**: If a write partially overlaps an existing entry, the system truncates the original or creates a "tail" `RIOCacheItem` to preserve non-overlapping data [libr/io/io_cache.c:167-181]().
4. **Insertion**: The new item is inserted into the `RRBTree` for fast lookup and the `RVec` for iteration [libr/io/io_cache.c:206-207]().

**Sources:** [libr/io/io_cache.c:138-209](), [libr/io/io_cache.c:21-36]()

### Read Operations

The `r_io_cache_read_at` function [libr/io/io_cache.c:212-269]() iterates through layers. If `io->cache.mode & R_PERM_R` is set, `internal_r_io_read_at` will attempt to satisfy the read from the cache [libr/io/io.c:230-232]().

---

## Map Overlay System

### Per-Map Modifications

Unlike the global `RIOCache`, map overlays are specific to an `RIOMap`. This allows modifications to be "sticky" to a specific memory segment even if it is moved in the virtual address space. The `RIOMap` structure contains the `overlay` tree [libr/include/r_io.h:275]().

| Entity | Role |
|--------|------|
| `RIOMap->overlay` | An `RRBTree` containing modifications [libr/include/r_io.h:275](). |
| `r_io_vwrite_to_overlay_at` | Core API to write data directly into the map's private tree [libr/io/io.c:208-219](). |
| `r_io_bank_write_to_overlay_at` | Bank-level routing for overlay writes [libr/io/io.c:218](). |

The overlay system is particularly useful for storing relocations or binary patches that should persist even if the underlying file descriptor is swapped or the map is rebased.

**Sources:** [libr/include/r_io.h:266-277](), [libr/io/io.c:208-219]()

---

## Descriptor Cache (RIODescCache)

The descriptor cache operates at the physical layer, caching data from `RIODesc` (file/device descriptors) in fixed blocks.

### Structure and Hash Table

The `RIODesc` structure maintains a hash table `HtUP *cache` [libr/include/r_io.h:184](). This table maps physical addresses to cache blocks.

```mermaid
graph LR
    subgraph "RIODesc"
        HT["HtUP cache"]
    end
    subgraph "Cache Block"
        Bitmap["ut64 cached (Bitmap)"]
        Data["ut8 cdata[64]"]
    end
    HT -- "Key: paddr / 64" --> Bitmap
```

- **Efficiency**: The system allows caching specific ranges of a file without loading the entire content into memory.
- **Scope**: Modifications at this level are visible to all maps that point to the same file descriptor.

**Sources:** [libr/include/r_io.h:178-188](), [libr/include/r_io.h:184]()

---

## Undo and Redo System

The I/O system maintains an undo history for both seek positions and write operations, initialized via `r_io_undo_init` [libr/io/io.c:29]().

### Seek Undo
The `RIOUndo` structure [libr/include/r_io.h:85-96]() tracks a circular buffer of previous offsets:
- **Capacity**: Defined by `R_IO_UNDOS` (64) [libr/include/r_io.h:18]().
- **Storage**: `RIOUndos seek[R_IO_UNDOS]` stores the offset and cursor position [libr/include/r_io.h:95]().

### Write Undo
Writes are tracked via `RIOUndoWrite` [libr/include/r_io.h:98-104](), which stores:
- `off`: The address of the change.
- `o`: The "old" data (pre-modification).
- `n`: The "new" data (post-modification).
- `len`: The length of the modification.

These are stored in the `w_list` of the `RIOUndo` structure [libr/include/r_io.h:89]().

**Sources:** [libr/include/r_io.h:80-104](), [libr/include/r_io.h:18](), [libr/io/io.c:29]()

---

## Write Path Integration

When a user executes a write (e.g., via `wx` or `wa` commands), the data flows through the following priority logic in `r_io_write_at` [libr/io/io.c:287-316]():

```mermaid
sequenceDiagram
    participant U as User (r_io_write_at)
    participant C as RIOCache (Level 1)
    participant B as RIOBank (Virtual)
    participant M as RIOMap Overlay (Level 2)
    participant D as RIODesc Cache (Level 3)
    participant P as RIOPlugin (Physical)

    U->>C: Check if io->cache.enabled
    alt Cache Enabled
        C->>C: r_io_cache_write_at
    else Cache Disabled
        U->>B: r_io_vwrite_at
        B->>M: r_io_bank_write_at
        M->>D: r_io_desc_write_at
        D->>P: plugin->write
    end
```

**Sources:** [libr/io/io.c:287-316](), [libr/io/io_cache.c:138-142](), [libr/io/io_bank.c:195-206]()

---

# Page: User Interface and Visualization

# User Interface and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/print.c](libr/util/print.c)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



## Purpose and Scope

This document describes radare2's interactive user interface systems and visualization capabilities. It covers the console output system (`RCons`), visual modes for interactive binary inspection, panels-based multi-view interfaces, graph visualization for control flow analysis, output formatting systems, and interactive input handling. For information about command processing and dispatch, see [Command Processing and Dispatch System](#2.2). For details on configuration management, see [Configuration System (RConfig)](#2.3).

## High-Level UI Architecture

The user interface in radare2 is built on a layered architecture with the console system (`RCons`) at its foundation, supporting various interactive modes and visualization systems on top.

**UI Component Architecture**

```mermaid
graph TB
    subgraph "Interactive Modes"
        Visual["Visual Mode<br/>RCoreVisual<br/>Single-buffer display"]
        Panels["Panels Mode<br/>RPanels<br/>Multi-panel layout"]
        Graph["Graph Mode<br/>RAGraph<br/>Control flow graphs"]
    end
    
    subgraph "Console System - RCons"
        Buffer["Output Buffer<br/>cons->context->buffer<br/>cons_palloc()"]
        Grep["Grep Filter<br/>RConsGrep<br/>~, ~{}, ~!"]
        Pager["Interactive Pager<br/>r_cons_less_str()<br/>More-like interface"]
        ColorPal["Color Palette<br/>RConsPalette<br/>Theme system"]
    end
    
    subgraph "Rendering Systems"
        DisasmRender["Disassembly Renderer<br/>RDisasmState<br/>ds_* functions"]
        PrintCmds["Print Commands<br/>px, pd, pC*<br/>Format handlers"]
        Graph2["Graph Renderer<br/>agf, agft<br/>ASCII art"]
    end
    
    subgraph "Input Systems"
        DietLine["Command Line<br/>RLine (dietline.c)<br/>History, completion"]
        HUD["HUD Selector<br/>r_cons_hud()<br/>Interactive menus"]
        Mouse["Mouse Support<br/>r_cons_enable_mouse()"]
    end
    
    Visual --> Buffer
    Panels --> Buffer
    Graph --> Buffer
    
    Buffer --> Grep
    Grep --> Pager
    Pager --> ColorPal
    
    DisasmRender --> Buffer
    PrintCmds --> Buffer
    Graph2 --> Buffer
    
    DietLine --> Visual
    DietLine --> Panels
    HUD --> Visual
    HUD --> Panels
    Mouse --> Visual
    Mouse --> Panels
    
    ColorPal --> DisasmRender
    ColorPal --> PrintCmds
    ColorPal --> Graph2
```
Sources: [libr/cons/cons.c:1-100](), [libr/core/visual.c:1-50](), [libr/core/panels.c:1-50](), [libr/include/r_cons.h:1-100]()

## Console System (RCons)

`RCons` is the foundational output and interaction layer. It manages output buffering, color rendering, filtering, paging, and input handling.

### Console Context and State

The console maintains state through `RConsContext`, which supports stacking contexts for nested command execution and filtering. The context stores the output buffer, grep state, and palette.

```mermaid
graph LR
    subgraph "RCons_Entity_Space"
        RCons["RCons<br/>Global singleton"]
        Context["RConsContext*<br/>context"]
        Line["RLine*<br/>line"]
    end
    
    subgraph "RConsContext_Members"
        Buffer["char* buffer<br/>Accumulator"]
        BufLen["size_t buffer_len"]
        BufSz["size_t buffer_sz"]
        Grep["RConsGrep grep<br/>Filter state"]
        Pal["RConsPalette pal<br/>Color theme"]
        ColorMode["int color_mode"]
        ColorLimit["int color_limit"]
    end
    
    RCons --> Context
    RCons --> Line
    Context --> Buffer
    Context --> BufLen
    Context --> BufSz
    Context --> Grep
    Context --> Pal
    Context --> ColorMode
    Context --> ColorLimit
```
Sources: [libr/include/r_cons.h:238-330](), [libr/cons/cons.c:194-224]()

### Output Buffering and Flushing

Console output follows a buffer-accumulate-filter-flush pattern. The `cons_palloc` function ensures the buffer has sufficient space, often using exponential growth [libr/cons/cons.c:71-106]().

| Function | Purpose |
|----------|---------|
| `cons_palloc(cons, moar)` | Allocates/expands output buffer [libr/cons/cons.c:71-106]() |
| `r_cons_printf()` | Appends formatted text to buffer |
| `r_cons_flush()` | Outputs buffer to terminal and clears it |
| `count_display_lines()` | Calculates lines for paging based on terminal size [libr/cons/cons.c:40-67]() |

Sources: [libr/cons/cons.c:40-106]()

### Console Break Handling

Radare2 implements Ctrl+C handling through a break stack. `r_cons_context_break` sets the `breaked` flag in the current context [libr/cons/cons.c:21]().

Sources: [libr/cons/cons.c:19-26](), [libr/include/r_cons.h:198-205]()

## Visual Mode System

Visual mode provides an interactive, cursor-based interface. It is managed via the `RCoreVisual` structure [libr/include/r_core.h:240-290]().

### Visual Mode State Machine

Visual mode cycles through several predefined formats using the `p`/`P` keys, which update `printidx` [libr/core/visual.c:7-8]().

| Mode | Format Array | Example Commands |
|------|-------------|------------------|
| Single column | `printfmtSingle` | `"xc"`, `"afsQ;pd $r"` [libr/core/visual.c:105-111]() |
| Column mode | `printfmtColumns` | `"pCx"`, `"pCd $r-1"` [libr/core/visual.c:113-119]() |
| Hex variants | `printHexFormats` | `"px"`, `"pxa"`, `"pxh"` [libr/core/visual.c:128-136]() |

Sources: [libr/core/visual.c:105-147](), [libr/include/r_core.h:240-290]()

### Visual Mode Cursor System

The cursor system allows byte-level navigation and modification. The `setcursor` function toggles the interactive cursor and sets the `R_PRINT_FLAGS_CURSOR` flag in `RPrint` [libr/core/visual.c:203-216]().

Sources: [libr/core/visual.c:203-216](), [libr/include/r_core.h:219-220]()

## Panels Mode System

Panels mode (`RPanels`) provides a tiled windowing system within the terminal, managed by `r_core_panels_root` [libr/core/panels.c:116-177]().

### Panel Structure

Panels are organized into an `RPanels` container. Each panel has a `model` (logic/command) and a `view` (geometry). The `RPanelsRoot` orchestrates multiple layouts and caches [libr/core/panels.c:118-142]().

```mermaid
graph TB
    subgraph "RPanels_Code_Entities"
        RPanelsRoot["RPanelsRoot<br/>libr/core/panels.c"]
        RPanels["RPanels<br/>libr/include/r_util/r_panels.h"]
        RPanel["RPanel<br/>Individual Tile"]
        RPanelModel["RPanelModel<br/>model (Cmd, Title)"]
        RPanelView["RPanelView<br/>view (Pos)"]
    end
    
    RPanelsRoot --> RPanels
    RPanels --> RPanel
    RPanel --> RPanelModel
    RPanel --> RPanelView
```
Sources: [libr/core/panels.c:35-45](), [libr/core/panels.c:116-125]()

### Layout Management

Panels can be saved and loaded from JSON configurations using `r_core_panels_save` and `r_core_panels_load`. Layouts include panel titles, commands, and geometry coordinates [libr/core/panels.c:19-58](), [libr/core/panels.c:60-114]().

Sources: [libr/core/panels.c:19-114]()

## Graph Visualization System

The graph system renders control flow graphs (CFGs) using the `RAGraph` structure. Analysis commands like `ag` draw graphs in various formats including ASCII art, JSON, DOT, and GML [libr/core/cmd_anal.inc.c:42](), [libr/include/r_core.h:69-75]().

Sources: [libr/core/cmd_anal.inc.c:42](), [libr/include/r_core.h:10-15](), [libr/include/r_core.h:69-75]()

## Disassembly Rendering System

The disassembly renderer (`RDisasmState`) coordinates the presentation of instructions, metadata, and visual aids like flow lines.

### RDisasmState Configuration

The `r_disasm_state_t` structure (defined in [libr/core/disasm.c:79-336]()) contains extensive flags for customizing output:
- `show_bytes`: Display instruction hex [libr/core/disasm.c:161]()
- `show_color`: Enable ANSI colors [libr/core/disasm.c:85]()
- `show_lines`: Draw flow arrows [libr/core/disasm.c:105]()
- `show_emu`: Show ESIL emulation results [libr/core/disasm.c:134]()

Sources: [libr/core/disasm.c:79-336]()

## Color Management and Themes

Radare2 uses a palette system (`RConsPalette`) to map abstract syntax (like `call`, `jmp`, `num`) to specific colors [libr/include/r_cons.h:165-241]().

### Palette and Themes

The palette is initialized via `r_cons_pal_init` [libr/cons/cons.c:220](). It supports different color modes determined by the `TERM` environment variable [libr/cons/cons.c:166-192]():
- `COLOR_MODE_DISABLED`: No color
- `COLOR_MODE_16`: Standard ANSI
- `COLOR_MODE_16M`: Truecolor (24-bit)

Sources: [libr/include/r_cons.h:165-321](), [libr/cons/cons.c:166-192]()

## Print Commands and Formatters

The `p` command family provides diverse ways to visualize data.

| Command | Description | Source |
|---------|-------------|--------|
| `px` | Hexadecimal dump honoring `hex.cols` | [libr/core/cmd_print.inc.c:70]() |
| `pd` | Disassembly | [libr/core/cmd.c:42]() |
| `pf` | Formatted print for structures | [libr/core/cmd_print.inc.c:6]() |
| `p8` | 8-bit hexpair list of bytes | [libr/core/cmd_print.inc.c:59-71]() |
| `pc` | Print as code (C, Python, JSON, etc.) | [libr/core/cmd_print.inc.c:95-123]() |

Sources: [libr/core/cmd_print.inc.c:1-174]()

## Child Pages
- [Visual Modes and Panels](#6.1) — Detailed documentation of `RCoreVisual` and `RPanels`.
- [Graph Visualization](#6.2) — Deep dive into `RAGraph` and ASCII CFGs.
- [Print Commands and Formatters](#6.3) — Comprehensive list of `RPrint` utilities.
- [Color Management and Themes](#6.4) — Theme customization and `RConsPalette` details.

---

# Page: Visual Modes and Panels

# Visual Modes and Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/print.c](libr/util/print.c)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



This document describes radare2's interactive visual interfaces: **Visual Mode** (`RCoreVisual`) and **Panels Mode** (`RPanels`). These provide full-screen, keyboard-driven interfaces for binary analysis, debugging, and navigation. Visual Mode offers multiple print format views (hexdump, disassembly, debugger view) with cursor-based interaction, while Panels Mode provides a split-screen interface with multiple concurrent views and customizable layouts.

## Visual Mode Architecture

Visual Mode is implemented through the `RCoreVisual` structure which maintains the complete state of the visual interface including current print mode, cursor position, tabs, and display settings.

```mermaid
graph TB
    subgraph "Visual Mode Core State"
        RCoreVisual["RCoreVisual (libr/include/r_core.h)"]
        printidx["printidx (RCoreVisualMode)"]
        tabs["RList* tabs (Visual Tabs)"]
        cursor["cursor state (setcursor)"]
        display["display settings (colors, zoom, split)"]
    end
    
    subgraph "Print Mode System"
        HEXDUMP["Mode 0: R_CORE_VISUAL_MODE_PX (px, pxa, pxh, etc)"]
        ASSEMBLY["Mode 1: R_CORE_VISUAL_MODE_PD (pd, disassembly)"]
        DEBUGGER["Mode 2: R_CORE_VISUAL_MODE_DB (stack+regs+disasm)"]
        OVERVIEW["Mode 3: R_CORE_VISUAL_MODE_OV (prc, summary)"]
        COPYPASTE["Mode 4: R_CORE_VISUAL_MODE_CD (psb, text output)"]
    end
    
    subgraph "Tab Management"
        RCoreVisualTab["RCoreVisualTab (libr/include/r_core.h)"]
        tab_addr["addr: ut64"]
        tab_cursor["cur, ocur, cur_enabled"]
        tab_modes["disMode, hexMode, printMode"]
        tab_name["name[32]"]
    end
    
    subgraph "Visual Implementation"
        visual_c["libr/core/visual.c"]
        visual_refresh["visual_refresh() (Redraw logic)"]
        r_core_visual["r_core_visual() (Main loop)"]
        applyHexMode["applyHexMode() (Mode configuration)"]
    end
    
    RCoreVisual --> printidx
    RCoreVisual --> tabs
    RCoreVisual --> cursor
    RCoreVisual --> display
    
    printidx --> HEXDUMP
    printidx --> ASSEMBLY
    printidx --> DEBUGGER
    printidx --> OVERVIEW
    printidx --> COPYPASTE
    
    tabs --> RCoreVisualTab
    RCoreVisualTab --> tab_addr
    RCoreVisualTab --> tab_cursor
    RCoreVisualTab --> tab_modes
    RCoreVisualTab --> tab_name
    
    visual_c --> visual_refresh
    visual_c --> r_core_visual
    visual_c --> applyHexMode
```
Sources: [libr/include/r_core.h:90-96](), [libr/include/r_core.h:216-290](), [libr/core/visual.c:13-14](), [libr/core/visual.c:149-170]()

The `RCoreVisual` structure ([libr/include/r_core.h:240-290]()) contains:

| Field | Type | Purpose |
|-------|------|---------|
| `printidx` | `RCoreVisualMode` | Current print mode (0-4) |
| `tabs` | `RList*` | List of `RCoreVisualTab` instances |
| `tab` | `int` | Current active tab index |
| `disMode`, `hexMode`, `printMode` | `int` | Mode indices for different views |
| `autoblocksize` | `bool` | Auto-adjust block size based on view |
| `splitView`, `splitPtr` | `bool`, `ut64` | Split screen state and pointer |
| `hold` | `RConfigHold*` | Saved configuration state for toggles |
| `mousemode` | `int` | Mouse interaction state |

## Print Modes System

Visual Mode supports five primary print modes defined in `RCoreVisualMode` ([libr/include/r_core.h:90-96]()). Each mode uses format strings to define commands for the view.

| Mode | Enum Index | Command (`printfmtSingle`) | Description |
|------|------------|----------------------------|-------------|
| HEXDUMP | 0 | `xc` | Hexadecimal dump |
| ASSEMBLY | 1 | `afsQ;pd $r` | Disassembly view |
| DEBUGGER | 2 | `pxw 64@r:SP;dr=;drcq;afsQ;pd $r` | Stack + registers + disasm |
| OVERVIEW | 3 | `prc` | Overview/summary |
| COPYPASTE | 4 | `psb` | Copyable text output |

Sources: [libr/core/visual.c:105-111](), [libr/core/visual.c:113-119]()

Each hexdump mode can cycle through 14 different formats defined in `printHexFormats` ([libr/core/visual.c:128-136]()):
- `px`/`pxa` - hex with/without ASCII
- `pxh`/`pxq` - half-word/quad-word
- `pxb` - binary display
- `pxr`/`pxr4` - references (64/32-bit)
- `pxu`/`pxd` - unsigned/signed decimal

The function `applyHexMode` ([libr/core/visual.c:149-170]()) automatically configures `hex.compact` and `hex.comments` based on the selected format index using `r_config_set_b`.

## Visual Mode Command System

Visual Mode implements a comprehensive key binding system. Commands are defined in help messages and handled within the core visual loop.

```mermaid
graph TB
    subgraph "Input Layer"
        r_cons_readchar["r_cons_readchar() (libr/cons/cons.c)"]
    end
    
    subgraph "Visual Command Dispatcher"
        r_core_visual["r_core_visual() (libr/core/visual.c)"]
        visual_cmd_handler["Command Logic (switch/case)"]
    end
    
    subgraph "Navigation Commands"
        hjkl["hjkl - seek cursor"]
        gg["g - goto offset"]
        dot["'.' - seek to PC"]
        nN["n/N - next/prev hit"]
        uU["u/U - undo/redo seek"]
    end
    
    subgraph "Mode Commands"
        pP["p/P - rotate printidx"]
        space["space - rotate format"]
        cC["c/C - cursor/color toggle"]
        vV["v/V - function/graph modes"]
    end
    
    subgraph "Action Commands"
        iI["i/I - insert hex/asm"]
        semicolon["; - visual_add_comment"]
        dD["d - define/disasm"]
        z_fold["z - fold comments"]
    end
    
    r_cons_readchar --> r_core_visual
    r_core_visual --> visual_cmd_handler
    
    visual_cmd_handler --> hjkl
    visual_cmd_handler --> gg
    visual_cmd_handler --> dot
    visual_cmd_handler --> nN
    visual_cmd_handler --> uU
    
    visual_cmd_handler --> pP
    visual_cmd_handler --> space
    visual_cmd_handler --> cC
    visual_cmd_handler --> vV
    
    visual_cmd_handler --> iI
    visual_cmd_handler --> semicolon
    visual_cmd_handler --> dD
    visual_cmd_handler --> z_fold
```
Sources: [libr/core/visual.c:22-34](), [libr/core/visual.c:36-93](), [libr/core/vmenus.c:39-108]()

Key command categories:

**Navigation** ([libr/core/visual.c:36-70]()):
- `hjkl`: Move cursor or seek address (left, down, up, right).
- `g`: Go/seek to given offset.
- `.`: Seek to program counter.
- `^`: Seek to the beginning of the function.
- `n/N`: Seek next/prev function/flag/hit.

**Display and Modes** ([libr/core/visual.c:71-92]()):
- `p/P`: Rotate print modes (hex, disasm, debug, etc.).
- `Tab`: Switch to next print mode or element in cursor mode.
- `c/C`: Toggle cursor and colors.
- `V`: Enter interactive ASCII art graph mode (`agfv`).
- `!`: Swap into Visual Panels mode.

**Editing and Meta** ([libr/core/vmenus.c:39-108]()):
- `;`: Calls `visual_add_comment` to add or edit comments at the current address or cursor position.
- `i`: Insert hex or string (in hexdump).
- `A`: Visual Assembler.
- `d`: Define function, data, or code.

## Tab Management

Visual Mode supports multiple tabs via `core->visual.tabs` ([libr/include/r_core.h:242]()). Each tab is an `RCoreVisualTab` instance ([libr/include/r_core.h:216-237]()).

| Field | Type | Purpose |
|-------|------|---------|
| `addr` | `ut64` | Current seek address for the tab |
| `printidx` | `int` | Print mode index |
| `cur`, `ocur` | `int` | Current and previous cursor positions |
| `cur_enabled` | `bool` | Cursor state for the tab |
| `name[32]` | `char` | Label for the tab |

Tab operations ([libr/core/visual.c:82]()):
- `tt`: Create new tab.
- `t[1-9]`: Switch to nth tab.
- `t-`: Close current tab.
- `t=`: Name current tab.

## Panels Mode Architecture

Panels Mode provides a tiling window manager interface within radare2. It is initialized via `r_core_panels_root` ([libr/core/panels.c:116]()).

```mermaid
graph TB
    subgraph "Panels Core"
        RPanelsRoot["RPanelsRoot (libr/core/panels.c)"]
        RPanels["RPanels (Current session)"]
        n_panels["n_panels: int"]
        curnode["curnode: int (Focused panel)"]
    end
    
    subgraph "Panel Structure"
        RPanel["RPanel (libr/core/panels.c)"]
        model["RPanelModel* model (Logic and commands)"]
        view["RPanelView* view (Geometry and state)"]
    end
    
    subgraph "Panel Model"
        RPanelModel["RPanelModel"]
        title["title: char*"]
        cmd["cmd: char* (r2 command)"]
    end
    
    subgraph "Panel View"
        RPanelView["RPanelView"]
        pos["pos: RPanelPos (x, y, w, h)"]
    end
    
    RPanelsRoot --> RPanels
    RPanels --> RPanel
    RPanel --> model
    RPanel --> view
```
Sources: [libr/core/panels.c:35-45](), [libr/core/panels.c:116-177]()

The panels system manages layout through:
- **Splitting**: Vertical and horizontal splits.
- **Resizing**: Arrow keys or dedicated shortcuts modify `RPanelPos` geometry ([libr/core/panels.c:100]()).
- **Persistence**: `r_core_panels_save` ([libr/core/panels.c:19]()) and `r_core_panels_load` ([libr/core/panels.c:60]()) serialize panel layouts to JSON configuration files using the `PJ` (Print JSON) utility.

## Panel Command Execution

Each panel's content is generated by executing the command stored in `panel->model->cmd`.

1. **Trigger**: Input or refresh event calls `panels_process` ([libr/core/panels.c:162]()).
2. **Execution**: The command is dispatched to the core.
3. **Rendering**: The output is captured and rendered within the panel's boundaries ([libr/core/panels.c:101]()).
4. **Caching**: Disassembly caches for panels are managed via `pdc_caches` in `RPanelsRoot` ([libr/core/panels.c:124]()).

Sources: [libr/core/panels.c:116-142](), [libr/core/panels.c:160-169]()

## Visual ESIL Debugger

A specialized visual mode for ESIL (Evaluable Strings Intermediate Language) is available via `r_core_visual_esil` ([libr/core/vmenus.c:215]()).

- **Initialization**: Creates a temporary ESIL VM using `visual_esil_new` ([libr/core/vmenus.c:193]()) which sets up the analyzer and register arena ([libr/core/vmenus.c:244]()).
- **Mechanism**: Steps through ESIL expressions and observes register changes. It uses `r_esil_set_pc` ([libr/core/vmenus.c:199]()) to sync with the current core address.
- **Interaction**: Allows manual expression entry or stepping through the current instruction's ESIL string.

Sources: [libr/core/vmenus.c:193-214](), [libr/core/vmenus.c:215-254]()

---

# Page: Graph Visualization

# Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/p/core_agD.c](libr/core/p/core_agD.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_agraph.h](libr/include/r_agraph.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_graph.h](libr/include/r_util/r_graph.h)
- [libr/include/r_util/r_graph_drawable.h](libr/include/r_util/r_graph_drawable.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/graph.c](libr/util/graph.c)
- [libr/util/graph_drawable.c](libr/util/graph_drawable.c)
- [libr/util/print.c](libr/util/print.c)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/Makefile](test/unit/Makefile)
- [test/unit/test_agraph.c](test/unit/test_agraph.c)
- [test/unit/test_anal_class_graph.c](test/unit/test_anal_class_graph.c)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_graph.c](test/unit/test_graph.c)

</details>



The graph visualization system provides ASCII art rendering of control flow graphs (CFG), function call graphs, and other graph-based analysis results. This system enables interactive navigation of program structure through visual representations, offering multiple display modes and layout algorithms optimized for terminal display.

## System Architecture

The graph visualization system centers around the `RAGraph` structure, which manages graph data, layout, rendering, and user interaction. It operates within the `RCore` framework and integrates with the analysis engine to display function structure.

Title: Graph Visualization Data Flow
```mermaid
graph TB
    subgraph "User Input Layer"
        VisualMode["Visual Mode<br/>(V command)"]
        GraphCmd["Graph Commands<br/>(ag* family)"]
    end
    
    subgraph "Graph Management - RAGraph"
        RAGraph["RAGraph Structure<br/>graph state & config"]
        GraphDB["Graph Database<br/>node/edge storage"]
        LayoutEngine["Layout Engine<br/>node positioning"]
        Modes["Display Modes<br/>normal/mini/tiny/summary"]
    end
    
    subgraph "Rendering System"
        Canvas["RConsCanvas<br/>ASCII art buffer"]
        NodeRender["Node Renderer<br/>basic block content"]
        EdgeRender["Edge Renderer<br/>line drawing"]
        Highlighter["Syntax Highlighter<br/>instruction colors"]
    end
    
    subgraph "Data Sources"
        AnalFunc["RAnalFunction<br/>function metadata"]
        BasicBlocks["RAnalBlock<br/>basic blocks"]
        Xrefs["Cross-References<br/>call/jump targets"]
    end
    
    subgraph "Output Layer"
        RCons["RCons<br/>terminal output"]
        Mouse["Mouse Input<br/>scrolling/selection"]
    end
    
    VisualMode --> RAGraph
    GraphCmd --> RAGraph
    
    RAGraph --> GraphDB
    RAGraph --> LayoutEngine
    RAGraph --> Modes
    
    LayoutEngine --> Canvas
    Modes --> NodeRender
    NodeRender --> Canvas
    EdgeRender --> Canvas
    
    AnalFunc --> GraphDB
    BasicBlocks --> GraphDB
    Xrefs --> GraphDB
    
    GraphDB --> NodeRender
    GraphDB --> EdgeRender
    
    Canvas --> RCons
    RAGraph --> Mouse
    Mouse --> RCons
```

**Sources:** [libr/core/cmd_anal.inc.c:42-43](), [libr/include/r_core.h:10-10](), [libr/core/visual.c:85-85]()

## Core Data Structures

### RAGraph and RANode

The `RAGraph` structure maintains all state for graph visualization, including nodes, edges, display configuration, and user interaction state.

Title: RAGraph Code Entity Relationships
```mermaid
classDiagram
    class RAGraph {
        +RGraph *graph
        +RConsCanvas *can
        +RList *nodes
        +RANode *curnode
        +int mode
        +int layout
        +int zoom
        +int x, y
        +int w, h
        +bool is_tiny
        +bool is_dis
        +Sdb *db
        +int movspeed
        +bool need_reload_nodes
        +bool need_set_layout
        +bool need_update_dim
        +int edgemode
        +bool is_callgraph
    }
    
    class RANode {
        +char *title
        +char *body
        +int x, y
        +int w, h
        +ut64 offset
        +RGraphNode *gnode
        +bool is_dummy
        +bool is_reversed
        +bool is_mini
        +Sdb *annotations
    }
    
    class AEdge {
        +RANode *from
        +RANode *to
        +RList *x
        +RList *y
        +bool is_reversed
        +bool is_highlight
    }
    
    class RConsCanvas {
        +int w, h
        +char **b
        +int *blen
        +int *bsize
        +int sx, sy
        +RStrConstPool constpool
    }
    
    RAGraph "1" --> "*" RANode : contains
    RAGraph "1" --> "*" AEdge : renders
    RAGraph "1" --> "1" RConsCanvas : uses
    RANode "1" --> "1" RGraphNode : wraps
```

**Sources:** [libr/include/r_core.h:10-10](), [libr/include/r_core.h:240-291](), [libr/core/visual.c:182-201]()

### Graph Modes

The system supports several distinct display modes, each optimized for different use cases. These are typically toggled via the `p` key in visual graph mode.

| Mode | Enum/Config | Description | Use Case |
|------|------------|-------------|----------|
| Normal | `R_AGRAPH_MODE_NORMAL` | Full disassembly with addresses | Detailed code analysis |
| Offset | `R_AGRAPH_MODE_OFFSET` | Show instruction offsets | Understanding code layout |
| Mini | `R_AGRAPH_MODE_MINI` | Compact block representation | Overview of large functions |
| Tiny | `R_AGRAPH_MODE_TINY` | Minimal single-character blocks | Program structure overview |
| Summary | `R_AGRAPH_MODE_SUMMARY` | Function call summary | High-level control flow |

**Sources:** [libr/include/r_core.h:47-53](), [libr/core/visual.c:105-120]()

## Interactive Navigation

The graph visualization mode provides a comprehensive set of keyboard and mouse controls for navigation and manipulation.

Title: Visual Graph Interaction Loop
```mermaid
sequenceDiagram
    participant User
    participant Main as r_core_visual_graph()
    participant Input as Input Handler
    participant Action as Action Handler
    participant Refresh as Refresh System
    
    User->>Main: Enter visual graph (VV)
    Main->>Main: initialize RAGraph
    Main->>Refresh: initial render
    
    loop Event Loop
        Main->>Input: r_cons_readchar()
        User->>Input: key press
        
        alt Navigation (hjkl)
            Input->>Action: move_current_node()
            Action->>Refresh: update position
        else Mode Change (pP)
            Input->>Action: next/prev mode
            Action->>Refresh: rebuild nodes
        else Seek (g)
            Input->>Action: prompt for address
            Action->>Main: r_core_seek()
            Main->>Refresh: reload graph
        else Zoom (+/-)
            Input->>Action: adjust zoom
            Action->>Refresh: recalculate dims
        end
        
        Refresh->>Main: r_cons_flush()
        Main->>User: display graph
    end
    
    User->>Main: quit (q)
    Main->>Main: cleanup RAGraph
```

**Sources:** [libr/core/visual.c:36-92](), [libr/core/visual.c:172-201]()

## Integration with Analysis Engine

The graph system tightly integrates with the `RAnal` subsystem to visualize function structure and control flow.

### Graph Construction from Analysis

Title: Analysis to Graph Translation
```mermaid
flowchart TD
    Start["agraph_refresh()"] --> GetFunc["Get RAnalFunction<br/>r_anal_get_fcn_in()"]
    GetFunc --> HasFunc{Function<br/>exists?}
    
    HasFunc -->|No| CreateFunc["Analyze function<br/>r_core_anal_fcn()"]
    CreateFunc --> GetFunc
    
    HasFunc -->|Yes| ClearGraph["Clear existing graph<br/>r_graph_reset()"]
    ClearGraph --> IterBBs["Iterate basic blocks<br/>fcn->bbs"]
    
    IterBBs --> CreateNodes["Create RANode per BB<br/>with disassembly"]
    CreateNodes --> BuildEdges["Build edges from<br/>bb->jump/fail"]
    BuildEdges --> AddXrefs["Add cross-references<br/>calls/jumps"]
    
    AddXrefs --> SetEntry["Set entry node<br/>fcn->addr"]
    SetEntry --> Layout["Apply layout algorithm"]
    Layout --> Render["Render to canvas"]
```

**Sources:** [libr/core/canal.c:135-153](), [libr/core/canal.c:242-260](), [libr/core/cmd_anal.inc.c:42-42]()

## Disassembly Rendering and Lines

The system uses `r_disasm_state_t` to manage the rendering of instructions within graph nodes. This includes the logic for drawing control flow lines (jump/call/ret) using specific character sets.

### Character Sets for Lines
Radare2 supports multiple character sets for drawing control flow lines, including ASCII and Unicode variants.

| Type | Set Name | Characters (Vert, Cross, Horiz, Up, Corner) |
|------|----------|---------------------------------------------|
| ASCII | `r_vline_a` | `|`, `|-`, `-`, `:`, `,`, `\`, `/`, `` ` ` |
| Unicode | `r_vline_u` | `│`, `├`, `─`, `╎`, `┘`, `└`, `┌`, `┐` |
| Unicode Curved | `r_vline_uc` | `│`, `├`, `─`, `╎`, `╯`, `╰`, `╭`, `╮` |

**Sources:** [libr/core/disasm.c:26-68](), [libr/core/disasm.c:79-281]()

## Configuration and Customization

The graph visualization system is controlled by configuration variables in the `graph.*` and `asm.*` namespaces. The `r_core_visual_toggle_decompiler_disasm` function specifically manages settings when switching between standard disassembly and graph-optimized views.

| Variable | Target Subsystem | Functionality |
|----------|------------------|---------------|
| `asm.hint.pos` | RAnal / RDisasm | Position of analysis hints |
| `asm.lines` | RDisasm | Toggle control flow lines |
| `asm.indent` | RDisasm | Toggle instruction indentation |
| `asm.bytes` | RDisasm | Show/hide instruction hex bytes |
| `asm.dwarf` | RBin / RAnal | Show/hide DWARF info |

**Sources:** [libr/core/visual.c:172-201](), [libr/core/cconfig.c:117-142]()

## Summary

The graph visualization system provides a powerful interface for understanding program structure through visual representation. Key capabilities include:

- **Multiple display modes** optimized for different analysis tasks (Normal, Mini, Tiny).
- **Interactive navigation** with keyboard (hjkl) and mouse controls.
- **Tight integration** with the analysis engine (`RAnal`) for accurate control flow representation.
- **ASCII and Unicode rendering** via `RConsCanvas` that works in any terminal environment.

**Sources:** [libr/core/visual.c:1-92](), [libr/include/r_core.h:1-291]()

---

# Page: Print Commands and Formatters

# Print Commands and Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/casm.c](libr/core/casm.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/axml.c](libr/util/axml.c)
- [libr/util/bplist.c](libr/util/bplist.c)
- [libr/util/print.c](libr/util/print.c)
- [libr/util/strs_store.c](libr/util/strs_store.c)
- [libr/util/utf16.c](libr/util/utf16.c)
- [test/db/cmd/cmd_ahi](test/db/cmd/cmd_ahi)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cmd_pd](test/db/cmd/cmd_pd)
- [test/db/cmd/cmd_pd2](test/db/cmd/cmd_pd2)
- [test/db/cmd/cmd_pd_bugs](test/db/cmd/cmd_pd_bugs)
- [test/db/cmd/cmd_pdj](test/db/cmd/cmd_pdj)
- [test/db/cmd/cmd_pi](test/db/cmd/cmd_pi)
- [test/db/cmd/cmd_print](test/db/cmd/cmd_print)
- [test/db/cmd/cmd_px](test/db/cmd/cmd_px)
- [test/db/cmd/cmd_search_ad](test/db/cmd/cmd_search_ad)
- [test/db/cmd/midbb](test/db/cmd/midbb)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



## Purpose and Scope

This document describes radare2's print command system and output formatting infrastructure. The print command family (`p*`) provides various ways to display and format data from memory, including hexadecimal dumps, disassembly, strings, and structured representations. The formatting system is built around the `RPrint` utility library and integrates with the console output system (`RCons`).

For information about interactive visual display modes that use these print commands, see [Visual Modes and Panels](6.1). For color configuration in printed output, see [Color Management and Themes](6.4).

## Print Command Architecture

The print command system consists of three main layers: command dispatch, format rendering, and console output.

### System Architecture Diagram
The following diagram associates the natural language concepts of printing with the specific code entities in the `radare2` repository.

```mermaid
graph TB
    User["User Input<br/>(e.g., 'px 64')"]
    r_core_cmd["Command Dispatcher<br/>r_core_cmd()<br/>libr/core/cmd.c"]
    cmd_print["Print Command Handler<br/>cmd_print.inc.c"]
    RPrint["RPrint Utility Struct<br/>libr/include/r_util/r_print.h"]
    r_disasm_state_t["Disasm State Engine<br/>libr/core/disasm.c"]
    RCons["Console Output System<br/>libr/console/r_cons.c"]
    
    User --> r_core_cmd
    r_core_cmd --> cmd_print
    cmd_print --> RPrint
    cmd_print --> r_disasm_state_t
    RPrint --> RCons
    r_disasm_state_t --> RCons
    
    subgraph "Configuration Integration"
        RConfig["RConfig System<br/>libr/core/cconfig.c"]
    end
    
    RPrint -.reads.-> RConfig
    r_disasm_state_t -.reads.-> RConfig
```
Sources: [libr/core/cmd.c:104](), [libr/core/cmd_print.inc.c:9](), [libr/include/r_util/r_print.h:95-177](), [libr/core/disasm.c:79-281]()

### Command Dispatch Flow

Print commands are dispatched through the core command system and routed to specialized handlers in `cmd_print.inc.c`.

```mermaid
sequenceDiagram
    participant U as User
    participant CP as r_core_cmd0 (libr/core/cmd.c)
    participant PH as cmd_print (libr/core/cmd_print.inc.c)
    participant RP as r_print_hexdump (libr/util/print.c)
    participant RC as r_cons_println (libr/console/r_cons.c)
    
    U->>CP: "px 64"
    CP->>CP: Parse command string
    CP->>PH: Call cmd_print()
    PH->>RP: Call RPrint utility function
    RP->>RP: Format buffer to string
    RP->>RC: Output via r_cons_println()
    RC->>RC: Buffer output in context
    CP->>RC: r_cons_flush()
    RC->>U: Final terminal display
```
Sources: [libr/core/cmd.c:104](), [libr/core/cmd_print.inc.c:9-17](), [libr/core/core.c:63-77]()

## Print Command Family

The print commands are organized by output format type. Each command has multiple variants for different display options.

| Command Prefix | Purpose | Key Subcommands |
|---------------|---------|------------------|
| `pa` | Assembly | `pa` (asm to hex), `pad` (hex to asm), `pae` (ESIL) [libr/core/cmd_print.inc.c:20-28]() |
| `p8` | Hexpairs | `p8` (string), `p8j` (JSON), `p8f` (function bytes) [libr/core/cmd_print.inc.c:59-72]() |
| `pc` | Code/Language | `pcc` (C), `pcj` (JSON), `pcp` (Python), `pcy` (Yara) [libr/core/cmd_print.inc.c:95-123]() |
| `ps` | Strings | `psz` (zero-term), `psj` (JSON), `psp` (Pascal) [libr/core/cmd_print.inc.c:30-57]() |
| `pf` | Formatted | `pf` (custom struct), `pfj` (JSON) [libr/core/cmd_print.inc.c:6-7]() |
| `px` | Hexdump | `px` (hex), `pxw` (words), `pxq` (quads), `pxj` (JSON) [libr/core/cmd_print.inc.c:164-174]() |
| `p6` | Base64 | `p6e` (encode), `p6d` (decode) [libr/core/cmd_print.inc.c:125-134]() |
| `pF` | Structured | `pFa` (ASN1), `pFb` (Protobuf), `pFJ` (JWT) [libr/core/cmd_print.inc.c:136-149]() |
| `pri` | Images | `pri1` (bitmap), `pris` (sixel), `prig` (grayscale) [libr/core/cmd_print.inc.c:151-162]() |

Sources: [libr/core/cmd_print.inc.c:20-174]()

### Formatted Printing (`pf`)
The `pf` command allows users to define custom data structures for memory interpretation. It supports a wide variety of format specifiers including bitfields, floats, and quadwords.
Sources: [libr/core/cmd_print.inc.c:6-7]()

## RPrint Utility Library

The `RPrint` structure (defined in `r_util/r_print.h`) provides the core formatting functionality. It maintains state about display preferences and provides utility functions for rendering.

### RPrint Structure

Key fields in the `RPrint` structure include:
- **Configuration**: `flags`, `cols`, `width`, `stride`, `bytespace` [libr/include/r_util/r_print.h:116-125]()
- **Callbacks**: `offname`, `offsize`, `colorfor`, `get_comments` [libr/include/r_util/r_print.h:103-112]()
- **State**: `cur_enabled`, `cur` (cursor), `ocur` (selection end) [libr/include/r_util/r_print.h:127-129]()
- **Formatting**: `datefmt`, `formats` (Sdb for pf formats) [libr/include/r_util/r_print.h:114, 131]()

Sources: [libr/include/r_util/r_print.h:95-177]()

### Print Flags System

Print flags control rendering behavior through a bitfield system:

| Flag | Purpose |
|------|---------|
| `R_PRINT_FLAGS_COLOR` | Enable ANSI colorization |
| `R_PRINT_FLAGS_ADDRMOD` | Show address modifiers |
| `R_PRINT_FLAGS_CURSOR` | Show cursor in hexdump |
| `R_PRINT_FLAGS_HEADER` | Show hexdump header |
| `R_PRINT_FLAGS_OFFSET` | Show offsets/addresses |
| `R_PRINT_FLAGS_USEUTF8` | Use UTF-8 characters (e.g., for ellipsis) |

Sources: [libr/include/r_util/r_print.h:14-38]()

### Utility Functions

The library provides several specialized rendering functions:
- `r_print_bytes`: Formats a buffer into a string based on format and separator [libr/core/cmd_print.inc.c:11-17]().
- `r_print_portionbar`: Renders a colorized horizontal bar showing data distribution [libr/util/print.c:23-58]().
- `r_print_columns`: Renders a vertical histogram-like view of data [libr/util/print.c:60-103]().
- `r_print_stereogram`: Generates 3D ASCII stereograms from memory blocks [libr/util/print.c:192-233]().

## Disassembly Rendering Pipeline

Disassembly printing (`pd`) is managed via `r_disasm_state_t`, which tracks indentation, color states, and configuration-driven visibility.

```mermaid
graph LR
    RAnal["Analysis Engine<br/>(RAnal)"]
    RAsm["Assembler Engine<br/>(RAsm)"]
    r_disasm_state_t["Disasm State Engine<br/>(libr/core/disasm.c)"]
    RCons["Console Output"]

    RAnal --> r_disasm_state_t
    RAsm --> r_disasm_state_t
    r_disasm_state_t --> RCons
```
Sources: [libr/core/disasm.c:79-281]()

The `r_disasm_state_t` structure includes over 100 configuration toggles derived from `asm.*` and `emu.*` variables, such as:
- `show_color`, `show_bytes`, `show_offset` [libr/core/disasm.c:85, 161, 130]()
- `show_emu`, `show_emu_stack`, `show_emu_write` [libr/core/disasm.c:134, 143, 144]()
- `show_lines`, `show_lines_call`, `show_lines_fcn` [libr/core/disasm.c:105, 109, 110]()

## Output Format Types

### JSON Output
Most print commands support a `j` suffix (e.g., `pxj`, `psj`, `p8j`). This is implemented using the `PJ` (Print JSON) API, which ensures valid JSON escaping and structure.
Sources: [libr/core/cmd_print.inc.c:34, 68, 106]()

### Image and Visual Data
Radare2 can render binary data as images directly in the terminal:
- `pri1`: 1 bitmap image [libr/core/cmd_print.inc.c:154]()
- `pris`: Sixel image [libr/core/cmd_print.inc.c:157]()
- `prig`: Greyscale image [libr/core/cmd_print.inc.c:158]()
- `prir`: RGB image [libr/core/cmd_print.inc.c:159]()

Sources: [libr/core/cmd_print.inc.c:151-162](), [libr/util/print.c:235-249]()

---

# Page: Color Management and Themes

# Color Management and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



This document describes radare2's color management and theming system, which provides syntax highlighting and visual customization across the console output. The system handles color representation, palette management, theme loading/saving, terminal capability detection, and ANSI escape code generation.

For information about console I/O and output buffering, see [Console and Output System (RCons)](#2.4). For visual mode rendering that uses these colors, see [Visual Modes and Panels](#6.1).

---

## Color Representation Architecture

The color system uses two parallel representations: an internal RGB-based format (`RConsPalette`) and a string-based format for serialization (`RConsPrintablePalette`). This dual representation enables efficient runtime color operations while maintaining human-readable configuration.

### Color Modes and Capabilities

The color system supports four color modes defined in the `RConsColorMode` enum:

Title: RCons Color Modes and Storage
```mermaid
graph TB
    subgraph "RConsColorMode Enum"
        CM0["COLOR_MODE_DISABLED<br/>Value: 0<br/>No color output"]
        CM1["COLOR_MODE_16<br/>Value: 1<br/>Basic ANSI colors"]
        CM2["COLOR_MODE_256<br/>Value: 2<br/>Extended palette"]
        CM3["COLOR_MODE_16M<br/>Value: 3<br/>True color RGB"]
    end
    
    subgraph "RColor Structure [libr/include/r_cons.h:153-163]"
        RC["RColor<br/>attr: ut8 (bold/italic/etc)<br/>a: ut8 (alpha)<br/>r,g,b: ut8 (RGB)<br/>r2,g2,b2: ut8 (background)<br/>id16: st8 (16-color map)"]
    end
    
    subgraph "Context Storage [libr/include/r_cons.h:436-465]"
        CTX["RConsContext"]
        CMODE["color_mode<br/>(active mode)"]
        CLIMIT["color_limit<br/>(terminal max)"]
    end
    
    CTX --> CMODE
    CTX --> CLIMIT
    
    CM0 --> CMODE
    CM1 --> CMODE
    CM2 --> CMODE
    CM3 --> CMODE
    
    CMODE --> RC
```

**Terminal Capability Detection**

On initialization via `init_cons_context()`, the function `rcons_update_color_limit_from_term()` examines the `TERM` environment variable to determine maximum color capability.

Title: Terminal Capability Detection Logic
```mermaid
flowchart TD
    Start["rcons_update_color_limit_from_term [libr/cons/cons.c:166]"]
    GetEnv["r_sys_getenv('TERM') [libr/cons/cons.c:167]"]
    CheckVal{"TERM value?"}
    
    Dumb["'dumb'"]
    VT["vt100/vt102/vt220/vt200/cons25"]
    Color16["Contains '16color'"]
    Color256["Contains '256color'"]
    Ansi["'ansi' or 'screen'"]
    Default["Other/NULL"]
    
    SetDisabled["color_limit = COLOR_MODE_DISABLED"]
    Set16["color_limit = COLOR_MODE_16"]
    Set256M["color_limit = COLOR_MODE_16M<br/>(most 256color terminals support truecolor)"]
    SetDefault["color_limit = COLOR_MODE_16M"]
    
    Start --> GetEnv
    GetEnv --> CheckVal
    
    CheckVal --> Dumb --> SetDisabled
    CheckVal --> VT --> SetDisabled
    CheckVal --> Color16 --> Set16
    CheckVal --> Color256 --> Set256M
    CheckVal --> Ansi --> Set16
    CheckVal --> Default --> SetDefault
    
    SetDisabled --> End["Store in ctx->color_limit [libr/cons/cons.c:190]"]
    Set16 --> End
    Set256M --> End
    SetDefault --> End
```

Sources: [libr/cons/cons.c:166-192](), [libr/include/r_cons.h:145-163](), [libr/cons/cons.c:194-224]()

### Palette Structure Definitions

The system maintains two synchronized palette representations in `RConsContext`:

| Structure | Purpose | Field Type | Usage |
|-----------|---------|------------|-------|
| `RConsPalette` (cpal) | Runtime colors | `RColor` | ANSI code generation, color operations |
| `RConsPrintablePalette` (pal) | String colors | `char*` | Configuration I/O, user commands, themes |

Both structures are kept synchronized through the `keys[]` array registration system and `pal_refresh()` function. Each color element has a corresponding entry in both structures at calculated offsets using `r_offsetof`.

Title: Palette Color Categories
```mermaid
graph TB
    subgraph "RConsPalette/RConsPrintablePalette [libr/include/r_cons.h:165-321]"
        CPAL["cpal (RConsPalette)<br/>Runtime RColor structs"]
        PAL["pal (RConsPrintablePalette)<br/>String ANSI codes"]
    end
    
    subgraph "Syntax Elements"
        comment["comment"]
        usercomment["usercomment"]
        args["args"]
        num["num"]
        reg["reg"]
        creg["creg"]
        var["var"]
        var_name["var.name"]
        var_type["var.type"]
        var_addr["var.addr"]
    end
    
    subgraph "Code Structure"
        fname["fname"]
        floc["floc"]
        fline["fline"]
        flag["flag"]
        label["label"]
        addr["addr"]
        input["input"]
        help["help"]
        other["other"]
    end
    
    subgraph "Instructions"
        call["call"]
        ucall["ucall"]
        cjmp["cjmp"]
        jmp["jmp"]
        ujmp["ujmp"]
        ret["ret"]
        mov["mov"]
        push["push"]
        pop["pop"]
        nop["nop"]
        swi["swi"]
        cmp["cmp"]
        trap["trap"]
        crypto["crypto"]
    end
    
    subgraph "Data & Bytes"
        bin["bin"]
        btext["btext"]
        invalid["invalid"]
        b0x00["b0x00"]
        b0x7f["b0x7f"]
        b0xff["b0xff"]
    end
    
    subgraph "Graph Colors"
        graph_box["graph_box"]
        graph_box2["graph_box2"]
        graph_box3["graph_box3"]
        graph_box4["graph_box4"]
        graph_true["graph_true"]
        graph_false["graph_false"]
        graph_trufae["graph_trufae"]
        graph_current["graph_current"]
        graph_traced["graph_traced"]
        diff_match["diff.match"]
    end
    
    subgraph "UI Elements"
        prompt["prompt"]
        bgprompt["bgprompt"]
        flow["flow/flow2"]
        gui_cflow["gui.cflow"]
        gui_dataoffset["gui.dataoffset"]
        gui_background["gui.background"]
        gui_border["gui.border"]
        wordhl["wordhl"]
        linehl["linehl"]
        widget_bg["widget.bg"]
    end
    
    CPAL -.synchronized via pal_refresh [libr/cons/pal.c:165].-> PAL
```

Sources: [libr/include/r_cons.h:165-241](), [libr/include/r_cons.h:243-321](), [libr/cons/pal.c:15-96]()

---

## Palette Initialization and Management

### Initialization Sequence

The initialization of the console context sets up the palette. If a parent context is provided (e.g., when spawning a sub-shell), the palette is copied; otherwise, it is initialized to defaults.

Title: Console Palette Initialization Lifecycle
```mermaid
sequenceDiagram
    participant Core as RCore
    participant Cons as RCons
    participant Ctx as RConsContext
    participant Pal as r_cons_pal_init [libr/cons/pal.c]
    
    Core->>Cons: r_cons_new2() [libr/cons/cons.c:239]
    Cons->>Ctx: Allocate RConsContext
    Cons->>Cons: init_cons_context(cons, NULL) [libr/cons/cons.c:194]
    
    Note over Cons,Pal: Initialize color system
    Cons->>Pal: r_cons_pal_init(cons)
    
    Note over Pal: Set default RColor values
    Pal->>Pal: ctx->cpal.comment = RColor_RED
    
    Pal->>Pal: pal_refresh(cons, false) [libr/cons/pal.c:165]
    
    Note over Pal: Convert RColor to strings
    loop For each palette key
        Pal->>Pal: r_cons_rgb_str_mode(cons, NULL, 0, rcolor) [libr/cons/rgb.c:150]
        Pal->>Pal: Store ANSI string in pal
    end
    
    Cons->>Cons: rcons_update_color_limit_from_term(cons)
    Cons-->>Core: RCons ready with palette
```

Sources: [libr/cons/cons.c:194-224](), [libr/cons/cons.c:239-251](), [libr/cons/pal.c:165-198]()

### Core Palette Management

The system uses a key-based registration system in `libr/cons/pal.c` to map color names to structure offsets.

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `r_cons_pal_init()` | Initialize default colors and refresh strings | [libr/cons/pal.c]() |
| `r_cons_pal_copy()` | Copy palette from a parent context | [libr/cons/pal.c]() |
| `r_cons_pal_free()` | Release allocated strings in printable palette | [libr/cons/pal.c]() |
| `pal_refresh()` | Regenerate ANSI strings from `cpal` based on `color_mode` | [libr/cons/pal.c:165-198]() |
| `r_cons_rgb_str_mode()` | Core ANSI escape code generator for different modes | [libr/cons/rgb.c:150-176]() |

**ANSI Generation (`rgb_gen`)**
The `rgb_gen` function handles the specific logic for 16-color, 256-color, and Truecolor (16M) escape sequences.
*   **16 Colors**: Maps RGB to basic ANSI codes (30-37, 90-97) [libr/cons/rgb.c:119-139]().
*   **256 Colors**: Uses `rgb()` lookup/approximation to find index in the 256-color table [libr/cons/rgb.c:113-115]().
*   **16M Colors**: Generates `2;r;g;b` truecolor sequences [libr/cons/rgb.c:116-118]().

Sources: [libr/cons/rgb.c:82-147](), [libr/cons/pal.c:165-198](), [libr/cons/pal.c:15-96]()

---

## Themes and Commands

### The `ec` Command Family
Themes and colors are managed via the `ec` (Eval Color) command family, implemented in the console subsystem.

| Command | Action | Implementation |
|---------|--------|----------------|
| `ec` | List current palette with samples | `r_cons_pal_show()` |
| `ecd` | Reset to default palette | `r_cons_pal_init()` |
| `ecr` | Randomize current palette | `r_cons_pal_random()` |
| `eco` | List/Load themes | Directory scanning |
| `ec*` | Show palette in `ec` command format | `r_cons_pal_list()` |
| `ecp` | Cycle to next theme | `r_cons_pal_next()` |
| `ecn` | Cycle to previous theme | `r_cons_pal_prev()` |

### Grep and Color Highlighting
The `r_cons_grep` system allows for dynamic highlighting of search terms using the `wordhl` color. When `~` is used with a search term, radare2 can highlight the matches in the output buffer.

Sources: [libr/cons/grep.c:112-243](), [libr/cons/pal.c:170-185](), [test/db/cmd/cmd_ec:1-15]()

---

## Advanced Visual Features

### Rainbow Mode
Radare2 supports a "rainbow" palette where colors are assigned dynamically to different elements (e.g., function blocks or graph edges) to improve visual distinction.
*   `r_cons_rainbow_new()`: Allocates the rainbow palette array [libr/cons/pal.c:185]().
*   `pal_refresh()`: When `rain` is true, it populates the rainbow array with distinct colors found in the current palette [libr/cons/pal.c:180-197]().

### HUD (Heads-Up Display)
The HUD system (`r_cons_hud`) uses colors to highlight matching characters as the user types a filter. It uses `Color_GREEN` to emphasize matching parts of the strings.

Sources: [libr/cons/hud.c:227-252](), [libr/cons/pal.c:180-197]()

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/core/cmd_api.c](libr/core/cmd_api.c)
- [libr/include/r_cmd.h](libr/include/r_cmd.h)
- [libr/include/r_core_priv.h](libr/include/r_core_priv.h)
- [libr/include/r_util.h](libr/include/r_util.h)
- [libr/include/r_util/r_mem.h](libr/include/r_util/r_mem.h)
- [libr/include/r_util/r_str.h](libr/include/r_util/r_str.h)
- [libr/include/r_util/r_table.h](libr/include/r_util/r_table.h)
- [libr/include/r_util/r_trie.h](libr/include/r_util/r_trie.h)
- [libr/util/Makefile](libr/util/Makefile)
- [libr/util/markdown.c](libr/util/markdown.c)
- [libr/util/mem.c](libr/util/mem.c)
- [libr/util/meson.build](libr/util/meson.build)
- [libr/util/str.c](libr/util/str.c)
- [libr/util/table.c](libr/util/table.c)
- [libr/util/trie.c](libr/util/trie.c)
- [test/db/cmd/cmd_ab](test/db/cmd/cmd_ab)
- [test/db/cmd/cmd_p-](test/db/cmd/cmd_p-)
- [test/db/cmd/cmd_table](test/db/cmd/cmd_table)
- [test/unit/meson.build](test/unit/meson.build)
- [test/unit/test_cmd_api.c](test/unit/test_cmd_api.c)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_table.c](test/unit/test_table.c)
- [test/unit/test_trie.c](test/unit/test_trie.c)

</details>



The utility libraries (`libr_util` / `r_util`) provide foundational operations used throughout radare2. These libraries implement string manipulation, data structures, system operations, file I/O, character encoding, compression, and sandboxing. All other radare2 components depend on these utilities.

**Key Components:**
- **String Operations** (`r_str`): String manipulation, escaping, tokenization, hashing.
- **Data Structures**: `RVec`, `RList`, `RRBTree`, `RIntervalTree`, `HtPP`, `HtUP`, `RTrie`.
- **System Operations** (`r_sys`): Process management, environment variables, command execution.
- **File Operations** (`r_file`, `RBuffer`): File I/O, memory mapping, buffer management.
- **Character Sets** (`RCharset`): Encoding/decoding for EBCDIC, JIS7, Pokemon, and other character sets.
- **Compression** (`r_lz4`): LZ4 compression/decompression.
- **Base Encoding**: Base32, Base36, Base64, Base85, Base91.
- **ID Management** (`RIDPool`): Efficient allocation and reuse of integer IDs.
- **Sandbox** (`r_sandbox`): Security controls for untrusted binaries.

**Sources:** [libr/include/r_util.h:1-110](), [libr/util/meson.build:1-118](), [libr/util/Makefile:1-21]()

## Utility Library Architecture

The utility libraries are organized into several functional domains. All components are compiled into `libr_util.so` (or `r_util.dll` on Windows) and accessed through `r_util.h`.

**Utility Library Organization**

```mermaid
graph TB
    subgraph "Layer 5: Core & Analysis"
        RCore["RCore"]
        RAnal["RAnal"]
        RBin["RBin"]
        RIO["RIO"]
        RDebug["RDebug"]
    end
    
    subgraph "Layer 1: RUtil Foundation"
        subgraph "String & Text"
            r_str["str.c<br/>r_str_*()"]
            r_strbuf["strbuf.c<br/>RStrBuf"]
            r_strpool["strpool.c<br/>RStrpool"]
            r_markdown["markdown.c<br/>r_str_md2txt()"]
        end
        
        subgraph "Data Structures"
            r_list["list.c<br/>RList"]
            r_vec["r_vec.h<br/>RVec*"]
            r_rbtree["rbtree.c<br/>RRBTree"]
            r_ht["ht_*.c<br/>HtPP/HtUP"]
            r_trie["trie.c<br/>RTrie"]
        end
        
        subgraph "System & I/O"
            r_sys["sys.c<br/>r_sys_*()"]
            r_file["file.c<br/>r_file_*()"]
            r_buf["buf.c<br/>RBuffer"]
            r_syscmd["syscmd.c<br/>r_syscmd_*()"]
        end
        
        subgraph "Utilities"
            r_idpool["idpool.c<br/>RIDPool"]
            r_charset["r_str.h<br/>RCharset"]
            r_table["table.c<br/>RTable"]
            r_sandbox["sandbox.c<br/>r_sandbox_*()"]
        end
    end
    
    RCore --> r_str
    RCore --> r_list
    RCore --> r_sys
    RCore --> r_sandbox
    RCore --> r_trie
    
    RAnal --> r_str
    RAnal --> r_rbtree
    RAnal --> r_idpool
    
    RBin --> r_charset
    RBin --> r_buf
    RBin --> r_vec
    
    RIO --> r_file
    RIO --> r_buf
    RIO --> r_ht
    
    RDebug --> r_sys
    RDebug --> r_list
```

**Build System:** The library is built using Meson. All source files in `libr/util/` are compiled into a single shared library `r_util`. The header files in `libr/include/r_util/` define the public API.

**Sources:** [libr/util/meson.build:1-153](), [libr/include/r_util.h:1-110](), [libr/util/Makefile:1-21]()

## String Manipulation Library (r_str)

The `r_str` library provides comprehensive string manipulation functions used throughout radare2. It handles both ASCII and Unicode strings, with support for various escape sequences and encoding conversions. For details, see [String Utilities (r_str)](#7.1).

### Core String Operations

```mermaid
graph LR
    subgraph "String Creation"
        r_str_new["r_str_new()"]
        r_str_newf["r_str_newf()"]
        r_str_newlen["r_str_newlen()"]
    end
    
    subgraph "String Modification"
        r_str_replace["r_str_replace()"]
        r_str_case["r_str_case()"]
        r_str_trim["r_str_trim()"]
        r_str_remove_char["r_str_remove_char()"]
    end
    
    subgraph "String Analysis"
        r_str_eq["r_str_eq()"]
        r_str_eqi["r_str_eqi()"]
        r_str_casecmp["r_str_casecmp()"]
        r_str_bits["r_str_bits()"]
    end
    
    subgraph "Memory Structures"
        RString["RString"]
        RStrBuf["RStrBuf"]
        RStringSlice["RStringSlice"]
    end
    
    r_str_new --> RString
    r_str_newf --> RString
    r_str_replace --> RString
```

**String Comparison and Equality**

The library provides multiple comparison functions for different use cases:

| Function | Purpose | Case-Sensitive |
|----------|---------|----------------|
| `r_str_eq()` | Exact string equality | Yes |
| `r_str_eqi()` | Case-insensitive equality | No |
| `r_str_casecmp()` | Lexicographic comparison | No |
| `r_str_ncasecmp()` | Bounded case-insensitive comparison | No |

**Sources:** [libr/util/str.c:49-78](), [libr/include/r_util/r_str.h:101-102](), [libr/include/r_util/r_str.h:25-31]()

### String Replacement and Substitution

The replacement functions support both simple character swaps and complex substring substitutions:

| Function | Behavior | Global |
|----------|----------|--------|
| `r_str_replace_ch()` | Replace character `a` with `b` | Optional |
| `r_str_replace_char()` | Replace all occurrences of char | Always |
| `r_str_replace_char_once()` | Replace first occurrence of char | No |
| `r_str_remove_char()` | Remove all instances of char | Always |
| `r_str_replace()` | Substring replacement (allocates) | Optional |

**Sources:** [libr/util/str.c:82-124](), [libr/include/r_util/r_str.h:133-147](), [test/unit/test_str.c:85-114]()

### Numeric and Permission Conversions

Radare2 includes utilities for converting bitstreams and Unix-style permissions:
- `r_str_bits()`: Converts a buffer to a bitstring representation [libr/util/str.c:138-158]().
- `r_str_bits64()`: Converts a `ut64` to a bitstring [libr/util/str.c:189-200]().
- `r_str_rwx()`: Parses a string like "rwx" into an integer bitmask [libr/util/str.c:226-242]().
- `r_str_perm()`: Converts an integer bitmask back to a string (e.g., `7` to `rwx`) [libr/util/str.c:248-254]().

**Sources:** [libr/util/str.c:138-254](), [libr/include/r_util/r_str.h:140-150]()

## Character Set Encoding (RCharset)

The `RCharset` system provides character mapping trees and conversion functions for various encodings, including legacy and game-specific formats. For details, see [Character Set Encoding](#7.2).

**Key Features:**
- **RCharsetRune**: A tree-based mapping structure for character-to-hex and hex-to-character lookups [libr/include/r_util/r_str.h:50-55]().
- **Conversion**: `r_charset_decode_str()` and `r_charset_encode_str()` handle the actual data transformation [libr/include/r_util/r_str.h:80-81]().
- **Persistence**: Integration with `Sdb` for loading character maps from external files [libr/include/r_util/r_str.h:57-64]().

**Sources:** [libr/include/r_util/r_str.h:50-89]()

## File and System Operations

This domain covers file I/O, process execution, and numeric parsing. For details, see [File and System Operations](#7.3).

### System and Filesystem
- **r_sys**: Platform-abstracted utilities for environment variables, process forking, and system command execution [libr/include/r_util.h:77]().
- **r_file**: High-level file operations, including path manipulation (`r_file_new`) and directory traversal [libr/include/r_util.h:52](), [test/unit/test_str.c:14-22]().
- **r_sandbox**: Security layer to restrict file and system access during analysis [libr/include/r_util.h:66]().

### Data Presentation and Formatting
- **RTable**: A powerful table rendering engine supporting multiple output modes (JSON, CSV, HTML, Fancy ASCII) [libr/util/table.c:159-173]().
- **RMarkdown**: Markdown to text rendering with color and UTF-8 support [libr/util/markdown.c:24-47](), [test/unit/test_str.c:34-75]().

**Sources:** [libr/util/table.c:14-32](), [libr/include/r_util.h:44-74](), [libr/util/markdown.c:1-224]()

## Data Structures and Memory

Radare2 implements several custom data structures in `libr_util`:
- **RList**: Doubly-linked list used for plugin lists and object collections [libr/include/r_util.h:9]().
- **RVec**: Type-safe dynamic vectors [libr/include/r_util/r_str.h:39]().
- **RRBTree**: Red-black tree for efficient searching [libr/include/r_util.h:35]().
- **RTrie**: Prefix tree used for command handler registration [libr/core/cmd_api.c:91](), [libr/include/r_cmd.h:107]().
- **RIDPool**: Efficient allocation and reuse of integer IDs [libr/include/r_util.h:83]().

**Sources:** [libr/util/meson.build:1-118](), [libr/include/r_util.h:9-15](), [libr/include/r_cmd.h:96-108]()

## Summary of Child Pages

| Page | Description |
|------|-------------|
| [String Utilities (r_str)](#7.1) | Details on `RString`, `RStrBuf`, and the extensive `r_str_*` API for manipulation and tokenization. |
| [Character Set Encoding](#7.2) | Deep dive into `RCharset`, supported encodings (EBCDIC, JIS), and the SDB-backed mapping system. |
| [File and System Operations](#7.3) | Documentation for `r_file`, `r_sys`, `r_num`, `r_buf`, threading primitives, and the `rahash2` hashing system. |

**Sources:** [libr/include/r_util.h:1-114](), [libr/util/meson.build:1-181]()

---

# Page: String Utilities (r_str)

# String Utilities (r_str)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/include/r_util/r_mem.h](libr/include/r_util/r_mem.h)
- [libr/include/r_util/r_range.h](libr/include/r_util/r_range.h)
- [libr/include/r_util/r_str.h](libr/include/r_util/r_str.h)
- [libr/include/r_util/r_strbuf.h](libr/include/r_util/r_strbuf.h)
- [libr/include/r_util/r_table.h](libr/include/r_util/r_table.h)
- [libr/util/markdown.c](libr/util/markdown.c)
- [libr/util/mem.c](libr/util/mem.c)
- [libr/util/range.c](libr/util/range.c)
- [libr/util/str.c](libr/util/str.c)
- [libr/util/strbuf.c](libr/util/strbuf.c)
- [libr/util/table.c](libr/util/table.c)
- [test/db/cmd/cmd_ab](test/db/cmd/cmd_ab)
- [test/db/cmd/cmd_p-](test/db/cmd/cmd_p-)
- [test/db/cmd/cmd_table](test/db/cmd/cmd_table)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_strbuf.c](test/unit/test_strbuf.c)
- [test/unit/test_table.c](test/unit/test_table.c)

</details>



## Purpose and Scope

This document covers the string utility library (`r_str`) within radare2's `r_util` subsystem. The library provides comprehensive string manipulation, parsing, encoding, and transformation functions used throughout the codebase. This includes basic C-string operations, tokenization, escaping/unescaping, character set conversions, ANSI code processing, and specialized string buffer types like `RStrBuf`.

For information about character set encoding systems and charset databases, see [Character Set Encoding](7.2).  
For file I/O and system-level string operations, see [File and System Operations](7.3).

## Architecture Overview

The string utilities are implemented primarily in `libr/util/str.c` and `libr/util/strbuf.c`, and exposed through `libr/include/r_util/r_str.h` and `libr/include/r_util/r_strbuf.h`. The library is compiled into `r_util` and serves as a foundational dependency for nearly all radare2 components.

### Core Component Organization

```mermaid
graph TB
    subgraph "String Operations API"
        BasicOps["Basic Operations<br/>r_str_eq, r_str_casecmp<br/>r_str_lchr, r_str_nstr"]
        Creation["String Creation<br/>r_str_new, r_str_newf<br/>r_str_ndup, r_str_append"]
        Modification["String Modification<br/>r_str_replace, r_str_trim<br/>r_str_reverse, r_str_remove_char"]
    end
    
    subgraph "Parsing & Tokenization"
        Tokenize["Tokenization<br/>r_str_split, r_str_word_set0<br/>r_str_word_set0_stack"]
        Extract["Token Extraction<br/>r_str_word_get0<br/>r_str_split_vec"]
    end
    
    subgraph "Encoding & Escaping"
        Escape["Escape Functions<br/>r_str_escape, r_str_unescape<br/>r_str_escape_sh, r_str_escape_sql"]
        UTF["UTF Processing<br/>r_str_escape_utf8<br/>r_str_escape_utf16le"]
        URI["URI Encoding<br/>r_str_uri_encode<br/>r_str_uri_decode"]
    end
    
    subgraph "Specialized Processing"
        ANSI["ANSI Code Handling<br/>r_str_ansi_strip<br/>r_str_ansi_filter, r_str_ansi_len"]
        Charset["Character Sets<br/>RCharset, r_charset_encode_str<br/>r_charset_decode_str"]
    end
    
    subgraph "Data Structures"
        RString["RString<br/>String buffer with<br/>small-string optimization"]
        RStrBuf["RStrBuf<br/>Dynamic string buffer<br/>with adaptive growth"]
        RStringSlice["RStringSlice<br/>Token position tracking<br/>from, to fields"]
        RCharset["RCharset<br/>Character encoding DB<br/>RCharsetRune tree"]
    end
    
    subgraph "Utility Functions"
        Bits["Bit Operations<br/>r_str_bits, r_str_bits64<br/>r_str_rwx, r_str_perm"]
        Hash["Hash Functions<br/>r_str_hash<br/>r_str_hash64"]
    end
    
    BasicOps --> Modification
    Creation --> RString
    Creation --> RStrBuf
    Tokenize --> RStringSlice
    Escape --> UTF
    Escape --> URI
    ANSI --> Modification
    Charset --> RCharset
```

Sources: [libr/util/str.c:1-106](), [libr/include/r_util/r_str.h:1-120](), [libr/util/strbuf.c:1-19]()

## Basic String Operations

### String Comparison Functions

The library provides a suite of comparison functions with different semantics:

| Function | Case Sensitive | Null-Safe | Comparison Type |
|----------|---------------|-----------|-----------------|
| `r_str_eq` | Yes | Yes | Equality only |
| `r_str_eqi` | No | Yes | Equality only |
| `r_str_casecmp` | No | Partial | Full comparison |
| `r_str_ncasecmp` | No | No | Limited length |

**Implementation Details:**

- **`r_str_eq(s1, s2)`** [libr/util/str.c:49-51]() - Simple equality check with NULL guards, returns boolean.
- **`r_str_eqi(s1, s2)`** [libr/util/str.c:54-56]() - Case-insensitive equality using `r_str_casecmp`.
- **`r_str_casecmp(s1, s2)`** [libr/util/str.c:58-70]() - Platform abstraction over `strcasecmp` (POSIX) or `stricmp` (MSVC).
- **`r_str_ncasecmp(s1, s2, n)`** [libr/util/str.c:72-78]() - Limited length case-insensitive comparison.

Sources: [libr/util/str.c:49-78](), [libr/include/r_util/r_str.h:101-102]()

### String Search Operations

```mermaid
graph LR
    InputString["Input String"]
    
    subgraph "Forward Search Functions"
        r_str_nchr["r_str_nchr<br/>char in maxlen bytes"]
        r_str_nstr["r_str_nstr<br/>substring in maxlen"]
    end
    
    subgraph "Reverse Search Functions"
        r_str_rchr["r_str_rchr<br/>last char before ptr"]
        r_str_rstr["r_str_rstr<br/>last substring"]
    end
    
    InputString --> r_str_nchr
    InputString --> r_str_nstr
    InputString --> r_str_rchr
    InputString --> r_str_rstr
```

**Key Search Functions:**

- **`r_str_nchr(str, chr, maxlen)`** [libr/include/r_util/r_str.h:98]() - Forward search for a character with a length limit.
- **`r_str_rchr(base, p, ch)`** [libr/include/r_util/r_str.h:97]() - Reverse search for a character starting from a specific pointer.
- **`r_str_rstr(base, p)`** [libr/include/r_util/r_str.h:95]() - Finds the last occurrence of a substring.

Sources: [libr/include/r_util/r_str.h:95-98]()

### String Creation and Memory Management

- **`r_str_new(str)`** [libr/include/r_util/r_str.h:157]() - Duplicates a string.
- **`r_str_newf(fmt, ...)`** [libr/include/r_util/r_str.h:165]() - Creates a new formatted string.
- **`r_str_newlen(str, len)`** [libr/include/r_util/r_str.h:168]() - Creates a new string of a specific length.

Sources: [libr/include/r_util/r_str.h:157-168]()

## String Tokenization

### Tokenization Function Taxonomy

```mermaid
graph TB
    InputStr["Input String"]
    
    subgraph "In-Place Tokenization"
        r_str_split["r_str_split(str, ch)<br/>Replace delimiter with NULL<br/>Returns: token count"]
    end
    
    subgraph "Allocating Tokenization"
        r_str_split_vec["r_str_split_vec(str, c, n)<br/>Returns: RVecStringSlice"]
        r_str_split_list["r_str_split_list(str, c, n)<br/>Returns: RList of strings"]
        r_str_split_duplist["r_str_split_duplist(str, c, trim)<br/>Returns: RList (duplicated)"]
        r_str_split_lines["r_str_split_lines(str, count)<br/>Returns: array of positions"]
    end
    
    InputStr --> r_str_split
    InputStr --> r_str_split_vec
    InputStr --> r_str_split_list
    InputStr --> r_str_split_duplist
    InputStr --> r_str_split_lines
```

### Vector-Based Tokenization

**`RStringSlice` Structure** [libr/include/r_util/r_str.h:34-37]():
```c
typedef struct {
	ut16 from;
	ut16 to;
} RStringSlice;
```

- **`r_str_split_vec(str, c, n)`** [libr/include/r_util/r_str.h:129]() - Returns an `RVecStringSlice` containing position information for each token. This is memory-efficient as it avoids duplicating strings.
- **`r_str_slice(str, s)`** [libr/include/r_util/r_str.h:125]() - Extracts a substring from a string using an `RStringSlice`.

Sources: [libr/include/r_util/r_str.h:34-129]()

## String Replacement

### Replacement Function Overview

```mermaid
graph TB
    subgraph "Basic Replacement"
        r_str_replace["r_str_replace(str, key, val, g)<br/>Basic substring replacement"]
        r_str_replace_all["r_str_replace_all(str, key, val)<br/>Replace all occurrences"]
    end
    
    subgraph "Character Replacement"
        r_str_replace_ch["r_str_replace_ch(s, a, b, global)<br/>Character replacement"]
        r_str_replace_char["r_str_replace_char(s, a, b)<br/>Replace all occurrences"]
        r_str_replace_char_once["r_str_replace_char_once(s, a, b)<br/>Replace first occurrence"]
        r_str_remove_char["r_str_remove_char(str, c)<br/>Remove all instances"]
    end
```

### Character-Level Replacement

- **`r_str_replace_ch(s, a, b, global)`** [libr/util/str.c:82-106]() - In-place character replacement. If `b` is `0` (NULL), it removes character `a`. The `global` flag determines if all occurrences or just the first one are replaced.
- **`r_str_replace_char(s, a, b)`** [libr/util/str.c:112-114]() - Replaces all occurrences of character `a` with `b`.
- **`r_str_replace_char_once(s, a, b)`** [libr/util/str.c:108-110]() - Replaces only the first occurrence of character `a` with `b`.
- **`r_str_remove_char(str, c)`** [libr/util/str.c:116-124]() - Removes all occurrences of character `c` using `memmove`.

Sources: [libr/util/str.c:82-124](), [libr/include/r_util/r_str.h:144-147]()

## RStrBuf: Dynamic String Buffer

`RStrBuf` is a specialized dynamic string buffer designed for efficient string building with adaptive growth and small-string optimization.

### Structure Definition

```mermaid
classDiagram
    class RStrBuf {
        +char[32] buf
        +size_t len
        +char* ptr
        +size_t ptrlen
        +bool weakref
    }
    note for RStrBuf "buf[32] is used for small strings.\nptr is used for larger strings via heap allocation."
```

### Adaptive Growth Mechanism

`RStrBuf` uses an adaptive growth algorithm called `growlog` to minimize reallocations while avoiding sharp size-class boundaries.

- **`growlog(cap, required)`** [libr/util/strbuf.c:8-19]() - Increases capacity by ~12.5% or more if the required size is significantly larger. It adds a small slack (64 bytes for small buffers, or 1/16th for larger ones) to avoid hitting allocator limits exactly.

### Key RStrBuf Functions

| Function | Description |
|----------|-------------|
| `r_strbuf_new(str)` | Allocates and initializes a new RStrBuf [libr/util/strbuf.c:55-61]() |
| `r_strbuf_init(sb)` | Initializes an existing RStrBuf structure [libr/util/strbuf.c:96-99]() |
| `r_strbuf_set(sb, s)` | Sets the buffer content to string `s` [libr/util/strbuf.c:230-242]() |
| `r_strbuf_append(sb, s)` | Appends string `s` to the buffer [libr/util/strbuf.c:283-286]() |
| `r_strbuf_get(sb)` | Returns the current string pointer [libr/util/strbuf.c:487-489]() |
| `r_strbuf_fini(sb)` | Frees internal heap allocation [libr/util/strbuf.c:496-501]() |

Sources: [libr/util/strbuf.c:1-300](), [libr/include/r_util/r_strbuf.h:11-54]()

## Utility Functions

### Bit String Operations

- **`r_str_bits(strout, buf, len, bitz)`** [libr/util/str.c:138-158]() - Converts a buffer of bytes into a bit string representation. If `bitz` is provided, it uses the characters in `bitz` to represent set bits.
- **`r_str_bits64(strout, in)`** [libr/util/str.c:189-200]() - Converts a `ut64` value into a bit string, trimmed to 8-bit boundaries using `trimbits`.
- **`r_str_bits_from_string(buf, bitz)`** [libr/util/str.c:206-222]() - Parses a string and returns a `ut64` where bits are set based on the characters found in the `bitz` alphabet.

Sources: [libr/util/str.c:138-222]()

### Permission String Handling

Radare2 uses a bitmask to represent permissions (rwx).

- **`r_str_rwx(str)`** [libr/util/str.c:226-242]() - Converts a string like "rwx", "rx", or "7" into an integer bitmask.
- **`r_str_perm(perm, with_dash)`** [libr/util/str.c:248-254]() - Converts an integer bitmask into a symbolic permission string (e.g., "-rwx" or "rwx").

Sources: [libr/util/str.c:226-254]()

### Case Modification

- **`r_str_case(str, up)`** [libr/util/str.c:268-279]() - In-place modification of string case. If `up` is true, it converts to uppercase; otherwise, to lowercase. It specifically avoids upcasing the 'x' in '0x' hex prefixes [libr/util/str.c:271]().

Sources: [libr/util/str.c:268-279]()

## Character Set Support (RCharset)

The `RCharset` system manages character mappings and encodings, allowing radare2 to handle non-standard or game-specific encodings.

### RCharset Architecture

```mermaid
graph TB
    subgraph "RCharset Entities"
        rc["RCharset Structure<br/>libr/include/r_util/r_str.h"]
        rcr["RCharsetRune Node<br/>Binary Search Tree"]
    end
    
    subgraph "Operations"
        encode["r_charset_encode_str<br/>String to Bytes"]
        decode["r_charset_decode_str<br/>Bytes to String"]
    end
    
    rc --> rcr
    encode --> rc
    decode --> rc
```

- **`RCharset`** [libr/include/r_util/r_str.h:57-64]() - Holds Sdb databases for character-to-hex mappings and a binary tree for custom charsets.
- **`r_charset_encode_str`** [libr/include/r_util/r_str.h:80]() - Encodes a character string into its byte representation based on the loaded charset.
- **`r_charset_decode_str`** [libr/include/r_util/r_str.h:81]() - Decodes bytes back into a human-readable string.

Sources: [libr/include/r_util/r_str.h:50-89]()

## Markdown Rendering

The `r_str` library includes a Markdown to text renderer (`r_str_md2txt`) which supports ANSI color output and UTF-8 box-drawing characters for tables.

- **Table Rendering**: Implemented in `md_render_table` [libr/util/markdown.c:126-224](), it uses the `RTable` utility to format Markdown tables into aligned text or fancy Unicode tables.
- **Emphasis**: Handles bold (`**`), italic (`*`), and strikethrough (`~~`) by injecting ANSI escape codes [libr/util/markdown.c:226-289]().
- **Code Blocks**: Formats inline and fenced code blocks with specific background colors if requested [libr/util/markdown.c:299]().

Sources: [libr/util/markdown.c:1-299](), [test/unit/test_str.c:34-75]()

---

# Page: Character Set Encoding

# Character Set Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/include/r_muta.h](libr/include/r_muta.h)
- [libr/main/rahash2.c](libr/main/rahash2.c)
- [libr/muta/meson.build](libr/muta/meson.build)
- [libr/muta/muta.c](libr/muta/muta.c)
- [libr/muta/p/Makefile](libr/muta/p/Makefile)
- [man/rahash2.1](man/rahash2.1)
- [test/db/cmd/hash](test/db/cmd/hash)
- [test/db/tools/rahash2](test/db/tools/rahash2)

</details>



## Purpose and Scope

The Character Set Encoding system provides support for converting between different character encodings beyond standard ASCII and Unicode. This system enables radare2 to correctly display and interpret strings from binaries that use alternative character encodings such as EBCDIC, JIS, Pokemon Game Boy encodings, and various legacy code pages.

**Note**: For standard Unicode encodings (UTF-8, UTF-16, UTF-32), see the `RStrEnc` enumeration [libr/include/r_util/r_str.h:15-23]() and related UTF conversion functions in the [String Utilities](7.1) page. This document focuses on the `RCharset` system for custom and legacy character sets, which is integrated into the `RMuta` plugin system.

Sources: [libr/include/r_util/r_str.h:50-82](), [libr/include/r_muta.h:60-68]()

---

## Core Architecture

The character set system consists of the `RCharset` management structure, the `RCharsetRune` binary tree for character mapping, and the `RMuta` plugin architecture which provides a unified interface for hash, crypto, and character set operations.

### System Components

Title: RCharset and RMuta Plugin Integration
```mermaid
graph TB
    subgraph "RMuta Subsystem [libr/muta]"
        RMuta["RMuta<br/>Main API"]
        LibStore["RLibStore<br/>Plugin Management"]
        Session["RMutaSession<br/>Context"]
    end

    subgraph "Charset Plugins [R_MUTA_TYPE_CHARSET]"
        P_EBCDIC["r_muta_plugin_charset_ebcdic37"]
        P_POKEMON["r_muta_plugin_charset_pokemon"]
        P_JIS["r_muta_plugin_charset_jis7"]
        P_ASCII["r_muta_plugin_charset_ascii"]
    end
    
    subgraph "RCharset Structure [r_charset_t]"
        RCharset["RCharset<br/>Management"]
        DB1["Sdb *db<br/>Hex-to-Char Map"]
        Tree["RCharsetRune *custom_charset<br/>Binary Search Tree"]
    end
    
    RMuta --> LibStore
    LibStore --> P_EBCDIC
    LibStore --> P_POKEMON
    LibStore --> P_JIS
    LibStore --> P_ASCII
    
    Session --> RMuta
    RCharset --> DB1
    RCharset --> Tree
```

Sources: [libr/include/r_muta.h:36-58](), [libr/include/r_muta.h:166-187](), [libr/muta/muta.c:25-29]()

### Data Structures

**RMutaPlugin Structure**

The `RMutaPlugin` represents a generic transformation plugin, including character sets [libr/include/r_muta.h:73-92]():

| Field | Type | Purpose |
|-------|------|---------|
| `meta` | `RPluginMeta` | Plugin name, description, and author [libr/include/r_muta.h:74]() |
| `type` | `RMutaType` | Set to `R_MUTA_TYPE_CHARSET` for character sets [libr/include/r_muta.h:77]() |
| `decode` | `function` | Callback to convert encoded bytes to string [libr/include/r_muta.h:90]() |
| `update` | `function` | Incremental processing callback [libr/include/r_muta.h:85]() |

**RCharset Structure**

The `RCharset` structure (aliased from `struct r_charset_t`) manages the active character set configuration [libr/include/r_util/r_str.h:57-64]():

| Field | Type | Purpose |
|-------|------|---------|
| `loaded` | `bool` | Indicates if a charset is currently loaded [libr/include/r_util/r_str.h:58]() |
| `db` | `Sdb*` | Database mapping hex values to characters (decode) [libr/include/r_util/r_str.h:59]() |
| `custom_charset` | `RCharsetRune*` | Root of binary search tree for custom mappings [libr/include/r_util/r_str.h:61]() |

Sources: [libr/include/r_muta.h:73-92](), [libr/include/r_util/r_str.h:50-64]()

---

## Supported Character Sets

Character sets are implemented as `RMuta` plugins. You can list them using `rahash2 -L` [man/rahash2.1:60-61]().

### Common Encodings
- **EBCDIC**: `ebcdic37` (Extended Binary Coded Decimal Interchange Code) [libr/muta/p/muta_charset_ebcdic37.c]()
- **JIS**: `jis7` (7-bit Roman) and `katakana`/`hiragana` stubs [libr/muta/p/muta_charset_jis7.c]()
- **Pokemon**: `pokemon` (Gen 1) and `pokered` (Pokemon Red specific) [libr/muta/p/muta_charset_pokemon.c]()
- **Legacy PC**: `ascii.ansi`, `ascii.oem`, and various ISO-8859 variants [libr/muta/p/muta_charset_iso8859_1.c]()

### Conversion Flow

Title: RMuta Conversion Pipeline
```mermaid
graph LR
    subgraph "Input Space"
        Data["Raw Buffer"]
        Algo["Charset Name<br/>(e.g. 'ebcdic37')"]
    end

    subgraph "Code Entity Space [libr/muta/muta_process.c]"
        Process["r_muta_process()"]
        Find["r_muta_find()"]
        Session["r_muta_session_new()"]
        Update["r_muta_session_update()"]
        End["r_muta_session_end()"]
    end

    subgraph "Output Space"
        Result["RMutaResult"]
        OutBuf["result.output"]
    end

    Data --> Process
    Algo --> Find
    Find --> Session
    Session --> Update
    Update --> End
    End --> Result
    Result --> OutBuf
```

Sources: [libr/muta/muta_process.c:131-133](), [libr/muta/muta.c:45-82](), [libr/include/r_muta.h:26-34]()

---

## API Reference

### RMuta Session Management

The primary way to perform character set conversion is through the `RMutaSession` API [libr/include/r_muta.h:102-121]():

- `r_muta_new()`: Initializes the muta subsystem and loads plugins [libr/muta/muta.c:32-36]().
- `r_muta_use()`: Finds a plugin by name and creates a session [libr/muta/muta.c:94-106]().
- `r_muta_process_simple()`: A high-level wrapper for one-shot conversions [libr/include/r_muta.h:128]().
- `r_muta_session_decode_string()`: Specialized for character set decoding with a callback [libr/include/r_muta.h:125]().

### RCharset Management

For low-level mapping manipulation:
- `r_charset_new()`: Creates a new `RCharset` instance [libr/include/r_util/r_str.h:69]().
- `r_charset_open()`: Opens a charset by name, loading its Sdb definitions [libr/include/r_util/r_str.h:75]().
- `r_charset_decode_str()`: Decodes bytes into a string using the loaded charset [libr/include/r_util/r_str.h:74]().

Sources: [libr/include/r_muta.h:102-128](), [libr/muta/muta.c:32-106](), [libr/include/r_util/r_str.h:69-78]()

---

## rahash2: The Command Line Interface

`rahash2` is the primary tool for interacting with the `RMuta` system from the command line [man/rahash2.1:3-5]().

### Character Set Usage
To convert data using a specific character set, use the `-E` (encode) or `-D` (decrypt/decode) flags with the charset name:

```bash
# Convert a string to EBCDIC
rahash2 -E ebcdic37 -s "hello"

# List all available charset and crypto plugins
rahash2 -L
```

The `-L` flag displays the type (`char` for character sets), the plugin name, and a short description [test/db/tools/rahash2:180-213]().

Sources: [libr/main/rahash2.c:199-282](), [man/rahash2.1:39-42](), [test/db/tools/rahash2:180-213]()

---

# Page: File and System Operations

# File and System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [libr/arch/p/i4004/plugin.c](libr/arch/p/i4004/plugin.c)
- [libr/cons/pager.c](libr/cons/pager.c)
- [libr/cons/private.h](libr/cons/private.h)
- [libr/core/cmd_seek.inc.c](libr/core/cmd_seek.inc.c)
- [libr/core/cmd_task.inc.c](libr/core/cmd_task.inc.c)
- [libr/core/corelog.c](libr/core/corelog.c)
- [libr/core/patch.c](libr/core/patch.c)
- [libr/core/task.c](libr/core/task.c)
- [libr/core/xpatch.c](libr/core/xpatch.c)
- [libr/debug/p/native/linux/linux_coredump.c](libr/debug/p/native/linux/linux_coredump.c)
- [libr/include/r_muta.h](libr/include/r_muta.h)
- [libr/include/r_th.h](libr/include/r_th.h)
- [libr/include/r_util/r_asn1.h](libr/include/r_util/r_asn1.h)
- [libr/include/r_util/r_bloom.h](libr/include/r_util/r_bloom.h)
- [libr/include/r_util/r_buf.h](libr/include/r_util/r_buf.h)
- [libr/include/r_util/r_file.h](libr/include/r_util/r_file.h)
- [libr/include/r_util/r_hex.h](libr/include/r_util/r_hex.h)
- [libr/include/r_util/r_json.h](libr/include/r_util/r_json.h)
- [libr/include/r_util/r_log.h](libr/include/r_util/r_log.h)
- [libr/include/r_util/r_num.h](libr/include/r_util/r_num.h)
- [libr/include/r_util/r_pkcs7.h](libr/include/r_util/r_pkcs7.h)
- [libr/include/r_util/r_sandbox.h](libr/include/r_util/r_sandbox.h)
- [libr/include/r_util/r_strpool.h](libr/include/r_util/r_strpool.h)
- [libr/include/r_util/r_sys.h](libr/include/r_util/r_sys.h)
- [libr/include/r_util/r_x509.h](libr/include/r_util/r_x509.h)
- [libr/main/r2pm.c](libr/main/r2pm.c)
- [libr/main/rahash2.c](libr/main/rahash2.c)
- [libr/muta/meson.build](libr/muta/meson.build)
- [libr/muta/muta.c](libr/muta/muta.c)
- [libr/muta/p/Makefile](libr/muta/p/Makefile)
- [libr/util/asn1.c](libr/util/asn1.c)
- [libr/util/asn1_str.c](libr/util/asn1_str.c)
- [libr/util/bloom.c](libr/util/bloom.c)
- [libr/util/bscanf.c](libr/util/bscanf.c)
- [libr/util/buf.c](libr/util/buf.c)
- [libr/util/buf_bytes.inc.c](libr/util/buf_bytes.inc.c)
- [libr/util/buf_cache.inc.c](libr/util/buf_cache.inc.c)
- [libr/util/buf_file.inc.c](libr/util/buf_file.inc.c)
- [libr/util/buf_io.inc.c](libr/util/buf_io.inc.c)
- [libr/util/buf_mmap.inc.c](libr/util/buf_mmap.inc.c)
- [libr/util/buf_ref.inc.c](libr/util/buf_ref.inc.c)
- [libr/util/buf_sparse.inc.c](libr/util/buf_sparse.inc.c)
- [libr/util/file.c](libr/util/file.c)
- [libr/util/hex.c](libr/util/hex.c)
- [libr/util/json_parser.c](libr/util/json_parser.c)
- [libr/util/log.c](libr/util/log.c)
- [libr/util/math.c](libr/util/math.c)
- [libr/util/mmap.c](libr/util/mmap.c)
- [libr/util/pkcs7.c](libr/util/pkcs7.c)
- [libr/util/punycode.c](libr/util/punycode.c)
- [libr/util/sandbox.c](libr/util/sandbox.c)
- [libr/util/strpool.c](libr/util/strpool.c)
- [libr/util/sys.c](libr/util/sys.c)
- [libr/util/syscmd.c](libr/util/syscmd.c)
- [libr/util/thread.c](libr/util/thread.c)
- [libr/util/thread_chan.c](libr/util/thread_chan.c)
- [libr/util/thread_lock.c](libr/util/thread_lock.c)
- [libr/util/thread_sem.c](libr/util/thread_sem.c)
- [libr/util/unum.c](libr/util/unum.c)
- [libr/util/x509.c](libr/util/x509.c)
- [man/r2pm.1](man/r2pm.1)
- [man/rahash2.1](man/rahash2.1)
- [mk/termux-host.mk](mk/termux-host.mk)
- [shlr/www/t/app.js](shlr/www/t/app.js)
- [shlr/www/t/index.html](shlr/www/t/index.html)
- [shlr/www/t/rlogo.png](shlr/www/t/rlogo.png)
- [shlr/www/t/stylesheet.css](shlr/www/t/stylesheet.css)
- [test/db/archos/darwin-x86_64/http](test/db/archos/darwin-x86_64/http)
- [test/db/cmd/cmd_pFa](test/db/cmd/cmd_pFa)
- [test/db/cmd/cmd_pFp](test/db/cmd/cmd_pFp)
- [test/db/cmd/cmd_seek](test/db/cmd/cmd_seek)
- [test/db/cmd/cmd_system](test/db/cmd/cmd_system)
- [test/db/cmd/hash](test/db/cmd/hash)
- [test/db/cmd/posixshell](test/db/cmd/posixshell)
- [test/db/cmd/sandbox](test/db/cmd/sandbox)
- [test/db/cmd/shell](test/db/cmd/shell)
- [test/db/cmd/task](test/db/cmd/task)
- [test/db/formats/pe/signature_cert](test/db/formats/pe/signature_cert)
- [test/db/tools/r2pm](test/db/tools/r2pm)
- [test/db/tools/rahash2](test/db/tools/rahash2)
- [test/fuzz/fuzz_bin_demangle.c](test/fuzz/fuzz_bin_demangle.c)
- [test/fuzz/fuzz_punycode_decode.c](test/fuzz/fuzz_punycode_decode.c)
- [test/fuzz/fuzz_x509_parse.c](test/fuzz/fuzz_x509_parse.c)
- [test/unit/legacy_unit/util/test_str.c](test/unit/legacy_unit/util/test_str.c)
- [test/unit/test_buf.c](test/unit/test_buf.c)
- [test/unit/test_hex.c](test/unit/test_hex.c)
- [test/unit/test_json.c](test/unit/test_json.c)
- [test/unit/test_math.c](test/unit/test_math.c)
- [test/unit/test_nibble_mask.c](test/unit/test_nibble_mask.c)
- [test/unit/test_scanf.c](test/unit/test_scanf.c)
- [test/unit/test_thread.c](test/unit/test_thread.c)
- [test/unit/test_thread_channel.c](test/unit/test_thread_channel.c)
- [test/unit/test_thread_cond.c](test/unit/test_thread_cond.c)
- [test/unit/test_thread_lock.c](test/unit/test_thread_lock.c)
- [test/unit/test_thread_sem.c](test/unit/test_thread_sem.c)
- [test/unit/test_unum.c](test/unit/test_unum.c)
- [test/unit/test_util.c](test/unit/test_util.c)
- [test/unit/test_xpatch.c](test/unit/test_xpatch.c)

</details>



This page documents the file I/O, system-level utility functions, and foundational abstractions provided by `libr/util`. These facilities provide cross-platform abstractions for file operations, process execution, environment management, numeric parsing, and buffer management. The implementation prioritizes portability across Unix-like systems and Windows while integrating with radare2's sandbox security model.

## Architecture Overview

The file and system operations are implemented in several modules within `libr/util`, `libr/muta`, and `libr/main`:

```mermaid
graph TB
    subgraph "Public API Layer"
        FileAPI["r_file_* functions<br/>(r_file.h)"]
        SysAPI["r_sys_* functions<br/>(r_sys.h)"]
        NumAPI["r_num_* functions<br/>(r_num.h)"]
        BufAPI["r_buf_* functions<br/>(r_buf.h)"]
    end
    
    subgraph "Core Implementation"
        FileOps["file.c / mmap.c<br/>File I/O, paths, mmap"]
        SysOps["sys.c / thread.c<br/>Process, env, threads"]
        NumOps["unum.c / hex.c<br/>Numeric utilities"]
        BufOps["buf.c<br/>Buffer abstraction"]
        MutaOps["muta.c<br/>Hash/Crypto plugins"]
        PMOps["r2pm.c<br/>Package Management"]
    end
    
    subgraph "Security Layer"
        Sandbox["sandbox.c<br/>r_sandbox_check()"]
    end
    
    subgraph "Platform Abstraction"
        UnixImpl["POSIX Implementation"]
        WinImpl["Windows Implementation<br/>sys_w32.c"]
    end
    
    FileAPI --> FileOps
    SysAPI --> SysOps
    NumAPI --> NumOps
    BufAPI --> BufOps
    
    FileOps --> Sandbox
    SysOps --> Sandbox
    
    FileOps --> UnixImpl
    FileOps --> WinImpl
    SysOps --> UnixImpl
    SysOps --> WinImpl
```

Sources: [libr/util/file.c:1-50](), [libr/util/sys.c:1-110](), [libr/util/unum.c:1-100](), [libr/util/buf.c:1-150]()

## File Operations

### File Information and Testing

The file API provides functions to query file metadata. All path-based operations perform UTF-8 to platform-native encoding conversion on Windows.

| Function | Purpose | Returns |
|----------|---------|---------|
| `r_file_exists()` | Test if file is a regular file | `bool` |
| `r_file_is_directory()` | Test if path is a directory | `bool` |
| `r_file_is_regular()` | Test if path is a regular file | `bool` |
| `r_file_size()` | Get file size in bytes | `ut64` |
| `r_file_is_abspath()` | Check if path is absolute | `bool` |

Sources: [libr/util/file.c:170-190](), [libr/util/file.c:216-228](), [libr/util/file.c:230-233]()

### File Reading and Writing

**`r_file_slurp(const char *str, size_t *usz)`**
Reads entire file into a null-terminated buffer. For regular files, it allocates exact size + 1. For special files (pipes), it reads in 1KB chunks. [libr/util/file.c:427-507]()

**`r_file_dump(const char *file, const ut8 *buf, int len, bool append)`**
Primary file writing function. It opens in binary write or append mode, truncating existing files if not appending. [libr/util/file.c:877-907]()

### Path Manipulation

**`r_file_abspath(const char *file)`**
Resolves relative paths to absolute paths, expanding `~/` to the home directory and resolving `.` and `..` components. [libr/util/file.c:286-292]()

**`r_file_new(const char *root, ...)`**
Variadic constructor for paths, joining components with the `R_SYS_DIR` separator. [libr/util/file.c:55-92]()

## System Operations

### Process and Environment Management

**`r_sys_fork()`**
Creates a child process on Unix systems. It includes a `r_sandbox_check` to ensure the operation is permitted. [libr/util/sys.c:168-181]()

**`r_sys_getenv(const char *key)` / `r_sys_setenv(const char *key, const char *value)`**
Platform-abstracted environment variable access. On Windows, it uses wide-character APIs with UTF-8 conversion. [libr/util/sys.c:623-705]()

### Command Execution and Shell Subsets

**`r_sys_cmd_str(const char *cmd, const char *input, int *len)`**
Executes a command, optionally provides stdin input, and captures stdout output as a string. [libr/util/sys.c:1080-1100]()

**`r_syscmd_ls(const char *input, int column_width)`**
Internal implementation of a cross-platform `ls` command, supporting JSON, emoji, and long-format outputs. [libr/util/syscmd.c:270-300]()

```mermaid
graph LR
    subgraph "Execution Flow"
        r_sys_cmd["r_sys_cmd"]
        r_sandbox_system["r_sandbox_system"]
        OS_Exec["OS Exec (execl/CreateProcess)"]
    end
    r_sys_cmd --> r_sandbox_system
    r_sandbox_system --> OS_Exec
```
Sources: [libr/util/sys.c:1030-1040](), [libr/util/syscmd.c:14-135](), [libr/util/sandbox.c:1-100]()

## Numeric Utilities (RNum)

The `r_num` library provides advanced numeric parsing and bit manipulation.

**Numeric Parsing:**
- `r_num_math(RNum *num, const char *str)`: Evaluates complex mathematical expressions including bitwise operators and radare2-specific symbols. [libr/util/unum.c:600-800]()
- `r_num_get_err(RNum *num, const char *str, const char **err)`: Numeric conversion with error reporting, supporting hex, binary (`0b`), ternary (`0t`), and octal (`0o`). [libr/util/unum.c:232-310]()

**Numeric Formatting:**
- `r_num_units(char *buf, size_t len, ut64 num)`: Converts a number to human-readable units (KB, MB, GB, etc.). [libr/util/unum.c:83-129]()

Sources: [libr/util/unum.c:1-100](), [libr/include/r_util/r_num.h:1-50]()

## Buffer Abstraction (RBuffer)

`RBuffer` provides a polymorphic interface for data access, allowing code to treat memory, files, and sparse structures identically.

| Type | Implementation File | Purpose |
|------|---------------------|---------|
| `R_BUFFER_BYTES` | `buf_bytes.inc.c` | Fixed-size memory buffer |
| `R_BUFFER_FILE` | `buf_file.inc.c` | File-backed buffer |
| `R_BUFFER_SPARSE` | `buf_sparse.inc.c` | Non-contiguous data mapping |
| `R_BUFFER_IO` | `buf_io.inc.c` | Integrated with `RIO` system |

**Core API:**
- `r_buf_read(RBuffer *b, ut8 *buf, size_t len)`: Read from current seek position. [libr/util/buf.c:58-63]()
- `r_buf_seek(RBuffer *b, st64 addr, int whence)`: Move internal cursor. [libr/util/buf.c:73-78]()
- `r_buf_new_slice(RBuffer *b, ut64 offset, ut64 size)`: Create a reference-counted sub-view of an existing buffer. [libr/util/buf.c:187-190]()

Sources: [libr/util/buf.c:1-200](), [libr/include/r_util/r_buf.h:1-100]()

## Threading and Tasks

The `r_th` module abstracts threading and synchronization, while `RCoreTask` provides a higher-level task scheduling system.

**Threading:**
- `r_th_new(RThreadFunction fun, void *user, ut32 delay)`: Spawns a new thread. [libr/util/thread.c:188-217]()
- `r_th_lock_new(bool recursive)`: Creates a mutex. [libr/util/thread_lock.c:1-50]()

**Task Scheduling:**
The scheduler manages background execution of commands.
- `r_core_task_new()`: Creates a new task in `COOP`, `THREAD`, or `FORK` mode. [libr/core/task.c:40-45]()
- `r_core_task_run()`: Dispatches the task based on its mode. [libr/core/task.c:260-280]()

Sources: [libr/util/thread.c:1-250](), [libr/core/task.c:34-115]()

## RMuta and rahash2

`RMuta` is the plugin system for hashing, encryption, and encoding. The `rahash2` utility leverages this to perform operations on files or memory ranges.

- **`r_hash_calculate()`**: Computes the digest for a specific algorithm. [libr/main/rahash2.c:184-190]()
- **`r_hash_do_spice()`**: Applies iterations and seeds to a hash computation. [libr/main/rahash2.c:192-194]()

Sources: [libr/main/rahash2.c:1-200](), [libr/muta/muta.c:1-50]()

## Package Management (r2pm)

`r2pm` is the radare2 package manager, implemented as a core utility to manage external plugins and tools.

- **`r2pm_install()`**: Handles cloning from git and script execution. [libr/main/r2pm.c:14-30]()
- **`git_clone()` / `git_pull()`**: Wrappers around system git commands using `r_sandbox_system`. [libr/main/r2pm.c:136-183]()

Sources: [libr/main/r2pm.c:1-200]()

---

# Page: Extension and Distribution

# Extension and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/pic/plugin.c](libr/arch/p/pic/plugin.c)
- [libr/core/cplugin.c](libr/core/cplugin.c)
- [libr/include/r_event.h](libr/include/r_event.h)
- [libr/include/r_util/r_file.h](libr/include/r_util/r_file.h)
- [libr/include/r_util/r_sandbox.h](libr/include/r_util/r_sandbox.h)
- [libr/include/r_util/r_sys.h](libr/include/r_util/r_sys.h)
- [libr/lang/p/qjs.c](libr/lang/p/qjs.c)
- [libr/lang/p/qjs/arch.c](libr/lang/p/qjs/arch.c)
- [libr/lang/p/qjs/core.c](libr/lang/p/qjs/core.c)
- [libr/lang/p/qjs/loader.c](libr/lang/p/qjs/loader.c)
- [libr/lang/p/qjs/test.qjs](libr/lang/p/qjs/test.qjs)
- [libr/lang/p/tsc.c](libr/lang/p/tsc.c)
- [libr/main/r2pm.c](libr/main/r2pm.c)
- [libr/util/file.c](libr/util/file.c)
- [libr/util/sandbox.c](libr/util/sandbox.c)
- [libr/util/sys.c](libr/util/sys.c)
- [libr/util/syscmd.c](libr/util/syscmd.c)
- [man/r2pm.1](man/r2pm.1)
- [mk/termux-host.mk](mk/termux-host.mk)
- [shlr/qjs/Makefile](shlr/qjs/Makefile)
- [shlr/qjs/js_r2papi.c](shlr/qjs/js_r2papi.c)
- [shlr/qjs/js_r2papi.qjs](shlr/qjs/js_r2papi.qjs)
- [shlr/qjs/js_repl.c](shlr/qjs/js_repl.c)
- [shlr/qjs/js_repl.qjs](shlr/qjs/js_repl.qjs)
- [shlr/qjs/js_require.c](shlr/qjs/js_require.c)
- [shlr/qjs/package.json](shlr/qjs/package.json)
- [test/db/cmd/cmd_js](test/db/cmd/cmd_js)
- [test/db/cmd/posixshell](test/db/cmd/posixshell)
- [test/db/cmd/sandbox](test/db/cmd/sandbox)
- [test/db/tools/r2pm](test/db/tools/r2pm)
- [test/unit/test_util.c](test/unit/test_util.c)

</details>



This page documents the systems for extending radare2 and distributing those extensions. Radare2 is designed as a modular framework where most functionality is implemented via plugins. These plugins can be distributed as part of the core distribution or managed via external package management.

## Plugin Architecture (RLib)

The core of radare2's extensibility is the `RLib` subsystem, which manages the loading, validation, and lifecycle of plugins. Plugins in radare2 are typically shared libraries (`.so`, `.dylib`, or `.dll`) that export a specific symbol named `radare_plugin` [libr/include/r_lib.h:20]().

### Plugin Lifecycle and Management

Plugins are categorized by type, such as IO, Debug, Analysis, or Assembler [libr/include/r_lib.h:100-120](). The `RLib` structure maintains lists of loaded plugins and handlers for each type [libr/include/r_lib.h:128-142]().

- **ABI Validation**: To prevent crashes, r2 validates the `abiversion` of a plugin against the current framework version [libr/include/r_lib.h:26-27](), [libr/include/r_lib.h:93]().
- **Safe Loading**: The system supports a "safe loading" mode which can validate a plugin without executing its constructors [libr/util/lib.c:19-33]().
- **Internal vs. External**: Plugins can be built-in (static) or loaded dynamically from directories like `~/.local/share/radare2/plugins` [libr/include/r_lib.h:160-166]().

For details, see [Plugin Development Guide](#8.1).

### Code Entity Map: Plugin System

```mermaid
graph TD
    subgraph "RLib Core Entities"
        RLib["RLib (struct)<br/>Central registry"]
        RLibPlugin["RLibPlugin (struct)<br/>Loaded instance"]
        RLibHandler["RLibHandler (struct)<br/>Type-specific manager"]
        RLibStruct["RLibStruct (struct)<br/>The 'radare_plugin' symbol"]
    end

    subgraph "Loading Logic"
        r_lib_new["r_lib_new()<br/>Initialize registry"]
        r_lib_open["r_lib_open()<br/>Load specific file"]
        r_lib_dl_open["r_lib_dl_open()<br/>OS-level dlopen/LoadLibrary"]
        r_lib_run_handler["r_lib_run_handler()<br/>Execute constructor"]
    end

    RLib --> RLibPlugin
    RLib --> RLibHandler
    RLibPlugin --> RLibStruct
    r_lib_open --> r_lib_dl_open
    r_lib_open --> r_lib_run_handler
    r_lib_run_handler --> RLibHandler
```
Sources: [libr/include/r_lib.h:64-94](), [libr/include/r_lib.h:128-142](), [libr/util/lib.c:14-86](), [libr/util/lib.c:178-197]()

## Package Manager (r2pm)

`r2pm` is the official package manager for radare2. It handles the discovery, installation, and updates of external plugins, tools, and documentation. It operates by managing git repositories and executing package scripts to build and install extensions.

- **Repository**: By default, it uses the [radare2-pm](https://github.com/radareorg/radare2-pm) repository as its database [libr/main/r2pm.c:8]().
- **Environment**: It manages its own directory structure for git clones (`R2PM_GITDIR`) and package metadata (`R2PM_DBDIR`) [libr/main/r2pm.c:190-210]().
- **Actions**: Supports installation (`-i`), uninstallation (`-u`), searching (`-s`), and global system-wide installation (`-gi`) [libr/main/r2pm.c:16-43]().
- **Registration**: Once installed, packages are registered in the `pkg` directory with installation dates and metadata [libr/main/r2pm.c:222-238]().

For details, see [Package Manager (r2pm)](#8.2).

Sources: [libr/main/r2pm.c:16-43](), [libr/main/r2pm.c:190-214](), [libr/main/r2pm.c:222-238](), [man/r2pm.1:3-69]()

## Scripting and Language Bindings

Radare2 provides multiple ways to script the framework beyond C plugins.

- **RLang**: A plugin type (`R_LIB_TYPE_LANG`) that allows implementing r2 plugins in high-level languages like Python, Lua, or JavaScript [libr/include/r_lib.h:103]().
- **QuickJS Integration**: Radare2 bundles the QuickJS engine (`qjs`) for high-performance JavaScript scripting directly within the core. The `QjsPluginManager` handles JavaScript-based core, arch, IO, and assembly plugins [libr/lang/p/qjs.c:136-145]().
- **r2pipe**: A simple protocol for interacting with r2 from any language using pipes, sockets, or HTTP. The `R2Shell` class in JavaScript provides a high-level API over `r2pipe` [shlr/qjs/js_r2papi.qjs:10-18]().
- **TypeScript Support**: Support for TypeScript is provided through the `tsc` lang plugin [libr/lang/p/tsc.c]().

For details, see [Scripting and Language Bindings](#8.3).

Sources: [libr/include/r_lib.h:103](), [libr/lang/p/qjs.c:136-145](), [shlr/qjs/js_r2papi.qjs:10-18](), [libr/lang/p/tsc.c]()

## Testing Framework (r2r)

The `r2r` (radare2 regression) framework is used to ensure the stability of the codebase and its extensions.

- **Test Database**: Tests are defined in a JSON or key-value format within `test/db/`.
- **Execution**: The framework runs r2 commands and compares the output against expected results.
- **Sandboxing**: Tests often utilize the sandbox system to ensure security and isolation during execution [libr/util/sandbox.c:157-162]().

For details, see [Testing Framework](#8.4).

Sources: [test/db/tools/r2pm:1-5](), [libr/util/sandbox.c:157-162]()

## Code Entity Bridge: Distribution Logic

This diagram illustrates how the `RCore` orchestrator interacts with the filesystem and the plugin system to load extensions.

```mermaid
graph LR
    subgraph "Filesystem Space"
        UserPlugins["~/.local/share/radare2/plugins"]
        SysPlugins["/usr/lib/radare2/plugins"]
        Scripts["p/script.js, p/script.py"]
    end

    subgraph "Code Entity Space"
        RCore["RCore (struct)<br/>Central context"]
        r_core_loadlibs["r_core_loadlibs()<br/>Main entry point"]
        load_plugins["load_plugins()<br/>Scan directories"]
        load_scripts["load_scripts()<br/>Auto-run scripts"]
        r_lib_opendir["r_lib_opendir()<br/>Iterate and dlopen"]
    end

    RCore --> r_core_loadlibs
    r_core_loadlibs --> load_plugins
    r_core_loadlibs --> load_scripts
    load_plugins --> r_lib_opendir
    r_lib_opendir --> UserPlugins
    r_lib_opendir --> SysPlugins
    load_scripts --> Scripts
```
Sources: [libr/core/libs.c:57-72](), [libr/core/libs.c:119-158](), [libr/util/file.c:54-91]()

## Filesystem and Utility Integration

Extending radare2 often involves interacting with the filesystem and sandboxing mechanisms.

- **r_file**: Provides cross-platform abstractions for file operations, path resolution, and directory traversal [libr/include/r_util/r_file.h:23-86]().
- **Sandbox**: A security layer that restricts file access and system calls. It checks paths for directory traversal and manages "grains" of allowed operations [libr/util/sandbox.c:65-120](), [libr/util/sandbox.c:151-155]().
- **System Commands**: The `r_syscmd` utilities provide internal implementations of common shell commands like `ls`, `cat`, and `mkdir` that respect the r2 environment [libr/util/syscmd.c:147-152]().

Sources: [libr/include/r_util/r_file.h:23-86](), [libr/util/sandbox.c:65-120](), [libr/util/sandbox.c:151-155](), [libr/util/syscmd.c:147-152]()

---

# Page: Plugin Development Guide

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_lang.h](libr/include/r_lang.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/lang/lang.c](libr/lang/lang.c)
- [libr/lang/p/asm.c](libr/lang/p/asm.c)
- [libr/lang/p/c.c](libr/lang/p/c.c)
- [libr/lang/p/cpipe.c](libr/lang/p/cpipe.c)
- [libr/lang/p/go.c](libr/lang/p/go.c)
- [libr/lang/p/lib.c](libr/lang/p/lib.c)
- [libr/lang/p/nim.c](libr/lang/p/nim.c)
- [libr/lang/p/pipe.c](libr/lang/p/pipe.c)
- [libr/lang/p/poke.c](libr/lang/p/poke.c)
- [libr/lang/p/rust.c](libr/lang/p/rust.c)
- [libr/lang/p/s.c](libr/lang/p/s.c)
- [libr/lang/p/spp.c](libr/lang/p/spp.c)
- [libr/lang/p/v.c](libr/lang/p/v.c)
- [libr/lang/p/vala.c](libr/lang/p/vala.c)
- [libr/lang/p/zig.c](libr/lang/p/zig.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/meson.build](libr/meson.build)
- [libr/util/lib.c](libr/util/lib.c)
- [man/radare2.1](man/radare2.1)

</details>



This document provides technical guidance for developing plugins that extend radare2's functionality. It covers the plugin infrastructure, plugin type specifications, registration mechanisms, and build integration. For information about using the r2pm package manager to distribute plugins, see [Package Manager (r2pm)](#8.2).

---

## Plugin System Overview

Radare2's plugin architecture allows external code to extend core functionality without modifying the main codebase. The system supports 15+ plugin categories spanning architecture decoders, binary format parsers, I/O backends, debuggers, and more.

### Core Plugin Infrastructure

The plugin system is built around **RLib** (the dynamic library loader) and category-specific plugin structures. Each subsystem (RAnal, RBin, RIO, etc.) defines its own plugin interface while sharing common infrastructure for loading, registration, and lifecycle management.

Title: Plugin Architecture and Subsystem Integration
```mermaid
graph TB
    subgraph "Plugin Loading"
        RLib["RLib (libr/include/r_lib.h)"]
        StaticPlugins["Static Plugins (RLibStore->static_plugins)"]
        DynamicPlugins["Dynamic Plugins (.so/.dll/.dylib)"]
    end
    
    subgraph "Plugin Registry"
        RLibHandler["RLibHandler (r_lib_handler_t)"]
        PluginList["Registered Plugins (RList)"]
    end
    
    subgraph "Plugin Types"
        RAnalPlugin["RAnalPlugin (libr/include/r_anal.h)"]
        RArchPlugin["RArchPlugin (libr/include/r_arch.h)"]
        RAsmPlugin["RAsmPlugin (libr/include/r_asm.h)"]
        RIOPlugin["RIOPlugin (libr/include/r_io.h)"]
        RLangPlugin["RLangPlugin (libr/include/r_lang.h)"]
        RCorePlugin["RCorePlugin (libr/include/r_core.h)"]
    end
    
    subgraph "Host System"
        RAnal["RAnal Instance"]
        RArch["RArch Instance"]
        RAsm["RAsm Instance"]
        RIO["RIO Instance"]
        RCore["RCore Instance"]
    end
    
    StaticPlugins --> RLib
    DynamicPlugins --> RLib
    RLib --> RLibHandler
    RLibHandler --> PluginList
    
    PluginList --> RAnalPlugin
    PluginList --> RArchPlugin
    PluginList --> RAsmPlugin
    PluginList --> RIOPlugin
    PluginList --> RLangPlugin
    PluginList --> RCorePlugin
    
    RAnalPlugin --> RAnal
    RArchPlugin --> RArch
    RAsmPlugin --> RAsm
    RIOPlugin --> RIO
    RCorePlugin --> RCore
```

Sources: [libr/include/r_lib.h:1-158](), [libr/include/r_arch.h:111-119](), [libr/include/r_asm.h:65-84]()

---

## Plugin Metadata and Registration

### RPluginMeta Structure

All plugin types share a common metadata structure for identification and versioning defined in `r_lib.h`:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `char*` | Unique plugin identifier (e.g., "x86", "elf") |
| `desc` | `char*` | Human-readable description |
| `author` | `char*` | Plugin author(s) |
| `version` | `char*` | Plugin version string |
| `license` | `char*` | License identifier (e.g., "LGPL", "GPL") |
| `status` | `RPluginStatus` | Development status (BROKEN, OK, COMPLETE, etc.) |

The `RPluginStatus` enum indicates plugin maturity:

```c
typedef enum r_plugin_status_t {
	R_PLUGIN_STATUS_BROKEN = 0,
	R_PLUGIN_STATUS_INCOMPLETE = 1,
	R_PLUGIN_STATUS_BASIC = 2,
	R_PLUGIN_STATUS_OK = 3,
	R_PLUGIN_STATUS_GOOD = 4,
	R_PLUGIN_STATUS_COMPLETE = 5,
} RPluginStatus;
```

Sources: [libr/include/r_lib.h:42-61]()

### RLibPlugin Structure

The `RLibPlugin` structure wraps loaded plugins:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `int` | Plugin category (R_LIB_TYPE_*) |
| `file` | `char*` | Path to plugin file (for dynamic plugins) |
| `data` | `void*` | Pointer to plugin-specific structure |
| `handler` | `RLibHandler*` | Registration handler |
| `dl_handler` | `void*` | Dynamic library handle (dlopen) |
| `free` | `void (*)(void*)` | Cleanup callback |
| `name` | `char*` | Plugin name from metadata |

Sources: [libr/include/r_lib.h:64-72]()

### Plugin Type Constants

Plugin categories are identified by these constants:

```c
enum {
	R_LIB_TYPE_IO,      /* io layer */
	R_LIB_TYPE_DBG,     /* debugger */
	R_LIB_TYPE_LANG,    /* language */
	R_LIB_TYPE_ASM,     /* assembler */
	R_LIB_TYPE_ANAL,    /* analysis */
	R_LIB_TYPE_BIN,     /* bin headers */
	R_LIB_TYPE_BIN_XTR, /* bin extractors */
	R_LIB_TYPE_BIN_LDR, /* bin loaders */
	R_LIB_TYPE_BP,      /* breakpoint */
	R_LIB_TYPE_CORE,    /* RCore commands */
	R_LIB_TYPE_ARCH,    /* arch plugins */
	R_LIB_TYPE_MUTA,    /* mutator */
	// ...
};
```

Sources: [libr/include/r_lib.h:100-121]()

---

## Architecture Plugins (RArchPlugin)

Architecture plugins provide instruction decoding/encoding and register profile management. They bridge between binary code and semantic analysis. In modern radare2, `RArch` is the primary abstraction for CPU behaviors.

### Plugin Structure

Title: Architecture Plugin Interface Mapping
```mermaid
graph LR
    RArchPlugin["RArchPlugin (libr/include/r_arch.h)"]
    
    RArchPlugin --> Meta["meta (RPluginMeta)"]
    RArchPlugin --> Arch["arch (Arch Name)"]
    RArchPlugin --> Decode["decode() (RArchPluginDecodeCallback)"]
    RArchPlugin --> Encode["encode() (RArchPluginEncodeCallback)"]
    RArchPlugin --> Regs["regs() (RArchPluginRegistersCallback)"]
    RArchPlugin --> Esil["esilcb() (RArchPluginEsilCallback)"]
    
    Decode --> RAnalOp["RAnalOp (libr/include/r_anal/op.h)"]
```

Sources: [libr/include/r_arch.h:158-179]()

### Key Callbacks

| Callback | Signature | Purpose |
|----------|-----------|---------|
| `decode` | `bool (*)(RArchSession*, RAnalOp*, RArchDecodeMask)` | Decode instruction at session->data into RAnalOp |
| `encode` | `bool (*)(RArchSession*, RAnalOp*, RArchEncodeMask)` | Assemble mnemonic into bytes |
| `regs` | `char* (*)(RArchSession*)` | Return register profile string (SDB format) |
| `info` | `int (*)(RArchSession*, ut32)` | Query architecture properties (align, sizes) |

Sources: [libr/include/r_arch.h:145-155]()

---

## Assembler and Parser Plugins (RAsmPlugin)

While `RArch` handles the heavy lifting of decoding, `RAsm` plugins handle assembly syntax transformations and pseudo-instruction parsing.

### Key Callbacks

| Callback | Signature | Purpose |
|----------|-----------|---------|
| `parse` | `char* (*)(RAsmPluginSession*, const char*)` | Handle pseudo-instructions (e.g., .byte, .align) |
| `filter` | `char* (*)(RAsmPluginSession*, ut64, RFlag*, const char*)` | Transform mnemonics (e.g., att2intel) |
| `patch` | `char* (*)(RAsmPluginSession*, RAnalOp*, const char*)` | Modify instruction bytes based on new mnemonic |

Sources: [libr/include/r_asm.h:99-107]()

---

## Building and Loading Plugins

### Dynamic Plugin Interface

Every dynamic plugin must export a symbol named `radare_plugin` (defined by `R_LIB_SYMNAME`) of type `RLibStruct`:

```c
typedef struct r_lib_struct_t {
	int type;
	void *data; /* pointer to plugin structure */
	const char *version; /* r2 version */
	void (*free)(void *data);
	const char *pkgname; /* associated package name */
	ut32 abiversion; /* ABI version check */
} RLibStruct;
```

The current ABI version is defined as `R2_ABIVERSION`:
```c
#define R2_ABIVERSION 124
```

Sources: [libr/include/r_lib.h:19-28](), [libr/include/r_lib.h:87-94]()

### Static vs Shared Plugins

Radare2 can be built with plugins linked statically or loaded as shared objects. The build system configuration in `libr/meson.build` determines which plugins are included in the base binary.

*   **Static Plugins**: Defined in arrays like `anal_plugins` or `arch_plugins` and compiled into `libr_core`.
*   **Shared Plugins**: Loaded at runtime via `r_lib_open` or `r_lib_opendir`.

Sources: [libr/meson.build:1-30](), [libr/include/r_lib.h:182-183]()

### Plugin Discovery

Plugins are loaded from paths specified in the `R2_LIBR_PLUGINS` environment variable or default system/home paths:

```c
#define R_LIB_ENV "R2_LIBR_PLUGINS"
```

The system checks for library extensions based on the host OS (`.so`, `.dll`, or `.dylib`).

Sources: [libr/include/r_lib.h:29-39]()

---

## Best Practices

1.  **ABI Stability**: Always compile plugins against the same version of radare2 they will run with. The `abiversion` field in `RLibStruct` prevents loading incompatible plugins [libr/include/r_lib.h:93-94]().
2.  **Version Verification**: Radare2 performs a version check during startup to ensure library consistency. Mismatches generate warnings [libr/main/radare2.c:84-152]().
3.  **Memory Management**: Plugins should provide a `free` callback in their `RLibStruct` to clean up resources when the plugin is unloaded [libr/include/r_lib.h:91]().
4.  **Registration**: Use the specific subsystem's registration function (e.g., `r_asm_plugin_add`) rather than low-level `RLib` calls when possible to ensure proper subsystem state management [libr/include/r_asm.h:166]().

Sources: [libr/include/r_lib.h:1-158](), [libr/main/radare2.c:84-233]()

---

# Page: Package Manager (r2pm)

# Package Manager (r2pm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/include/r_util/r_file.h](libr/include/r_util/r_file.h)
- [libr/include/r_util/r_sandbox.h](libr/include/r_util/r_sandbox.h)
- [libr/include/r_util/r_sys.h](libr/include/r_util/r_sys.h)
- [libr/main/r2pm.c](libr/main/r2pm.c)
- [libr/util/file.c](libr/util/file.c)
- [libr/util/sandbox.c](libr/util/sandbox.c)
- [libr/util/sys.c](libr/util/sys.c)
- [libr/util/syscmd.c](libr/util/syscmd.c)
- [man/r2pm.1](man/r2pm.1)
- [mk/termux-host.mk](mk/termux-host.mk)
- [test/db/cmd/posixshell](test/db/cmd/posixshell)
- [test/db/cmd/sandbox](test/db/cmd/sandbox)
- [test/db/tools/r2pm](test/db/tools/r2pm)
- [test/unit/test_util.c](test/unit/test_util.c)

</details>



`r2pm` is the package manager for radare2, providing installation, update, uninstallation, and discovery of plugins, tools, and extensions. It manages packages from a centralized Git repository, resolves dependencies, handles both user-local and system-wide installations, and executes platform-specific installation scripts.

For information about the plugin system that `r2pm` installs packages into, see [Plugin System (RLib)](#2.5). For information about build configuration, see [Build System](#1.2).

## Architecture Overview

`r2pm` operates as a standalone command-line tool that manages an ecosystem of community-contributed packages. The system consists of three main components: a local package database synchronized from GitHub, a source cache for downloaded code, and installation directories for plugins and binaries.

### Code Entity Space to System Names
The following diagram maps internal C functions and variables to the logical components of the package manager.

Title: r2pm Implementation Mapping
```mermaid
graph TB
    subgraph "Core Orchestration"
        Main["r_main_r2pm()<br/>libr/main/r2pm.c"]
        Installer["r2pm_install()<br/>libr/main/r2pm.c"]
        PkgInstaller["r2pm_install_pkg()<br/>libr/main/r2pm.c"]
    end
    
    subgraph "Environment & State"
        R2PmStruct["typedef struct r_r2pm_t<br/>libr/main/r2pm.c"]
        EnvSetter["r2pm_setenv()<br/>libr/main/r2pm.c"]
    end
    
    subgraph "External Operations"
        GitClone["git_clone()<br/>libr/main/r2pm.c"]
        GitPull["git_pull()<br/>libr/main/r2pm.c"]
        SandboxSys["r_sandbox_system()<br/>libr/util/sandbox.c"]
    end

    Main --> R2PmStruct
    Main --> EnvSetter
    Installer --> PkgInstaller
    PkgInstaller --> GitClone
    PkgInstaller --> GitPull
    PkgInstaller --> SandboxSys
```
Sources: [libr/main/r2pm.c:45-69](), [libr/main/r2pm.c:136-183](), [libr/util/sandbox.c:36-36]()

### Directory Structure and Data Flow
`r2pm` uses environment variables to locate directories and control behavior. Key directory paths are resolved via `r_sys_getenv` and `r_xdg_datadir`.

Title: r2pm Data Flow and Storage
```mermaid
graph TB
    subgraph "Package Database"
        GitRepo["GitHub Repository<br/>radareorg/radare2-pm"]
        LocalDB["Local Database<br/>R2PM_DBDIR<br/>~/.local/share/radare2/r2pm/git/radare2-pm/db"]
    end
    
    subgraph "Source Management"
        GitDir["Source Cache<br/>R2PM_GITDIR<br/>~/.local/share/radare2/r2pm/git"]
        PkgSrc["Package Sources"]
    end
    
    subgraph "Installation Targets"
        PluginDir["Plugin Directory<br/>R2PM_PLUGDIR"]
        PrefixBin["Binaries<br/>R2PM_BINDIR"]
    end
    
    subgraph "Registry"
        PkgDir["Installed Packages<br/>R2PM_PKGDIR"]
        PkgMeta["Package Metadata"]
    end
    
    GitRepo -->|git_clone| LocalDB
    LocalDB -->|r2pm_pkgpath| PkgSrc
    PkgSrc -->|r_sandbox_system| PluginDir
    PkgSrc -->|r_sandbox_system| PrefixBin
    Installer -->|r2pm_register| PkgMeta
    PkgMeta -->|stored in| PkgDir
```
Sources: [libr/main/r2pm.c:190-214](), [libr/main/r2pm.c:222-238](), [libr/main/r2pm.c:250-260]()

## Command-Line Interface

The `r2pm` command-line interface is implemented in `r_main_r2pm()` and uses a central `R2Pm` struct to track state.

| Option | Logic | Description |
|--------|-------|-------------|
| `-U` | `git_pull` / `git_clone` | Update package database from GitHub [libr/main/r2pm.c:41]() |
| `-UU` | `r2pm_upgrade` | Update database and upgrade all installed packages [libr/main/r2pm.c:42]() |
| `-i <pkg>` | `r2pm_install` | Install or update package and its dependencies [libr/main/r2pm.c:29]() |
| `-u <pkg>` | `r2pm_uninstall` | Uninstall package [libr/main/r2pm.c:38]() |
| `-c <pkg>` | `r2pm_clean` | Clear cached sources for the given package [libr/main/r2pm.c:20]() |
| `-l` | `r2pm_list` | List installed packages [libr/main/r2pm.c:32]() |
| `-s <term>` | `r2pm_search` | Search available packages in database [libr/main/r2pm.c:36]() |
| `-I` | `r2pm_info` | Information about repository and installed packages [libr/main/r2pm.c:30]() |
| `-d <pkg>` | `r2pm_doc` | Show documentation and source for package [libr/main/r2pm.c:23]() |
| `-e <pkg>` | `r2pm_edit` | Edit package script using `$EDITOR` [libr/main/r2pm.c:24]() |
| `-gi <pkg>` | `global=true` | Global install (system-wide) [libr/main/r2pm.c:26]() |
| `-H [var]` | `r2pm_envhelp` | List r2pm environment variables [libr/main/r2pm.c:28]() |
| `-r <cmd>` | `r2pm_run` | Run shell command with `R2PM_BINDIR` in `PATH` [libr/main/r2pm.c:34]() |

Sources: [libr/main/r2pm.c:16-43](), [libr/main/r2pm.c:45-69]()

## Package Script Format

Package scripts are shell scripts containing metadata markers parsed by internal logic. The parser recognizes several token types:

| Token Type | Code Entity | Purpose |
|------------|-------------|---------|
| `TT_TEXTLINE` | `R2pmTokenType` | Single quoted line (e.g., `R2PM_DESC`) [libr/main/r2pm.c:216]() |
| `TT_TEXTLINE_LIST` | `R2pmTokenType` | Space-separated list (e.g., `R2PM_DEPS`) [libr/main/r2pm.c:217]() |
| `TT_CODEBLOCK` | `R2pmTokenType` | Shell script block (e.g., `R2PM_INSTALL()`) [libr/main/r2pm.c:218]() |

Key markers within scripts:
- **R2PM_DESC**: Human-readable package description.
- **R2PM_DEPS**: List of other `r2pm` packages required.
- **R2PM_NEEDS**: System tools required (checked via `r_file_path`).
- **R2PM_GIT**: Git URL for source code.
- **R2PM_TGZ**: Tarball URL for source code.
- **R2PM_INSTALL()**: Shell script executed during installation.
- **R2PM_UNINSTALL()**: Shell script executed during uninstallation.

Sources: [libr/main/r2pm.c:215-220](), [man/r2pm.1:10-69]()

## Installation Flow

The installation process involves multiple stages: database synchronization, dependency resolution, source acquisition, compilation, and registration.

Title: r2pm Installation Sequence
```mermaid
sequenceDiagram
    participant CLI as r_main_r2pm
    participant Env as r2pm_setenv
    participant Inst as r2pm_install
    participant Pkg as r2pm_install_pkg
    participant Reg as r2pm_register

    CLI->>Env: Setup R2PM_BINDIR, R2PM_PLUGDIR
    CLI->>Inst: Start installation for target list
    Inst->>Inst: Check radare2 version
    loop For each package
        Inst->>Pkg: Resolve R2PM_DEPS & R2PM_NEEDS
        Pkg->>Pkg: git_clone() or git_pull()
        Pkg->>Pkg: Execute R2PM_INSTALL() via r_sandbox_system()
        Pkg->>Reg: Create metadata in R2PM_PKGDIR
    end
    Inst-->>CLI: Return status code
```
Sources: [libr/main/r2pm.c:14-15](), [libr/main/r2pm.c:222-238](), [libr/util/sandbox.c:36-36]()

### Installation Steps Detail

1. **Environment Setup**: Establishing `PATH`, `PKG_CONFIG_PATH`, and `LD_LIBRARY_PATH` to include `r2pm` specific prefixes.
2. **Dependency Resolution**: Recursively checks `R2PM_DEPS`. It also verifies `R2PM_NEEDS` using `r_file_path()` to ensure build tools are available [libr/main/r2pm.c:163-167]().
3. **Source Acquisition**: 
   - `git_clone()`: Executes `git clone --depth=1 --recursive` [libr/main/r2pm.c:162-183]().
   - `git_pull()`: Updates existing clones [libr/main/r2pm.c:136-160]().
4. **Execution**: The `R2PM_INSTALL` code block is extracted and passed to `r_sandbox_system()` for execution [libr/util/sandbox.c:36-36]().
5. **Registration**: `r2pm_register()` writes a file to `R2PM_PKGDIR` containing the installation date and global flag [libr/main/r2pm.c:222-238]().

## Environment Configuration

`r2pm` relies heavily on environment variables for path resolution. These can be inspected using `r2pm -H`.

| Variable | Default (via `r_xdg_datadir`) | Purpose |
|----------|-------------------------------|---------|
| `R2PM_GITDIR` | `~/.local/share/radare2/r2pm/git` | Source cache directory [libr/main/r2pm.c:190-197]() |
| `R2PM_DBDIR` | `$R2PM_GITDIR/radare2-pm/db` | Package database directory [libr/main/r2pm.c:199-209]() |
| `R2PM_PLUGDIR`| `~/.local/share/radare2/plugins` | User plugin directory [man/r2pm.1:75-76]() |
| `R2PM_BINDIR` | `~/.local/share/radare2/prefix/bin` | User binary directory [man/r2pm.1:77-78]() |
| `R2PM_OFFLINE`| `0` | Disable online operations [man/r2pm.1:83-84]() |

Sources: [libr/main/r2pm.c:190-214](), [man/r2pm.1:70-101]()

## Security and Sandboxing

`r2pm` operations are subject to the radare2 sandbox system defined in `libr/util/sandbox.c`.

- **Path Validation**: `r_sandbox_check_path()` ensures that operations do not perform directory traversal via `..` or access unauthorized absolute paths [libr/util/sandbox.c:65-120]().
- **System Execution**: `r_sandbox_system()` is used to run package installation scripts. If the sandbox is enabled, this function enforces restrictions based on the current grain type [libr/util/sandbox.c:36-36]().
- **Localhost Checks**: `r_sandbox_check_localhost()` is used to verify if network operations are targeting local addresses [libr/util/sandbox.c:164-196]().

Sources: [libr/util/sandbox.c:65-120](), [libr/util/sandbox.c:36-36](), [libr/util/sandbox.c:164-196]()

## Utility Integration

`r2pm` utilizes foundational `r_util` components:
- **File I/O**: `r_file_exists`, `r_file_is_directory`, and `r_file_slurp` are used for package discovery and metadata reading [libr/util/file.c:178-190](), [libr/util/file.c:216-219]().
- **XDG Paths**: `r_xdg_datadir` provides cross-platform standard paths [libr/main/r2pm.c:196-196]().
- **System Operations**: `r_sys_getenv` and `r_sys_mkdirp` handle environment access and directory creation [libr/main/r2pm.c:191-191](), [libr/main/r2pm.c:224-224]().

Sources: [libr/util/file.c:178-219](), [libr/main/r2pm.c:190-224]()

---

# Page: Scripting and Language Bindings

# Scripting and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/pic/plugin.c](libr/arch/p/pic/plugin.c)
- [libr/core/cplugin.c](libr/core/cplugin.c)
- [libr/include/r_event.h](libr/include/r_event.h)
- [libr/include/r_lang.h](libr/include/r_lang.h)
- [libr/include/r_socket.h](libr/include/r_socket.h)
- [libr/io/p/io_debug.c](libr/io/p/io_debug.c)
- [libr/io/p/io_rap.c](libr/io/p/io_rap.c)
- [libr/lang/lang.c](libr/lang/lang.c)
- [libr/lang/p/asm.c](libr/lang/p/asm.c)
- [libr/lang/p/c.c](libr/lang/p/c.c)
- [libr/lang/p/cpipe.c](libr/lang/p/cpipe.c)
- [libr/lang/p/go.c](libr/lang/p/go.c)
- [libr/lang/p/lib.c](libr/lang/p/lib.c)
- [libr/lang/p/nim.c](libr/lang/p/nim.c)
- [libr/lang/p/pipe.c](libr/lang/p/pipe.c)
- [libr/lang/p/poke.c](libr/lang/p/poke.c)
- [libr/lang/p/qjs.c](libr/lang/p/qjs.c)
- [libr/lang/p/qjs/arch.c](libr/lang/p/qjs/arch.c)
- [libr/lang/p/qjs/core.c](libr/lang/p/qjs/core.c)
- [libr/lang/p/qjs/loader.c](libr/lang/p/qjs/loader.c)
- [libr/lang/p/qjs/test.qjs](libr/lang/p/qjs/test.qjs)
- [libr/lang/p/rust.c](libr/lang/p/rust.c)
- [libr/lang/p/s.c](libr/lang/p/s.c)
- [libr/lang/p/spp.c](libr/lang/p/spp.c)
- [libr/lang/p/tsc.c](libr/lang/p/tsc.c)
- [libr/lang/p/v.c](libr/lang/p/v.c)
- [libr/lang/p/vala.c](libr/lang/p/vala.c)
- [libr/lang/p/zig.c](libr/lang/p/zig.c)
- [libr/main/rarun2.c](libr/main/rarun2.c)
- [libr/muta/p/add.mk](libr/muta/p/add.mk)
- [libr/muta/p/muta_add.c](libr/muta/p/muta_add.c)
- [libr/muta/p/muta_sip.c](libr/muta/p/muta_sip.c)
- [libr/socket/r2pipe.c](libr/socket/r2pipe.c)
- [libr/socket/run.c](libr/socket/run.c)
- [libr/socket/socket.c](libr/socket/socket.c)
- [libr/socket/socket_rap_client.c](libr/socket/socket_rap_client.c)
- [libr/socket/socket_rap_server.c](libr/socket/socket_rap_server.c)
- [shlr/qjs/Makefile](shlr/qjs/Makefile)
- [shlr/qjs/js_r2papi.c](shlr/qjs/js_r2papi.c)
- [shlr/qjs/js_r2papi.qjs](shlr/qjs/js_r2papi.qjs)
- [shlr/qjs/js_repl.c](shlr/qjs/js_repl.c)
- [shlr/qjs/js_repl.qjs](shlr/qjs/js_repl.qjs)
- [shlr/qjs/js_require.c](shlr/qjs/js_require.c)
- [shlr/qjs/package.json](shlr/qjs/package.json)
- [test/db/cmd/cmd_js](test/db/cmd/cmd_js)

</details>



The radare2 scripting system provides a multi-layered approach to extending the framework's functionality through external languages. It consists of the `RLang` abstraction layer for in-process scripting, the `QuickJS` integration for high-performance JavaScript execution, and the `r2pipe` protocol for out-of-process communication.

## RLang Scripting System

The `RLang` subsystem acts as a bridge between radare2's C core and various high-level languages. It allows users to write scripts that can be executed directly within the radare2 process space, providing direct access to the `RCore` instance and other internal structures.

### Architecture and Lifecycle

The system is managed via the `RLang` structure, which holds a list of available language plugins and active sessions [libr/lang/lang.c:69-77]().

1.  **Initialization**: The `r_lang_new()` function initializes the subsystem and populates it with built-in plugins such as `qjs`, `python`, `rust`, `go`, and `pipe` [libr/lang/lang.c:38-67]().
2.  **Plugin Registration**: Plugins are defined using the `RLangPlugin` structure, which specifies the language name, file extension, and handlers for initialization (`init`), execution (`run`), and file loading (`run_file`) [libr/lang/lang.c:178-194]().
3.  **Session Management**: When a script is executed, an `RLangSession` is created to maintain the state of the interpreter for that specific language [libr/lang/lang.c:218-233]().

### Scripting Data Flow

The following diagram illustrates how a script command (e.g., `#!qjs script.js`) flows through the system:

**RLang Command Execution Flow**
```mermaid
graph TD
    subgraph "RCore Space"
        A["RCore Command Dispatcher"] -->|"(#!ext file)"| B["r_lang_run_file()"]
    end

    subgraph "RLang Subsystem"
        B --> C["r_lang_get_by_extension()"]
        C --> D["RLangPlugin (e.g., qjs)"]
        D --> E["r_lang_use_plugin()"]
        E --> F["RLangSession"]
    end

    subgraph "Language Engine (QuickJS)"
        F --> G["plugin->run_file()"]
        G --> H["JS_Eval()"]
    end
```
**Sources:** [libr/lang/lang.c:200-268](), [libr/lang/p/qjs.c:2310-2330]()

## QuickJS (qjs) Integration

QuickJS is the primary JavaScript engine integrated into radare2. It is implemented as an `RLang` plugin and provides deep integration with the core subsystems, allowing users to implement IO, Arch, and Asm plugins in JavaScript.

### Plugin Manager Implementation

The `qjs` plugin utilizes a `QjsPluginManager` to track JavaScript-defined extensions [libr/lang/p/qjs.c:136-145](). It supports several plugin types:
*   **Core Plugins**: Registered via `plugin_manager_add_core_plugin` [libr/lang/p/qjs.c:157-164](). These are handled by `r2plugin_core_load` which wraps JS functions into `RCorePlugin` structures [libr/lang/p/qjs/core.c:154-243]().
*   **IO Plugins**: Registered via `plugin_manager_add_io_plugin`, mapping JS functions to `RIOPlugin` operations like `read`, `seek`, and `open` [libr/lang/p/qjs.c:166-180]().
*   **Asm/Parse Plugins**: Registered via `plugin_manager_add_parse_plugin` [libr/lang/p/qjs.c:182-191]().

### Interrupt and Break Handling

To ensure the UI remains responsive during long-running scripts, the `qjs` integration includes an interrupt handler `qjs_interrupt_handler` that checks the `RCons` break state [libr/lang/p/qjs.c:35-41](). If interrupted, it invokes `qjs_break_handler` to log the JavaScript stack trace [libr/lang/p/qjs.c:43-62]().

### Technical Entity Mapping

| radare2 C Entity | JavaScript Equivalent | Purpose |
| :--- | :--- | :--- |
| `RCore*` | `r2` / `core` | Central orchestrator access |
| `r_core_cmd_str()` | `r2.cmd()` | Execute r2 commands |
| `RLangPlugin` | `r_lang_plugin_qjs` | The C-side plugin definition [libr/lang/p/qjs.c:2417-2432]() |
| `JSRuntime*` | `pm->rt` | The QuickJS execution environment [libr/lang/p/qjs.c:139]() |

**Sources:** [libr/lang/p/qjs.c:17-191](), [libr/lang/p/qjs.c:2310-2432](), [libr/lang/p/qjs/core.c:154-243]()

## r2pipe Protocol

`r2pipe` is the universal communication protocol for radare2. It allows external processes to interact with a running radare2 instance using a simple request-response model, typically over pipes, sockets, or HTTP.

### Implementation Details

The `R2Pipe` structure manages the communication channels [libr/include/r_socket.h:51-67]().

*   **Local Pipes**: On Unix, it uses two pipes (`input[2]`, `output[2]`) for bi-directional communication with a spawned process [libr/include/r_socket.h:56-59]().
*   **HTTP Backend**: When `is_http` is true, commands are sent via `r_socket_http_post` to a remote `http_url` [libr/include/r_socket.h:61-66]().
*   **Socket Spawning**: The `r_socket_spawn` function can wrap a command in a `rarun2` instance that listens on a local port for TCP-based pipe communication [libr/socket/socket.c:201-253]().

### Data Flow

**r2pipe Communication Flow**
```mermaid
sequenceDiagram
    participant Script as "External Script (Python/JS)"
    participant R2P as "R2Pipe (C Implementation)"
    participant Core as "RCore (radare2)"

    Script->>R2P: r2pipe.cmd("pd 5")
    Note over R2P: Check if HTTP or Local Pipe
    R2P->>Core: r_core_cmd_str("pd 5")
    Core-->>R2P: Disassembly Output (String)
    R2P-->>Script: Response String
```

**Sources:** [libr/include/r_socket.h:51-105](), [libr/socket/socket.c:201-253]()

## TypeScript and r2.js Helpers

Radare2 provides a native TypeScript compiler (`tsc`) plugin and a set of helper scripts located in `shlr/qjs/`.

### TypeScript Support (`tsc.c`)

The `tsc` plugin allows running `.ts` files directly. It functions by:
1.  Checking if the `.js` output is newer than the `.ts` source [libr/lang/p/tsc.c:78]().
2.  Invoking the system `tsc` compiler to generate an AMD-module compatible JavaScript file [libr/lang/p/tsc.c:91]().
3.  Patching the entrypoint using `patch_entrypoint` to inject radare2 globals like `R2Papi` and `EsilParser` [libr/lang/p/tsc.c:11-54](), [libr/lang/p/tsc.c:98-102]().
4.  Executing the resulting code via the `qjs` or `pipe` plugin [libr/lang/p/tsc.c:121-130]().

### r2.js and r2papi

The `shlr/qjs/` directory contains `js_r2papi.c`, which is a minified and C-wrapped version of the `r2papi` JavaScript library [shlr/qjs/js_r2papi.c:1-79]().

*   **R2Shell**: Provides shell-like utilities (`mkdir`, `ls`, `chdir`) implemented on top of `r2pipe` [shlr/qjs/js_r2papi.qjs:10-166]().
*   **EsilParser**: A JavaScript implementation for parsing and manipulating ESIL (Evaluable Strings Intermediate Language) expressions [shlr/qjs/js_r2papi.qjs:169-241]().
*   **Require System**: A custom `require` implementation (`js_require.c`) allows JavaScript scripts to load modules within the QuickJS environment [libr/lang/p/qjs.c:13]().

**Sources:** [libr/lang/p/tsc.c:1-169](), [shlr/qjs/js_r2papi.qjs:1-241](), [shlr/qjs/Makefile:38-81](), [libr/lang/p/qjs.c:13-14]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binr/r2r/load.c](binr/r2r/load.c)
- [binr/r2r/r2r.c](binr/r2r/r2r.c)
- [binr/r2r/r2r.h](binr/r2r/r2r.h)
- [binr/r2r/run.c](binr/r2r/run.c)
- [man/r2r.1](man/r2r.1)
- [test/fuzz/Makefile](test/fuzz/Makefile)
- [test/fuzz/README.md](test/fuzz/README.md)
- [test/fuzz/config.mk](test/fuzz/config.mk)
- [test/fuzz/fuzz_anal.c](test/fuzz/fuzz_anal.c)
- [test/fuzz/fuzz_bin.c](test/fuzz/fuzz_bin.c)
- [test/fuzz/fuzz_bin2.c](test/fuzz/fuzz_bin2.c)
- [test/fuzz/fuzz_bplist_parse.c](test/fuzz/fuzz_bplist_parse.c)
- [test/fuzz/fuzz_cmd.c](test/fuzz/fuzz_cmd.c)
- [test/fuzz/fuzz_common.h](test/fuzz/fuzz_common.h)
- [test/fuzz/fuzz_dwarf.c](test/fuzz/fuzz_dwarf.c)
- [test/fuzz/fuzz_fs.c](test/fuzz/fuzz_fs.c)
- [test/fuzz/fuzz_ia.c](test/fuzz/fuzz_ia.c)
- [test/fuzz/fuzz_pkcs7_parse.c](test/fuzz/fuzz_pkcs7_parse.c)
- [test/fuzz/fuzz_run_parseline.c](test/fuzz/fuzz_run_parseline.c)
- [test/fuzz/fuzz_types_parser.c](test/fuzz/fuzz_types_parser.c)
- [test/fuzz/meson.build](test/fuzz/meson.build)
- [test/unit/test_r2r.c](test/unit/test_r2r.c)

</details>



The `r2r` testing framework is the primary system for automated testing in radare2. It executes tests defined in a file-based test database, validates outputs, and provides detailed reporting. The framework supports multiple test types, parallel execution, and interactive debugging modes.

## Overview

`r2r` is implemented as a standalone tool in `binr/r2r/` that loads test definitions from `test/db/` and executes them by spawning radare2 processes. The framework uses a multi-threaded worker pool for parallel test execution and provides both command-line and JSON output formats.

**r2r Architecture and Test Execution Flow**

```mermaid
flowchart TD
    User["User/CI"]
    TestDB["test/db/*<br/>Test Definitions"]
    
    subgraph R2RCore["r2r Core (binr/r2r/)"]
        Main["main()<br/>binr/r2r/r2r.c"]
        LoadDB["r2r_test_database_load()<br/>binr/r2r/load.c"]
        State["R2RState<br/>Test Queue & Results"]
        Workers["Worker Threads<br/>r2r_run_thread()"]
    end
    
    subgraph TestExec["Test Execution"]
        RunTest["r2r_run_test()<br/>binr/r2r/run.c"]
        RunUnit["r2r_test_run_unit()"]
        RunCmd["r2r_run_cmd_test()"]
        RunAsm["r2r_run_asm_test()"]
        RunJSON["r2r_run_json_test()"]
    end
    
    SubprocStart["r2r_subprocess_start()<br/>binr/r2r/run.c"]
    R2["radare2 process"]
    Rasm2["rasm2 process"]
    
    User --> Main
    Main --> LoadDB
    LoadDB --> TestDB
    LoadDB --> State
    Main --> Workers
    Workers --> RunTest
    
    RunTest --> RunUnit
    RunTest --> RunCmd
    RunTest --> RunAsm
    RunTest --> RunJSON
    
    RunCmd --> SubprocStart
    RunAsm --> SubprocStart
    RunJSON --> SubprocStart
    
    SubprocStart --> R2
    SubprocStart --> Rasm2
    
    RunTest --> State
    State --> Main
```
Sources: [binr/r2r/r2r.c:26-42](), [binr/r2r/load.c:10-22](), [binr/r2r/run.c:224-240]()

## Test Types

`r2r` implements five distinct test types, each with its own runner logic and test file format. These are defined by the `R2RTestType` enum in `binr/r2r/r2r.h`:

| Test Type | Enum Constant | Runner Function | Description |
|-----------|---------------|-----------------|-------------|
| Command Tests | `R2R_TEST_TYPE_CMD` | `r2r_run_cmd_test` | Execute r2 commands and compare output |
| Assembly Tests | `R2R_TEST_TYPE_ASM` | `r2r_run_asm_test` | Test assembly/disassembly via rasm2 |
| JSON Tests | `R2R_TEST_TYPE_JSON` | `r2r_run_json_test` | Validate JSON command output structure |
| Fuzz Tests | `R2R_TEST_TYPE_FUZZ` | `r2r_run_fuzz_test` | Load files with r2 to detect crashes |
| Leak Tests | `R2R_TEST_TYPE_LEAK` | N/A | Leak detection using Valgrind/ASAN |

Sources: [binr/r2r/r2r.h:115-121](), [binr/r2r/r2r.h:238-241]()

## Test File Format

### Command Test Format

Command tests are defined in text files and parsed by `r2r_load_cmd_test_file()` in `binr/r2r/load.c`. Each test is represented by an `R2RCmdTest` structure. Records are defined by `KEY=VALUE` pairs and finalized with the `RUN` keyword.

```text
NAME=example_test
FILE=bins/elf/crackme
CMDS=<<EOF
pd 1
EOF
EXPECT=<<EOF
0x00400000      55             push rbp
EOF
RUN
```

**Command Test Fields (R2RCmdTest structure)**

| Field | R2RCmdTest Member | Parser Macro | Description |
|-------|-------------------|--------------|-------------|
| NAME | `name` | `DO_KEY_STR` | Test identifier used for reporting |
| FILE | `file` | `DO_KEY_STR` | Binary file path relative to `test/bins/` |
| ARGS | `args` | `DO_KEY_STR` | Additional arguments passed to radare2 |
| CMDS | `cmds` | `read_string_val` | Newline-separated r2 commands |
| EXPECT | `expect` | `read_string_val` | Expected stdout output |
| EXPECT_ERR | `expect_err` | `read_string_val` | Expected stderr output |
| BROKEN | `broken` | `DO_KEY_BOOL` | Mark test as expected to fail |
| TIMEOUT | `timeout` | `DO_KEY_NUM` | Custom timeout in seconds |

Sources: [binr/r2r/r2r.h:47-65](), [binr/r2r/load.c:100-156](), [binr/r2r/load.c:158-241]()

## Test Database Structure

The test database is organized hierarchically. The `r2r_test_database_load()` function recursively traverses paths to build the `R2RTestDatabase`.

**Test Database Entity Mapping**

```mermaid
classDiagram
    class R2RTestDatabase {
        +RVecR2RTestPtr tests
        +RStrConstPool strpool
    }
    class R2RTest {
        +const char* path
        +R2RTestType type
        +union cmd_test, asm_test, json_test, fuzz_test
    }
    class R2RCmdTest {
        +R2RCmdTestStringRecord name
        +R2RCmdTestStringRecord cmds
        +R2RCmdTestStringRecord expect
    }
    class R2RAsmTest {
        +const char* arch
        +char* disasm
        +ut8* bytes
    }
    R2RTestDatabase "1" *-- "many" R2RTest
    R2RTest o-- R2RCmdTest
    R2RTest o-- R2RAsmTest
```
Sources: [binr/r2r/r2r.h:129-143](), [binr/r2r/r2r.h:47-65](), [binr/r2r/r2r.h:92-102]()

## Running Tests

### Parallel Execution

`r2r` uses a multi-threaded model. The `WORKERS_DEFAULT` determines the number of threads spawned to process the `queue` in `R2RState`.

```c
// binr/r2r/r2r.c:10
#define WORKERS_DEFAULT 8

// binr/r2r/r2r.c:33
RThreadCond *cond; // signaled from workers to main thread to update status
RThreadLock *lock; // protects the queue and counters
```

### Subprocess Management

The framework abstracts platform-specific process execution via `R2RSubprocess`. On Windows, it uses named pipes for I/O redirection to handle overlapped operations.

| Platform | Implementation Detail | Source |
|----------|-----------------------|--------|
| Windows | `CreateNamedPipeA`, `CreateProcessA` | [binr/r2r/run.c:65-81](), [binr/r2r/run.c:276-300]() |
| Unix | `pipe()`, `fork()`, `execvp()` | [binr/r2r/run.c:22-44]() |

Sources: [binr/r2r/r2r.c:10-13](), [binr/r2r/r2r.c:33-42](), [binr/r2r/run.c:224-232]()

## Unit and Fuzz Testing

### Unit Tests
Unit tests are compiled as individual executables.
- **Execution**: `r2r_test_run_unit()` executes `make -C unit run` using `r_sandbox_system`.
- **Location**: Implementation details and test cases are found in `test/unit/`.

### Fuzz Tests
Fuzz tests utilize `libFuzzer` and are defined in `test/fuzz/meson.build`.
- **Targets**: Include `anal`, `bin`, `dwarf`, `json_parse`, `cmd`, etc.
- **Instrumentation**: Compiled with `-fsanitize=fuzzer,address`.
- **Custom Mutators**: Supports building custom mutators for specific targets like `fuzz_types_parser`.

Sources: [binr/r2r/r2r.c:203-214](), [test/fuzz/meson.build:1-23](), [test/fuzz/Makefile:24-28](), [test/fuzz/Makefile:68-118]()

## Configuration and Environment

`r2r` behavior can be modified via environment variables or command-line flags parsed in `main()`:

| Variable | CLI Flag | Description |
|----------|----------|-------------|
| `R2R_SKIP_ASM` | `-s asm` | Skip assembly tests |
| `R2R_SKIP_JSON` | `-s json` | Skip JSON tests |
| `R2R_JOBS` | `-j` | Set parallel job count (default 8) |
| `R2R_TIMEOUT` | `-t` | Set test timeout in seconds |
| `R2R_SHALLOW` | `-S` | Skip a random percentage of tests (0-100) |

Sources: [binr/r2r/r2r.c:68-86](), [binr/r2r/r2r.c:88-105](), [binr/r2r/r2r.c:107-135]()

## Result Reporting

Test results are categorized into four states defined in `R2RTestResult`:
1. `R2R_TEST_RESULT_OK`: Test passed.
2. `R2R_TEST_RESULT_FAILED`: Test failed.
3. `R2R_TEST_RESULT_BROKEN`: Test failed, but was marked as `BROKEN=1`.
4. `R2R_TEST_RESULT_FIXED`: Test passed, but was marked as `BROKEN=1`.

The results are tracked in `R2RState.counters` and can be exported to a JSON file using the `-o` flag via the `PJ` (Print JSON) object.

Sources: [binr/r2r/r2r.h:174-179](), [binr/r2r/r2r.c:31-42]()

---

# Page: Debugging and Dynamic Analysis

# Debugging and Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/line.c](libr/cons/line.c)
- [libr/cons/winutils.c](libr/cons/winutils.c)
- [libr/core/cmd_debug.inc.c](libr/core/cmd_debug.inc.c)
- [libr/core/visual_riu.inc.c](libr/core/visual_riu.inc.c)
- [libr/debug/debug.c](libr/debug/debug.c)
- [libr/debug/dmap.c](libr/debug/dmap.c)
- [libr/debug/dreg.c](libr/debug/dreg.c)
- [libr/debug/p/debug_native.c](libr/debug/p/debug_native.c)
- [libr/debug/p/native/linux/linux_coredump.h](libr/debug/p/native/linux/linux_coredump.h)
- [libr/debug/p/native/linux/linux_debug.c](libr/debug/p/native/linux/linux_debug.c)
- [libr/debug/p/native/linux/linux_debug.h](libr/debug/p/native/linux/linux_debug.h)
- [libr/debug/p/native/linux/reg/linux-loongarch64.h](libr/debug/p/native/linux/reg/linux-loongarch64.h)
- [libr/debug/plugin.c](libr/debug/plugin.c)
- [libr/debug/trace.c](libr/debug/trace.c)
- [libr/include/r_debug.h](libr/include/r_debug.h)
- [libr/util/str_strip.c](libr/util/str_strip.c)

</details>



The radare2 debugging subsystem provides a unified interface for dynamic analysis across diverse platforms and protocols. It abstracts the complexities of OS-specific process control, register access, and memory manipulation into a coherent API managed by the `RDebug` engine.

## Overview

The debugging architecture is centered around the `RDebug` structure, which orchestrates interaction between the user (via `RCore` commands) and various backends. The system supports native debugging (using OS primitives like `ptrace` or `mach`), remote debugging (GDB, WinKd, RAP), and hardware-assisted features.

### System Architecture

The following diagram illustrates the relationship between the core command layer and the underlying debug plugins.

**Debug Subsystem Orchestration**
```mermaid
graph TD
    subgraph "RCore (Command Layer)"
        A["cmd_debug.inc.c"] -- "d commands" --> B["RCore (r_core_debug_*)"]
    end

    subgraph "RDebug Engine (libr/debug)"
        B --> C["RDebug (r_debug_*)"]
        C --> D["RBreakpoint (r_bp_*)"]
        C --> E["RReg (r_reg_*)"]
        C --> F["RDebugSession"]
    end

    subgraph "Backends (RDebugPlugin)"
        C --> G["debug_native.c"]
        C --> H["debug_gdb.c"]
        C --> I["debug_winkd.c"]
        C --> J["debug_esil.c"]
    end

    G --> K["OS Primitives (ptrace/Mach/Win32)"]
    H --> L["GDB Remote Protocol"]
    I --> M["Windows Kernel Debugging"]
```
Sources: [libr/include/r_debug.h:283-304](), [libr/core/cmd_debug.inc.c:30-61](), [libr/debug/plugin.c:38-57]()

## Debug Engine (RDebug)

The `RDebug` engine is the central component of the dynamic analysis pipeline. It manages the lifecycle of a debug session, including attaching to processes, handling thread contexts, and coordinating with the register and breakpoint subsystems.

Key responsibilities include:
*   **Process/Thread Management**: Tracking PIDs and TIDs through `RDebugPid` structures.
*   **Execution Control**: Implementing `step`, `continue`, and `wait` operations that translate to plugin-specific calls.
*   **Memory Mapping**: Retrieving and displaying process memory maps via `r_debug_map_list`.
*   **Session Management**: Supporting checkpoints and history through `RDebugSession`.

For details, see [Debug Engine (RDebug)](#9.1).

Sources: [libr/include/r_debug.h:221-233](), [libr/debug/debug.c:11-18](), [libr/debug/dmap.c:87-101]()

## Breakpoints and Tracing

Radare2 handles both software and hardware breakpoints. Software breakpoints are managed by the `RBreakpoint` subsystem, which handles the "recoil" process—temporarily removing a breakpoint to step over the original instruction before re-inserting it.

**Breakpoint Hit Workflow**
```mermaid
sequenceDiagram
    participant P as Target Process
    participant D as RDebug (r_debug_bp_hit)
    participant B as RBreakpoint (r_bp_restore)
    participant R as RReg (PC adjustment)

    P->>D: SIGTRAP / Exception
    D->>B: r_bp_restore(dbg->bp, false) [Unset SW BPs]
    D->>R: r_reg_set_value(PC - bpsize)
    Note over D: Set recoil_mode = R_DBG_RECOIL_STEP
    D->>P: r_debug_step(1)
    P->>D: Step Complete
    D->>B: r_bp_restore(dbg->bp, true) [Re-enable SW BPs]
```
Sources: [libr/debug/debug.c:59-185](), [libr/debug/debug.c:210-252]()

The tracing subsystem (`RDebugTrace`) allows recording execution paths, instruction counts, and register changes during a session. It utilizes `RVecDebugTracepoint` for storing trace data.

Sources: [libr/debug/trace.c:9-29](), [libr/debug/trace.c:173-189](), [libr/include/r_debug.h:256-264]()

## Native Debugger Backends

The native debugger implementation (`debug_native.c`) acts as a wrapper for platform-specific APIs. It leverages different logic depending on the host operating system:
*   **Linux**: Uses `ptrace` for process control and `procfs` for memory map and status information. It handles syscall hooks via `PTRACE_SYSCALL`.
*   **macOS/iOS**: Uses the Mach microkernel interface (`task_for_pid`, `mach_vm_read`) and thread port manipulation via `xnu_debug.h` wrappers.
*   **Windows**: Uses the Win32 Debugging API (`DebugActiveProcess`, `WaitForDebugEvent`) via `windows_debug.h`.

For details, see [Native Debugger Backends](#9.2).

Sources: [libr/debug/p/debug_native.c:118-133](), [libr/debug/p/native/linux/linux_debug.c:90-103](), [libr/debug/p/native/linux/linux_debug.c:186-223]()

## Remote Debugging Protocols

Radare2 supports various remote debugging protocols through specialized plugins. This allows for cross-platform debugging and kernel-level analysis.

| Protocol | Plugin | Implementation Details |
| :--- | :--- | :--- |
| **GDB** | `debug_gdb` | Implements the GDB Remote Serial Protocol via `shlr/gdb`. |
| **WinKd** | `debug_winkd` | Implements the Windows Kernel Debugging protocol for NT kernels. |
| **QNX** | `debug_qnx` | Supports the QNX `pdebug` protocol. |
| **RAP** | `debug_rap` | Radare's own remote protocol for r2-to-r2 communication. |

For details, see [Remote Debugging Protocols](#9.3).

Sources: [libr/debug/plugin.c:38-57](), [libr/debug/p/debug_native.c:262-270]()

## Session and State Management

The `RDebugSession` structure facilitates "timeless" or reversible debugging concepts by managing checkpoints. Each `RDebugCheckpoint` stores the register arena state (`RRegArena`) and memory snapshots (`RDebugSnap`), allowing the user to revert the process state to a previous point in time.

Sources: [libr/include/r_debug.h:192-201](), [libr/include/r_debug.h:221-233](), [libr/debug/trace.c:123-144]()

---

# Page: Debug Engine (RDebug)

# Debug Engine (RDebug)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/line.c](libr/cons/line.c)
- [libr/cons/winutils.c](libr/cons/winutils.c)
- [libr/core/cmd_debug.inc.c](libr/core/cmd_debug.inc.c)
- [libr/core/visual_riu.inc.c](libr/core/visual_riu.inc.c)
- [libr/debug/debug.c](libr/debug/debug.c)
- [libr/debug/dmap.c](libr/debug/dmap.c)
- [libr/debug/dreg.c](libr/debug/dreg.c)
- [libr/debug/p/debug_native.c](libr/debug/p/debug_native.c)
- [libr/debug/p/native/linux/linux_coredump.h](libr/debug/p/native/linux/linux_coredump.h)
- [libr/debug/p/native/linux/linux_debug.c](libr/debug/p/native/linux/linux_debug.c)
- [libr/debug/p/native/linux/linux_debug.h](libr/debug/p/native/linux/linux_debug.h)
- [libr/debug/p/native/linux/reg/linux-loongarch64.h](libr/debug/p/native/linux/reg/linux-loongarch64.h)
- [libr/debug/plugin.c](libr/debug/plugin.c)
- [libr/debug/trace.c](libr/debug/trace.c)
- [libr/include/r_debug.h](libr/include/r_debug.h)
- [libr/util/str_strip.c](libr/util/str_strip.c)

</details>



The `RDebug` subsystem provides the infrastructure for dynamic analysis in radare2. It abstracts platform-specific debugging APIs (like `ptrace`, Mach ports, or the Windows Debug API) into a unified interface for process control, register manipulation, memory mapping, and breakpoint management.

## Architecture Overview

`RDebug` acts as a middle layer between `RCore` and various debugger plugins. It maintains the state of the debugged process (the "inferior"), including its PID, thread list, and stop reasons.

### Core Data Structures

| Structure | Description | File |
|-----------|-------------|------|
| `RDebug` | The main handle containing the debug session state, plugins, and configurations. | [libr/include/r_debug.h:283-366]() |
| `RDebugPlugin` | The interface definition for debugger backends (native, gdb, windbg, etc.). | [libr/include/r_debug.h:384-445]() |
| `RDebugReason` | Describes why the inferior stopped (breakpoint, signal, exit, etc.). | [libr/include/r_debug.h:133-141]() |
| `RDebugMap` | Represents a memory region in the target process. | [libr/include/r_debug.h:143-153]() |
| `RDebugInfo` | Metadata about the process (executable path, user, status). | [libr/include/r_debug.h:285-304]() |

### Component Interaction

The following diagram illustrates how `RDebug` interacts with the rest of the radare2 ecosystem, mapping high-level concepts to specific code entities.

**RDebug Architecture & Entity Mapping**
```mermaid
graph TD
    subgraph "Core Space"
        RCore["RCore (libr/core/core.c)"]
        CmdDebug["cmd_debug (libr/core/cmd_debug.inc.c)"]
    end

    subgraph "Debug Engine (RDebug)"
        RD["RDebug Struct (libr/include/r_debug.h)"]
        RDP["RDebugPlugin Interface (libr/include/r_debug.h)"]
        RDT["RDebugTrace (libr/debug/trace.c)"]
        RDS["RDebugSession (libr/include/r_debug.h)"]
    end

    subgraph "Plugins (Backends)"
        Native["debug_native (libr/debug/p/debug_native.c)"]
        GDB["debug_gdb (libr/debug/p/debug_gdb.c)"]
        ESIL["debug_esil (libr/debug/p/debug_esil.c)"]
    end

    subgraph "Auxiliary Systems"
        RReg["RReg (libr/include/r_reg.h)"]
        RBP["RBreakpoint (libr/include/r_bp.h)"]
        RIO["RIO (libr/include/r_io.h)"]
    end

    RCore --> RD
    CmdDebug --> RD
    RD --> RDP
    RDP --> Native
    RDP --> GDB
    RDP --> ESIL
    RD --> RReg
    RD --> RBP
    RD --> RIO
    RD --> RDT
    RD --> RDS
```
**Sources:** [libr/include/r_debug.h:283-445](), [libr/debug/debug.c:1-50](), [libr/core/cmd_debug.inc.c:30-61]()

## Process and Thread Management

`RDebug` manages multiple threads and processes through a list of `RDebugPid` structures.

- **Attach:** Performed via `r_debug_attach()`, which calls the plugin's `attach` method. In the native plugin, this routes to platform-specific logic like `linux_attach`, `w32_attach`, or `xnu_attach`. [libr/debug/p/debug_native.c:135-158]()
- **Thread Selection:** The `r_debug_select(dbg, pid, tid)` function switches the current focus to a specific thread. On Linux, this is implemented in `linux_select`. [libr/debug/p/debug_native.c:173-182]()
- **Thread Control:** On Linux, `linux_stop_threads` is used to halt all running threads except the one reported by a wait event. [libr/debug/p/debug_native.c:206-213]()

**Sources:** [libr/debug/p/debug_native.c:135-213](), [libr/debug/p/native/linux/linux_debug.c:80-90]()

## Execution Control: Step, Continue, and Recoil

Execution control is a two-stage process, especially when dealing with software breakpoints.

### The Recoil Mechanism
When a software breakpoint is hit, the Program Counter (PC) typically points to the instruction after the breakpoint (e.g., on x86) or at the breakpoint itself. `RDebug` must "recoil" to allow the program to continue without immediately re-triggering the same breakpoint:
1. **Stage 1 (`r_debug_bp_hit`):** Restore the original byte, fix the program counter to the start of the instruction, and notify the core. [libr/debug/debug.c:59-185]()
2. **Stage 2 (`r_debug_recoil`):** Before the next continue/step, it single-steps the original instruction, then re-inserts the breakpoint. [libr/debug/debug.c:210-253]()

### Execution Flow Control

**Step/Continue Logic Flow**
```mermaid
sequenceDiagram
    participant C as RCore (libr/core/core.c)
    participant D as RDebug (libr/debug/debug.c)
    participant P as RDebugPlugin (libr/debug/p/debug_native.c)
    participant B as RBreakpoint (libr/bp/bp.c)

    C->>D: r_debug_continue(dbg)
    D->>D: r_debug_recoil(dbg, R_DBG_RECOIL_CONTINUE)
    Note over D: Handles BP restoration & single-step past hit BP
    D->>P: plugin->continue(pid, tid, sig)
    P->>P: ptrace(PTRACE_CONT) / w32_continue()
    P-->>D: Stop Reason (e.g., R_DEBUG_REASON_BREAKPOINT)
    D->>B: r_bp_get_at(pc)
    D->>C: Update Core State (r_core_cmd_call)
```
**Sources:** [libr/debug/debug.c:59-253](), [libr/debug/p/debug_native.c:225-260]()

## Breakpoint Management

Breakpoints are managed via the `RBreakpoint` subsystem (`RBP`), but `RDebug` coordinates their application.
- **Software Breakpoints:** `RDebug` uses `r_bp_restore()` to write trap instructions into memory before execution. [libr/debug/debug.c:77-79]()
- **Hardware Breakpoints:** Handled via the `drx` interface. On x86, this interacts with debug registers (DR0-DR7). [libr/debug/debug.c:42-48](), [libr/debug/p/debug_native.c:9-13]()
- **Breakpoint Indexing:** Users can manipulate breakpoints by index using the `dbi` command family. [libr/core/cmd_debug.inc.c:63-78]()

**Sources:** [libr/debug/debug.c:31-48](), [libr/core/cmd_debug.inc.c:80-108]()

## Register Synchronization

Registers are not automatically synced with the hardware on every command for performance reasons.
- **Read Sync:** `r_debug_reg_sync(dbg, type, false)` reads registers from the process into the `RReg` arena using `plugin->reg_read`. [libr/debug/dreg.c:6-82]()
- **Write Sync:** `r_debug_reg_sync(dbg, type, true)` flushes the local `RReg` arena back to the process using `plugin->reg_write`. [libr/debug/dreg.c:52-63]()
- **Register Profiles:** Each plugin provides a register profile (e.g., `linux_reg_profile`) that defines the layout for the current architecture/OS. [libr/debug/p/native/linux/linux_debug.c:27-77]()

**Sources:** [libr/debug/dreg.c:6-82](), [libr/debug/p/native/linux/linux_debug.c:27-77]()

## Memory Maps

Memory maps provide a view of the process's virtual address space. `RDebug` retrieves these maps from the OS.

- **Map Display:** The `r_debug_map_list` function handles various output formats, including JSON (`dmj`) and ASCII art. [libr/debug/dmap.c:87-184]()
- **Linux Implementation:** On Linux, maps are typically parsed from `/proc/pid/maps` via the `procfs` utility. [libr/debug/p/native/linux/linux_debug.c:13-14]()

| Map Property | Description | Structure Field |
|--------------|-------------|-----------------|
| Virtual Start| Start address of the region | `map->addr` |
| Virtual End  | End address of the region   | `map->addr_end` |
| Permissions  | rwx flags                   | `map->perm` |
| Name/File    | Associated library or file  | `map->name` / `map->file` |

**Sources:** [libr/debug/dmap.c:8-21](), [libr/debug/dmap.c:87-184](), [libr/include/r_debug.h:143-153]()

## Debug Plugin Interface

The `RDebugPlugin` structure defines the contract for any debugger backend. Plugins are managed via `RLibStore`.

| Function Pointer | Purpose |
|------------------|---------|
| `attach(dbg, pid)` | Attach to a process. |
| `step(dbg)` | Execute a single instruction. |
| `continue(dbg, pid, tid, sig)` | Resume execution. |
| `reg_read` / `reg_write` | Sync register state. |
| `maps(dbg)` | Retrieve memory maps. |
| `drx(...)` | Handle hardware breakpoints/watchpoints. |

**Sources:** [libr/include/r_debug.h:384-445](), [libr/debug/plugin.c:125-144]()

## Tracing and Session Management

`RDebug` includes a tracing engine (`RDebugTrace`) and a session manager (`RDebugSession`) for recording execution and state changes.
- **Trace Points:** Execution can be logged at specific addresses using `r_debug_trace_add`. [libr/debug/trace.c:191-196]()
- **State Recording:** During a step, `r_debug_trace_ins_before` and `r_debug_trace_ins_after` capture register and memory changes to the `RDebugSession`. [libr/debug/trace.c:49-168]()
- **Syscall Tracing:** On Linux, `PTRACE_SYSCALL` is used to implement `dcs` (continue until syscall) and syscall logging. [libr/debug/p/native/linux/linux_debug.c:98-105]()

**Sources:** [libr/debug/trace.c:9-47](), [libr/debug/trace.c:118-168](), [libr/debug/p/native/linux/linux_debug.c:186-223]()

---

# Page: Native Debugger Backends

# Native Debugger Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.bat](configure.bat)
- [libr/arch/p/arm/v35/Makefile](libr/arch/p/arm/v35/Makefile)
- [libr/bin/mangling/cxx/libiberty.h](libr/bin/mangling/cxx/libiberty.h)
- [libr/cons/line.c](libr/cons/line.c)
- [libr/cons/winutils.c](libr/cons/winutils.c)
- [libr/core/cmd_debug.inc.c](libr/core/cmd_debug.inc.c)
- [libr/core/dmh_windows.inc.c](libr/core/dmh_windows.inc.c)
- [libr/core/visual_riu.inc.c](libr/core/visual_riu.inc.c)
- [libr/debug/ddesc.c](libr/debug/ddesc.c)
- [libr/debug/debug.c](libr/debug/debug.c)
- [libr/debug/dmap.c](libr/debug/dmap.c)
- [libr/debug/dreg.c](libr/debug/dreg.c)
- [libr/debug/p/debug_evm.c](libr/debug/p/debug_evm.c)
- [libr/debug/p/debug_native.c](libr/debug/p/debug_native.c)
- [libr/debug/p/debug_windbg.c](libr/debug/p/debug_windbg.c)
- [libr/debug/p/native/darwin.c](libr/debug/p/native/darwin.c)
- [libr/debug/p/native/linux/linux_coredump.h](libr/debug/p/native/linux/linux_coredump.h)
- [libr/debug/p/native/linux/linux_debug.c](libr/debug/p/native/linux/linux_debug.c)
- [libr/debug/p/native/linux/linux_debug.h](libr/debug/p/native/linux/linux_debug.h)
- [libr/debug/p/native/linux/reg/linux-loongarch64.h](libr/debug/p/native/linux/reg/linux-loongarch64.h)
- [libr/debug/p/native/maps/darwin.c](libr/debug/p/native/maps/darwin.c)
- [libr/debug/p/native/windows/windows_debug.c](libr/debug/p/native/windows/windows_debug.c)
- [libr/debug/p/native/windows/windows_message.c](libr/debug/p/native/windows/windows_message.c)
- [libr/debug/p/native/xnu/reg/darwin-arm64.h](libr/debug/p/native/xnu/reg/darwin-arm64.h)
- [libr/debug/p/native/xnu/xnu_debug.c](libr/debug/p/native/xnu/xnu_debug.c)
- [libr/debug/p/native/xnu/xnu_debug.h](libr/debug/p/native/xnu/xnu_debug.h)
- [libr/debug/p/native/xnu/xnu_excthreads.c](libr/debug/p/native/xnu/xnu_excthreads.c)
- [libr/debug/p/native/xnu/xnu_threads.c](libr/debug/p/native/xnu/xnu_threads.c)
- [libr/debug/p/native/xnu/xnu_threads.h](libr/debug/p/native/xnu/xnu_threads.h)
- [libr/debug/plugin.c](libr/debug/plugin.c)
- [libr/debug/trace.c](libr/debug/trace.c)
- [libr/include/r_debug.h](libr/include/r_debug.h)
- [libr/include/r_util/r_w32.h](libr/include/r_util/r_w32.h)
- [libr/util/str_strip.c](libr/util/str_strip.c)
- [libr/util/thread_cond.c](libr/util/thread_cond.c)
- [libr/util/w32.c](libr/util/w32.c)
- [make.bat](make.bat)
- [preconfigure.bat](preconfigure.bat)
- [shlr/spp/r_api.h](shlr/spp/r_api.h)
- [sys/create_r2.bat](sys/create_r2.bat)
- [test/db/archos/darwin-arm_64/dbg](test/db/archos/darwin-arm_64/dbg)

</details>



The native debugger backends in radare2 provide the platform-specific glue between the high-level `RDebug` engine and the operating system's debugging APIs. These backends implement essential primitives such as process attachment, register manipulation, memory mapping, and signal/exception handling for Linux, macOS (XNU), Windows, and various BSD flavors.

## Architecture Overview

The native debugger is implemented as a plugin within the `libr/debug` subsystem. The primary entry point for native debugging is `debug_native.c`, which acts as a dispatcher to platform-specific implementations located in `libr/debug/p/native/` [libr/debug/p/debug_native.c:24-81]().

### Debugger Plugin Interface
Each backend must satisfy the `RDebugPlugin` interface, which includes hooks for:
- `step`: Execute a single instruction [libr/debug/p/debug_native.c:118-133]().
- `reg_read` / `reg_write`: Synchronize CPU state [libr/debug/p/debug_native.c:17-18]().
- `attach` / `detach`: Manage process lifecycle [libr/debug/p/debug_native.c:135-170]().
- `wait`: Wait for the inferior to change state [libr/debug/p/native/xnu/xnu_debug.c:253-259]().
- `info`: Retrieve process metadata like executable path and CWD [libr/debug/debug.c:11-18]().

### Data Flow: Signal to RDebugReason
When a process stops, the backend translates OS-specific statuses (like `waitpid` status on Linux or Mach exceptions on XNU) into a cross-platform `RDebugReason` [libr/include/r_debug.h:133-141]().

**Entity Mapping: OS Signals to RDebug Entities**
The following diagram illustrates how platform-specific events are captured by the `native` plugin and mapped to internal `RDebug` states.

```mermaid
graph TD
    subgraph "OS Space"
        LINUX_SIG["Linux: PTRACE_EVENT / SIGTRAP"]
        XNU_EXC["XNU: Mach Exception Message"]
        WIN_EVT["Windows: DEBUG_EVENT"]
    end

    subgraph "Code Entity Space (libr/debug/p/native/)"
        L_DBG["linux_handle_signals()"]
        X_DBG["__xnu_wait()"]
        W_DBG["w32_continue()"]
        
        L_EVT["linux_ptrace_event()"]
    end

    subgraph "RDebug Engine"
        REASON["RDebugReason.type"]
        R_BP["R_DEBUG_REASON_BREAKPOINT"]
        R_ST["R_DEBUG_REASON_STEP"]
        R_ERR["R_DEBUG_REASON_SEGFAULT"]
    end

    LINUX_SIG --> L_DBG
    L_DBG --> L_EVT
    XNU_EXC --> X_DBG
    WIN_EVT --> W_DBG

    L_EVT --> REASON
    X_DBG --> REASON
    W_DBG --> REASON

    REASON --> R_BP
    REASON --> R_ST
    REASON --> R_ERR
```
Sources: [libr/debug/p/native/linux/linux_debug.c:90-173](), [libr/debug/p/native/linux/linux_debug.c:224-243](), [libr/include/r_debug.h:94-123]()

---

## Linux Backend (ptrace)

The Linux implementation relies heavily on the `ptrace` system call and the `/proc` filesystem [libr/debug/p/native/linux/linux_debug.c:13-19]().

### Key Components
- **Process Management**: Uses `PTRACE_ATTACH`, `PTRACE_DETACH`, and `PTRACE_CONT` [libr/debug/p/debug_native.c:143-168]().
- **Thread Handling**: radare2 tracks threads by iterating over `/proc/PID/task` and uses `PTRACE_SETOPTIONS` with `PTRACE_O_TRACECLONE` to automatically catch new threads [libr/debug/p/native/linux/linux_debug.c:83-88]().
- **Register Access**: Architecture-specific register profiles are loaded (e.g., `linux-x64.h`) based on the detected architecture and bitness [libr/debug/p/native/linux/linux_debug.c:27-77]().
- **Syscall Tracing**: Supports `PTRACE_SYSCALL` for intercepting entry and exit points, integrated with `RConfig` options like `cmd.syscall.enter` [libr/debug/p/native/linux/linux_debug.c:98-128]().

### Linux Signal Handling
The function `linux_handle_signals` uses `PTRACE_GETSIGINFO` to differentiate between standard signals (SIGSEGV, SIGINT) and debugger events (SIGTRAP) [libr/debug/p/native/linux/linux_debug.c:225-240]().

Sources: [libr/debug/p/native/linux/linux_debug.c:1-243](), [libr/debug/p/debug_native.c:62-74]()

---

## macOS/XNU Backend (Mach)

XNU debugging utilizes Mach ports and exception handlers rather than just standard Unix signals [libr/debug/p/native/xnu/xnu_debug.c:8-12]().

### Mach Exception Handling
While radare2 can use `ptrace` on macOS for basic operations (`XNU_USE_PTRACE`), the preferred method for robust debugging is via Mach exception threads.
- **Task Ports**: The backend acquires a task port for the PID using `task_for_pid` workarounds for different OS versions [libr/debug/p/native/xnu/xnu_debug.c:202-251]().
- **Thread States**: Register access is performed via `thread_get_state` and `thread_set_state` using flavors like `x86_THREAD_STATE64` or `ARM_UNIFIED_THREAD_STATE` [libr/debug/p/native/xnu/xnu_debug.c:53-121]().

### Memory Mapping
Memory maps on XNU are retrieved by iterating through the VM regions of a task. The backend also supports `proc_regionfilename` to identify backing files for memory regions [libr/debug/p/native/xnu/xnu_debug.c:123-132]().

Sources: [libr/debug/p/native/xnu/xnu_debug.c:1-276](), [libr/debug/p/native/xnu/xnu_debug.h:1-50]()

---

## Windows Backend (WinAPI)

The Windows backend utilizes the Win32 Debugging API and native context manipulation.

### Debug Loop and Events
The Windows backend manages a list of thread structures to track handles and thread-local storage (TLS) bases.
- **Register Context**: Uses the `CONTEXT` structure. For modern processors, it handles extended states (AVX/YMM) via `InitializeContext` and `LocateXStateFeature` [libr/debug/p/native/windows/windows_debug.c:124-150]().
- **Window Messages**: Unique to Windows, radare2 can set conditional breakpoints on window message handlers [libr/core/cmd_debug.inc.c:102-104]().

**Entity Mapping: Windows Debugger Structures**
The following diagram shows the relationship between Win32 API structures and the `RDebug` internal management.

```mermaid
classDiagram
    class THREAD_ITEM {
        +DWORD tid
        +HANDLE hThread
        +LPVOID lpThreadLocalBase
        +BOOL bFinished
    }
    class RDebug {
        +int pid
        +RList* threads
        +RReg* reg
    }
    class CONTEXT {
        +DWORD ContextFlags
        +Dr0..Dr7
        +Rip/Eip
    }

    RDebug "1" *-- "many" THREAD_ITEM : tracks
    THREAD_ITEM ..> CONTEXT : GetThreadContext()
    RDebug ..> CONTEXT : syncs to RReg
```
Sources: [libr/debug/p/native/windows/windows_debug.c:16-57](), [libr/include/r_debug.h:283-304](), [libr/debug/p/debug_native.c:33-46]()

---

## Register Synchronization

Register synchronization is a two-step process handled by `r_debug_reg_sync` [libr/debug/dreg.c:6-82]().

1.  **Read Path (`must_write=false`)**:
    - `RDebug` calls the plugin's `reg_read`.
    - The plugin populates a buffer with raw register data from the OS.
    - `r_reg_set_bytes` updates the `RReg` arena [libr/debug/dreg.c:64-75]().
2.  **Write Path (`must_write=true`)**:
    - `r_reg_get_bytes` extracts the current arena state.
    - The plugin's `reg_write` is called to push these bytes back to the hardware/OS [libr/debug/dreg.c:52-63]().

### Hardware Breakpoints (DRX)
On x86 platforms, the native backends support hardware breakpoints via Debug Registers (DR0-DR7). The `drx` implementation manages these registers during the register sync process [libr/debug/p/debug_native.c:42-48]().

Sources: [libr/debug/dreg.c:6-82](), [libr/debug/p/debug_native.c:42-48]()

---

## Memory Maps and Tracing

### Memory Maps (`RDebugMap`)
The `RDebugMap` structure abstracts memory segments across platforms, including permissions and backing files [libr/include/r_debug.h:143-153]().
- **Listing**: The `dm` command family iterates through `dbg->maps` and `dbg->maps_user` to display memory layout [libr/debug/dmap.c:125-177]().
- **ASCII Art**: radare2 provides a visual representation of the address space via `print_debug_maps_ascii_art` [libr/debug/dmap.c:213-234]().

### Instruction Tracing
The `RDebugTrace` system records executed addresses. Backends integrate with this by calling `r_debug_trace_pc` or `r_debug_trace_op` after a step or breakpoint hit [libr/debug/trace.c:173-196]().

Sources: [libr/include/r_debug.h:143-153](), [libr/debug/dmap.c:87-184](), [libr/debug/trace.c:9-38]()

---

# Page: Remote Debugging Protocols

# Remote Debugging Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/core/rtr.c](libr/core/rtr.c)
- [libr/core/rtr_http.inc.c](libr/core/rtr_http.inc.c)
- [libr/core/rtr_shell.inc.c](libr/core/rtr_shell.inc.c)
- [libr/debug/p/debug_bf.c](libr/debug/p/debug_bf.c)
- [libr/debug/p/debug_bochs.c](libr/debug/p/debug_bochs.c)
- [libr/debug/p/debug_esil.c](libr/debug/p/debug_esil.c)
- [libr/debug/p/debug_gdb.c](libr/debug/p/debug_gdb.c)
- [libr/debug/p/debug_io.c](libr/debug/p/debug_io.c)
- [libr/debug/p/debug_qnx.c](libr/debug/p/debug_qnx.c)
- [libr/debug/p/debug_rap.c](libr/debug/p/debug_rap.c)
- [libr/debug/p/debug_rv32ima.c](libr/debug/p/debug_rv32ima.c)
- [libr/debug/p/debug_winkd.c](libr/debug/p/debug_winkd.c)
- [libr/include/r_socket.h](libr/include/r_socket.h)
- [libr/io/io_memory.c](libr/io/io_memory.c)
- [libr/io/p/io_debug.c](libr/io/p/io_debug.c)
- [libr/io/p/io_gzip.c](libr/io/p/io_gzip.c)
- [libr/io/p/io_http.c](libr/io/p/io_http.c)
- [libr/io/p/io_isotp.c](libr/io/p/io_isotp.c)
- [libr/io/p/io_malloc.c](libr/io/p/io_malloc.c)
- [libr/io/p/io_null.c](libr/io/p/io_null.c)
- [libr/io/p/io_r2web.c](libr/io/p/io_r2web.c)
- [libr/io/p/io_rap.c](libr/io/p/io_rap.c)
- [libr/io/p/io_reg.c](libr/io/p/io_reg.c)
- [libr/io/p/io_serial.c](libr/io/p/io_serial.c)
- [libr/io/p/io_socket.c](libr/io/p/io_socket.c)
- [libr/io/p/io_tcpslurp.c](libr/io/p/io_tcpslurp.c)
- [libr/io/p/io_treebuf.c](libr/io/p/io_treebuf.c)
- [libr/io/p/io_winkd.c](libr/io/p/io_winkd.c)
- [libr/io/p/io_xalz.c](libr/io/p/io_xalz.c)
- [libr/io/p/io_xattr.c](libr/io/p/io_xattr.c)
- [libr/io/p/xalz.mk](libr/io/p/xalz.mk)
- [libr/main/rarun2.c](libr/main/rarun2.c)
- [libr/muta/p/add.mk](libr/muta/p/add.mk)
- [libr/muta/p/muta_add.c](libr/muta/p/muta_add.c)
- [libr/muta/p/muta_sip.c](libr/muta/p/muta_sip.c)
- [libr/socket/r2pipe.c](libr/socket/r2pipe.c)
- [libr/socket/run.c](libr/socket/run.c)
- [libr/socket/socket.c](libr/socket/socket.c)
- [libr/socket/socket_http.c](libr/socket/socket_http.c)
- [libr/socket/socket_http_server.c](libr/socket/socket_http_server.c)
- [libr/socket/socket_rap_client.c](libr/socket/socket_rap_client.c)
- [libr/socket/socket_rap_server.c](libr/socket/socket_rap_server.c)
- [shlr/gdb/include/gdbclient/commands.h](shlr/gdb/include/gdbclient/commands.h)
- [shlr/gdb/include/gdbclient/responses.h](shlr/gdb/include/gdbclient/responses.h)
- [shlr/gdb/include/libgdbr.h](shlr/gdb/include/libgdbr.h)
- [shlr/gdb/include/reg/mips.h](shlr/gdb/include/reg/mips.h)
- [shlr/gdb/include/utils.h](shlr/gdb/include/utils.h)
- [shlr/gdb/src/arch.c](shlr/gdb/src/arch.c)
- [shlr/gdb/src/common.c](shlr/gdb/src/common.c)
- [shlr/gdb/src/gdbclient/core.c](shlr/gdb/src/gdbclient/core.c)
- [shlr/gdb/src/gdbclient/responses.c](shlr/gdb/src/gdbclient/responses.c)
- [shlr/gdb/src/gdbclient/xml.c](shlr/gdb/src/gdbclient/xml.c)
- [shlr/gdb/src/gdbserver/core.c](shlr/gdb/src/gdbserver/core.c)
- [shlr/gdb/src/libgdbr.c](shlr/gdb/src/libgdbr.c)
- [shlr/gdb/src/packet.c](shlr/gdb/src/packet.c)
- [shlr/gdb/src/utils.c](shlr/gdb/src/utils.c)
- [shlr/winkd/winkd.c](shlr/winkd/winkd.c)
- [shlr/winkd/winkd.h](shlr/winkd/winkd.h)
- [test/db/extras/anal/hexagon](test/db/extras/anal/hexagon)
- [test/db/formats/pdb](test/db/formats/pdb)
- [test/db/io/hex](test/db/io/hex)
- [test/unit/test_debug.c](test/unit/test_debug.c)
- [test/unit/test_punycode.c](test/unit/test_punycode.c)

</details>



radare2 supports a wide variety of remote debugging protocols through specialized libraries and plugins. This infrastructure allows users to debug targets ranging from embedded systems and kernels to remote analysis sessions over the network. The primary protocols implemented include the GDB Remote Serial Protocol (via `libgdbr`), Windows Kernel Debugging (WinKd), QNX Pdebug, and radare2's own Radare Analysis Protocol (RAP).

## GDB Remote Serial Protocol (libgdbr)

The GDB remote support in radare2 is primarily implemented in `shlr/gdb`, which provides `libgdbr`. This library handles the low-level packet construction, checksumming, and state management required by the GDB Remote Serial Protocol (RSP).

### Architecture and Data Flow

The integration follows a layered approach where the `RDebug` plugin `debug_gdb` acts as a bridge between the radare2 debug engine and the `libgdbr_t` client.

1.  **RDebug Plugin**: `libr/debug/p/debug_gdb.c` implements the `RDebugPlugin` interface.
2.  **Client Library**: `shlr/gdb/src/gdbclient/core.c` manages the session state using the `libgdbr_t` structure [shlr/gdb/include/libgdbr.h:54-105]().
3.  **Transport Layer**: `RSocket` (from `libr/socket`) provides the underlying TCP or Serial communication [libr/include/r_socket.h:69-85]().

### Key Functions and Lifecycle

- **Connection**: `gdbr_connect` initializes the socket (TCP or Serial) and performs the initial handshake, including `qSupported` queries and feature negotiation (e.g., `no-ack` mode) [shlr/gdb/src/gdbclient/core.c:200-280]().
- **Register Access**: `gdb_reg_read` calls `gdbr_read_registers`, which sends the `g` packet. The results are parsed and stored in the `PluginData` register buffer [libr/debug/p/debug_gdb.c:73-120]().
- **XML Target Support**: For modern targets, `gdbr_read_target_xml` fetches target descriptions to dynamically build register profiles [shlr/gdb/src/gdbclient/xml.c:15-118]().
- **Execution Control**: `gdbr_step` and `gdbr_continue` send the `s` and `c` (or `vCont`) packets respectively [shlr/gdb/src/gdbclient/core.c:240-260]().

### GDB Protocol Interaction Diagram

Title: GDB Remote Protocol Entity Mapping
```mermaid
graph TD
    subgraph "radare2 Core Space"
        RCore["RCore"]
        RDebug["RDebug Engine"]
    end

    subgraph "GDB Plugin Space (libr/debug/p/debug_gdb.c)"
        PluginData["PluginData (struct)"]
        GdbAttach["r_debug_gdb_attach()"]
        GdbStep["r_debug_gdb_step()"]
    end

    subgraph "libgdbr Space (shlr/gdb/)"
        LibGDBR["libgdbr_t (handle)"]
        GdbConnect["gdbr_connect()"]
        SendMsg["send_msg()"]
        ReadPacket["read_packet()"]
        RegCache["reg_cache (static struct)"]
    end

    subgraph "Transport Space (libr/socket/)"
        RSocket["RSocket"]
        TcpConnect["r_socket_connect_tcp()"]
        SerialConnect["r_socket_connect_serial()"]
    end

    RDebug --> GdbAttach
    GdbAttach --> GdbConnect
    GdbConnect --> TcpConnect
    GdbConnect --> SerialConnect
    GdbStep --> SendMsg
    SendMsg --> RSocket
    PluginData -- "holds" --> LibGDBR
    LibGDBR -- "updates" --> RegCache
```
**Sources:** [libr/debug/p/debug_gdb.c:15-31](), [shlr/gdb/src/gdbclient/core.c:74-128](), [shlr/gdb/src/gdbclient/core.c:200-240](), [libr/include/r_socket.h:108-112]()

---

## Windows Kernel Debugging (WinKd)

Radare2 supports the Windows Kernel Debugging protocol (KD), used for debugging Windows kernels over serial, network, or USB connections. This is implemented in `shlr/winkd` and exposed via the `debug_winkd` plugin.

### Implementation Details

The protocol relies on a state machine that handles `kd_packet_t` structures. These packets consist of a leader (control or data), a packet type, and a checksum.

- **Handshake**: `winkd_sync` is used to synchronize the connection with the target by sending break sequences and waiting for a response [libr/debug/p/debug_winkd.c:155-159]().
- **State Changes**: The debugger waits for `KD_PACKET_TYPE_STATE_CHANGE64` packets, which notify the host of exceptions or module loads [libr/debug/p/debug_winkd.c:87-98]().
- **Context Management**: The session state is maintained in a context structure that tracks sequence IDs and the current target architecture (x86 vs x64).

### WinKd Packet Handling

| Function | Role |
| :--- | :--- |
| `kd_read_packet` | Low-level byte stream parsing into `kd_packet_t`. |
| `winkd_wait_packet` | High-level loop that filters for specific packet types and handles background I/O replies. |
| `do_io_reply` | Automatically responds to `KD_PACKET_TYPE_FILE_IO` requests from the target. |

**Sources:** [libr/debug/p/debug_winkd.c:74-132](), [shlr/winkd/winkd.c:150-226]()

---

## Radare Analysis Protocol (RAP)

RAP is a proprietary radare2 protocol designed for remote I/O and command execution. It allows a radare2 instance to act as a server (providing access to files or a debug session) while another instance acts as a client.

### Protocol Packets

The protocol uses a simple command-response model defined in `r_socket.h`:

- `RAP_PACKET_OPEN` (1): Open a remote file [libr/include/r_socket.h:189]().
- `RAP_PACKET_READ` (2): Read memory/file content [libr/include/r_socket.h:190]().
- `RAP_PACKET_WRITE` (3): Write memory/file content [libr/include/r_socket.h:191]().
- `RAP_PACKET_CMD` (7): Execute a radare2 command on the server [libr/include/r_socket.h:195]().
- `RAP_PACKET_REPLY` (0x80): Bitmask indicating a response from the server [libr/include/r_socket.h:196]().

### RAP Server Implementation

The server logic in `libr/socket/socket_rap_server.c` uses a dispatch loop within `r_socket_rap_server_continue`. It reads a packet header, determines the type, and executes the corresponding callback [libr/socket/socket_rap_server.c:53-155]().

Title: RAP Server Command Dispatch
```mermaid
sequenceDiagram
    participant C as RAP Client
    participant S as RSocketRapServer
    participant CB as Server Callbacks (rap_server_cmd)

    C->>S: Send RAP_PACKET_CMD (len + cmd)
    S->>S: r_socket_read_block(fd, buf, 1)
    Note over S: Detects RAP_PACKET_CMD [0x07]
    S->>S: Reads command length (BE32)
    S->>CB: s->cmd(s->user, cmd_string)
    CB-->>S: Return result string
    S->>C: Send RAP_PACKET_CMD | RAP_PACKET_REPLY [0x87]
    S->>C: Send result string length and data
```
**Sources:** [libr/socket/socket_rap_server.c:53-155](), [libr/include/r_socket.h:181-212]()

---

## R2Pipe and Remote Scripting

While not a debugging protocol in the strict sense, `r2pipe` provides the infrastructure for remote interaction via pipes, sockets, or HTTP.

- **Environment-based**: When radare2 spawns a child process, it sets `R2PIPE_IN` and `R2PIPE_OUT` environment variables to file descriptors for communication [libr/socket/r2pipe.c:185-203]().
- **HTTP/r2web**: `R2Pipe` can be configured to send commands via HTTP POST requests to a remote `r2web` instance [libr/socket/r2pipe.c:254-265]().
- **Socket Spawn**: The `r_socket_spawn` function uses `rarun2` to start a process and listen on a random port, then connects to it via TCP [libr/socket/socket.c:201-253]().

### R2Pipe Structure
The `R2Pipe` structure encapsulates the communication channels, supporting both local pipes and remote HTTP endpoints [libr/include/r_socket.h:51-67]().

```c
typedef struct {
#if R2__WINDOWS__
    HANDLE pipe;
    HANDLE child;
#else
    int child;
    int input[2];
    int output[2];
#endif
    RCoreBind coreb;
    char *http_url;
    bool is_http;
} R2Pipe;
```

### HTTP Remote Interface
The `rtr_http` system in `libr/core/rtr.c` and `libr/core/rtr_http.inc.c` provides a web-based remote interface. It handles `GET` and `POST` requests, allowing command execution via the `/cmd/` endpoint [libr/core/rtr_http.inc.c:96-224]().

**Sources:** [libr/include/r_socket.h:51-67](), [libr/socket/r2pipe.c:33-59](), [libr/core/rtr_http.inc.c:96-150](), [libr/socket/socket.c:201-253]()

---

# Page: Search, Flags, and Signatures

# Search, Flags, and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/intro.md](doc/intro.md)
- [libr/anal/flirt.c](libr/anal/flirt.c)
- [libr/anal/global.c](libr/anal/global.c)
- [libr/anal/sign.c](libr/anal/sign.c)
- [libr/arch/p/mips/plugin_cs.c](libr/arch/p/mips/plugin_cs.c)
- [libr/arch/p/mips_gnu/plugin.c](libr/arch/p/mips_gnu/plugin.c)
- [libr/core/cmd_flag.inc.c](libr/core/cmd_flag.inc.c)
- [libr/core/cmd_search.inc.c](libr/core/cmd_search.inc.c)
- [libr/core/cmd_search_gadget.inc.c](libr/core/cmd_search_gadget.inc.c)
- [libr/core/cmd_zign.inc.c](libr/core/cmd_zign.inc.c)
- [libr/core/panels.inc.c](libr/core/panels.inc.c)
- [libr/flag/flag.c](libr/flag/flag.c)
- [libr/flag/zones.c](libr/flag/zones.c)
- [libr/include/r_flag.h](libr/include/r_flag.h)
- [libr/include/r_sign.h](libr/include/r_sign.h)
- [libr/main/rasign2.c](libr/main/rasign2.c)
- [test/db/anal/avr](test/db/anal/avr)
- [test/db/anal/mips](test/db/anal/mips)
- [test/db/cmd/cmd_flirt](test/db/cmd/cmd_flirt)
- [test/db/cmd/cmd_rop](test/db/cmd/cmd_rop)
- [test/db/cmd/cmd_search](test/db/cmd/cmd_search)
- [test/db/cmd/cmd_search_asm](test/db/cmd/cmd_search_asm)
- [test/db/cmd/cmd_zignature](test/db/cmd/cmd_zignature)
- [test/db/cmd/flags](test/db/cmd/flags)
- [test/db/esil/mips_32](test/db/esil/mips_32)
- [test/db/esil/mips_64](test/db/esil/mips_64)
- [test/db/formats/pe/imports_tinyW7](test/db/formats/pe/imports_tinyW7)
- [test/db/tools/rasign2](test/db/tools/rasign2)
- [test/unit/test_sign.c](test/unit/test_sign.c)

</details>



This page documents the subsystems responsible for finding, labeling, and identifying code and data within radare2. These systems bridge the gap between raw bytes and high-level semantics by providing robust pattern matching, a flexible bookmarking system, and advanced function identification via signatures and types.

## Search Engine (RSearch)

The search engine is implemented in the `RSearch` subsystem and exposed primarily via the `/` command family. It supports a wide variety of algorithms and search targets, ranging from simple strings and hex patterns to complex ESIL-based semantic searches.

Key features include:
*   **Pattern Matching:** Implements Boyer-Moore and other efficient algorithms for searching strings, wide strings, and hexadecimal patterns [libr/core/cmd_search.inc.c:19-26]().
*   **Specialized Search:** Built-in support for detecting cryptographic materials like AES keys, SM4 keys, and private keys [libr/core/cmd_search.inc.c:11-15]().
*   **ESIL Search:** Allows searching for offsets where a specific ESIL expression evaluates to true (e.g., finding where a register is set to a specific value) [libr/core/cmd_search.inc.c:28-35]().
*   **ROP Gadgets:** Integrated ROP/COP/JOP gadget search engine (`/g`) for finding instruction sequences matching specific opcodes [libr/core/cmd_search.inc.c:108]().
*   **Instruction Search:** The `/a` and `/at` families allow searching for instructions by assembly text, mnemonic, or opcode type (e.g., all `jmp` instructions) [libr/core/cmd_search.inc.c:139-156]().

For details, see [Search Engine (RSearch)](#10.1).

### Search Subsystem Overview
Title: Search Subsystem Architecture
```mermaid
graph TD
    subgraph "Search Engine Architecture"
        RC["RCore (cmd_search)"] --> B["RSearch Subsystem"]
        B --> C["Boyer-Moore / Regex"]
        B --> D["AES/SM4/ECC Key Detect"]
        B --> E["ESIL VM (Semantic Search)"]
        B --> F["RMagic (Magic Files)"]
    end
    
    subgraph "Code Entities"
        RC -- "implements" --> G["libr/core/cmd_search.inc.c"]
        B -- "uses" --> H["libr/util/r_search.c"]
        E -- "executes" --> I["libr/anal/esil.c"]
    end
```
Sources: [libr/core/cmd_search.inc.c:7-156](), [libr/core/cmd_search_gadget.inc.c:1-20]()

---

## Flags and Bookmarks (RFlag)

The `RFlag` system is radare2's primary mechanism for associating names with specific addresses. Flags are more than simple bookmarks; they form the basis for symbols, function names, and entry points.

*   **Flag Management:** Flags are stored in an `RFlag` structure, which uses an `RSkipList` (`by_addr`) for fast address-based lookups and a hash table (`ht_name`) for name-based lookups [libr/include/r_flag.h:61-62]().
*   **Flag Spaces:** Flags can be organized into "spaces" (e.g., `sym`, `fcn`, `strings`), allowing users to filter or hide specific categories of labels [libr/include/r_flag.h:55]().
*   **Metadata:** Each flag can have associated metadata such as colors, comments, and aliases (mathematical expressions defining an address) [libr/include/r_flag.h:30-38]().
*   **Zones:** Supports defining address ranges or "zones" for grouping flags spatially [libr/include/r_flag.h:17-21]().
*   **Memory Efficiency:** Uses an `RArena` bump pool for efficient management of flag name strings [libr/include/r_flag.h:69]().

For details, see [Flags and Bookmarks (RFlag)](#10.2).

### Flag System Data Model
Title: RFlag Internal Data Structures
```mermaid
graph LR
    subgraph "RFlag Internal Structures"
        RF["RFlag"] --> SL["RSkipList (by_addr)"]
        RF --> HT["HtPP (ht_name)"]
        RF --> SP["RSpaces (spaces)"]
        SL --> FO["RFlagsAtOffset"]
        FO --> FI["RFlagItem"]
        HT --> FI
    end

    subgraph "Code Entities"
        RF -- "defined in" --> H["libr/include/r_flag.h"]
        FI -- "managed by" --> C["libr/flag/flag.c"]
        FO -- "wraps RList in" --> C
    end
```
Sources: [libr/include/r_flag.h:25-70](), [libr/flag/flag.c:107-138](), [libr/flag/flag.c:255-267]()

---

## Signatures and Type System

Radare2 uses signatures (zignatures) and a C-like type system to identify known functions and manage data structures. This is critical for analyzing stripped binaries or libraries.

*   **Zignatures:** Function signatures that can include byte patterns (with masking), graph metrics (cyclomatic complexity, number of basic blocks), and reference tracking [libr/anal/sign.c:278-317]().
*   **FLIRT Support:** Compatibility with IDA Pro's Fast Library Identification and Recognition Technology (FLIRT) signatures via the `zf` command family [libr/core/cmd_zign.inc.c:55-64]().
*   **Type System:** An SDB-backed system for managing C types, function prototypes, and calling conventions. This allows r2 to "understand" function arguments and local variables [libr/anal/sign.c:180-216]().
*   **Collision Detection:** The `zac` command computes collisions between signatures to ensure identification uniqueness [libr/core/cmd_zign.inc.c:47]().

For details, see [Signatures and Type System](#10.3).

### Signature Components
| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **Bytes/Mask** | Hex pattern of the function with wildcards for relocations. | [libr/anal/sign.c:112-133]() |
| **Graph Metrics** | Cyclomatic complexity (cc), edges, and basic blocks (nbbs). | [libr/anal/sign.c:96-115]() |
| **Refs/XRefs** | List of symbols referenced by or referencing the function. | [libr/anal/sign.c:44-68]() |
| **Types** | Function prototypes and variable types used for identification. | [libr/anal/sign.c:180-216]() |

Sources: [libr/anal/sign.c:44-300](), [libr/core/cmd_zign.inc.c:44-53]()

---

## Subsystem Interaction

The following diagram illustrates how these three systems interact within the `RCore` orchestrator to facilitate binary analysis.

Title: Analysis Interaction Flow
```mermaid
graph TD
    subgraph "RCore Orchestration"
        RC["RCore"]
    end

    subgraph "Analysis Flow"
        RC --> Search["RSearch: Find Pattern (/)"]
        Search -- "Hit" --> Flag["RFlag: Mark Address (f)"]
        RC --> Sign["RSign: Identify Function (z)"]
        Sign -- "Match" --> Flag
        Flag -- "Name/Type" --> Anal["RAnal: Apply Types (t)"]
    end
    
    subgraph "Data Storage"
        Flag -- "persists in" --> SDB["SDB (Metadata)"]
        Sign -- "loads from" --> SIG["Signature Files (.sig/.sdb)"]
    end
```
Sources: [libr/core/cmd_search.inc.c:90-137](), [libr/core/cmd_flag.inc.c:22-75](), [libr/core/cmd_zign.inc.c:5-27]()

---

# Page: Search Engine (RSearch)

# Search Engine (RSearch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/intro.md](doc/intro.md)
- [libr/core/cmd_search.inc.c](libr/core/cmd_search.inc.c)
- [libr/core/cmd_search_gadget.inc.c](libr/core/cmd_search_gadget.inc.c)
- [libr/core/panels.inc.c](libr/core/panels.inc.c)
- [libr/include/r_search.h](libr/include/r_search.h)
- [libr/search/Makefile](libr/search/Makefile)
- [libr/search/bytepat.c](libr/search/bytepat.c)
- [libr/search/keyword.c](libr/search/keyword.c)
- [libr/search/meson.build](libr/search/meson.build)
- [libr/search/regexp.c](libr/search/regexp.c)
- [libr/search/search.c](libr/search/search.c)
- [libr/search/search.h](libr/search/search.h)
- [libr/search/sm4_find.c](libr/search/sm4_find.c)
- [libr/search/strings.c](libr/search/strings.c)
- [test/db/anal/avr](test/db/anal/avr)
- [test/db/cmd/cmd_an](test/db/cmd/cmd_an)
- [test/db/cmd/cmd_rop](test/db/cmd/cmd_rop)
- [test/db/cmd/cmd_search](test/db/cmd/cmd_search)
- [test/db/cmd/cmd_search_asm](test/db/cmd/cmd_search_asm)
- [test/db/cmd/cmd_search_crypto](test/db/cmd/cmd_search_crypto)
- [test/db/cmd/cmd_search_hit](test/db/cmd/cmd_search_hit)
- [test/db/cmd/cmd_search_str](test/db/cmd/cmd_search_str)
- [test/db/cmd/regexp](test/db/cmd/regexp)
- [test/unit/legacy_unit/search/test-regexp.c](test/unit/legacy_unit/search/test-regexp.c)
- [test/unit/legacy_unit/search/test-str.c](test/unit/legacy_unit/search/test-str.c)
- [test/unit/legacy_unit/search/test.c](test/unit/legacy_unit/search/test.c)

</details>



The `RSearch` subsystem provides a high-performance pattern matching engine within radare2. It supports searching for various data types including byte sequences, strings (wide and narrow), regular expressions, assembly instructions, and cryptographic materials. The system is designed to handle large buffers efficiently using optimized algorithms like Boyer-Moore and Rabin-Karp.

## Core Architecture

The search engine is centered around the `RSearch` structure, which maintains the search configuration and a list of keywords to match. The engine operates by updating the search state as data is fed through it, allowing for stream-based searching across block boundaries.

### RSearch Data Structure
The `RSearch` object manages the lifecycle of a search operation, including the defined keywords and the callback to be executed upon a hit.

| Structure | Description |
| :--- | :--- |
| `RSearch` | The main search context containing the list of keywords and search state [libr/include/r_search.h:75-100](). |
| `RSearchKeyword` | Represents a specific pattern (bytes, mask, string) to search for [libr/include/r_search.h:39-52](). |
| `RSearchHit` | Represents a discovery found during a search operation [libr/include/r_search.h:60-66](). |

**Sources:** [libr/include/r_search.h:1-120](), [libr/search/search.c:16-46]()

### System Entities Relationship
The following diagram illustrates how `RCore` interacts with `RSearch` and the internal components of the search engine.

**Search Engine Entity Map**
```mermaid
graph TD
    subgraph "Code Entity Space (libr/search/)"
        RSearch["struct r_search_t"]
        RSearchKeyword["struct r_search_keyword_t"]
        r_search_new["r_search_new()"]
        r_search_update["r_search_update()"]
        r_search_hit_new["r_search_hit_new()"]
    end

    subgraph "Algorithm Implementations"
        search_kw_update["search_kw_update (Boyer-Moore)"]
        search_regexp_update["search_regexp_update (Regex)"]
        search_aes_update["search_aes_update (AES Key)"]
        search_sm4_update["search_sm4_update (SM4 Key)"]
        search_strings_update["search_strings_update (Strings)"]
    end

    subgraph "RCore Dispatch (libr/core/cmd_search.inc.c)"
        cmd_search["cmd_search()"]
        cmd_search_asm["cmd_search_asm()"]
    end

    cmd_search --> r_search_new
    r_search_new --> RSearch
    RSearch --> RSearchKeyword
    cmd_search --> r_search_update
    r_search_update --> search_kw_update
    r_search_update --> search_regexp_update
    r_search_update --> search_aes_update
    r_search_update --> search_sm4_update
    r_search_update --> search_strings_update
    search_kw_update --> r_search_hit_new
```
**Sources:** [libr/search/search.c:78-106](), [libr/core/cmd_search.inc.c:7-100](), [libr/include/r_search.h:75-100]()

## Pattern Matching Algorithms

`RSearch` implements several specialized algorithms to optimize different types of searches:

### 1. Boyer-Moore & Hex Patterns
Used for standard byte sequence searches. It allows for efficient skipping of non-matching segments.
*   **Hex Search with Mask:** Supports ignoring specific nibbles or bytes using a mask, configured via `/x` [libr/core/cmd_search.inc.c:124-124]().
*   **Implementation:** The mode `R_SEARCH_KEYWORD` uses `search_kw_update` for these operations [libr/search/search.c:82-82]().

### 2. String Searching
*   **Narrow Strings:** Standard ASCII/UTF-8 searches using `search_strings_update` [libr/search/strings.c:105-119]().
*   **Wide Strings:** Searches for `f\0o\0o\0` patterns using `/w` commands [libr/core/cmd_search.inc.c:19-26]().
*   **Rabin-Karp:** An alternative string searching algorithm accessible via `/k` [libr/core/cmd_search.inc.c:111-111]().

### 3. Cryptographic Material Detection
The `/c` command family allows searching for crypto-related data:
*   **AES Keys:** Detection of AES key schedules (128, 192, 256 bits) using `search_aes_update` [libr/core/cmd_search.inc.c:11-11](), [libr/search/search.c:84-84]().
*   **SM4 Keys:** Specialized search for SM4 keys using `search_sm4_update` [libr/search/sm4_find.c:40-63]().
*   **Private Keys:** Searches for ASN.1 or raw private key headers [libr/core/cmd_search.inc.c:13-14]().

**Sources:** [libr/core/cmd_search.inc.c:11-126](), [libr/search/search.c:78-106](), [libr/search/strings.c:62-103]()

## Command Family (/)

The search engine is primarily exposed through the `/` command.

| Command | Description | Implementation Details |
| :--- | :--- | :--- |
| `/ [str]` | Search for a string | `R_SEARCH_KEYWORD` mode |
| `/x [hex]` | Search for hex pairs with mask | Supports `.` for nibble masking |
| `/a [instr]` | Search for assembly instructions | Uses `RAsm` for assembly [libr/core/cmd_search.inc.c:151-151]() |
| `/e [regex]` | Search using regular expressions | `search_regexp_update` [libr/search/search.c:83-83]() |
| `/m` | Search for magic patterns | Uses `RMagic` subsystem [libr/core/cmd_search.inc.c:80-88]() |
| `/g` | Search for ROP/COP/JOP gadgets | `cmd_search_gadget.inc.c` logic [libr/core/cmd_search_gadget.inc.c:1-125]() |
| `/v` | Search for numeric values | Big/Little endian aware [libr/core/cmd_search.inc.c:120-121]() |

**Sources:** [libr/core/cmd_search.inc.c:90-147](), [libr/core/cmd_search_gadget.inc.c:104-125]()

## ESIL-Based Search

One of the most powerful features of `RSearch` is the ability to search for offsets matching an **ESIL (Evaluable Strings Intermediate Language)** expression. This is performed using the `/E` command.

### Data Flow for /E
The ESIL search emulates instructions at each offset and checks if the resulting VM state satisfies a boolean expression.

**ESIL Search Workflow**
```mermaid
sequenceDiagram
    participant C as RCore
    participant S as RSearch
    participant E as REsil VM
    participant I as RIO

    C->>S: /E [esil-expr]
    loop Every Offset in Range
        S->>I: Read instruction bytes
        I-->>S: ut8* buffer
        S->>E: r_esil_parse() + r_esil_run()
        E->>E: Check if expression evaluates to != 0
        alt Condition Met
            S->>C: r_search_hit_new()
            C->>C: Create hit flag (hitN_N)
        end
    end
```

Example: `/E $$,0x100001060,-,!` hits when the current address (`$$`) equals `0x100001060` [libr/core/cmd_search.inc.c:33-33]().

**Sources:** [libr/core/cmd_search.inc.c:28-35](), [test/db/cmd/cmd_search:21-31](), [libr/include/r_search.h:17-17]()

## Search Configuration

The behavior of the search engine is controlled by configuration variables (`e search.*`):

*   `search.in`: Defines the search scope (e.g., `file`, `bin`, `sect`, `map`) [libr/core/cmd_search.inc.c:130-130]().
*   `search.from` / `search.to`: Address range for the search [libr/core/cmd_search.inc.c:132-133]().
*   `search.align`: Only report hits aligned to a specific boundary [libr/core/cmd_search.inc.c:131-131]().
*   `search.flags`: Automatically creates flags at discovery locations if true [libr/core/cmd_search.inc.c:134-134]().
*   `search.maxhits`: Limits the number of hits returned [libr/include/r_search.h:88-88]().
*   `search.overlap`: Boolean determining if two matches can overlap [libr/include/r_search.h:92-92]().

**Sources:** [libr/core/cmd_search.inc.c:128-135](), [libr/include/r_search.h:75-100](), [libr/search/search.c:29-45]()

---

# Page: Flags and Bookmarks (RFlag)

# Flags and Bookmarks (RFlag)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/global.c](libr/anal/global.c)
- [libr/core/cmd_flag.inc.c](libr/core/cmd_flag.inc.c)
- [libr/flag/flag.c](libr/flag/flag.c)
- [libr/flag/zones.c](libr/flag/zones.c)
- [libr/include/r_flag.h](libr/include/r_flag.h)
- [test/db/cmd/flags](test/db/cmd/flags)
- [test/db/formats/pe/imports_tinyW7](test/db/formats/pe/imports_tinyW7)

</details>



The `RFlag` system in radare2 provides a mechanism for managing named address bookmarks, often referred to as "flags". These flags allow users and analysis loops to associate human-readable names, comments, and colors with specific virtual addresses or ranges.

## Architecture and Data Model

The flag system is built around the `RFlag` structure, which acts as a central repository for all flags within a session. It utilizes multiple data structures to provide efficient lookup by name, address, and proximity.

### Key Structures

*   **`RFlag`**: The primary container for the flag system. It holds the hash tables for lookups, the skiplist for ordered address access, and the flagspace management system [libr/include/r_flag.h:54-70]().
*   **`RFlagItem`**: Represents a single flag. It contains the flag's `name`, `addr`, `size`, and a pointer to its `RSpace` [libr/include/r_flag.h:40-52]().
*   **`RFlagsAtOffset`**: A container used to handle multiple flags residing at the same address. It contains a list of `RFlagItem` objects [libr/include/r_flag.h:25-28]().
*   **`RFlagItemMeta`**: Stores auxiliary information such as comments, colors, and aliases for a specific flag [libr/include/r_flag.h:30-38]().

### Data Flow and Storage

The system maintains three primary indices for flag management:
1.  **Name Lookup**: A hash table (`HtPP *ht_name`) maps flag names directly to `RFlagItem` pointers [libr/include/r_flag.h:62]().
2.  **Address Lookup**: A skiplist (`RSkipList *by_addr`) stores `RFlagsAtOffset` objects, allowing for $O(\log n)$ lookup of flags by address and range queries [libr/include/r_flag.h:61]().
3.  **Metadata**: A separate hash table (`HtUP *ht_meta`) stores `RFlagItemMeta` indexed by the flag's unique ID [libr/include/r_flag.h:63]().

### Flag Logic Entity Map

This diagram maps the natural language concepts of "Flags" to their internal code representations.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Flag["Flag / Bookmark"]
        Space["Flag Space (Namespace)"]
        Zone["Flag Zone (Range)"]
        Meta["Metadata (Color/Comment)"]
    end

    subgraph "Code_Entity_Space"
        RFlagItem["RFlagItem (struct)"]
        RFlag["RFlag (struct)"]
        RSpace["RSpace (struct)"]
        RFlagZoneItem["RFlagZoneItem (struct)"]
        RFlagItemMeta["RFlagItemMeta (struct)"]
        HtName["ht_name (HtPP)"]
        ByAddr["by_addr (RSkipList)"]
    end

    Flag --> RFlagItem
    Space --> RSpace
    Zone --> RFlagZoneItem
    Meta --> RFlagItemMeta

    RFlagItem --> HtName
    RFlagItem --> ByAddr
    RFlag --> RSpace
    RFlag --> RFlagZoneItem
```
Sources: [libr/include/r_flag.h:17-70](), [libr/flag/flag.c:255-274]()

## Flag Spaces (RSpaces)

Flag spaces provide a namespacing mechanism to group flags (e.g., `imports`, `symbols`, `strings`). Users can "select" a flag space, which filters the output of listing commands.

### Implementation
The `RSpaces` system is integrated into `RFlag` to handle categorization [libr/include/r_flag.h:55]().

*   **Current Space**: `RFlag` tracks a "current" flag space. If set, many operations (like listing) default to this space [libr/include/r_flag.h:164-169]().
*   **Stack**: The system supports pushing and popping namespaces, allowing temporary context switches (via `fs+` and `fs-` commands) [libr/core/cmd_flag.inc.c:137-138]().
*   **Auto-assignment**: If `autospace` is enabled, flags are automatically assigned to spaces based on name prefixes [libr/include/r_flag.h:58]().

Sources: [libr/include/r_flag.h:55-58](), [libr/include/r_flag.h:160-184](), [libr/core/cmd_flag.inc.c:128-149]()

## Flag Zones

Flag Zones (`RFlagZoneItem`) represent named memory ranges. Unlike standard flags which are usually point-based (even if they have a size), zones are explicitly designed to group regions of interest [libr/include/r_flag.h:17-21]().

*   **Management**: Zones are stored in an `RList` within `RFlag` [libr/include/r_flag.h:64]().
*   **API**: Functions like `r_flag_zone_add` and `r_flag_zone_del` manage these ranges [libr/flag/zones.c:30-51](), [libr/flag/zones.c:60-72]().
*   **Visualization**: The `fz` command family allows users to view and manage these zones, including generating bar lists for visual modes [libr/core/cmd_flag.inc.c:151-155](), [libr/flag/zones.c:169-180]().

Sources: [libr/include/r_flag.h:17-21](), [libr/flag/zones.c:5-15](), [libr/flag/zones.c:181-200]()

## Flag Operations and Commands

The flag system is exposed via the `f` command family.

### Core Lifecycle Functions
| Function | Description |
| :--- | :--- |
| `r_flag_set` | Creates or updates a flag with a name, address, and size [libr/flag/flag.c:1115-1122]() |
| `r_flag_get` | Retrieves an `RFlagItem` by its name [libr/flag/flag.c:543-546]() |
| `r_flag_get_at` | Retrieves a flag at a specific address, with an optional "closest" match [libr/flag/flag.c:668-683]() |
| `r_flag_unset` | Removes a specific flag item from all internal indices [libr/flag/flag.c:1011-1025]() |
| `r_flag_rename` | Updates a flag's name and maintains hash table consistency [libr/flag/flag.c:1340-1361]() |

### Command Mapping
The command processing for flags is implemented in `cmd_flag.inc.c`.

| Command | Function Call / Logic |
| :--- | :--- |
| `f [name] [size] @ [addr]` | Sets flag via `r_flag_set()` [libr/core/cmd_flag.inc.c:25]() |
| `f- [name]` | Removes flag via `r_flag_unset_name()` [libr/core/cmd_flag.inc.c:36]() |
| `fs` | Manages flagspaces [libr/core/cmd_flag.inc.c:68]() |
| `fc [color]` | Sets color via `r_flag_item_set_color()` [libr/core/cmd_flag.inc.c:44]() |
| `fz` | Manages `RFlagZoneItem` ranges [libr/core/cmd_flag.inc.c:73]() |

Sources: [libr/core/cmd_flag.inc.c:22-75](), [libr/flag/flag.c:1332-1338]()

## Internal Data Flow

When a flag is added or modified, the system ensures all indices are synchronized.

```mermaid
sequenceDiagram
    participant C as RCore
    participant F as RFlag
    participant HT as ht_name_(HtPP)
    participant SL as by_addr_(RSkipList)

    C->>F: r_flag_set(name, addr, size)
    F->>F: filter_item_name(name)
    F->>HT: ht_pp_find(name)
    alt New Flag
        F->>HT: ht_pp_insert(pooled_name, item)
    else Existing Flag
        F->>HT: ht_pp_update_key(old, new)
    end
    F->>F: update_flag_item_addr(fi, addr)
    F->>SL: r_skiplist_insert(RFlagsAtOffset)
    F->>F: R_DIRTY_SET(f)
```

### Proximity Search
The `r_flag_get_at` function supports finding the "closest" flag if no exact match exists at the requested address. It uses `r_skiplist_get_leq` (Get Less Than or Equal) to find the nearest preceding flag in the address space [libr/flag/flag.c:102-103]().

### Relocation
The `r_flag_relocate` function allows mass-moving flags when a binary is rebased. It iterates through the address space, applies a bitmask, and updates addresses while maintaining index integrity [libr/flag/flag.c:1363-1386]().

Sources: [libr/flag/flag.c:99-105](), [libr/flag/flag.c:140-167](), [libr/flag/flag.c:191-205](), [libr/flag/flag.c:211-230]()

---

# Page: Signatures and Type System

# Signatures and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/c2/kv.c](libr/anal/c2/kv.c)
- [libr/anal/codemeta.c](libr/anal/codemeta.c)
- [libr/anal/dwarf_process.c](libr/anal/dwarf_process.c)
- [libr/anal/flirt.c](libr/anal/flirt.c)
- [libr/anal/p/anal_tp.c](libr/anal/p/anal_tp.c)
- [libr/anal/rtti_itanium.c](libr/anal/rtti_itanium.c)
- [libr/anal/sign.c](libr/anal/sign.c)
- [libr/anal/type.c](libr/anal/type.c)
- [libr/anal/type_pdb.c](libr/anal/type_pdb.c)
- [libr/arch/p/mips/plugin_cs.c](libr/arch/p/mips/plugin_cs.c)
- [libr/arch/p/mips_gnu/plugin.c](libr/arch/p/mips_gnu/plugin.c)
- [libr/core/cmd_type.inc.c](libr/core/cmd_type.inc.c)
- [libr/core/cmd_zign.inc.c](libr/core/cmd_zign.inc.c)
- [libr/core/p/core_writedwarf.c](libr/core/p/core_writedwarf.c)
- [libr/include/r_codemeta.h](libr/include/r_codemeta.h)
- [libr/include/r_sign.h](libr/include/r_sign.h)
- [libr/include/r_types_base.h](libr/include/r_types_base.h)
- [libr/include/r_util/r_new_rbtree.h](libr/include/r_util/r_new_rbtree.h)
- [libr/include/r_util/r_spaces.h](libr/include/r_util/r_spaces.h)
- [libr/include/r_util/r_type.h](libr/include/r_util/r_type.h)
- [libr/main/rasign2.c](libr/main/rasign2.c)
- [libr/util/new_rbtree.c](libr/util/new_rbtree.c)
- [libr/util/spaces.c](libr/util/spaces.c)
- [libr/util/utype.c](libr/util/utype.c)
- [test/db/anal/mips](test/db/anal/mips)
- [test/db/anal/types](test/db/anal/types)
- [test/db/cmd/cmd_flirt](test/db/cmd/cmd_flirt)
- [test/db/cmd/cmd_to](test/db/cmd/cmd_to)
- [test/db/cmd/cmd_zignature](test/db/cmd/cmd_zignature)
- [test/db/cmd/types](test/db/cmd/types)
- [test/db/cmd/types2](test/db/cmd/types2)
- [test/db/esil/mips_32](test/db/esil/mips_32)
- [test/db/esil/mips_64](test/db/esil/mips_64)
- [test/db/tools/rasign2](test/db/tools/rasign2)
- [test/unit/test_anal_types.c](test/unit/test_anal_types.c)
- [test/unit/test_codemeta.c](test/unit/test_codemeta.c)
- [test/unit/test_sign.c](test/unit/test_sign.c)

</details>



The radare2 framework provides a robust infrastructure for identifying code patterns and managing data abstractions. This system is divided into two primary domains: **Signatures** (zignatures and FLIRT), used for function identification and library matching, and the **Type System**, which manages C-like data structures, calling conventions, and function prototypes using an SDB-backed database.

## 1. Zignatures (Function Signatures)

Zignatures (commands starting with `z`) are radare2's native mechanism for identifying functions based on various metrics including byte patterns, control flow graphs, and referenced symbols.

### 1.1 Data Structures and Core API
The signature system is managed within the `RAnal` subsystem. Signatures are represented by the `RSignItem` structure.

| Structure | Role |
| :--- | :--- |
| `RSignItem` | Container for a single signature, including name, bytes, graph metrics, and types. |
| `RSignBytes` | Holds byte patterns and their corresponding masks for wildcard matching. |
| `RSignGraph` | Stores control flow metrics: Cyclomatic Complexity (`cc`), number of basic blocks (`nbbs`), edges, and exit blocks (`ebbs`). |

[libr/anal/sign.c:112-166](), [libr/anal/sign.c:226-250]()

### 1.2 Signature Types
Signatures are categorized by the type of information they use for matching:

*   **Bytes (`R_SIGN_BYTES`)**: Exact or masked byte sequences.
*   **Analysis (`R_SIGN_ANAL`)**: Bytes processed by the analysis engine (e.g., with certain bits masked).
*   **Graph (`R_SIGN_GRAPH`)**: Control flow graph metrics used for fuzzy matching.
*   **References (`R_SIGN_REFS`)**: Names of symbols or strings referenced by the function.
*   **Types (`R_SIGN_TYPES`)**: Function prototypes and variable types.

[libr/anal/sign.c:277-310](), [libr/core/cmd_zign.inc.c:162-214]()

### 1.3 Natural Language to Code Mapping: Zignatures
The following diagram illustrates how user-level signature commands interact with the underlying `RAnal` and `RSign` entities.

**Zignature Dispatch and Storage Flow**
```mermaid
graph TD
    subgraph "User Interface (Natural Language Space)"
        U1["'zaf my_func' (Add function)"]
        U2["'z/' (Search signatures)"]
        U3["'zs' (Manage spaces)"]
    end

    subgraph "Command Dispatch (libr/core/cmd_zign.inc.c)"
        CD["r_core_cmd_zign()"]
        ZA["za_add()"]
    end

    subgraph "Analysis Logic (libr/anal/sign.c)"
        RA["r_sign_deserialize()"]
        RF["r_sign_fcn_refs()"]
        RB["deserialize_bytes()"]
    end

    subgraph "Storage (SDB Space)"
        SDB["anal.zigns.sdb"]
        ZS["RAnal.zign_spaces"]
    end

    U1 --> CD
    CD --> ZA
    ZA --> RA
    RA --> SDB
    U3 --> ZS
    U2 --> RF
```
Sources: [libr/core/cmd_zign.inc.c:5-27](), [libr/anal/sign.c:88-110](), [libr/anal/sign.c:135-154](), [libr/anal/sign.c:226-250]()

## 2. FLIRT Signature Support

radare2 supports IDA Pro's Fast Library Identification and Recognition Technology (FLIRT) signatures. These are typically stored in `.sig` files.

*   **Dumping**: The `zfd` command (implemented via `r_sign_flirt_dump`) parses and displays the contents of a FLIRT file.
*   **Scanning**: The `zfs` command performs a scan of the current binary using a FLIRT signature file to identify known library functions.
*   **Implementation**: The parser handles various versions of the FLIRT format (v5 through v9), including node variant masks, CRCs, and tail bytes.

[libr/anal/flirt.c:14-103](), [libr/core/cmd_zign.inc.c:55-64]()

## 3. The C Type System

The type system (commands starting with `t`) allows radare2 to understand and apply C data structures to memory. It is heavily integrated with the `pf` (print format) system for rendering.

### 3.1 Type Storage (SDB)
All types are stored in an SDB (String Database) instance. This allows for persistent storage and efficient querying of complex structures.

*   **Key Formats**:
    *   `type.<name>=type`: Defines a basic type.
    *   `struct.<name>=member1,member2`: Defines structure members.
    *   `struct.<name>.<member>=type,offset,count`: Defines member details (key is "struct.name.member" holding "type,offset,count").

[libr/util/utype.c:52-83](), [libr/util/utype.c:139-208]()

### 3.2 Key Type Commands
| Command | Function | Implementation Function |
| :--- | :--- | :--- |
| `td` | Load types from a string/declaration | `r_anal_save_parsed_type()` |
| `ts` | List/Manage structures | `r_type_get_struct_memb()` |
| `tl` | Link a type to a specific address | `r_type_set()` |
| `tcc` | Manage calling conventions | `r_anal_cc_get()` |

[libr/core/cmd_type.inc.c:7-32](), [libr/util/utype.c:7-24](), [libr/anal/type.c:188-213]()

### 3.3 Natural Language to Code Mapping: Type System
This diagram maps the C-style type declarations provided by the user to the internal SDB representation and the analysis structures.

**C Type Parsing and Application**
```mermaid
graph TD
    subgraph "Input (C Syntax)"
        C1["'td struct foo { int a; char b; }'"]
    end

    subgraph "Parser (libr/anal/c2/kv.c)"
        KV["KVCParser"]
        BT["RAnalBaseType"]
        EM["kvc_basetype_emit()"]
    end

    subgraph "Utility (libr/util/utype.c)"
        RT["r_type_kind()"]
        RS["r_type_get_bitsize()"]
    end

    subgraph "Database (SDB)"
        TDB["RAnal.sdb_types"]
    end

    C1 --> KV
    KV --> BT
    BT --> EM
    EM --> TDB
    TDB --> RT
    RT --> RS
```
Sources: [libr/anal/c2/kv.c:25-51](), [libr/util/utype.c:26-51](), [libr/util/utype.c:139-160](), [libr/anal/type.c:190-213]()

## 4. Calling Conventions and Function Prototypes

Function signatures in radare2 define how arguments are passed (registers vs. stack) and the return type.

*   **Calling Conventions (CC)**: radare2 maintains a database of calling conventions (e.g., `cdecl`, `stdcall`, `fastcall`, `arm32`) per architecture.
*   **Function Definitions**: The `tf` command family manages function prototypes. These prototypes are used by the decompiler and analysis engine to label arguments and return values.
*   **CC Management**: The `tcc` command allows users to list, define, or modify calling conventions.

[libr/core/cmd_type.inc.c:54-66](), [libr/core/cmd_type.inc.c:68-80]()

## 5. Type Database (SDB-backed)

radare2 ships with built-in type databases for common environments (e.g., Windows API, Linux Syscalls, JNI).

*   **Loading**: Databases can be loaded using `tol` (load built-in) or `to` (load from C header).
*   **Header Parsing**: The `to` command uses an internal C parser (located in `libr/anal/c2`) to convert C headers into SDB entries.
*   **Type Links**: Once a type is defined, it can be "linked" to a memory address using `tl`. This causes radare2 to treat the data at that address as an instance of the linked type during disassembly and hex dumps.

[libr/core/cmd_type.inc.c:82-91](), [libr/core/cmd_type.inc.c:138-151](), [libr/util/utype.c:210-250](), [libr/anal/type.c:73-109]()

## 6. Implementation Details: `rasign2`

`rasign2` is a standalone tool for manipulating signature files. It provides a CLI interface to the `r_sign` API.

*   **Workflow**:
    1.  Open a binary or archive (`.a`) file.
    2.  Perform analysis (`aa`, `aaa`) to identify functions.
    3.  Generate signatures for all identified functions.
    4.  Save the resulting signatures to an SDB file.

[libr/main/rasign2.c:17-34](), [libr/main/rasign2.c:121-152]()

Sources:
* [libr/anal/sign.c:1-250]()
* [libr/core/cmd_type.inc.c:1-166]()
* [libr/core/cmd_zign.inc.c:1-214]()
* [libr/anal/flirt.c:1-103]()
* [libr/util/utype.c:1-260]()
* [libr/main/rasign2.c:1-270]()
* [libr/anal/c2/kv.c:1-318]()
* [libr/anal/type.c:1-250]()

---

# Page: Additional Subsystems

# Additional Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/ppc_nz/plugin.c](libr/arch/p/ppc_nz/plugin.c)
- [libr/core/cmd_cmp.inc.c](libr/core/cmd_cmp.inc.c)
- [libr/core/cmd_egg.inc.c](libr/core/cmd_egg.inc.c)
- [libr/core/cmd_log.inc.c](libr/core/cmd_log.inc.c)
- [libr/core/cmd_magic.inc.c](libr/core/cmd_magic.inc.c)
- [libr/core/cmd_mount.inc.c](libr/core/cmd_mount.inc.c)
- [libr/egg/Makefile](libr/egg/Makefile)
- [libr/egg/egg.c](libr/egg/egg.c)
- [libr/egg/egg_lang.c](libr/egg/egg_lang.c)
- [libr/egg/emit_a64.c](libr/egg/emit_a64.c)
- [libr/egg/emit_arm.c](libr/egg/emit_arm.c)
- [libr/egg/emit_arm64.c](libr/egg/emit_arm64.c)
- [libr/egg/emit_esil.c](libr/egg/emit_esil.c)
- [libr/egg/emit_ppc.c](libr/egg/emit_ppc.c)
- [libr/egg/emit_ppc64.c](libr/egg/emit_ppc64.c)
- [libr/egg/emit_trace.c](libr/egg/emit_trace.c)
- [libr/egg/emit_x86.c](libr/egg/emit_x86.c)
- [libr/egg/meson.build](libr/egg/meson.build)
- [libr/fs/fs.c](libr/fs/fs.c)
- [libr/fs/fs_file.c](libr/fs/fs_file.c)
- [libr/fs/fs_shell.c](libr/fs/fs_shell.c)
- [libr/fs/meson.build](libr/fs/meson.build)
- [libr/fs/p/Makefile](libr/fs/p/Makefile)
- [libr/fs/p/fossil.mk](libr/fs/p/fossil.mk)
- [libr/fs/p/fs_fossil.c](libr/fs/p/fs_fossil.c)
- [libr/fs/p/fs_tmp.c](libr/fs/p/fs_tmp.c)
- [libr/fs/p/tmp.mk](libr/fs/p/tmp.mk)
- [libr/include/r_egg.h](libr/include/r_egg.h)
- [libr/include/r_fs.h](libr/include/r_fs.h)
- [libr/include/r_magic.h](libr/include/r_magic.h)
- [libr/magic/apprentice.c](libr/magic/apprentice.c)
- [libr/magic/ascmagic.c](libr/magic/ascmagic.c)
- [libr/magic/d/default/microsoft](libr/magic/d/default/microsoft)
- [libr/magic/file.h](libr/magic/file.h)
- [libr/magic/funcs.c](libr/magic/funcs.c)
- [libr/magic/is_tar.c](libr/magic/is_tar.c)
- [libr/magic/magic.c](libr/magic/magic.c)
- [libr/magic/mdump.c](libr/magic/mdump.c)
- [libr/magic/softmagic.c](libr/magic/softmagic.c)
- [libr/main/ragg2.c](libr/main/ragg2.c)
- [man/3/r_magic.3](man/3/r_magic.3)
- [test/db/tools/ragg2](test/db/tools/ragg2)
- [test/unit/legacy_unit/ragg2/fastcall-basic.r](test/unit/legacy_unit/ragg2/fastcall-basic.r)
- [test/unit/legacy_unit/ragg2/fastcall-decls.r](test/unit/legacy_unit/ragg2/fastcall-decls.r)
- [test/unit/legacy_unit/ragg2/fastcall-deref.r](test/unit/legacy_unit/ragg2/fastcall-deref.r)
- [test/unit/test_magic.c](test/unit/test_magic.c)

</details>



This section documents the supplementary subsystems of radare2 that provide high-level abstractions for filesystems, operating system interfaces, project persistence, and networking. These components extend the core analysis capabilities by allowing radare2 to interact with complex data containers, manage long-term research state, and communicate over networks.

## Filesystem and Syscall Abstraction

The **RFS** (Radare Filesystem) subsystem provides a virtual filesystem layer that allows radare2 to mount and navigate various disk images and partition formats as if they were local directories. It supports a wide range of filesystems including ext2/3/4, FAT, NTFS, HFS+, and specialized formats like APFS or SquashFS [libr/fs/fs.c:25-51](). The system uses a `libstore` to manage `RFSPlugin` instances [libr/fs/fs.c:70]().

Complementing this is the **RSyscall** database, which provides a mapping of syscall numbers to names and signatures across different operating systems and architectures. The **RMagic** system (based on libmagic) is also integrated here to facilitate file type detection by checking magic numbers and patterns within buffers [libr/magic/funcs.c:115-157]().

| Feature | Description | Command |
| --- | --- | --- |
| **Mounting** | Mount a filesystem at a specific offset | `m /mnt [type] [offset]` |
| **Listing** | List files in a mounted directory | `md /mnt` |
| **Extraction** | Copy a file from the virtual FS to local disk | `mg /mnt/file [local]` |
| **Partitions** | List partitions in a disk image | `mp` |

For details, see [Filesystem and Syscall Abstraction](#11.1).

**Subsystem Mapping: RFS and RMagic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Mount Point"
        "Filesystem Plugin"
        "File Type Detection"
    end

    subgraph "Code Entity Space"
        RFS["RFS (struct)"]
        RFSRoot["RFSRoot (struct)"]
        RFSPlugin["RFSPlugin (struct)"]
        RMagic["RMagic (struct)"]
        r_fs_mount["r_fs_mount()"]
        magic_buffer["__magic_file_buffer()"]
        
        RFS -- "contains" --> RFSRoot
        RFSRoot -- "uses" --> RFSPlugin
        r_fs_mount -- "creates" --> RFSRoot
        magic_buffer -- "uses" --> RMagic
    end

    "Mount Point" <--> RFSRoot
    "Filesystem Plugin" <--> RFSPlugin
    "File Type Detection" <--> RMagic
```
Sources: [libr/include/r_fs.h:21-97](), [libr/fs/fs.c:131-231](), [libr/core/cmd_mount.inc.c:7-40](), [libr/magic/funcs.c:115-157]()

---

## Project Management and Diffing Tools

Radare2 features a project management system for serializing analysis states. Projects allow users to save their work, including flags, comments, and function definitions. The framework also includes a suite of diffing and comparison tools accessible via the `c` command family [libr/core/cmd_cmp.inc.c:44-77]().

Key features include:
* **Compare Watchers**: Monitor memory changes at specific addresses using `cw` [libr/core/cmd_cmp.inc.c:16-26]().
* **Unified Diffing**: Compare memory or disassembly between two addresses using `cu` or `cud` [libr/core/cmd_cmp.inc.c:79-90]().
* **Binary Object Comparison**: Compare symbols, imports, and exports between different binary objects using `ci` [libr/core/cmd_cmp.inc.c:28-35]().

For details, see [Project Management and Diffing Tools](#11.2).

**Comparison Subsystem Lifecycle**
| Command | Action | Implementation |
| --- | --- | --- |
| `cw [addr] [sz]` | Add a compare watcher | `r_core_cmpwatch_add()` |
| `cwu [addr]` | Update watcher data | `r_core_cmpwatch_update()` |
| `cg [file]` | Graph diff current vs file | `help_msg_cg` |
| `cc [at]` | Compare hex columns | `help_msg_c` |

Sources: [libr/core/cmd_cmp.inc.c:123-156](), [libr/core/cmd_cmp.inc.c:44-77](), [libr/core/cmd_cmp.inc.c:92-99]()

---

## Shellcode Compiler and Networking

This section covers the connectivity and payload generation capabilities of the framework. 
* **r_egg (ragg2)**: A shellcode compiler that transforms C-like syntax into small, position-independent executables or payloads [libr/egg/egg.c:33-76](). It supports multiple architectures including x86, ARM, and PowerPC [libr/egg/egg.c:144-200]().
* **r_socket**: The networking abstraction layer providing support for TCP, UDP, and HTTP/HTTPS.
* **Remote Access**: Tools like `r2pipe` for IPC and the `T=` commands for syncing logs with remote r2 instances [libr/core/cmd_log.inc.c:48-65]().

**Shellcode and Compiler Entities**
```mermaid
graph LR
    subgraph "Compiler (ragg2)"
        REgg["REgg (struct)"]
        REggEmit["REggEmit (struct)"]
        r_egg_setup["r_egg_setup()"]
        r_egg_compile["r_egg_compile()"]
    end

    subgraph "Architecture Backends"
        emit_x86["emit_x86"]
        emit_arm["emit_arm"]
        emit_ppc["emit_ppc"]
    end

    REgg -- "uses" --> REggEmit
    r_egg_setup -- "assigns" --> REggEmit
    emit_x86 -- "implements" --> REggEmit
    emit_arm -- "implements" --> REggEmit
```

For details, see [Shellcode Compiler and Networking](#11.3).

Sources: [libr/egg/egg.c:132-205](), [libr/main/ragg2.c:203-246](), [libr/egg/egg_lang.c:107-165]()

---

# Page: Filesystem and Syscall Abstraction

# Filesystem and Syscall Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/ebc/ebc_disas.c](libr/arch/p/ebc/ebc_disas.c)
- [libr/core/cmd_cmp.inc.c](libr/core/cmd_cmp.inc.c)
- [libr/core/cmd_log.inc.c](libr/core/cmd_log.inc.c)
- [libr/core/cmd_magic.inc.c](libr/core/cmd_magic.inc.c)
- [libr/core/cmd_mount.inc.c](libr/core/cmd_mount.inc.c)
- [libr/fs/Makefile](libr/fs/Makefile)
- [libr/fs/fs.c](libr/fs/fs.c)
- [libr/fs/fs_file.c](libr/fs/fs_file.c)
- [libr/fs/fs_shell.c](libr/fs/fs_shell.c)
- [libr/fs/meson.build](libr/fs/meson.build)
- [libr/fs/p/Makefile](libr/fs/p/Makefile)
- [libr/fs/p/fossil.mk](libr/fs/p/fossil.mk)
- [libr/fs/p/fs_fossil.c](libr/fs/p/fs_fossil.c)
- [libr/fs/p/fs_io.c](libr/fs/p/fs_io.c)
- [libr/fs/p/fs_posix.c](libr/fs/p/fs_posix.c)
- [libr/fs/p/fs_r2.c](libr/fs/p/fs_r2.c)
- [libr/fs/p/fs_tmp.c](libr/fs/p/fs_tmp.c)
- [libr/fs/p/fs_zip.c](libr/fs/p/fs_zip.c)
- [libr/fs/p/grub/fs/fat.c](libr/fs/p/grub/fs/fat.c)
- [libr/fs/p/part_dos.c](libr/fs/p/part_dos.c)
- [libr/fs/p/tmp.mk](libr/fs/p/tmp.mk)
- [libr/include/r_fs.h](libr/include/r_fs.h)
- [libr/include/r_magic.h](libr/include/r_magic.h)
- [libr/io/p/io_zip.c](libr/io/p/io_zip.c)
- [libr/magic/apprentice.c](libr/magic/apprentice.c)
- [libr/magic/ascmagic.c](libr/magic/ascmagic.c)
- [libr/magic/d/default/microsoft](libr/magic/d/default/microsoft)
- [libr/magic/file.h](libr/magic/file.h)
- [libr/magic/funcs.c](libr/magic/funcs.c)
- [libr/magic/is_tar.c](libr/magic/is_tar.c)
- [libr/magic/magic.c](libr/magic/magic.c)
- [libr/magic/mdump.c](libr/magic/mdump.c)
- [libr/magic/softmagic.c](libr/magic/softmagic.c)
- [libr/muta/p/muta_crc.c](libr/muta/p/muta_crc.c)
- [man/3/r_magic.3](man/3/r_magic.3)
- [test/db/cmd/cmd_fs](test/db/cmd/cmd_fs)
- [test/db/formats/zip](test/db/formats/zip)
- [test/db/io/zip](test/db/io/zip)
- [test/db/leak/open](test/db/leak/open)
- [test/unit/test_magic.c](test/unit/test_magic.c)

</details>



Radare2 provides a comprehensive abstraction layer for interacting with filesystems, operating system syscalls, and file type identification. These systems allow the framework to treat disk images, compressed archives, and remote OS environments as unified resources.

## RFS: Virtual Filesystem Layer

The `RFS` subsystem provides a virtual filesystem abstraction that allows radare2 to mount, browse, and read files from various sources including disk images (FAT, EXT, HFS+, etc.), archives (ZIP, TAR), and the host operating system (POSIX) [libr/include/r_fs.h:21-29]().

### Core Data Structures

- `RFS`: The main filesystem context containing mounted roots and the plugin store [libr/include/r_fs.h:21-29]().
- `RFSRoot`: Represents a mount point, associating a specific path (e.g., `/mnt`) with a plugin and an I/O offset (`delta`) [libr/include/r_fs.h:60-72]().
- `RFSFile`: Represents a file within a virtual filesystem, containing metadata such as size, permissions, and type [libr/include/r_fs.h:35-58]().
- `RFSPlugin`: The interface for filesystem backends, defining operations like `open`, `read`, `dir`, and `mount` [libr/include/r_fs.h:75-98]().

### Mounting Logic
When a user executes a mount command (e.g., `m /mnt`), `r_fs_mount` identifies the appropriate plugin by probing the data at the specified offset or using a provided type [libr/fs/fs.c:131-154](). The system maintains a list of `fstypes` signatures to autodetect formats like `apfs`, `ntfs`, `ext2`, and `zip` [libr/fs/fs.c:25-52]().

#### Filesystem Abstraction Flow
Title: RFS Mounting and Access Flow
```mermaid
graph TD
    subgraph "Command Space (cmd_mount.inc.c)"
        M_CMD["r_core_cmd_m"]
        M_HELP["help_msg_m"]
    end

    subgraph "Entity Space (RFS)"
        RFS_OBJ["RFS Context"]
        R_STORE["RLibStore (plugins)"]
        R_ROOT["RFSRoot (/mnt)"]
        R_PLUG["RFSPlugin (ext2, zip, ...)"]
    end

    subgraph "IO Space"
        RIO_B["RIOBind (iob)"]
    end

    M_CMD -->|"r_fs_mount()"| RFS_OBJ
    RFS_OBJ -->|"r_libstore_find_name()"| R_STORE
    R_STORE -->|"returns"| R_PLUG
    R_PLUG -->|"mount(root)"| R_ROOT
    R_ROOT -->|"uses"| RIO_B
    R_ROOT -->|"linked to"| RFS_OBJ
```
Sources: [libr/fs/fs.c:131-231](), [libr/include/r_fs.h:21-29](), [libr/core/cmd_mount.inc.c:7-42]()

### Filesystem Plugins
Radare2 supports a wide variety of filesystem types through its plugin architecture.
- **Native/POSIX**: Accesses the host filesystem [libr/fs/p/fs_posix.c]().
- **Archives**: The `zip` plugin uses `libzip` to treat archives as directories, supporting `zip://`, `apk://`, and `ipa://` URI schemes [libr/io/p/io_zip.c:22-37](), [libr/io/p/io_zip.c:105-122]().
- **Disk Images**: Leverages logic for formats like `ext2`, `fat`, `hfs`, and `ntfs` [libr/fs/fs.c:25-51]().

## RSyscall: OS and Architecture Abstraction

The `RSyscall` subsystem provides a database for mapping syscall numbers to names and arguments across different Operating Systems and Architectures. This is critical for analysis and emulation, allowing the `RAnal` engine to identify system calls in disassembled code [libr/include/r_lib.h:110]().

### Data Flow
The syscall information is typically stored in SDB (String Database) files, which are loaded based on the current architecture (`asm.arch`) and OS (`asm.os`) configuration.

| Component | Role |
| --- | --- |
| `r_syscall_new` | Initializes a new syscall context. |
| `r_syscall_get` | Retrieves syscall metadata by number. |
| `r_syscall_get_num` | Retrieves syscall number by name. |
| `r_syscall_setup` | Configures the context for a specific arch/OS. |

Sources: [libr/include/r_lib.h:110]()

## RMagic: File Type Detection

`RMagic` is a port of the BSD `file` utility logic. It uses "magic numbers" and heuristic patterns to identify the file format of a buffer or file [libr/magic/apprentice.c:38-42]().

### Implementation Details
The system loads a magic database (usually `magic.mgc` or text-based magic files) and compiles them into an internal representation for fast matching [libr/magic/apprentice.c:105-129]().

- **Magic Entries**: Defined by `struct r_magic`, which includes the offset, type (byte, string, etc.), relation (e.g., `=`, `>`), and the description [libr/include/r_magic.h:50-180]().
- **Matching Engine**: The `softmagic` component performs the actual comparison between the input buffer and the loaded magic rules [libr/magic/softmagic.c]().
- **Strength Calculation**: Magic rules are weighted based on their specificity (e.g., a `LONG` match is stronger than a `BYTE` match) to resolve conflicts between multiple matches [libr/magic/apprentice.c:223-244]().

### Interaction with RBin
`RMagic` is often used as a fallback or pre-check for `RBin` format detection to determine if a file is a script, a specific compressed format, or a known binary type before deep parsing.

#### Logic Bridge: Magic Detection
Title: RMagic Detection Engine
```mermaid
graph LR
    subgraph "Natural Language / User"
        USER["What is this file?"]
    end

    subgraph "Code Entity Space"
        R_MAG["RMagic Context"]
        APP["apprentice.c (Parser)"]
        SOFT["softmagic.c (Matcher)"]
        DB["mlist (r_magic_entry)"]
    end

    USER -->|"r_magic_buffer()"| R_MAG
    R_MAG -->|"__magic_file_buffer()"| SOFT
    SOFT -->|"iterates"| DB
    APP -->|"magic_prepare_requirements()"| DB
```
Sources: [libr/magic/apprentice.c:38-129](), [libr/include/r_magic.h:197-204](), [libr/magic/funcs.c:115-157]()

## Key Functions and Data Flow

### Filesystem Operations
1. **Listing Directories**: `r_fs_dir` calls the `dir` callback of the plugin associated with the mount point [libr/fs/fs.c:274-290]().
2. **Reading Files**: `r_fs_read` abstracts the underlying plugin's `read` implementation, allowing data retrieval from virtual offsets [libr/include/r_fs.h:186]().
3. **Command Integration**: The `m` command family in `RCore` (e.g., `mc` for cat, `md` for ls) acts as the frontend for `RFS` [libr/core/cmd_mount.inc.c:7-41]().

### Plugin Registration
Filesystem plugins are registered via the `r_lib` system using the `R_LIB_TYPE_FS` type. During `RFS` initialization, static plugins are loaded into the `libstore` [libr/fs/fs.c:61-72]().

| Function | File | Description |
| --- | --- | --- |
| `r_fs_new` | [libr/fs/fs.c:61-72]() | Allocates a new RFS instance and initializes the plugin store. |
| `r_fs_mount` | [libr/fs/fs.c:233-235]() | Mounts a filesystem at a virtual path. |
| `r_fs_plugin_add` | [libr/fs/fs.c:107-119]() | Registers a new FS plugin into the libstore. |
| `__magic_file_buffer` | [libr/magic/funcs.c:115-157]() | Main entry point for buffer-based magic identification. |

Sources: [libr/fs/fs.c:61-72](), [libr/fs/fs.c:107-119](), [libr/magic/funcs.c:115-157](), [libr/include/r_fs.h:171-192]()

---

# Page: Project Management and Diffing Tools

# Project Management and Diffing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/anal/d/cc-x86-32.sdb.txt](libr/anal/d/cc-x86-32.sdb.txt)
- [libr/anal/d/cc-x86-64.sdb.txt](libr/anal/d/cc-x86-64.sdb.txt)
- [libr/anal/d/types.sdb.txt](libr/anal/d/types.sdb.txt)
- [libr/anal/meta.c](libr/anal/meta.c)
- [libr/anal/reflines.c](libr/anal/reflines.c)
- [libr/core/cmd_meta.inc.c](libr/core/cmd_meta.inc.c)
- [libr/core/cmd_project.inc.c](libr/core/cmd_project.inc.c)
- [libr/core/cproject.c](libr/core/cproject.c)
- [libr/core/p/core_prj.c](libr/core/p/core_prj.c)
- [libr/core/p/newprj/format.inc.c](libr/core/p/newprj/format.inc.c)
- [libr/core/p/newprj/load.inc.c](libr/core/p/newprj/load.inc.c)
- [libr/core/p/newprj/maps.inc.c](libr/core/p/newprj/maps.inc.c)
- [libr/core/p/newprj/newprj.h](libr/core/p/newprj/newprj.h)
- [libr/core/p/newprj/save.inc.c](libr/core/p/newprj/save.inc.c)
- [libr/core/project.c](libr/core/project.c)
- [libr/egg/egg_cfile.c](libr/egg/egg_cfile.c)
- [libr/include/rvc.h](libr/include/rvc.h)
- [libr/magic/d/default/crc](libr/magic/d/default/crc)
- [libr/magic/d/default/encoding](libr/magic/d/default/encoding)
- [libr/magic/d/default/flash](libr/magic/d/default/flash)
- [libr/main/r2agent.c](libr/main/r2agent.c)
- [libr/main/radiff2.c](libr/main/radiff2.c)
- [libr/main/rafind2.c](libr/main/rafind2.c)
- [libr/main/ravc2.c](libr/main/ravc2.c)
- [libr/util/rvc.c](libr/util/rvc.c)
- [libr/util/rvc_git.c](libr/util/rvc_git.c)
- [libr/util/rvc_rvc.c](libr/util/rvc_rvc.c)
- [libr/util/udiff.c](libr/util/udiff.c)
- [man/r2agent.1](man/r2agent.1)
- [man/radiff2.1](man/radiff2.1)
- [man/rafind2.1](man/rafind2.1)
- [man/ragg2.1](man/ragg2.1)
- [man/rasign2.1](man/rasign2.1)
- [sys/auto-format-files.txt](sys/auto-format-files.txt)
- [sys/indent.pl](sys/indent.pl)
- [test/db/cmd/cmd_afcl](test/db/cmd/cmd_afcl)
- [test/db/cmd/cmd_k](test/db/cmd/cmd_k)
- [test/db/cmd/cmd_meta](test/db/cmd/cmd_meta)
- [test/db/cmd/cmd_pd_str](test/db/cmd/cmd_pd_str)
- [test/db/cmd/cmd_repeats](test/db/cmd/cmd_repeats)
- [test/db/cmd/cmd_search_magic](test/db/cmd/cmd_search_magic)
- [test/db/cmd/metadata](test/db/cmd/metadata)
- [test/db/cmd/newprj](test/db/cmd/newprj)
- [test/db/cmd/projects](test/db/cmd/projects)
- [test/db/formats/elf/helloworld-gcc-elf](test/db/formats/elf/helloworld-gcc-elf)
- [test/db/formats/elf/reloc-arm64](test/db/formats/elf/reloc-arm64)
- [test/db/tools/radiff2](test/db/tools/radiff2)
- [test/db/tools/rafind2](test/db/tools/rafind2)
- [test/unit/test_diff.c](test/unit/test_diff.c)

</details>



This section documents the systems responsible for session persistence, version control integration, and standalone binary comparison and search utilities. Radare2 provides two distinct project management systems: the classic script-based serialization and the modern `core_prj` format.

## Project Management Systems

### Classic Project Serialization
The classic project system in radare2 functions by serializing the current state of the `RCore` session into a series of r2 commands. These commands are stored in a project directory.

*   **Storage Location**: Projects are stored in the directory defined by the `dir.projects` configuration key [libr/core/project.c:42-44]().
*   **Validation**: Project names are restricted to 64 characters and must consist of lowercase letters, digits, or underscores [libr/core/project.c:14-29]().
*   **Components**:
    *   `rc.r2`: The main script containing commands to restore flags, comments, analysis metadata, and configuration [libr/core/project.c:46-47]().
    *   `notes`: User-provided notes associated with the project, which can contain embedded r2 commands executed via `Pnx` [libr/core/cmd_project.inc.c:231-232]().
    *   **Zipped Projects**: Support for `.zrp` files allows importing and exporting projects as compressed archives using `Pzi` and `Pze` [libr/core/cmd_project.inc.c:45-52]().

### Modern Project Format (core_prj)
The `core_prj` system (accessed via the `prj` command) is a newer approach to project management implemented as an `RCorePlugin` [libr/core/p/core_prj.c:147-156](). It provides more granular control over merging project information into current sessions.

#### Key Operations
| Command | Function | Implementation |
| :--- | :--- | :--- |
| `prj save` | Serializes session to a new project file | `prj_save` [libr/core/p/core_prj.c:35-47]() |
| `prj load` | Merges project data into the current session | `prj_load` [libr/core/p/core_prj.c:25-33]() |
| `prj open` | Discards current session and opens project | `prj_open` [libr/core/p/core_prj.c:49-63]() |
| `prj diff` | Displays differences between session and file | `prj_callback` [libr/core/p/core_prj.c:118-120]() |
| `prj info` | Shows metadata about a project file | `prj_callback` [libr/core/p/core_prj.c:115-117]() |

### Project Data Flow
The following diagram illustrates the interaction between `RCore` and the project serialization logic.

**Project Serialization Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Save["Save Project"]
        Load["Load Project"]
    end

    subgraph "Code Entity Space"
        RCore["RCore (libr/core/r_core.h)"]
        CPrj["core_prj.c (libr/core/p/core_prj.c)"]
        SavePrj["r_core_project_save (libr/core/project.c)"]
        LoadPrj["r_core_project_load (libr/core/project.c)"]
        Rvc["Rvc Integration (libr/util/rvc.c)"]
        FS["File System (rc.r2)"]
    end

    Save --> CPrj
    Load --> CPrj
    CPrj -- "classic" --> SavePrj
    CPrj -- "modern" --> r_core_newprj_save["r_core_newprj_save (save.inc.c)"]
    SavePrj --> Rvc
    Rvc --> FS
    LoadPrj --> RCore
```
Sources: [libr/core/project.c:230-243](), [libr/core/p/core_prj.c:88-125](), [libr/core/p/core_prj.inc.c:1-20]()

## Version Control Integration (ravc2)

The `ravc2` tool provides a version control abstraction layer for binary analysis projects, supporting both a native `rvc` backend and `git` [libr/main/ravc2.c:136-150]().

### Rvc Architecture
The system uses a plugin-based architecture defined in the `rvc` module [libr/main/ravc2.c:5-7]().

*   **Rvc Object**: Opened via `rvc_open()` to manage repository state [libr/main/ravc2.c:150-155]().
*   **Core Actions**:
    *   `init`: Initializes a repository with a specific backend (git or rvc) [libr/main/ravc2.c:136-149]().
    *   `commit`: Records changes with a message, author, and file list [libr/main/ravc2.c:172-199]().
    *   `status`: Reports uncommitted files and current branch [libr/main/ravc2.c:202-218]().
    *   `log`: Displays commit history [libr/main/ravc2.c:221-222]().

Sources: [libr/main/ravc2.c:71-230](), [libr/core/project.c:254-255]()

## Diffing and Search Tools

### radiff2
`radiff2` is the primary tool for comparing binary files. It supports multiple diffing modes ranging from byte-level to graph-level [libr/main/radiff2.c:15-31]().

#### Output Modes
*   **Hexdump/HexII**: Visual comparison of bytes in columns [libr/main/radiff2.c:10-13]().
*   **Unified Diff**: Standard `---`/`+++` patch format [libr/main/radiff2.c:76-79]().
*   **Code Diff**: Disassembly-based comparison using `RAnal` metadata [libr/main/radiff2.c:278-288]().
*   **Graph Diff**: Generates control flow graphs in formats like Mermaid, Dot, or JSON [libr/main/radiff2.c:33-44]().

#### Implementation Details
The tool utilizes `opencore()` to initialize separate `RCore` instances for each binary [libr/main/radiff2.c:81-85](). It can perform analysis up to level 4 (`aaaa`) before diffing [libr/main/radiff2.c:125-134]().

Sources: [libr/main/radiff2.c:8-79](), [man/radiff2.1:1-157]()

### rafind2
`rafind2` is a specialized search tool for finding patterns, strings, and binary metadata [libr/main/rafind2.c:1-10]().

*   **Identification**: Can filter files based on binary metadata (arch, bits, OS) via `RBin` integration [libr/main/rafind2.c:163-185]().
*   **In-place Replacement**: Supports patching found patterns using `rafind_replace_at()` [libr/main/rafind2.c:187-233]().
*   **Search Engine**: Uses `RSearch` to perform pattern matching [libr/main/rafind2.c:234-245]().

**Search and Identify Flow**
```mermaid
graph LR
    subgraph "Input"
        Pattern["Search Pattern"]
        File["Target Binary"]
    end

    subgraph "Process (rafind2.c)"
        RO["RafindOptions (struct)"]
        RSearch["RSearch Engine"]
        RBin["RBin Info Matcher"]
    end

    subgraph "Code Entities"
        HitFunc["hit() (libr/main/rafind2.c:234)"]
        MatchFunc["rafind_match_bininfo() (libr/main/rafind2.c:163)"]
        IO["RIO (libr/include/r_io.h)"]
    end

    Pattern --> RSearch
    File --> RBin
    RBin --> MatchFunc
    RSearch --> HitFunc
    HitFunc --> IO
```
Sources: [libr/main/rafind2.c:45-81](), [libr/main/rafind2.c:163-185](), [libr/main/rafind2.c:234-297]()

### rahash2
`rahash2` provides an interface for calculating cryptographic hashes and checksums over binary data.

*   **Block Processing**: Supports processing data in specific block sizes for large files.
*   **Seeding**: Allows providing custom seeds for hashing algorithms.
*   **Integration**: Leverages the `RMuta` plugin system for extensible hashing support.

Sources: [libr/main/rahash2.c:1-9](), [libr/main/rahash2.c:40-85]()

---

# Page: Shellcode Compiler and Networking

# Shellcode Compiler and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/ppc_nz/plugin.c](libr/arch/p/ppc_nz/plugin.c)
- [libr/core/cmd_egg.inc.c](libr/core/cmd_egg.inc.c)
- [libr/core/rtr.c](libr/core/rtr.c)
- [libr/core/rtr_http.inc.c](libr/core/rtr_http.inc.c)
- [libr/core/rtr_shell.inc.c](libr/core/rtr_shell.inc.c)
- [libr/egg/Makefile](libr/egg/Makefile)
- [libr/egg/egg.c](libr/egg/egg.c)
- [libr/egg/egg_lang.c](libr/egg/egg_lang.c)
- [libr/egg/emit_a64.c](libr/egg/emit_a64.c)
- [libr/egg/emit_arm.c](libr/egg/emit_arm.c)
- [libr/egg/emit_arm64.c](libr/egg/emit_arm64.c)
- [libr/egg/emit_esil.c](libr/egg/emit_esil.c)
- [libr/egg/emit_ppc.c](libr/egg/emit_ppc.c)
- [libr/egg/emit_ppc64.c](libr/egg/emit_ppc64.c)
- [libr/egg/emit_trace.c](libr/egg/emit_trace.c)
- [libr/egg/emit_x86.c](libr/egg/emit_x86.c)
- [libr/egg/meson.build](libr/egg/meson.build)
- [libr/include/r_egg.h](libr/include/r_egg.h)
- [libr/include/r_socket.h](libr/include/r_socket.h)
- [libr/io/io_memory.c](libr/io/io_memory.c)
- [libr/io/p/io_debug.c](libr/io/p/io_debug.c)
- [libr/io/p/io_gzip.c](libr/io/p/io_gzip.c)
- [libr/io/p/io_http.c](libr/io/p/io_http.c)
- [libr/io/p/io_isotp.c](libr/io/p/io_isotp.c)
- [libr/io/p/io_malloc.c](libr/io/p/io_malloc.c)
- [libr/io/p/io_null.c](libr/io/p/io_null.c)
- [libr/io/p/io_r2web.c](libr/io/p/io_r2web.c)
- [libr/io/p/io_rap.c](libr/io/p/io_rap.c)
- [libr/io/p/io_reg.c](libr/io/p/io_reg.c)
- [libr/io/p/io_serial.c](libr/io/p/io_serial.c)
- [libr/io/p/io_socket.c](libr/io/p/io_socket.c)
- [libr/io/p/io_tcpslurp.c](libr/io/p/io_tcpslurp.c)
- [libr/io/p/io_treebuf.c](libr/io/p/io_treebuf.c)
- [libr/io/p/io_winkd.c](libr/io/p/io_winkd.c)
- [libr/io/p/io_xalz.c](libr/io/p/io_xalz.c)
- [libr/io/p/io_xattr.c](libr/io/p/io_xattr.c)
- [libr/io/p/xalz.mk](libr/io/p/xalz.mk)
- [libr/main/ragg2.c](libr/main/ragg2.c)
- [libr/main/rarun2.c](libr/main/rarun2.c)
- [libr/muta/p/add.mk](libr/muta/p/add.mk)
- [libr/muta/p/muta_add.c](libr/muta/p/muta_add.c)
- [libr/muta/p/muta_sip.c](libr/muta/p/muta_sip.c)
- [libr/socket/r2pipe.c](libr/socket/r2pipe.c)
- [libr/socket/run.c](libr/socket/run.c)
- [libr/socket/socket.c](libr/socket/socket.c)
- [libr/socket/socket_http.c](libr/socket/socket_http.c)
- [libr/socket/socket_http_server.c](libr/socket/socket_http_server.c)
- [libr/socket/socket_rap_client.c](libr/socket/socket_rap_client.c)
- [libr/socket/socket_rap_server.c](libr/socket/socket_rap_server.c)
- [test/db/extras/anal/hexagon](test/db/extras/anal/hexagon)
- [test/db/formats/pdb](test/db/formats/pdb)
- [test/db/io/hex](test/db/io/hex)
- [test/db/tools/ragg2](test/db/tools/ragg2)
- [test/unit/legacy_unit/ragg2/fastcall-basic.r](test/unit/legacy_unit/ragg2/fastcall-basic.r)
- [test/unit/legacy_unit/ragg2/fastcall-decls.r](test/unit/legacy_unit/ragg2/fastcall-decls.r)
- [test/unit/legacy_unit/ragg2/fastcall-deref.r](test/unit/legacy_unit/ragg2/fastcall-deref.r)

</details>



This section documents the systems in radare2 responsible for shellcode generation (`r_egg`), low-level networking abstraction (`r_socket`), remote communication protocols (RAP, HTTP), and Inter-Process Communication (IPC) via `r2pipe`.

## r_egg: Shellcode Compiler

The `r_egg` library provides a high-level language and API for generating position-independent code (shellcode). It abstracts architecture-specific details through a pluggable emitter system and integrates with `r_syscall` to handle system calls across different operating systems.

### Architecture and Data Flow

The compilation process in `r_egg` follows a pipeline from high-level source or assembly to raw binary:

1.  **Input Parsing**: Source code in the "egg" language is loaded into a buffer (`egg->src`) [libr/egg/egg.c:35-38]().
2.  **Language Processing**: The `r_egg_lang` module handles includes, aliases, and variable management [libr/egg/egg_lang.c:107-115](). It manages includes via `R_EGG_INCDIR_ENV` and `find_include` [libr/egg/egg_lang.c:56-105]().
3.  **Emitter Selection**: Based on the target architecture (x86, arm, etc.), an `REggEmit` backend is selected [libr/egg/egg.c:132-205]().
4.  **Code Generation**: The emitter translates logical operations (syscalls, math, jumps) into assembly. This involves `rcc_internal_mathop` for operations and `rcc_fastcall` for function handling [libr/egg/egg_lang.c:202-273]().
5.  **Assembly & Patching**: The resulting assembly is passed through `r_asm` to produce final machine code [libr/egg/egg.c:52-59]().

### REgg Emitters and Plugins

Emitters are defined as `REggEmit` structures containing function pointers for architecture-specific code generation.

| Emitter | Architecture | File Reference |
| :--- | :--- | :--- |
| `emit_x86` | Intel x86 (32-bit) | [libr/egg/egg.c:9]() |
| `emit_x64` | Intel x86 (64-bit) | [libr/egg/egg.c:10]() |
| `emit_arm` | ARM (32-bit) | [libr/egg/egg.c:11]() |
| `emit_a64` | AArch64 (64-bit) | [libr/egg/egg.c:12]() |
| `emit_esil` | ESIL Intermediate Language | [libr/egg/egg.c:15]() |

### Code Entity Mapping: ragg2

The `ragg2` tool is the primary command-line interface for `r_egg`.

```mermaid
graph TD
    subgraph "ragg2_CLI [libr/main/ragg2.c]"
        A["r_main_ragg2"] --> B["__es_new"]
        B --> C["r_egg_new"]
    end

    subgraph "REgg_Logic [libr/egg/egg.c]"
        C --> D["r_egg_setup"]
        D --> E["r_egg_include / r_egg_load"]
        E --> F["r_egg_compile"]
        F --> G["REggEmit_vtable"]
    end

    subgraph "Output_Stage"
        G --> H["r_bin_create [libr/main/ragg2.c:135]"]
        H --> I["Write_to_Stdout"]
    end
```
**Sources**: [libr/main/ragg2.c:135-154](), [libr/main/ragg2.c:203-246](), [libr/egg/egg.c:33-76](), [libr/egg/egg.c:132-205]()

## r_socket: Networking Layer

The `r_socket` library provides a cross-platform abstraction for TCP, UDP, Unix sockets, and HTTP(S) communication. It serves as the foundation for remote debugging and the r2 web interface.

### Key Structures and Functions

*   **`RSocket`**: The primary structure wrapping a file descriptor and SSL context [libr/include/r_socket.h:69-85]().
*   **`r_socket_new`**: Allocates a new socket, optionally with SSL support [libr/socket/socket.c:175-199]().
*   **`r_socket_connect`**: Establishes a connection to a remote host, respecting sandbox constraints [libr/socket/socket.c:255-263]().
*   **`r_socket_listen` / `r_socket_accept`**: Standard server-side operations [libr/socket/socket.c:47-53]().

### HTTP Client and Server

Radare2 includes a built-in HTTP client for slurping remote binaries and an HTTP server for the web UI.

*   **HTTP Client**: `r_socket_http_get` and `r_socket_http_post` handle requests, following redirects and managing headers [libr/socket/socket_http.c:62-166](). It can fall back to `curl` via `socket_http_use_curl` [libr/socket/socket_http.c:40-42]().
*   **HTTP Server**: The core orchestrator `RCore` can launch a web server via `r_core_rtr_http_run` [libr/core/rtr_http.inc.c:96-105](). The server handles request parsing in `r_socket_http_accept` [libr/socket/socket_http_server.c:12-132]().

**Sources**: [libr/socket/socket.c:94-118](), [libr/socket/socket_http.c:15-60](), [libr/socket/socket_http_server.c:186-201](), [libr/core/rtr_http.inc.c:140-165]()

## r2pipe Inter-Process Communication

`r2pipe` is the official IPC protocol for interacting with radare2 from external scripts. It supports multiple backends:

1.  **Pipe Backend**: Uses `stdin`/`stdout` of a spawned r2 process [libr/socket/r2pipe.c:274-280]().
2.  **Environment Backend**: Uses `R2PIPE_IN` and `R2PIPE_OUT` file descriptors when running as a plugin [libr/socket/r2pipe.c:182-196]().
3.  **HTTP Backend**: Sends commands via POST requests to a running `r2web` instance [libr/socket/r2pipe.c:254-265]().

### Implementation Data Flow

```mermaid
sequenceDiagram
    participant Script
    participant R2Pipe as "r2pipe [libr/socket/r2pipe.c]"
    participant RCore as "RCore [libr/core/rtr.c]"

    Script->>R2Pipe: r2pipe_write(cmd)
    R2Pipe->>RCore: write() to input FD
    RCore->>RCore: r_core_cmd_str()
    RCore->>R2Pipe: write() to output FD
    R2Pipe->>Script: r2pipe_read()
```
**Sources**: [libr/socket/r2pipe.c:33-59](), [libr/socket/r2pipe.c:62-114](), [libr/socket/r2pipe.c:249-269]()

## Remote Access Tools: r2agent and RAP

### RAP (Radare Analysis Protocol)
RAP is a binary protocol used for remote I/O operations. It allows a local r2 instance to read/write memory and execute commands on a remote machine.
*   **Server**: `RSocketRapServer` handles packets like `RAP_PACKET_READ`, `RAP_PACKET_WRITE`, and `RAP_PACKET_CMD` [libr/include/r_socket.h:188-212]().
*   **Protocol**: Packet types are defined in an enum ranging from `RAP_PACKET_OPEN` (1) to `RAP_PACKET_REPLY` (0x80) [libr/include/r_socket.h:188-198]().

### r2agent
The `r2agent` is a persistent service that allows discovering and managing multiple radare2 sessions on a remote host. It uses the `r_core_session_register` API to track active `r2web` instances [libr/core/rtr_http.inc.c:205-206]().

### Execution Helper: rarun2
`rarun2` is a utility (and library component) used to run programs with specific environments (chroot, setuid, redirected I/O, PTY).

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Profile Parsing** | `r_run_parse` | Parses `.rarun2` profile files [libr/socket/run.c:177-194]() |
| **PTY Handling** | `dyn_forkpty` | Dynamic loading of PTY utilities (openpty, login_tty) [libr/socket/run.c:65-96]() |
| **Process Spawning** | `fork_and_ptraceme` | Linux/Windows specific process creation for debugging [libr/io/p/io_debug.c:99-180]() |

**Sources**: [libr/socket/run.c:133-168](), [libr/socket/run.c:214-280](), [libr/include/r_socket.h:214-220](), [libr/io/p/io_debug.c:236-272]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/plugins-cfg/plugins.def.cfg](dist/plugins-cfg/plugins.def.cfg)
- [dist/plugins-cfg/plugins.mingw.cfg](dist/plugins-cfg/plugins.mingw.cfg)
- [dist/plugins-cfg/plugins.nocs.cfg](dist/plugins-cfg/plugins.nocs.cfg)
- [dist/plugins-cfg/plugins.nogpl.cfg](dist/plugins-cfg/plugins.nogpl.cfg)
- [dist/plugins-cfg/plugins.static.cfg](dist/plugins-cfg/plugins.static.cfg)
- [dist/plugins-cfg/plugins.static.nogpl.cfg](dist/plugins-cfg/plugins.static.nogpl.cfg)
- [dist/plugins-cfg/plugins.termux.cfg](dist/plugins-cfg/plugins.termux.cfg)
- [libr/anal/esil_cfg.c](libr/anal/esil_cfg.c)
- [libr/anal/esil_dfg.c](libr/anal/esil_dfg.c)
- [libr/anal/meson.build](libr/anal/meson.build)
- [libr/arch/meson.build](libr/arch/meson.build)
- [libr/asm/meson.build](libr/asm/meson.build)
- [libr/asm/p/Makefile](libr/asm/p/Makefile)
- [libr/bin/bfile.c](libr/bin/bfile.c)
- [libr/bin/bin.c](libr/bin/bin.c)
- [libr/bin/bobj.c](libr/bin/bobj.c)
- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/bin/p/bin_dex.c](libr/bin/p/bin_dex.c)
- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/help.c](libr/cons/help.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cbin.c](libr/core/cbin.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_info.inc.c](libr/core/cmd_info.inc.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/core_esil.c](libr/core/core_esil.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/esil/esil.c](libr/esil/esil.c)
- [libr/esil/esil_compiler.c](libr/esil/esil_compiler.c)
- [libr/esil/esil_handler.c](libr/esil/esil_handler.c)
- [libr/esil/esil_ops.c](libr/esil/esil_ops.c)
- [libr/esil/esil_plugin.c](libr/esil/esil_plugin.c)
- [libr/esil/esil_toc.c](libr/esil/esil_toc.c)
- [libr/esil/esil_trace.c](libr/esil/esil_trace.c)
- [libr/esil/p/esil_dummy.c](libr/esil/p/esil_dummy.c)
- [libr/esil/p/esil_forth.c](libr/esil/p/esil_forth.c)
- [libr/include/r_anal.h](libr/include/r_anal.h)
- [libr/include/r_arch.h](libr/include/r_arch.h)
- [libr/include/r_asm.h](libr/include/r_asm.h)
- [libr/include/r_bin.h](libr/include/r_bin.h)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_esil.h](libr/include/r_esil.h)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_cache.c](libr/io/io_cache.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [libr/io/ioutils.c](libr/io/ioutils.c)
- [libr/main/rabin2.c](libr/main/rabin2.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/meson.build](libr/meson.build)
- [libr/util/lib.c](libr/util/lib.c)
- [libr/util/print.c](libr/util/print.c)
- [man/3/r_esil.3](man/3/r_esil.3)
- [man/rabin2.1](man/rabin2.1)
- [man/radare2.1](man/radare2.1)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_iz](test/db/cmd/cmd_iz)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/db/esil/cmd](test/db/esil/cmd)
- [test/db/formats/dwarf](test/db/formats/dwarf)
- [test/db/formats/mach0/leb128](test/db/formats/mach0/leb128)
- [test/db/formats/mdmp](test/db/formats/mdmp)
- [test/db/formats/ne](test/db/formats/ne)
- [test/db/formats/qnx](test/db/formats/qnx)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)
- [test/db/json/cmd_i](test/db/json/cmd_i)
- [test/db/tools/rabin2](test/db/tools/rabin2)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_cons.c](test/unit/test_cons.c)
- [test/unit/test_esil.c](test/unit/test_esil.c)
- [test/unit/test_esil_dfg_filter.c](test/unit/test_esil_dfg_filter.c)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used throughout the radare2 codebase. It serves as a reference for onboarding engineers to understand the implementation details and the relationship between natural language concepts and code entities.

## 1. Core Orchestration and State

### RCore
The central management structure that holds the state of the entire radare2 session. It orchestrates communication between all subsystems (IO, Bin, Anal, Debug, etc.).
*   **Implementation**: Defined in `RCore` struct [libr/include/r_core.h:207-357]().
*   **Key Functions**: `r_core_new()` [libr/core/core.c](), `r_core_cmd()` [libr/core/cmd.c:3034-3112]().

### RConfig
The configuration engine used to store and manage global settings (e.g., `asm.arch`, `bin.format`). It uses a key-value store with change callbacks to propagate settings to subsystems.
*   **Implementation**: `RConfig` [libr/include/r_config.h:41-53]().
*   **Callbacks**: Configuration nodes use `r_config_set_cb` to trigger logic when a value changes, such as `cb_diff_sort` [libr/core/cconfig.c:117-142]().
*   **Key Files**: `libr/core/cconfig.c` [libr/core/cconfig.c:1-248]() initializes the standard r2 configuration tree.

### RCons
The console abstraction layer. It manages terminal output, color palettes, buffering, and user input via `RLine`. It supports context stacking for nested command execution.
*   **Implementation**: `RCons` struct [libr/include/r_cons.h:549-623]().
*   **Contexts**: Managed via `RConsContext` [libr/cons/cons.c:194-224]().
*   **Grep Logic**: Internal filtering via `~` is handled in `cons_grep_reset` [libr/cons/cons.c:136-146]().

### SDB (String Database)
A simple, fast, on-disk/in-memory key-value store based on Constant Database (CDB). It is used extensively for metadata, syscall tables, and analysis information.
*   **Usage**: Seen in `RBinFile->sdb` [libr/core/cbin.c:118-128]() for format-specific metadata and `RAnal->sdb`.

---

## 2. Binary and Format Analysis

### RBin
The subsystem responsible for parsing binary formats (ELF, PE, Mach-O, etc.) and extracting symbols, imports, sections, and entry points.
*   **Data Model**: `RBinFile` represents a loaded file, and `RBinObject` represents the parsed content of a specific architecture/view within that file [libr/include/r_bin.h]().
*   **Format Info**: Binary metadata is exported to the core session using `r_core_bin_export_info` [libr/core/cbin.c:116-253]().

### VA (Virtual Address) vs. PA (Physical Address)
*   **VA**: The address where a byte is mapped in virtual memory.
*   **PA**: The raw offset within the original file.
*   **Translation**: `rva` function [libr/core/cbin.c:101-106]() handles rebasing logic based on `bin.reloc`.

### Relocations
Metadata describing how to patch addresses in the binary when loaded at a non-preferred base address.
*   **Code Entity**: `RBinReloc` [libr/core/core.c:107-118]().

---

## 3. Code Analysis (RAnal)

### Basic Block (BB)
A sequence of instructions with exactly one entry point and one exit point.
*   **Implementation**: `RAnalBlock` struct [libr/include/r_anal.h:192]().
*   **Comparison**: `bb_cmpaddr` [libr/core/cmd.c:60-64]().

### ESIL (Evaluable Strings Intermediate Language)
A stack-based, Forth-like language used by radare2 to describe instruction semantics in a platform-independent way.
*   **Usage**: Used for emulation (`ae`), search (`/e`), and control-flow analysis. `r_core_anal_address` checks if addresses are reachable or contain executable code [libr/core/canal.c:242-260]().

### XRef (Cross-Reference)
A link between two addresses, indicating code flow (CALL, JMP) or data access (READ, WRITE).
*   **Code Entity**: Tracked via `r_anal_function_count_xrefs` [libr/core/canal.c:54-59]().

---

## 4. Input/Output (RIO)

### RIODesc
A descriptor representing an opened resource (file, socket, process memory).
*   **Implementation**: `RIODesc` [libr/include/r_io.h]().

### RIOMap
Maps a specific range of a `RIODesc` into the virtual address space of the session.
*   **Implementation**: `RIOMap` [libr/include/r_io.h]().

---

## 5. Visual and UI Concepts

### Visual Mode
An interactive Ncurses-like interface for browsing code and data.
*   **Orchestrator**: `RCoreVisual` [libr/include/r_core.h:258-305]().
*   **Print Modes**: Rotating through hex, disassembly, and debugger views using `printfmtSingle` [libr/core/visual.c:105-111]().

### RDisasmState
The internal state structure used to manage the rendering of disassembly, including colors, hints, and indentation.
*   **Implementation**: `r_disasm_state_t` [libr/core/disasm.c:79-293]().

---

## System Entity Maps

### Diagram 1: Analysis Data Flow
This diagram bridges the natural language concept of "Analyzing a Function" to the specific code entities involved in `RAnal`.

```mermaid
graph TD
    subgraph "Natural Language: Function Analysis"
        A["Function Start Address"] --> B["Instruction Decoding"]
        B --> C["Basic Block Construction"]
        C --> D["Control Flow Graph"]
    end

    subgraph "Code Entity Space: RAnal"
        E["RAnalFunction"] --> F["RAnalBlock"]
        F --> G["RAnalOp"]
        G --> H["RAnalRef (XRefs)"]
        F -- "bbs list" --> E
    end

    A -.-> E
    B -.-> G
    C -.-> F
    D -.-> E
```
**Sources**: [libr/include/r_anal.h:182-215](), [libr/core/canal.c:25-98]().

### Diagram 2: Command Dispatch Pipeline
This diagram maps the process of executing a command like `px 32` from the shell to the internal dispatchers.

```mermaid
graph LR
    subgraph "Natural Language: User Input"
        UI["User types 'px 32'"] --> CP["Command Parsing"]
    end

    subgraph "Code Entity Space: RCore"
        R_CMD["r_core_cmd()"] --> R_SUB["r_core_cmd_subst()"]
        R_SUB --> R_PRINT["cmd_print.inc.c"]
        R_PRINT --> R_IO["r_io_read_at()"]
    end

    UI -.-> R_CMD
    CP -.-> R_SUB
```
**Sources**: [libr/core/cmd.c:58-105](), [libr/core/cmd.c:68-77](), [libr/core/cmd_print.inc.c:9-17]().

---

## Terminology Table

| Term | Code Entity | File Pointer | Description |
| :--- | :--- | :--- | :--- |
| **Seek** | `core->addr` | [libr/include/r_core.h:212]() | The current offset/cursor address in the r2 session. |
| **Flag** | `RFlagItem` | [libr/include/r_flag.h]() | A named alias for a specific address. |
| **Hint** | `RAnalHint` | [libr/include/r_anal.h:18]() | Overrides for analysis (e.g., forcing a specific instruction size). |
| **Grep** | `RConsGrep` | [libr/cons/cons.c:136-146]() | Internal string filtering applied to console output. |
| **Block** | `core->block` | [libr/include/r_core.h:217]() | A cached buffer of bytes from the current seek address. |
| **Plugin** | `RCorePlugin` | [libr/include/r_core.h:112-117]() | Extension module for adding new commands or format support. |

**Sources**: [libr/include/r_core.h:207-357](), [libr/core/cmd.c:1-105](), [libr/cons/cons.c:136-146]().