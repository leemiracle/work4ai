<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 2 Plugin Architecture · fetched 2026-11-16 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/analysis_ghidra.cpp](src/analysis_ghidra.cpp)
- [src/asm_ghidra.cpp](src/asm_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This page documents the plugin architecture of rz-ghidra, explaining how the three main plugins (core, asm, analysis) and the optional Cutter GUI plugin integrate with Rizin's plugin framework. For detailed information about individual plugins, see:
- [Core Ghidra Plugin](#2.1) - decompilation commands and configuration
- [Sleigh Assembly Plugin](#2.2) - Sleigh-based disassembly
- [Sleigh Analysis Plugin](#2.3) - instruction analysis and ESIL generation
- [Cutter GUI Plugin](#2.4) - GUI integration

## Overview

rz-ghidra implements its functionality through four distinct Rizin plugins, each integrating at a different layer of the Rizin framework:

| Plugin | Type | Purpose | Source File |
|--------|------|---------|-------------|
| `core_ghidra` | `RZ_LIB_TYPE_CORE` | Provides `pdg` command family for decompilation and manages configuration through `ghidra.*` variables | [src/core_ghidra.cpp]() |
| `asm_ghidra` | `RZ_LIB_TYPE_ASM` | Implements Sleigh-based disassembly through Rizin's assembly interface | [src/asm_ghidra.cpp]() |
| `analysis_ghidra` | `RZ_LIB_TYPE_ANALYSIS` | Performs instruction-level semantic analysis, ESIL generation, and register profile generation | [src/analysis_ghidra.cpp]() |
| `rz_ghidra_cutter` | Cutter Plugin | Provides GUI integration for Cutter (optional, build-time configurable) | [src/RzGhidraDecompiler.cpp]() |

Each plugin is compiled as a separate shared library (`.so`/`.dll`/`.dylib`) and loaded dynamically by Rizin at runtime.

**Sources:** [src/core_ghidra.cpp:731-738](), [src/asm_ghidra.cpp:57-74](), [src/analysis_ghidra.cpp:1820-1838]()

## Plugin Integration with Rizin Framework

```mermaid
graph TB
    subgraph "Rizin Framework"
        RzCore["RzCore<br/>Command Processing"]
        RzAsm["RzAsm<br/>Assembly Interface"]
        RzAnalysis["RzAnalysis<br/>Analysis Interface"]
        RzConfig["RzConfig<br/>Configuration System"]
        RzCmd["RzCmd<br/>Command Registration"]
    end
    
    subgraph "core_ghidra Plugin"
        CoreInit["rz_ghidra_init()<br/>Registration"]
        CoreFini["rz_ghidra_fini()<br/>Cleanup"]
        PDGCommands["pdg command family<br/>(pdg, pdgj, pdgx, etc)"]
        ConfigVars["ghidra.* config variables"]
        DecompFunc["Decompile()<br/>Main decompilation logic"]
    end
    
    subgraph "asm_ghidra Plugin"
        AsmInit["init()<br/>Registration"]
        AsmFini["fini()<br/>Cleanup"]
        Disassemble["disassemble()<br/>Main disassembly"]
        SleighAsmObj["SleighAsm sasm<br/>Global instance"]
    end
    
    subgraph "analysis_ghidra Plugin"
        AnalInit["init()<br/>Registration"]
        AnalFini["fini()<br/>Cleanup"]
        SleighOp["sleigh_op()<br/>Main analysis"]
        SleighAnalysisObj["SleighAsm sanalysis<br/>Global instance"]
        ArchInfo["archinfo()<br/>Architecture query"]
    end
    
    subgraph "Shared Components"
        LibInit["rz_ghidra_lib_init()<br/>Ghidra library initialization"]
        LibFini["rz_ghidra_lib_fini()<br/>Ghidra library cleanup"]
        Mutex["decompiler_mutex<br/>Thread safety lock"]
        SleighHome["SetInitialSleighHome()<br/>SLEIGHHOME detection"]
    end
    
    RzCore --> CoreInit
    CoreInit --> RzCmd
    CoreInit --> RzConfig
    CoreInit --> LibInit
    RzCmd --> PDGCommands
    RzConfig --> ConfigVars
    PDGCommands --> DecompFunc
    CoreFini --> LibFini
    
    RzAsm --> AsmInit
    AsmInit --> LibInit
    AsmInit --> SleighAsmObj
    RzAsm --> Disassemble
    Disassemble --> SleighAsmObj
    AsmFini --> LibFini
    
    RzAnalysis --> AnalInit
    AnalInit --> LibInit
    AnalInit --> SleighAnalysisObj
    RzAnalysis --> SleighOp
    RzAnalysis --> ArchInfo
    SleighOp --> SleighAnalysisObj
    AnalFini --> LibFini
    
    LibInit --> Mutex
    CoreInit --> SleighHome
    ConfigVars --> SleighHome
```

**Diagram: Plugin Registration and Initialization Flow**

The diagram shows how each plugin registers with its corresponding Rizin interface and shares common initialization infrastructure. All three plugins call `rz_ghidra_lib_init()` which maintains a reference count to ensure the Ghidra decompiler library is properly initialized.

**Sources:** [src/core_ghidra.cpp:687-718](), [src/asm_ghidra.cpp:42-55](), [src/analysis_ghidra.cpp:1767-1819]()

## Plugin Structure and Registration

### Core Plugin Structure

The core plugin registers with Rizin using the `RzCorePlugin` structure and exports it through an `RzLibStruct`:

```c
RzCorePlugin rz_core_plugin_ghidra = {
    /* .name = */ "ghidra",
    /* .desc = */ "Ghidra integration",
    /* .license = */ "LGPL3",
    /* .author = */ "thestr4ng3r",
    /* .version = */ nullptr,
    /*.init = */ rz_ghidra_init,
    /*.fini = */ rz_ghidra_fini
};

RZ_API RzLibStruct rizin_plugin = {
    /* .type = */ RZ_LIB_TYPE_CORE,
    /* .data = */ &rz_core_plugin_ghidra,
    /* .version = */ RZ_VERSION,
    /* .free = */ nullptr,
};
```

**Sources:** [src/core_ghidra.cpp:731-749]()

### Assembly Plugin Structure

The assembly plugin registers with Rizin using the `RzAsmPlugin` structure:

```c
RzAsmPlugin rz_asm_plugin_ghidra = {
    /* .name = */ "ghidra",
    /* .arch = */ "sleigh",
    /* .author = */ "FXTi",
    /* .version = */ nullptr,
    /* .cpus = */ nullptr,
    /* .desc = */ "SLEIGH Disassembler from Ghidra",
    /* .license = */ "LGPL3",
    /* .bits = */ 8 | 16 | 32 | 64,
    /* .endian = */ 0,
    /* .init = */ &init,
    /* .fini = */ &fini,
    /* .disassemble = */ &disassemble,
    /* .assemble = */ nullptr,
    /* .modify */ nullptr,
    /* .mnemonics = */ nullptr,
    /* .features = */ nullptr
};
```

**Sources:** [src/asm_ghidra.cpp:57-74]()

### Analysis Plugin Structure

The analysis plugin registers with Rizin using the `RzAnalysisPlugin` structure:

```c
RzAnalysisPlugin rz_analysis_plugin_ghidra = {
    /* .name = */ "ghidra",
    /* .desc = */ "Ghidra SLEIGH Disassembler and Analysis",
    /* .license = */ "LGPL3",
    /* .arch = */ "sleigh",
    /* .author = */ "FXTi",
    /* .version = */ nullptr,
    /* .bits = */ 8 | 16 | 32 | 64,
    /* .esil = */ true,
    /* .fileformat_type = */ 0,
    /* .init = */ &init,
    /* .fini = */ &fini,
    /* .archinfo = */ archinfo,
    /* .get_reg_profile = */ &ghidra_reg_profile,
    /* .op = */ &sleigh_op,
    /* .mnemonics = */ nullptr,
    /* .il_config = */ nullptr
};
```

**Sources:** [src/analysis_ghidra.cpp:1820-1838]()

## Plugin Lifecycle and Initialization

### Library Initialization Reference Counting

All three main plugins share a common Ghidra library initialization system protected by a recursive mutex. This ensures thread-safe initialization and proper reference counting:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initializing: First plugin calls<br/>rz_ghidra_lib_init()
    Initializing --> Initialized: startDecompilerLibrary()
    Initialized --> Initialized: Additional plugins call<br/>rz_ghidra_lib_init()<br/>(refcount++)
    Initialized --> ShuttingDown: Last plugin calls<br/>rz_ghidra_lib_fini()<br/>(refcount == 0)
    ShuttingDown --> Uninitialized: shutdownDecompilerLibrary()
    Initialized --> Initialized: Plugin calls<br/>rz_ghidra_lib_fini()<br/>(refcount--)
```

**Diagram: Library Lifecycle with Reference Counting**

The reference counting mechanism ensures that:
1. The Ghidra decompiler library is initialized exactly once when the first plugin loads
2. Multiple plugins can safely share the same library instance
3. The library is only shut down when all plugins have been unloaded

**Sources:** [src/core_ghidra.cpp:81-82](), [src/core_ghidra.cpp:670-685]()

### Thread Safety Mechanism

The plugin architecture uses a recursive mutex to ensure thread-safe access to the Ghidra decompiler:

```cpp
static std::recursive_mutex decompiler_mutex;
static int lib_init_refcount = 0;

class DecompilerLock
{
    public:
        DecompilerLock()
        {
            if(!decompiler_mutex.try_lock())
            {
                void *bed = rz_cons_sleep_begin();
                decompiler_mutex.lock();
                rz_cons_sleep_end(bed);
            }
        }

        ~DecompilerLock()
        {
            decompiler_mutex.unlock();
        }
};
```

The `DecompilerLock` RAII class automatically acquires the lock on construction and releases it on destruction. When waiting for the lock, it uses `rz_cons_sleep_begin()/end()` to allow Rizin's console to remain responsive.

**Sources:** [src/core_ghidra.cpp:81-101]()

## Shared Infrastructure

### Configuration System

The core plugin manages all `ghidra.*` configuration variables that are shared across all plugins:

| Configuration Variable | Default | Description |
|------------------------|---------|-------------|
| `ghidra.sleighhome` | (auto-detected) | Path to SLEIGHHOME directory containing Sleigh specifications |
| `ghidra.lang` | (empty) | Custom Sleigh ID to override auto-detection |
| `ghidra.cmt.cpp` | `true` | C++ comment style |
| `ghidra.cmt.indent` | `4` | Comment indent level |
| `ghidra.nl.brace` | `false` | Newline before opening brace |
| `ghidra.nl.else` | `false` | Newline before else |
| `ghidra.indent` | `4` | Indent increment |
| `ghidra.linelen` | `120` | Maximum line length |
| `ghidra.maximplref` | `2` | Maximum implicit references before explicit variable |
| `ghidra.rawptr` | `true` | Show unknown globals as raw addresses |
| `ghidra.ropropagate` | `true` | Propagate read-only memory as constants |
| `ghidra.verbose` | `true` | Show verbose warning messages |

**Sources:** [src/core_ghidra.cpp:35-77](), [src/core_ghidra.cpp:692-703]()

### SleighAsm Global Instances

Both the assembly and analysis plugins maintain their own global `SleighAsm` instances:

```mermaid
graph LR
    subgraph "asm_ghidra.cpp"
        AsmPlugin["asm_ghidra plugin"]
        SasmGlobal["static SleighAsm sasm"]
    end
    
    subgraph "analysis_ghidra.cpp"
        AnalysisPlugin["analysis_ghidra plugin"]
        SanalysisGlobal["static SleighAsm sanalysis"]
    end
    
    subgraph "SleighAsm.cpp"
        SleighAsmClass["SleighAsm class"]
        InitMethod["init() method"]
        TranslateObj["Sleigh trans"]
        LoaderObj["AsmLoadImage loader"]
        ContextObj["ContextInternal context"]
    end
    
    AsmPlugin --> SasmGlobal
    AnalysisPlugin --> SanalysisGlobal
    SasmGlobal --> SleighAsmClass
    SanalysisGlobal --> SleighAsmClass
    SleighAsmClass --> InitMethod
    InitMethod --> TranslateObj
    InitMethod --> LoaderObj
    InitMethod --> ContextObj
```

**Diagram: Global SleighAsm Instances**

Each plugin maintains its own `SleighAsm` instance to avoid state conflicts. The `SleighAsm` class encapsulates:
- **Sleigh translator** - The core disassembly engine
- **AsmLoadImage** - Provides byte access to the analyzed binary
- **ContextInternal** - Maintains processor context state

**Sources:** [src/asm_ghidra.cpp:11](), [src/analysis_ghidra.cpp:18](), [src/SleighAsm.cpp:26-59]()

### SLEIGHHOME Detection

The core plugin implements automatic SLEIGHHOME detection using a priority-based search:

```mermaid
flowchart TD
    Start["SetInitialSleighHome()"] --> CheckUserSet{"User set<br/>ghidra.sleighhome?"}
    CheckUserSet -->|Yes| Done["Use user value"]
    CheckUserSet -->|No| CheckEnv{"SLEIGHHOME<br/>env var set?"}
    CheckEnv -->|Yes| SetEnv["Set config to env value"]
    CheckEnv -->|No| CheckDefault{"RZ_GHIDRA_SLEIGHHOME_DEFAULT<br/>exists?"}
    CheckDefault -->|Yes| SetDefault["Set config to default"]
    CheckDefault -->|No| CheckRzPm{"~/.local/share/rizin/<br/>rz-pm/git/ghidra<br/>exists?"}
    CheckRzPm -->|Yes| SetRzPm["Set config to rz-pm path"]
    CheckRzPm -->|No| NotSet["Leave unset"]
    
    SetEnv --> Done
    SetDefault --> Done
    SetRzPm --> Done
    NotSet --> Done
```

**Diagram: SLEIGHHOME Detection Priority**

The search order ensures user preferences take precedence while providing sensible defaults for common installation scenarios.

**Sources:** [src/core_ghidra.cpp:503-532](), [src/SleighAsm.cpp:445-487]()

## Inter-Plugin Dependencies

### Configuration Sharing

The assembly and analysis plugins retrieve configuration from the core plugin through `SleighAsm::getConfig()`:

```cpp
RzConfig *SleighAsm::getConfig(RzAsm *a)
{
    RzCore *core = a->num ? (RzCore *)(a->num->userptr) : NULL;
    if(!core)
        return nullptr;
    return core->config;
}

RzConfig *SleighAsm::getConfig(RzAnalysis *a)
{
    RzCore *core = a ? (RzCore *)a->coreb.core : nullptr;
    if(!core)
        return nullptr;
    return core->config;
}
```

This allows all plugins to access the same `ghidra.*` configuration variables managed by the core plugin.

**Sources:** [src/SleighAsm.cpp:429-443]()

### Architecture Initialization

Both the assembly and analysis plugins use the same architecture initialization path:

1. Call `SleighAsm::init()` with CPU string, bits, endianness, and config
2. `init()` resolves the Sleigh ID using `SleighIdFromSleighAsmConfig()`
3. If the ID changes, `initInner()` reinitializes the Sleigh translator
4. Register mappings and profiles are generated

**Sources:** [src/SleighAsm.cpp:26-59](), [src/asm_ghidra.cpp:16-40](), [src/analysis_ghidra.cpp:20-45]()

## Plugin Command Registration

### Core Plugin Commands

The core plugin registers the `pdg` command family during initialization:

```cpp
auto rzcmd = core->rcmd;
RzCmdDesc *root_cd = rz_cmd_desc_group_new(rzcmd, rz_cmd_get_desc(rzcmd, "pd"), 
                                           "pdg", pdg_handler, &pdg_help, &root_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgd", pdgd_handler, &pdgd_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgx", pdgx_handler, &pdgx_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgj", pdgj_handler, &pdgj_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgo", pdgo_handler, &pdgo_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgs", pdgs_handler, &pdgs_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgss", pdgss_handler, &pdgss_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdgsd", pdgsd_handler, &pdgsd_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdga", pdga_handler, &pdga_help);
rz_cmd_desc_argv_new(rzcmd, root_cd, "pdg*", pdgstar_handler, &pdgstar_help);
```

This creates a hierarchical command structure under `pd` (print disassembly) with the `pdg` prefix for Ghidra-related commands.

**Sources:** [src/core_ghidra.cpp:705-715]()

### Assembly and Analysis Plugin Registration

The assembly and analysis plugins register through their respective plugin structures but do not add new commands. Instead, they:

- **asm_ghidra**: Implements the `disassemble` callback to provide Sleigh-based disassembly when `asm.arch` is set to "ghidra"
- **analysis_ghidra**: Implements the `op` callback to perform instruction analysis and the `get_reg_profile` callback to generate register profiles

**Sources:** [src/asm_ghidra.cpp:16-40](), [src/analysis_ghidra.cpp:1388-1631]()

## Summary

The rz-ghidra plugin architecture demonstrates a clean separation of concerns:

1. **Core plugin** - Manages high-level decompilation workflow, configuration, and user commands
2. **Assembly plugin** - Provides Sleigh-based instruction disassembly through Rizin's assembly interface
3. **Analysis plugin** - Performs low-level instruction analysis, ESIL generation, and register profiling
4. **Cutter plugin** - Extends functionality to GUI environments (optional)

All plugins share common infrastructure (library initialization, configuration, thread safety) while maintaining independent state to avoid conflicts. The architecture allows users to enable only the plugins they need, and ensures proper resource management through reference counting and RAII patterns.

---

