# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

**rz-ghidra** is a native integration of the Ghidra decompiler and Sleigh disassembler for the Rizin reverse engineering framework. It provides three main capabilities:

1. **Decompilation**: Converting assembly code to C-like pseudocode using Ghidra's decompiler
2. **Disassembly**: Sleigh-based instruction decoding for multiple architectures
3. **Analysis**: Instruction semantic analysis and ESIL generation from Sleigh specifications

The plugin embeds only the C++ decompiler component from Ghidra (`libdecomp`) and the Sleigh processor specification engine, requiring no full Ghidra installation. This document provides a high-level overview of the system architecture and component interactions. For detailed information about specific subsystems, see:

- Plugin implementation details: [Plugin Architecture](#2)
- Integration bridge components: [Integration Bridge Components](#3)
- Decompilation pipeline: [Decompilation System](#4)
- Sleigh system details: [Sleigh Architecture Support](#5)
- Build instructions: [Build and Installation](#7)

Sources: [README.md:1-11](), [src/core_ghidra.cpp:1-11]()

---

## System Architecture

rz-ghidra implements a layered architecture where Rizin plugins interface with Ghidra C++ components through specialized bridge classes. The system comprises four primary layers:

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Rizin CLI<br/>(rz_core)"]
        GUI["Cutter GUI<br/>(optional)"]
    end
    
    subgraph "Plugin Layer"
        CorePlugin["rz_core_plugin_ghidra<br/>src/core_ghidra.cpp<br/>Commands: pdg, pdgj, pdgx, pdgo, pdgs"]
        AsmPlugin["rz_asm_plugin_ghidra<br/>src/asm_ghidra.cpp<br/>SleighAsm wrapper"]
        AnalysisPlugin["rz_analysis_plugin_ghidra<br/>src/analysis_ghidra.cpp<br/>Pcode analysis, ESIL generation"]
        CutterPlugin["rz_ghidra_cutter<br/>src/RizinGhidra.cpp<br/>GUI integration"]
    end
    
    subgraph "Integration Bridge"
        RizinArch["RizinArchitecture<br/>src/RizinArchitecture.h/cpp<br/>Main orchestrator"]
        RizinScope["RizinScope<br/>src/RizinScope.h/cpp<br/>Symbol table adapter"]
        TypeFactory["RizinTypeFactory<br/>src/RizinTypeFactory.h/cpp<br/>Type system bridge"]
        ArchMap["ArchMap<br/>src/ArchMap.h/cpp<br/>Architecture mapping"]
        CodeXML["ParseCodeXML<br/>src/CodeXMLParse.h/cpp<br/>Annotation generation"]
    end
    
    subgraph "Ghidra Components"
        LibDecomp["ghidra::Funcdata<br/>ghidra::Architecture<br/>ghidra/Ghidra/Features/Decompiler"]
        Sleigh["ghidra::Translate<br/>ghidra::SleighArchitecture<br/>ghidra/Ghidra/Features/Decompiler"]
        SlaFiles["*.sla processor specs<br/>*.cspec calling conventions<br/>*.pspec register definitions"]
    end
    
    CLI --> CorePlugin
    CLI --> AsmPlugin
    CLI --> AnalysisPlugin
    GUI --> CutterPlugin
    
    CorePlugin --> RizinArch
    CorePlugin --> CodeXML
    AsmPlugin --> ArchMap
    AnalysisPlugin --> ArchMap
    CutterPlugin --> CorePlugin
    
    RizinArch --> RizinScope
    RizinArch --> TypeFactory
    RizinArch --> LibDecomp
    
    AsmPlugin --> Sleigh
    AnalysisPlugin --> Sleigh
    
    Sleigh --> SlaFiles
    LibDecomp --> Sleigh
```

**Layer Responsibilities:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **User Interface** | Command execution and result display | Rizin CLI (`rz_core`), Cutter GUI |
| **Plugin Layer** | Rizin framework integration points | `rz_core_plugin_ghidra`, `rz_asm_plugin_ghidra`, `rz_analysis_plugin_ghidra` |
| **Integration Bridge** | Translation between Rizin and Ghidra data structures | `RizinArchitecture`, `RizinScope`, `RizinTypeFactory`, `ArchMap` |
| **Ghidra Components** | Core decompilation and disassembly functionality | `libdecomp` library, Sleigh engine, processor specifications |

Sources: [src/core_ghidra.cpp:1-750](), [README.md:7-10]()

---

## Plugin Components

rz-ghidra provides three independent Rizin plugins that can be loaded separately, plus an optional Cutter plugin for GUI integration:

```mermaid
graph LR
    subgraph "Rizin Framework Interfaces"
        CoreIF["RzCorePlugin API<br/>Command registration"]
        AsmIF["RzAsmPlugin API<br/>Disassembly interface"]
        AnalysisIF["RzAnalysisPlugin API<br/>Semantic analysis interface"]
    end
    
    subgraph "Plugin Implementations"
        CoreImpl["rz_core_plugin_ghidra<br/>rz_ghidra_init/fini<br/>Decompilation commands"]
        AsmImpl["rz_asm_plugin_ghidra<br/>disassemble/assemble<br/>Sleigh-based"]
        AnalysisImpl["rz_analysis_plugin_ghidra<br/>esil/op functions<br/>Pcode translation"]
    end
    
    subgraph "Configuration"
        ConfigVars["ConfigVar system<br/>ghidra.sleighhome<br/>ghidra.lang<br/>ghidra.indent, etc."]
    end
    
    CoreIF --> CoreImpl
    AsmIF --> AsmImpl
    AnalysisIF --> AnalysisImpl
    
    CoreImpl --> ConfigVars
    AsmImpl --> ConfigVars
    AnalysisImpl --> ConfigVars
```

### Core Plugin (`rz_core_plugin_ghidra`)

The core plugin registers the `pdg` command family and manages decompilation operations:

- **Commands**: `pdg`, `pdgj`, `pdgx`, `pdgo`, `pdgd`, `pdgs`, `pdgsd`, `pdga`, `pdg*`
- **Configuration**: Manages `ghidra.*` configuration variables
- **Thread Safety**: Uses `DecompilerLock` (recursive mutex) to serialize decompilation operations
- **Entry Point**: `rz_ghidra_init()` / `rz_ghidra_fini()`

### Assembly Plugin (`rz_asm_plugin_ghidra`)

Provides Sleigh-based disassembly for multiple architectures:

- **Name**: "ghidra" (used as `asm.arch`)
- **Capabilities**: Multi-architecture instruction decoding
- **Implementation**: `SleighAsm` wrapper class

### Analysis Plugin (`rz_analysis_plugin_ghidra`)

Performs instruction-level semantic analysis:

- **Name**: "ghidra" (used as `analysis.arch`)
- **Capabilities**: Pcode generation, ESIL translation, register profile generation
- **Implementation**: Sleigh-based instruction analysis

### Cutter Plugin (optional)

GUI integration for Cutter:

- **Build Option**: `-DBUILD_CUTTER_PLUGIN=ON`
- **Integration**: Connects Cutter's decompiler widget to rz-ghidra backend

Sources: [src/core_ghidra.cpp:731-750](), [src/core_ghidra.cpp:687-718]()

---

## Integration Bridge Architecture

The integration bridge translates between Rizin's internal data structures and Ghidra's C++ components. Five key classes provide this translation:

```mermaid
graph TB
    subgraph "Rizin Data Structures"
        RzCore["RzCore<br/>Analysis state"]
        RzAnalysis["RzAnalysis<br/>Functions, variables"]
        RzTypeDB["RzTypeDB<br/>Type database"]
        RzConfig["RzConfig<br/>Configuration"]
    end
    
    subgraph "Bridge Classes"
        RizinArch["RizinArchitecture<br/>extends ghidra::SleighArchitecture<br/>Main coordinator"]
        RizinScope["RizinScope<br/>extends ghidra::Scope<br/>Symbol table adapter"]
        TypeFact["RizinTypeFactory<br/>extends ghidra::TypeFactory<br/>Type converter"]
        ArchMapper["ArchMap<br/>static GetSleighId()<br/>Architecture ID resolver"]
        LoadImg["RizinLoadImage<br/>extends ghidra::LoadImage<br/>Memory accessor"]
    end
    
    subgraph "Ghidra Interfaces"
        GhidraArch["ghidra::Architecture<br/>Decompiler context"]
        GhidraScope["ghidra::Scope<br/>Symbol database"]
        GhidraType["ghidra::TypeFactory<br/>Type system"]
        GhidraLoad["ghidra::LoadImage<br/>Binary loader"]
    end
    
    RzCore --> RizinArch
    RzAnalysis --> RizinScope
    RzTypeDB --> TypeFact
    RzConfig --> ArchMapper
    RzCore --> LoadImg
    
    RizinArch -.implements.-> GhidraArch
    RizinScope -.implements.-> GhidraScope
    TypeFact -.implements.-> GhidraType
    LoadImg -.implements.-> GhidraLoad
    
    RizinArch --> RizinScope
    RizinArch --> TypeFact
    RizinArch --> LoadImg
```

**Key Bridge Classes:**

| Class | Extends | Primary Responsibility |
|-------|---------|------------------------|
| `RizinArchitecture` | `ghidra::SleighArchitecture` | Orchestrates decompilation, configures Sleigh processor, manages warnings |
| `RizinScope` | `ghidra::Scope` | Queries Rizin's analysis database to populate Ghidra's symbol table |
| `RizinTypeFactory` | `ghidra::TypeFactory` | Converts between `RzType` and `ghidra::Datatype` representations |
| `RizinLoadImage` | `ghidra::LoadImage` | Provides Ghidra with access to binary memory via `RzCore` |
| `ArchMap` | (static utility) | Maps Rizin architecture strings to Sleigh IDs (e.g., "x86:LE:64:default") |

Sources: [src/core_ghidra.cpp:127-223](), [src/RizinArchitecture.h:1-150]()

---

## Decompilation Flow

The decompilation process follows a multi-stage pipeline orchestrated by the `Decompile()` function:

```mermaid
flowchart TD
    Start["User invokes pdg command<br/>pdg_handler()"] --> GetFunc["rz_analysis_get_fcn_in()<br/>Retrieve function metadata"]
    GetFunc --> CreateArch["RizinArchitecture arch(core)<br/>Configure Sleigh processor"]
    
    CreateArch --> InitScope["arch.init(store)<br/>Initialize RizinScope<br/>Query symbols from RzAnalysis"]
    
    InitScope --> FindFunc["arch.symboltab->getGlobalScope()<br/>->findFunction(addr)<br/>Create ghidra::Funcdata"]
    
    FindFunc --> CheckArch{"arch == x86?"}
    CheckArch -->|Yes| Fixup["PcodeFixupPreprocessor<br/>fixupSharedReturnJumpToRelocs()<br/>Handle relocations"]
    CheckArch -->|No| Action
    
    Fixup --> Action["action->perform(*func)<br/>Run Ghidra action pipeline<br/>Generate high-level C"]
    
    Action --> OutputMode{"DecompileMode?"}
    
    OutputMode -->|XML/DEBUG_XML| XMLOut["func->encode()<br/>Direct XML output"]
    OutputMode -->|DEFAULT/JSON/OFFSET| PrintDoc["arch.print->docFunction(func)<br/>Generate internal XML"]
    
    XMLOut --> Return["Return string"]
    PrintDoc --> ParseXML["ParseCodeXML(func, xml)<br/>Extract annotations<br/>Create RzAnnotatedCode"]
    ParseXML --> Format["Format output<br/>(JSON, offset, default, comment)"]
    Format --> Return
```

**Pipeline Stages:**

1. **Function Retrieval**: Query Rizin's analysis database for function metadata at current offset
2. **Architecture Setup**: Create `RizinArchitecture` instance, configure Sleigh processor and type system
3. **Symbol Population**: `RizinScope` queries Rizin for functions, variables, flags, and types
4. **Fixup (x86 only)**: `PcodeFixupPreprocessor` handles shared return jump patterns and relocations
5. **Decompilation**: Ghidra's action pipeline transforms pcode to high-level C
6. **Output Generation**: Generate XML internally, parse to `RzAnnotatedCode`, format as requested

Sources: [src/core_ghidra.cpp:127-223](), [src/core_ghidra.cpp:250-310]()

---

## Configuration System

The plugin uses a centralized configuration system with variables in the `ghidra.*` namespace:

```mermaid
graph LR
    subgraph "Configuration Variables"
        direction TB
        SleighHome["ghidra.sleighhome<br/>Path to *.sla files<br/>Default: auto-detected"]
        SleighID["ghidra.lang<br/>Override Sleigh ID<br/>e.g., x86:LE:64:default"]
        Indent["ghidra.indent<br/>Indent increment<br/>Default: 4"]
        LineLen["ghidra.linelen<br/>Max line length<br/>Default: 120"]
        MaxRef["ghidra.maximplref<br/>Expression reference limit<br/>Default: 2"]
        RawPtr["ghidra.rawptr<br/>Show raw addresses<br/>Default: true"]
        ReadOnly["ghidra.ropropagate<br/>Propagate constants<br/>Default: true"]
        Verbose["ghidra.verbose<br/>Warning messages<br/>Default: true"]
    end
    
    subgraph "Configuration Access"
        ConfigVar["ConfigVar class<br/>Type-safe accessors<br/>GetInt(), GetBool(), GetString()"]
    end
    
    subgraph "Usage Sites"
        Decompile["Decompile()<br/>Apply settings to arch"]
        RizinArch["RizinArchitecture<br/>Read config in constructor"]
        PrintC["PrintC<br/>Apply formatting config"]
    end
    
    SleighHome --> ConfigVar
    SleighID --> ConfigVar
    Indent --> ConfigVar
    LineLen --> ConfigVar
    MaxRef --> ConfigVar
    RawPtr --> ConfigVar
    ReadOnly --> ConfigVar
    Verbose --> ConfigVar
    
    ConfigVar --> Decompile
    ConfigVar --> RizinArch
    ConfigVar --> PrintC
```

**Key Configuration Variables:**

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ghidra.sleighhome` | string | (auto) | Path to directory containing Sleigh specification files (*.sla, *.lspec, *.pspec) |
| `ghidra.lang` | string | "" | Override auto-detected Sleigh ID (format: `arch:endian:size:variant`) |
| `ghidra.indent` | int | 4 | Number of spaces per indentation level |
| `ghidra.linelen` | int | 120 | Maximum line length before wrapping |
| `ghidra.maximplref` | int | 2 | Maximum references to expression before creating explicit variable |
| `ghidra.rawptr` | bool | true | Display unknown globals as raw addresses instead of variable names |
| `ghidra.ropropagate` | bool | true | Propagate read-only memory locations as constants |
| `ghidra.verbose` | bool | true | Display verbose warning messages during decompilation |
| `ghidra.cmt.cpp` | bool | true | Use C++ style comments (//) instead of C style (/* */) |
| `ghidra.cmt.indent` | int | 4 | Indentation for comments |
| `ghidra.nl.brace` | bool | false | Insert newline before opening brace |
| `ghidra.nl.else` | bool | false | Insert newline before else keyword |

The `ConfigVar` class provides type-safe access to these variables with automatic type conversion and callback support for special handling (e.g., `SleighHomeConfig` callback for `ghidra.sleighhome`).

Sources: [src/core_ghidra.cpp:35-78](), [src/core_ghidra.cpp:492-532]()

---

## Command Interface

The core plugin exposes decompilation functionality through the `pdg` command family:

| Command | Function | Description |
|---------|----------|-------------|
| `pdg` | `pdg_handler()` | Decompile current function to C-like pseudocode |
| `pdgj` | `pdgj_handler()` | Output decompilation as JSON with annotations |
| `pdgx` | `pdgx_handler()` | Output raw XML from decompiler |
| `pdgd` | `pdgd_handler()` | Output debug XML with full decompiler state |
| `pdgo` | `pdgo_handler()` | Display decompilation with assembly offsets side-by-side |
| `pdgs` | `pdgs_handler()` | List all available Sleigh language IDs |
| `pdgss` | `pdgss_handler()` | Show auto-detected Sleigh ID for current binary |
| `pdgsd [N]` | `pdgsd_handler()` | Disassemble N instructions with Sleigh, show pcode |
| `pdga` | `pdga_handler()` | Enable Sleigh-based asm/analysis plugins (`asm.arch=ghidra`) |
| `pdg*` | `pdgstar_handler()` | Output decompilation as Rizin comment commands |

All commands operate on the function containing the current seek position (`core->offset`). The decompilation is protected by a global `DecompilerLock` (recursive mutex) to ensure thread safety.

Sources: [src/core_ghidra.cpp:560-668](), [src/core_ghidra.cpp:706-716]()

---

## Build System Overview

rz-ghidra uses CMake with a hierarchical structure:

```mermaid
graph TB
    subgraph "Root Build"
        RootCMake["CMakeLists.txt<br/>Project configuration"]
        FindRizin["find_package(Rizin REQUIRED)"]
        FindCutter["find_package(Cutter OPTIONAL)"]
    end
    
    subgraph "Ghidra Submodule"
        GhidraCMake["ghidra/CMakeLists.txt<br/>Build Ghidra libraries"]
        
        BaseLib["ghidra_base<br/>Core types, addresses"]
        DecompLib["ghidra_decompiler<br/>Decompilation engine"]
        SleighLib["ghidra_sleigh<br/>Sleigh processor specs"]
        LibDecomp["ghidra_libdecomp<br/>Unified API"]
        
        SleighC["sleighc compiler<br/>*.slaspec -> *.sla"]
    end
    
    subgraph "Plugin Sources"
        CoreSrc["src/core_ghidra.cpp<br/>+RizinArchitecture<br/>+RizinScope, etc."]
        AsmSrc["src/asm_ghidra.cpp<br/>+SleighAsm"]
        AnalysisSrc["src/analysis_ghidra.cpp<br/>+Analysis wrapper"]
        CutterSrc["src/RizinGhidra.cpp<br/>Cutter integration"]
    end
    
    subgraph "Output"
        CoreSO["core_ghidra.so"]
        AsmSO["asm_ghidra.so"]
        AnalysisSO["analysis_ghidra.so"]
        CutterSO["rz_ghidra_cutter.so"]
    end
    
    RootCMake --> FindRizin
    RootCMake --> FindCutter
    RootCMake --> GhidraCMake
    
    GhidraCMake --> BaseLib
    GhidraCMake --> DecompLib
    GhidraCMake --> SleighLib
    BaseLib --> DecompLib
    BaseLib --> SleighLib
    DecompLib --> LibDecomp
    SleighLib --> LibDecomp
    
    GhidraCMake --> SleighC
    
    CoreSrc --> CoreSO
    AsmSrc --> AsmSO
    AnalysisSrc --> AnalysisSO
    CutterSrc --> CutterSO
    
    LibDecomp --> CoreSO
    SleighLib --> AsmSO
    SleighLib --> AnalysisSO
```

**Build Flow:**

1. Root CMake finds Rizin installation (required) and optionally Cutter
2. Ghidra submodule builds four static libraries: `ghidra_base`, `ghidra_decompiler`, `ghidra_sleigh`, `ghidra_libdecomp`
3. `sleighc` compiler is built and used to compile Sleigh specifications (*.slaspec) into binary format (*.sla)
4. Plugin sources are compiled into three shared libraries: `core_ghidra.so`, `asm_ghidra.so`, `analysis_ghidra.so`
5. Optional Cutter plugin is built if `-DBUILD_CUTTER_PLUGIN=ON` is specified
6. Plugins are installed to `RIZIN_INSTALL_PLUGDIR`, Sleigh specs to `RZ_GHIDRA_SLEIGHHOME_DEFAULT`

For detailed build instructions, see [Build and Installation](#7).

Sources: [README.md:42-73]()

---

## Testing Infrastructure

The project includes comprehensive test suites for decompilation, disassembly, and analysis:

| Test Suite | Location | Coverage |
|------------|----------|----------|
| **Decompilation Tests** | `test/db/extras/ghidra/` | 370+ test cases covering functions, types, variables, strings, JNI, Objective-C |
| **Assembly Tests** | `test/db/extras/asm_ghidra/` | Multi-architecture disassembly tests (14 architectures) |
| **Analysis Tests** | `test/db/extras/analysis_ghidra/` | Instruction type classification, ESIL generation, register profiles |

Tests follow the Rizin test framework structure with `NAME`, `FILE`, `CMDS`, and `EXPECT` blocks. Test binaries are provided by the `rizin-testbins` submodule. Continuous integration runs on GitHub Actions (Linux Docker, Windows) and Travis CI (multi-architecture Linux: x86_64, ARM64, S390X, PPC64).

For detailed testing information, see [Testing Infrastructure](#8).

Sources: [test/db/extras/ghidra/](), [test/db/extras/asm_ghidra/](), [test/db/extras/analysis_ghidra/]()

---

# Page: Plugin Architecture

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

# Page: Core Ghidra Plugin

# Core Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

The Core Ghidra Plugin (`core_ghidra`) is the primary interface between Rizin and Ghidra's decompilation engine. It provides the `pdg` command family for decompiling functions, manages configuration through `ghidra.*` variables, orchestrates the complete decompilation pipeline, and ensures thread-safe access to the Ghidra decompiler library. This plugin operates at Rizin's command layer, exposing decompilation functionality directly to users and other plugins.

For Sleigh-based disassembly, see [Sleigh Assembly Plugin](#2.2). For instruction semantic analysis and ESIL generation, see [Sleigh Analysis Plugin](#2.3). For architectural mapping details, see [Architecture Mapping](#3.3).

**Sources:** [src/core_ghidra.cpp:1-750]()

## Plugin Registration and Lifecycle

The plugin registers itself with Rizin's core plugin system through the `RzCorePlugin` structure. Initialization and cleanup are protected by a recursive mutex to ensure thread safety across multiple Rizin core instances.

### Plugin Structure

```mermaid
graph TB
    RzLib["rizin_plugin<br/>(RzLibStruct)"]
    CorePlugin["rz_core_plugin_ghidra<br/>(RzCorePlugin)"]
    InitFunc["rz_ghidra_init()"]
    FiniFunc["rz_ghidra_fini()"]
    LibInit["rz_ghidra_lib_init()"]
    LibFini["rz_ghidra_lib_fini()"]
    
    RzLib -->|"references"| CorePlugin
    CorePlugin -->|"init callback"| InitFunc
    CorePlugin -->|"fini callback"| FiniFunc
    
    InitFunc --> LibInit
    InitFunc --> ConfigReg["Register ghidra.* config vars"]
    InitFunc --> CmdReg["Register pdg command tree"]
    InitFunc --> SleighHome["SetInitialSleighHome()"]
    
    FiniFunc --> LibFini
    FiniFunc --> CmdRemove["Remove pdg command tree"]
    
    LibInit --> RefCount["lib_init_refcount++"]
    LibInit --> GhidraInit["startDecompilerLibrary()"]
    
    LibFini --> RefDec["lib_init_refcount--"]
    LibFini --> GhidraShutdown["shutdownDecompilerLibrary()"]
```

**Sources:** [src/core_ghidra.cpp:731-750](), [src/core_ghidra.cpp:670-685](), [src/core_ghidra.cpp:687-718](), [src/core_ghidra.cpp:720-729]()

### Initialization Process

The initialization function `rz_ghidra_init` performs several critical setup tasks:

1. **Library Initialization**: Calls `rz_ghidra_lib_init` which maintains a reference count (`lib_init_refcount`) to track multiple plugin instances. The Ghidra decompiler library is initialized via `startDecompilerLibrary` only on the first instance.

2. **Configuration Registration**: Iterates through all `ConfigVar` instances and registers them with Rizin's configuration system, setting default values and optional callbacks.

3. **Command Registration**: Creates the `pdg` command tree under the `pd` (print disassembly) command family, registering all subcommands.

4. **SLEIGHHOME Setup**: Calls `SetInitialSleighHome` to determine the location of Sleigh processor specifications.

**Sources:** [src/core_ghidra.cpp:687-718](), [src/core_ghidra.cpp:670-685](), [src/core_ghidra.cpp:503-532]()

### Cleanup Process

The cleanup function `rz_ghidra_fini` ensures proper resource deallocation:

1. **Library Cleanup**: Decrements the reference count and shuts down the Ghidra library when the count reaches zero.

2. **Command Removal**: Removes the entire `pdg` command tree from Rizin's command system.

**Sources:** [src/core_ghidra.cpp:720-729](), [src/core_ghidra.cpp:677-685]()

## Command Family

The plugin provides a comprehensive set of commands under the `pdg` prefix, each offering different decompilation output formats or related functionality.

### Command Tree Structure

```mermaid
graph TB
    pdg["pdg<br/>Default decompilation"]
    pdgd["pdgd<br/>Debug XML dump"]
    pdgx["pdgx<br/>Function XML"]
    pdgj["pdgj<br/>JSON output"]
    pdgo["pdgo<br/>With offsets"]
    pdgs["pdgs<br/>List languages"]
    pdgss["pdgss<br/>Auto language ID"]
    pdgsd["pdgsd N<br/>Sleigh disassembly"]
    pdga["pdga<br/>Enable asm/analysis"]
    pdgstar["pdg*<br/>Comment commands"]
    
    PDRoot["pd (print disassembly)<br/>command family"] --> pdg
    PDRoot --> pdgd
    PDRoot --> pdgx
    PDRoot --> pdgj
    PDRoot --> pdgo
    PDRoot --> pdgs
    PDRoot --> pdgss
    PDRoot --> pdgsd
    PDRoot --> pdga
    PDRoot --> pdgstar
```

**Sources:** [src/core_ghidra.cpp:705-716]()

### Command Details

| Command | Handler Function | Output Mode | Description |
|---------|-----------------|-------------|-------------|
| `pdg` | `pdg_handler` | `DEFAULT` | Standard C-like decompiled output |
| `pdgd` | `pdgd_handler` | `DEBUG_XML` | Complete architecture state as XML |
| `pdgx` | `pdgx_handler` | `XML` | Function and code as XML |
| `pdgj` | `pdgj_handler` | `JSON` | JSON-formatted annotated code |
| `pdgo` | `pdgo_handler` | `OFFSET` | C code with assembly offset annotations |
| `pdgs` | `pdgs_handler` | N/A | List all available Sleigh languages |
| `pdgss` | `pdgss_handler` | N/A | Show auto-detected Sleigh language ID |
| `pdgsd` | `pdgsd_handler` | N/A | Disassemble with Sleigh and show pcode |
| `pdga` | `pdga_handler` | N/A | Switch to ghidra asm/analysis plugins |
| `pdg*` | `pdgstar_handler` | `STATEMENTS` | Output as Rizin comment commands |

**Sources:** [src/core_ghidra.cpp:565-668]()

### Command Registration

Commands are registered using Rizin's new command API. The root `pdg` command is created as a group with `rz_cmd_desc_group_new`, and subcommands are added using `rz_cmd_desc_argv_new`. Each command has an associated help structure (`RzCmdDescHelp`) defining its summary and arguments.

**Sources:** [src/core_ghidra.cpp:705-716](), [src/core_ghidra.cpp:554-668]()

## Configuration System

The plugin implements a type-safe configuration system using the `ConfigVar` class, which manages all `ghidra.*` configuration variables.

### ConfigVar Class Architecture

```mermaid
classDiagram
    class ConfigVar {
        -static vector~ConfigVar*~ vars_all
        -string name
        -const char* defval
        -const char* desc
        -ConfigVarCb callback
        +ConfigVar(var, defval, desc, callback)
        +GetName() const char*
        +GetDefault() const char*
        +GetDesc() const char*
        +GetCallback() ConfigVarCb
        +GetInt(cfg) ut64
        +GetBool(cfg) bool
        +GetString(cfg) string
        +Set(cfg, value) void
        +static GetAll() vector~ConfigVar*~
    }
    
    class RzConfigNode {
        +char* value
    }
    
    ConfigVar --> RzConfigNode : "registered in"
    ConfigVar --> ConfigVarCb : "optional callback"
```

**Sources:** [src/core_ghidra.cpp:35-62]()

### Configuration Variables

All configuration variables are declared as static `ConfigVar` instances with the `ghidra.` prefix:

| Variable | Type | Default | Description | Callback |
|----------|------|---------|-------------|----------|
| `ghidra.sleighhome` | string | `""` | SLEIGHHOME path | `SleighHomeConfig` |
| `ghidra.lang` | string | `""` | Custom Sleigh ID override | None |
| `ghidra.cmt.cpp` | bool | `true` | Use C++ comment style | None |
| `ghidra.cmt.indent` | int | `4` | Comment indentation | None |
| `ghidra.nl.brace` | bool | `false` | Newline before `{` | None |
| `ghidra.nl.else` | bool | `false` | Newline before `else` | None |
| `ghidra.indent` | int | `4` | Code indentation increment | None |
| `ghidra.linelen` | int | `120` | Maximum line length | None |
| `ghidra.maximplref` | int | `2` | Max implicit references before variable | None |
| `ghidra.rawptr` | bool | `true` | Show unknown globals as raw addresses | None |
| `ghidra.ropropagate` | bool | `true` | Propagate read-only memory as constants | None |
| `ghidra.verbose` | bool | `true` | Show verbose warning messages | None |

**Sources:** [src/core_ghidra.cpp:66-77]()

### SLEIGHHOME Configuration

The `ghidra.sleighhome` variable has special handling through the `SleighHomeConfig` callback, which reinitializes Ghidra's Sleigh architecture when changed. The `SetInitialSleighHome` function determines the initial value through a fallback chain:

1. User-set value (e.g., from `.rizinrc`)
2. `$SLEIGHHOME` environment variable
3. Compile-time default `RZ_GHIDRA_SLEIGHHOME_DEFAULT`
4. rz-pm installation path (`~/.local/share/rizin/rz-pm/git/ghidra`)

**Sources:** [src/core_ghidra.cpp:492-532](), [src/core_ghidra.cpp:66]()

### Configuration Application

Configuration values are applied at various stages of decompilation:

- **Print formatting**: `ApplyPrintCConfig` applies comment style, indentation, and line length settings to the `PrintC` formatter.
- **Architecture setup**: `RizinArchitecture` reads `maximplref`, `ropropagate`, and `rawptr` settings.
- **Language selection**: `ghidra.lang` overrides auto-detected Sleigh ID.

**Sources:** [src/core_ghidra.cpp:107-125](), [src/core_ghidra.cpp:132-141]()

## Thread Safety Mechanisms

The plugin implements comprehensive thread safety to handle concurrent decompilation requests and multiple Rizin core instances.

### DecompilerLock Class

```mermaid
graph TB
    subgraph "Thread 1"
        T1Call["Decompilation Call"]
        T1Lock["DecompilerLock lock"]
        T1Work["Decompile function"]
        T1Unlock["~DecompilerLock()"]
    end
    
    subgraph "Thread 2"
        T2Call["Decompilation Call"]
        T2Wait["try_lock fails<br/>rz_cons_sleep_begin()"]
        T2Block["Wait on mutex"]
        T2Lock["Acquire lock"]
        T2Work["Decompile function"]
    end
    
    Mutex["decompiler_mutex<br/>(recursive_mutex)"]
    
    T1Call --> T1Lock
    T1Lock -->|"lock()"| Mutex
    Mutex --> T1Work
    T1Work --> T1Unlock
    T1Unlock -->|"unlock()"| Mutex
    
    T2Call --> T2Wait
    T2Wait --> T2Block
    T2Block -->|"blocked"| Mutex
    Mutex -->|"released"| T2Lock
    T2Lock --> T2Work
```

**Sources:** [src/core_ghidra.cpp:81-101]()

### Thread Safety Implementation

The `DecompilerLock` class is a RAII wrapper around the global `decompiler_mutex`. Key features:

1. **Non-blocking Try-Lock**: First attempts `try_lock()` to avoid blocking if the mutex is available.

2. **Console Sleep Integration**: If the mutex is contended, calls `rz_cons_sleep_begin()` before blocking. This signals Rizin's console system that the thread is sleeping, preventing UI hangs.

3. **Recursive Mutex**: Uses `std::recursive_mutex` to allow the same thread to acquire the lock multiple times.

4. **Automatic Unlock**: The destructor ensures the mutex is always released, even if exceptions occur.

**Sources:** [src/core_ghidra.cpp:84-101]()

### Library Initialization Refcounting

The `lib_init_refcount` variable tracks how many plugin instances have initialized the Ghidra library:

- **Increment on init**: `rz_ghidra_lib_init` increments the counter and calls `startDecompilerLibrary` only when the counter goes from 0 to 1.
- **Decrement on cleanup**: `rz_ghidra_lib_fini` decrements the counter and calls `shutdownDecompilerLibrary` only when the counter reaches 0.

This ensures the Ghidra library is initialized exactly once across all plugin instances and properly cleaned up when the last instance is destroyed.

**Sources:** [src/core_ghidra.cpp:82](), [src/core_ghidra.cpp:670-685]()

## Decompilation Orchestration

The `Decompile` function is the central orchestrator that coordinates all stages of the decompilation pipeline.

### Decompilation Pipeline Flow

```mermaid
flowchart TD
    Entry["Decompile(core, addr, mode, ...)"]
    GetFunc["rz_analysis_get_fcn_in()<br/>Retrieve RzAnalysisFunction"]
    CheckFunc{Function exists?}
    
    CreateArch["Create RizinArchitecture<br/>- Load Sleigh ID<br/>- Configure settings"]
    InitArch["arch.init(store)"]
    
    FindFunc["symboltab->getGlobalScope()<br/>->findFunction()"]
    CheckGhidraFunc{Ghidra function?}
    
    SetupPrint["Configure PrintC formatter<br/>ApplyPrintCConfig()"]
    
    CheckX86{x86 architecture?}
    Fixup["PcodeFixupPreprocessor<br/>fixupSharedReturnJumpToRelocs()"]
    
    SleepBegin["arch.getCore()->sleepBegin()"]
    ActionReset["action->reset(*func)"]
    ActionPerform["action->perform(*func)"]
    SleepEnd["arch.getCore()->sleepEnd()"]
    
    CheckVerbose{Verbose mode?}
    ShowWarnings["func->warningHeader()<br/>for each warning"]
    
    CheckMode{Output mode?}
    
    ModeXML["mode == XML"]
    XMLEncode["func->encode(enc, ...)"]
    XMLWrap["Wrap in <result><function>"]
    
    ModeDefault["mode == DEFAULT/JSON/<br/>OFFSET/STATEMENTS"]
    DocFunc["arch.print->docFunction(func)"]
    ParseXML["ParseCodeXML(func, xml)"]
    CreateCode["Create RzAnnotatedCode"]
    
    ModeDebugXML["mode == DEBUG_XML"]
    EncodeArch["arch.encode(enc)"]
    
    Output["Return/Display output"]
    
    Error["throw LowlevelError"]
    
    Entry --> GetFunc
    GetFunc --> CheckFunc
    CheckFunc -->|No| Error
    CheckFunc -->|Yes| CreateArch
    
    CreateArch --> InitArch
    InitArch --> FindFunc
    FindFunc --> CheckGhidraFunc
    CheckGhidraFunc -->|No| Error
    CheckGhidraFunc -->|Yes| SetupPrint
    
    SetupPrint --> CheckX86
    CheckX86 -->|Yes| Fixup
    CheckX86 -->|No| SleepBegin
    Fixup --> SleepBegin
    
    SleepBegin --> ActionReset
    ActionReset --> ActionPerform
    ActionPerform --> SleepEnd
    SleepEnd --> CheckVerbose
    
    CheckVerbose -->|Yes| ShowWarnings
    CheckVerbose -->|No| CheckMode
    ShowWarnings --> CheckMode
    
    CheckMode --> ModeXML
    CheckMode --> ModeDefault
    CheckMode --> ModeDebugXML
    
    ModeXML --> XMLEncode
    XMLEncode --> XMLWrap
    XMLWrap --> Output
    
    ModeDefault --> DocFunc
    DocFunc --> ParseXML
    ParseXML --> CreateCode
    CreateCode --> Output
    
    ModeDebugXML --> EncodeArch
    EncodeArch --> Output
```

**Sources:** [src/core_ghidra.cpp:127-223]()

### Key Decompilation Steps

1. **Function Retrieval**: Uses `rz_analysis_get_fcn_in` to find the `RzAnalysisFunction` at the given address. Throws `LowlevelError` if no function exists.

2. **Architecture Creation**: Instantiates `RizinArchitecture` with the Rizin core and optional custom Sleigh ID from `ghidra.lang`. Configures decompiler settings from `ghidra.*` configuration variables.

3. **Architecture Initialization**: Calls `arch.init(store)` which initializes the Sleigh translator, type system, and symbol table. See [Symbol Management](#3.1) and [Type Conversion](#3.2).

4. **Function Lookup**: Queries the Ghidra symbol table for the function using `symboltab->getGlobalScope()->findFunction()`. This returns a `Funcdata` object populated by `RizinScope`.

5. **x86 Preprocessing**: For x86 architectures, applies `PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs` to handle shared return address locations and relocations.

6. **Sleep Management**: Calls `arch.getCore()->sleepBegin()` before decompilation to signal Rizin that a potentially long operation is starting. Ensures `sleepEnd()` is called even if exceptions occur.

7. **Action Execution**: Retrieves the current action pipeline with `arch.allacts.getCurrent()` and executes it via `action->reset()` and `action->perform()`. This is where Ghidra's actual decompilation occurs.

8. **Warning Collection**: If `ghidra.verbose` is enabled, collects warnings from `arch.getWarnings()` and adds them to the function via `func->warningHeader()`.

**Sources:** [src/core_ghidra.cpp:129-180]()

### Output Generation by Mode

The final stage branches based on `DecompileMode`:

- **XML**: Encodes function metadata with `func->encode()` and wraps output in `<result><function><code>` tags.

- **DEFAULT/JSON/OFFSET/STATEMENTS**: Calls `arch.print->docFunction()` to generate XML markup, then uses `ParseCodeXML` to convert it to `RzAnnotatedCode`. See [Code XML Parsing](#3.4).

- **DEBUG_XML**: Encodes the entire architecture state with `arch.encode()` for debugging purposes.

**Sources:** [src/core_ghidra.cpp:181-222]()

## Output Modes and Formatting

The plugin supports multiple output formats through the `DecompileMode` enum and corresponding command handlers.

### DecompileMode Enum

```mermaid
graph LR
    Enum["DecompileMode"]
    
    Enum --> DEFAULT["DEFAULT<br/>Standard C output"]
    Enum --> XML["XML<br/>Function + code XML"]
    Enum --> DEBUG_XML["DEBUG_XML<br/>Architecture dump"]
    Enum --> OFFSET["OFFSET<br/>With assembly offsets"]
    Enum --> STATEMENTS["STATEMENTS<br/>Rizin comment commands"]
    Enum --> JSON["JSON<br/>Annotated JSON"]
```

**Sources:** [src/core_ghidra.cpp:103]()

### Output Processing Flow

```mermaid
flowchart TD
    DecompileCmd["DecompileCmd(core, mode)"]
    Lock["DecompilerLock lock"]
    DecompileFunc["Decompile(core, addr, mode, out_stream, &code)"]
    
    CheckMode{mode?}
    
    ModeOffset["mode == OFFSET"]
    GetOffsets["rz_annotated_code_line_offsets(code)"]
    PrintOffset["rz_core_annotated_code_print(code, offsets)"]
    
    ModeDefault["mode == DEFAULT"]
    PrintDefault["rz_core_annotated_code_print(code, nullptr)"]
    
    ModeStatements["mode == STATEMENTS"]
    PrintStmt["rz_core_annotated_code_print_comment_cmds(code)"]
    
    ModeJSON["mode == JSON"]
    PrintJSON["rz_core_annotated_code_print_json(code)"]
    
    ModeXML["mode == XML/DEBUG_XML"]
    PrintRaw["rz_cons_printf(out_stream.str())"]
    
    Free["rz_annotated_code_free(code)"]
    
    ErrorCatch["catch(LowlevelError)"]
    ErrorHandle["Format and print error<br/>(JSON or plain text)"]
    
    DecompileCmd --> Lock
    Lock --> DecompileFunc
    DecompileFunc --> CheckMode
    
    CheckMode --> ModeOffset
    ModeOffset --> GetOffsets
    GetOffsets --> PrintOffset
    PrintOffset --> Free
    
    CheckMode --> ModeDefault
    ModeDefault --> PrintDefault
    PrintDefault --> Free
    
    CheckMode --> ModeStatements
    ModeStatements --> PrintStmt
    PrintStmt --> Free
    
    CheckMode --> ModeJSON
    ModeJSON --> PrintJSON
    PrintJSON --> Free
    
    CheckMode --> ModeXML
    ModeXML --> PrintRaw
    PrintRaw --> Free
    
    DecompileFunc -.exception.-> ErrorCatch
    ErrorCatch --> ErrorHandle
```

**Sources:** [src/core_ghidra.cpp:250-310]()

### Output Format Details

| Mode | Function | Output Type | Use Case |
|------|----------|------------|----------|
| `DEFAULT` | `rz_core_annotated_code_print` | Plain C code | Human-readable decompilation |
| `OFFSET` | `rz_core_annotated_code_print` with offsets | C code + assembly addresses | Correlating decompiled code with assembly |
| `STATEMENTS` | `rz_core_annotated_code_print_comment_cmds` | Rizin commands | Adding decompilation as comments |
| `JSON` | `rz_core_annotated_code_print_json` | JSON with annotations | Programmatic processing |
| `XML` | Direct stream output | Ghidra function XML | Detailed function metadata |
| `DEBUG_XML` | Direct stream output | Full architecture XML | Debugging decompiler state |

**Sources:** [src/core_ghidra.cpp:261-285]()

### Error Handling

All command handlers wrap decompilation in try-catch blocks (when `DEBUG_EXCEPTIONS` is not defined). Exceptions are caught and formatted appropriately:

- **JSON mode**: Errors are wrapped in a JSON structure with an `errors` array.
- **Other modes**: Errors are printed to stderr with the prefix "Ghidra Decompiler Error:".

**Sources:** [src/core_ghidra.cpp:254-309]()

## Integration Points

The Core Ghidra Plugin serves as the central integration point between Rizin and various Ghidra components.

### Component Dependencies

```mermaid
graph TB
    CorePlugin["core_ghidra.cpp"]
    
    CorePlugin --> RzCore["RzCore<br/>Rizin analysis state"]
    CorePlugin --> RzConfig["RzConfig<br/>Configuration system"]
    CorePlugin --> RzCmd["RzCmd<br/>Command system"]
    
    CorePlugin --> RizinArch["RizinArchitecture<br/>(src/RizinArchitecture.h)"]
    CorePlugin --> CodeXML["ParseCodeXML<br/>(src/CodeXMLParse.h)"]
    CorePlugin --> ArchMap["SleighIdFromCore<br/>(src/ArchMap.h)"]
    CorePlugin --> Fixup["PcodeFixupPreprocessor<br/>(src/PcodeFixupPreprocessor.h)"]
    
    RizinArch --> GhidraDecomp["ghidra::Funcdata<br/>ghidra::Action<br/>ghidra::PrintC"]
    RizinArch --> RizinScope["RizinScope<br/>(See page 3.1)"]
    RizinArch --> TypeFactory["RizinTypeFactory<br/>(See page 3.2)"]
    
    CodeXML --> RzAnnotated["RzAnnotatedCode<br/>Output structure"]
    
    ArchMap --> SleighArch["SleighArchitecture<br/>Language detection"]
```

**Sources:** [src/core_ghidra.cpp:7-23]()

### External API

The plugin exposes one public C API function for programmatic decompilation:

**Function**: `rz_ghidra_decompile_annotated_code`
- **Signature**: `RzAnnotatedCode *rz_ghidra_decompile_annotated_code(RzCore *core, ut64 addr)`
- **Purpose**: Decompile a function at the given address and return structured annotated code.
- **Thread Safety**: Protected by `DecompilerLock`.
- **Error Handling**: Returns an `RzAnnotatedCode` with error message on failure.
- **Usage**: Called by Cutter GUI plugin and other integrations.

**Sources:** [src/core_ghidra.cpp:225-248]()

### Utility Functions

The plugin provides several utility functions for language management:

- **`ListSleighLangs`**: Queries `SleighArchitecture` for available language descriptions and prints them sorted. Used by `pdgs` command.

- **`PrintAutoSleighLang`**: Calls `SleighIdFromCore` to detect the appropriate Sleigh ID for the current binary and prints it. Used by `pdgss` command.

- **`EnablePlugin`**: Automatically configures Rizin to use the ghidra asm and analysis plugins by setting `ghidra.lang`, `asm.cpu`, and `asm.arch`. Used by `pdga` command.

**Sources:** [src/core_ghidra.cpp:450-490]()

### Disassembly Integration

The `Disassemble` function provides direct Sleigh disassembly with pcode output:

1. Creates a `RizinArchitecture` instance with the current core state.
2. Instantiates `AssemblyRaw` and `PcodeRawOut` emitters for output.
3. Iterates through instructions using `trans->printAssembly()` and `trans->oneInstruction()`.
4. Handles `BadDataError` exceptions for invalid instructions.

This functionality is exposed through the `pdgsd` command and demonstrates Sleigh's instruction translation capabilities independent of full decompilation.

**Sources:** [src/core_ghidra.cpp:419-448](), [src/core_ghidra.cpp:314-417]()

---

# Page: Sleigh Assembly Plugin

# Sleigh Assembly Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/asm_ghidra.cpp](src/asm_ghidra.cpp)

</details>



## Purpose and Scope

The Sleigh Assembly Plugin (`asm_ghidra`) provides Sleigh-based disassembly for Rizin by integrating Ghidra's Sleigh processor specification engine. This plugin implements Rizin's `RzAsmPlugin` interface to translate raw bytes into human-readable assembly instructions using Sleigh's architecture-independent instruction semantics.

This document covers the plugin's registration, initialization, disassembly workflow, and Sleigh specification loading. For decompilation functionality, see [Core Ghidra Plugin](#2.1). For instruction semantic analysis and ESIL generation, see [Sleigh Analysis Plugin](#2.3). For details on Sleigh processor specifications, see [Processor Specifications](#5.3).

## Plugin Registration and Interface

The plugin registers itself with Rizin's plugin system through the `rz_asm_plugin_ghidra` structure, which defines the plugin's capabilities and entry points.

```mermaid
graph TB
    RzAsmPlugin["RzAsmPlugin<br/>rz_asm_plugin_ghidra"]
    PluginFields["Plugin Metadata:<br/>name='ghidra'<br/>arch='sleigh'<br/>bits=8|16|32|64"]
    InitFini["Lifecycle Functions:<br/>init()<br/>fini()"]
    Disassemble["disassemble()<br/>Main Entry Point"]
    SleighAsm["SleighAsm<br/>Global Instance 'sasm'"]
    
    RzAsmPlugin --> PluginFields
    RzAsmPlugin --> InitFini
    RzAsmPlugin --> Disassemble
    
    InitFini --> |"initializes"| SleighAsm
    Disassemble --> |"uses"| SleighAsm
    
    InitFini -.-> |"calls"| rz_ghidra_lib_init
    InitFini -.-> |"calls"| rz_ghidra_lib_fini
```

**Plugin Registration Structure**

The plugin is defined in [src/asm_ghidra.cpp:57-74]() with the following key attributes:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | "ghidra" | Plugin identifier |
| `arch` | "sleigh" | Architecture family name |
| `author` | "FXTi" | Plugin author |
| `desc` | "SLEIGH Disassembler from Ghidra" | Human-readable description |
| `license` | "LGPL3" | License type |
| `bits` | 8\|16\|32\|64 | Supported bit widths |
| `endian` | 0 | Both endianness supported |
| `disassemble` | `&disassemble` | Function pointer to disassembly routine |
| `assemble` | `nullptr` | No assembly support |

**Lifecycle Management**

The plugin lifecycle is managed through two functions defined in [src/asm_ghidra.cpp:42-55]():

- `init()` - Called when the plugin is loaded. Initializes the Ghidra library via `rz_ghidra_lib_init()`.
- `fini()` - Called when the plugin is unloaded. Cleans up resources via `rz_ghidra_lib_fini()` and frees the RzIO instance.

A global `SleighAsm` instance named `sasm` is declared at [src/asm_ghidra.cpp:11]() and shared across all disassembly operations.

Sources: [src/asm_ghidra.cpp:1-86]()

## Core Components

The plugin consists of two primary classes: `SleighAsm`, which orchestrates Sleigh-based disassembly, and `AsmLoadImage`, which provides byte access to the Sleigh engine.

```mermaid
graph TB
    subgraph "SleighAsm Class"
        SleighAsmClass["SleighAsm"]
        Translator["Sleigh trans<br/>Instruction Translator"]
        LoaderField["AsmLoadImage loader<br/>Byte Provider"]
        ContextField["ContextInternal context<br/>Context Registers"]
        DocStorage["DocumentStorage docstorage<br/>XML Specs"]
        RegMapping["reg_mapping<br/>map&lt;string, string&gt;"]
    end
    
    subgraph "AsmLoadImage Class"
        LoadImage["AsmLoadImage<br/>extends LoadImage"]
        BufField["unique_ptr&lt;RzBuf&gt; buf<br/>Sparse Buffer"]
        LoadFillMethod["loadFill()<br/>Read Bytes"]
        ResetBufferMethod["resetBuffer()<br/>Update Buffer"]
    end
    
    SleighAsmClass --> LoaderField
    SleighAsmClass --> Translator
    SleighAsmClass --> ContextField
    SleighAsmClass --> DocStorage
    SleighAsmClass --> RegMapping
    
    LoaderField --> LoadImage
    LoadImage --> BufField
    LoadImage --> LoadFillMethod
    LoadImage --> ResetBufferMethod
```

**SleighAsm Class**

The `SleighAsm` class is defined in [src/SleighAsm.h]() and implemented in [src/SleighAsm.cpp](). It manages:

- **Sleigh Translator** (`trans`): Core Sleigh instruction translation engine
- **AsmLoadImage** (`loader`): Provides byte access to instructions
- **ContextInternal** (`context`): Manages processor context registers
- **DocumentStorage** (`docstorage`): Stores parsed XML specification files
- **Register Mapping** (`reg_mapping`): Maps Sleigh register names to lowercase Rizin equivalents
- **Specification Paths** (`specpaths`): File manager for locating Sleigh files
- **Language Description** (`description`): List of available processor languages
- **Sleigh ID** (`sleigh_id`): Currently active architecture identifier

**AsmLoadImage Class**

The `AsmLoadImage` class is defined in [src/SleighAsm.cpp:10-24]() and extends Ghidra's `LoadImage` base class to provide byte access:

- **Sparse Buffer** (`buf`): A `unique_ptr<RzBuf>` using `rz_buf_new_sparse()` for memory-efficient byte storage
- **loadFill()**: Implements Ghidra's `LoadImage::loadFill()` to read bytes from the buffer at a given address
- **resetBuffer()**: Clears and repopulates the buffer with new instruction bytes

The sparse buffer design allows efficient handling of discontiguous memory regions without allocating unnecessary space.

Sources: [src/SleighAsm.cpp:10-24](), [src/SleighAsm.h]()

## Disassembly Entry Point

The disassembly process begins with the `disassemble()` function, which serves as the bridge between Rizin's assembly interface and the Sleigh engine.

```mermaid
flowchart TD
    Entry["disassemble(RzAsm *a, RzAsmOp *op,<br/>const ut8 *buf, int len)"]
    CheckCPU{"a->cpu != NULL?"}
    TryBlock["try block"]
    SleighInit["sasm.init(a->cpu, a->bits,<br/>a->big_endian, config)"]
    SleighDisasm["sasm.disassemble(op, a->pc,<br/>buf, len)"]
    CatchBlock["catch(LowlevelError)"]
    SetError["rz_strbuf_set(op->buf_asm,<br/>error message)"]
    SetSize["op->size = return_value"]
    Return["return size"]
    
    Entry --> CheckCPU
    CheckCPU -->|"No"| SetSize
    CheckCPU -->|"Yes"| TryBlock
    TryBlock --> SleighInit
    SleighInit --> SleighDisasm
    SleighDisasm --> SetSize
    TryBlock --> CatchBlock
    CatchBlock --> SetError
    SetError --> SetSize
    SetSize --> Return
    
    style SleighInit fill:#f9f9f9
    style SleighDisasm fill:#f9f9f9
```

**Function Signature and Implementation**

The `disassemble()` function is implemented in [src/asm_ghidra.cpp:16-40]():

```
Parameters:
- RzAsm *a: Rizin assembly context with CPU, bits, endianness, and PC
- RzAsmOp *op: Output structure for disassembled instruction
- const ut8 *buf: Input byte buffer
- int len: Length of input buffer

Returns:
- int: Instruction length in bytes (or alignment size on error)
```

**Error Handling**

The function employs conditional exception handling via the `DEBUG_EXCEPTIONS` macro:

1. **Production Mode** (default): Wraps Sleigh calls in `try-catch` blocks to handle `LowlevelError` exceptions. On error, sets `op->buf_asm` to the error message and returns 1.

2. **Debug Mode** (`DEBUG_EXCEPTIONS` defined): Disables exception handling to allow debugging tools to catch exceptions at their source.

The error handling is defined in [src/asm_ghidra.cpp:23-36]().

**Configuration Retrieval**

The function obtains Rizin's configuration through `SleighAsm::getConfig()`, which extracts the `RzCore` pointer from the `RzAsm` structure via the `num->userptr` chain, as shown in [src/SleighAsm.cpp:429-435]().

Sources: [src/asm_ghidra.cpp:16-40](), [src/SleighAsm.cpp:429-435]()

## Sleigh Initialization and Configuration

The `SleighAsm::init()` method configures the Sleigh engine for the target architecture, including specification file loading and translator initialization.

```mermaid
flowchart TD
    Init["SleighAsm::init(cpu, bits,<br/>bigendian, cfg)"]
    CheckDesc{"description.empty()?"}
    ScanSleigh["scanSleigh(getSleighHome(cfg))"]
    CollectSpec["collectSpecfiles()"]
    GetNewID["SleighIdFromSleighAsmConfig()<br/>Compute sleigh_id"]
    CheckSame{"new_sleigh_id == sleigh_id?"}
    InitInner["initInner(new_sleigh_id)"]
    Done["return"]
    
    Init --> CheckDesc
    CheckDesc -->|"Yes (first time)"| ScanSleigh
    ScanSleigh --> CollectSpec
    CollectSpec --> GetNewID
    CheckDesc -->|"No"| GetNewID
    GetNewID --> CheckSame
    CheckSame -->|"Same architecture"| Done
    CheckSame -->|"Different architecture"| InitInner
    InitInner --> Done
    
    style ScanSleigh fill:#f9f9f9
    style CollectSpec fill:#f9f9f9
    style InitInner fill:#f9f9f9
```

**Initialization Stages**

The `init()` method in [src/SleighAsm.cpp:26-41]() performs lazy initialization in two stages:

1. **One-time Initialization** (if `description` is empty):
   - Scans for Sleigh specification files via `scanSleigh()`
   - Collects all `.ldefs` files via `collectSpecfiles()`

2. **Per-Architecture Initialization** (if architecture changes):
   - Computes the Sleigh ID from CPU, bits, and endianness
   - Calls `initInner()` to reinitialize the Sleigh translator

**Sleigh Home Path Resolution**

The `getSleighHome()` function in [src/SleighAsm.cpp:445-487]() resolves the Sleigh specification directory using the following priority:

| Priority | Source | Configuration Method |
|----------|--------|---------------------|
| 1 | `ghidra.sleighhome` config variable | User-set via `.rizinrc` or `e` command |
| 2 | `SLEIGHHOME` environment variable | System environment |
| 3 | `RZ_GHIDRA_SLEIGHHOME_DEFAULT` | Compile-time default |
| 4 | `~/.local/share/rizin/rz-pm/git/ghidra` | Package manager installation |

If no valid directory is found, the function throws a `LowlevelError`.

**Inner Initialization**

The `initInner()` method in [src/SleighAsm.cpp:43-59]() performs the complete Sleigh setup:

```mermaid
flowchart LR
    A["Clear docstorage"]
    B["resolveArch()<br/>Find language index"]
    C["buildSpecfile()<br/>Load XML specs"]
    D["Reset context"]
    E["trans.initialize()<br/>Initialize translator"]
    F["parseProcConfig()<br/>Parse processor spec"]
    G["parseCompConfig()<br/>Parse compiler spec"]
    H["Get alignment"]
    I["trans.clearCache()"]
    J["initRegMapping()<br/>Build register map"]
    K["Store sleigh_id"]
    
    A --> B --> C --> D --> E
    E --> F --> G --> H --> I --> J --> K
```

This pipeline loads specification files, initializes the Sleigh translator, parses processor and compiler configurations, and builds the register name mapping.

Sources: [src/SleighAsm.cpp:26-59](), [src/SleighAsm.cpp:445-487]()

## Sleigh Specification Loading

The plugin loads Sleigh processor specifications through a hierarchical file scanning and XML parsing system.

```mermaid
graph TB
    subgraph "Directory Scanning"
        ScanSleigh["scanSleigh(rootpath)"]
        FindGhidra["Find 'Ghidra' directories<br/>(2 levels deep)"]
        FindProc["Find 'Processors' or 'contrib'<br/>(under Ghidra/)"]
        FindData["Find 'data' directories"]
        FindLang["Find 'languages' directories"]
        BuildPath["Build specpaths"]
    end
    
    subgraph "Specification Collection"
        CollectSpec["collectSpecfiles()"]
        MatchLdefs["Match *.ldefs files"]
        LoadDesc["loadLanguageDescription()<br/>Parse each .ldefs"]
        PopulateDesc["Populate 'description' vector"]
    end
    
    subgraph "Architecture Resolution"
        ResolveArch["resolveArch(sleigh_id)"]
        FindIndex["Find matching language<br/>in 'description'"]
        CheckDeprecated["Check isDeprecated()"]
        SetIndex["Set languageindex"]
    end
    
    subgraph "Spec File Building"
        BuildSpec["buildSpecfile(docstorage)"]
        LoadProc["Load processor spec (.pspec)"]
        LoadComp["Load compiler spec (.cspec)"]
        LoadSla["Load Sleigh spec (.sla)"]
        RegisterTags["Register XML tags in docstorage"]
    end
    
    ScanSleigh --> FindGhidra --> FindProc --> FindData
    FindData --> FindLang --> BuildPath
    
    BuildPath --> CollectSpec
    CollectSpec --> MatchLdefs --> LoadDesc --> PopulateDesc
    
    PopulateDesc --> ResolveArch
    ResolveArch --> FindIndex --> CheckDeprecated --> SetIndex
    
    SetIndex --> BuildSpec
    BuildSpec --> LoadProc --> LoadComp --> LoadSla --> RegisterTags
```

**Specification File Hierarchy**

Sleigh specifications are organized in a nested directory structure:

```
<sleighhome>/
├── Ghidra/
│   └── Processors/ or contrib/
│       └── <processor_family>/
│           └── data/
│               └── languages/
│                   ├── <processor>.ldefs    (Language definitions)
│                   ├── <processor>.pspec    (Processor spec)
│                   ├── <compiler>.cspec     (Compiler spec)
│                   └── <processor>.sla      (Compiled Sleigh)
```

**scanSleigh() Implementation**

The `scanSleigh()` function in [src/SleighAsm.cpp:329-372]() recursively scans directories:

1. Searches for "Ghidra" directories up to 2 levels deep
2. Under each Ghidra directory, finds "Processors" or "contrib"
3. Lists processor family subdirectories
4. Finds "data" directories under each family
5. Finds "languages" directories under each data directory
6. Adds all language directories to `specpaths`
7. Fallback: If no standard structure found, uses rootpath directly

**collectSpecfiles() Implementation**

The `collectSpecfiles()` function in [src/SleighAsm.cpp:417-427]() collects language definitions:

1. Uses `specpaths.matchList()` to find all `.ldefs` files
2. Calls `loadLanguageDescription()` for each `.ldefs` file
3. Populates the `description` vector with `LanguageDescription` objects

**Language Definition Parsing**

The `loadLanguageDescription()` function in [src/SleighAsm.cpp:378-411]() parses `.ldefs` XML files:

- Opens and ingests the XML file using `XmlDecode`
- Parses the `<language_definitions>` root element
- Decodes each `<language>` element into a `LanguageDescription` object
- Appends to the `description` vector

**Architecture Resolution**

The `resolveArch()` function in [src/SleighAsm.cpp:305-323]() finds the language index:

1. Extracts the base ID (before final colon) from the sleigh_id
2. Iterates through `description` vector to find matching ID
3. Checks if the language is deprecated
4. Sets `languageindex` to the matching entry
5. Throws `LowlevelError` if no match found

**Specification File Building**

The `buildSpecfile()` function in [src/SleighAsm.cpp:225-298]() loads three specification files:

1. **Processor Spec** (`.pspec`): Hardware-specific information (register names, context data)
2. **Compiler Spec** (`.cspec`): Calling convention, stack pointer, parameter registers
3. **Sleigh Spec** (`.sla`): Compiled instruction semantics

Each file is:
- Located via `specpaths.findFile()`
- Opened and parsed via `store.openDocument()`
- Registered in the DocumentStorage via `store.registerTag()`

Error handling wraps each load operation in try-catch blocks, converting `DecoderError` and `LowlevelError` exceptions into descriptive `SleighError` messages.

Sources: [src/SleighAsm.cpp:225-427]()

## Processor and Compiler Configuration

After loading specification files, the plugin parses processor and compiler configurations to extract register information and calling conventions.

**Processor Configuration Parsing**

The `parseProcConfig()` function in [src/SleighAsm.cpp:185-219]() extracts processor-specific data from the `.pspec` file:

```mermaid
graph LR
    Start["parseProcConfig(docstorage)"]
    GetTag["Get 'processor_spec' tag"]
    OpenElem["decoder.openElement()"]
    PeekLoop["Loop: decoder.peekElement()"]
    
    ParsePC["Parse PROGRAMCOUNTER<br/>Store in pc_name"]
    ParseCtx["Parse CONTEXT_DATA<br/>context.decodeFromSpec()"]
    ParseReg["Parse REGISTER_DATA<br/>parseRegisterData()"]
    Skip["Skip other elements"]
    
    CloseElem["decoder.closeElement()"]
    
    Start --> GetTag --> OpenElem --> PeekLoop
    PeekLoop --> ParsePC
    PeekLoop --> ParseCtx
    PeekLoop --> ParseReg
    PeekLoop --> Skip
    PeekLoop --> CloseElem
```

The function processes three key XML elements:

| Element | Description | Storage |
|---------|-------------|---------|
| `PROGRAMCOUNTER` | Program counter register name | `pc_name` field |
| `CONTEXT_DATA` | Context register initialization | `context` object |
| `REGISTER_DATA` | Register metadata (groups, aliases) | Parsed but not stored (reserved for future use) |

The `parseRegisterData()` helper in [src/SleighAsm.cpp:141-177]() extracts register attributes (group, hidden, unused, rename) but currently only collects them into a map without further processing.

**Compiler Configuration Parsing**

The `parseCompConfig()` function in [src/SleighAsm.cpp:122-139]() extracts calling convention data from the `.cspec` file:

```mermaid
graph LR
    Start["parseCompConfig(docstorage)"]
    GetTag["Get 'compiler_spec' tag"]
    Loop["Loop through children"]
    
    ParseSP["Parse 'stackpointer'<br/>Store in sp_name"]
    ParseProto["Parse 'default_proto'<br/>Call parseDefaultProto()"]
    
    ExtractArgs["Extract input registers<br/>Store in arg_names"]
    ExtractRets["Extract output registers<br/>Store in ret_names"]
    
    Start --> GetTag --> Loop
    Loop --> ParseSP
    Loop --> ParseProto
    ParseProto --> ExtractArgs
    ParseProto --> ExtractRets
```

The function extracts:

- **Stack Pointer** (`sp_name`): Register name from `<stackpointer>` element
- **Function Prototype** (`arg_names`, `ret_names`): Parameter and return registers from `<default_proto>` element

The `parseDefaultProto()` function in [src/SleighAsm.cpp:107-120]() delegates to `parseProto()` in [src/SleighAsm.cpp:61-105](), which:

1. Parses `<prototype>` element
2. Iterates through `<input>` and `<output>` children
3. Extracts `<pentry>` elements containing `<register>` subelements
4. Filters out floating-point registers (metatype="float")
5. Collects register names into `arg_names` or `ret_names` vectors

Sources: [src/SleighAsm.cpp:61-219]()

## Disassembly Execution

The actual disassembly operation is performed by `SleighAsm::disassemble()`, which translates raw bytes into assembly mnemonics.

```mermaid
flowchart TD
    Entry["SleighAsm::disassemble(op, offset,<br/>buf, size)"]
    ResetBuf["resetBuffer(offset, buf, size)<br/>Update AsmLoadImage"]
    CreateAssem["Create AssemblySlg instance"]
    CreateAddr["Create Address object"]
    TryBlock["try block"]
    PrintAsm["trans.printAssembly(assem, addr)<br/>Sleigh disassembly"]
    SetOutput["rz_strbuf_set(op->buf_asm,<br/>assem.str)"]
    CatchBad["catch(BadDataError)"]
    CatchUnimp["catch(UnimplError)"]
    SetInvalid["Set op->buf_asm = 'invalid'<br/>length = alignment"]
    ReturnLen["return length"]
    
    Entry --> ResetBuf --> CreateAssem --> CreateAddr
    CreateAddr --> TryBlock --> PrintAsm --> SetOutput --> ReturnLen
    TryBlock --> CatchBad --> SetInvalid --> ReturnLen
    TryBlock --> CatchUnimp --> SetInvalid --> ReturnLen
    
    style PrintAsm fill:#f9f9f9
    style ResetBuf fill:#f9f9f9
```

**Buffer Management**

Before disassembly, the `resetBuffer()` method in [src/SleighAsm.cpp:669-682]() updates the instruction bytes:

1. Calls `loader.resetBuffer()` to update the `AsmLoadImage` buffer
2. Invalidates the Sleigh translator's parser cache if bytes have changed
3. Compares cached bytes against new bytes to detect modifications
4. Sets parser state to uninitialized if changes detected

This ensures the Sleigh engine always operates on current instruction bytes.

**Assembly Output Generation**

The `trans.printAssembly()` method invokes the Sleigh translator, which calls back to `AssemblySlg::dump()` defined in [src/SleighAsm.cpp:615-634]():

```mermaid
flowchart LR
    Dump["AssemblySlg::dump(addr, mnem, body)"]
    ParseBody["Parse body string<br/>character by character"]
    CheckAlnum{"Character<br/>alphanumeric?"}
    BuildToken["Build token"]
    CheckMapping{"Token in<br/>reg_mapping?"}
    UseMapped["Use mapped name"]
    UseOriginal["Use original"]
    BuildResult["Concatenate to result"]
    Format["Format: mnem + result"]
    Store["Store in str field"]
    
    Dump --> ParseBody --> CheckAlnum
    CheckAlnum -->|"No"| BuildResult
    CheckAlnum -->|"Yes"| BuildToken --> CheckMapping
    CheckMapping -->|"Yes"| UseMapped --> BuildResult
    CheckMapping -->|"No"| UseOriginal --> BuildResult
    BuildResult --> ParseBody
    ParseBody --> Format --> Store
```

The `dump()` method:

1. Parses the instruction body string token by token
2. For each alphanumeric token, checks if it's a register name in `reg_mapping`
3. Replaces register names with lowercase Rizin equivalents
4. Preserves non-alphanumeric characters (operators, separators)
5. Formats the final string as `"<mnemonic> <operands>"`
6. Stores the result in the `str` field (later copied to `op->buf_asm`)

**Exception Handling**

The disassembly operation catches two exception types:

- **BadDataError**: Invalid or corrupted instruction bytes
- **UnimplError**: Unimplemented instruction encoding

Both exceptions result in:
- Setting `op->buf_asm` to "invalid"
- Returning the alignment size (typically 1 or 2 bytes)
- Allowing disassembly to continue at the next instruction

Sources: [src/SleighAsm.cpp:489-634](), [src/SleighAsm.cpp:669-682]()

## Register Mapping System

The plugin maintains a mapping between Sleigh register names (typically uppercase) and Rizin register names (lowercase) to ensure consistent naming across the Rizin ecosystem.

```mermaid
graph TB
    subgraph "Register Collection"
        GetRegs["trans.getAllRegisters(reglist)"]
        RegList["map&lt;VarnodeData, string&gt;<br/>Sleigh register list"]
    end
    
    subgraph "Name Normalization"
        InitRegMap["initRegMapping()"]
        LoopRegs["Loop through reglist"]
        ToLower["Convert name to lowercase"]
        CheckDup{"Duplicate name?"}
        AppendSuffix["Append '_dup' suffix"]
        InsertMap["Insert into reg_mapping"]
    end
    
    subgraph "Usage"
        AssemblyDump["AssemblySlg::dump()"]
        TokenParse["Parse instruction tokens"]
        Lookup["Lookup in reg_mapping"]
        ReplaceReg["Replace with Rizin name"]
    end
    
    GetRegs --> RegList --> InitRegMap
    InitRegMap --> LoopRegs --> ToLower --> CheckDup
    CheckDup -->|"Yes"| AppendSuffix --> InsertMap
    CheckDup -->|"No"| InsertMap
    InsertMap --> LoopRegs
    
    InsertMap -.-> AssemblyDump
    AssemblyDump --> TokenParse --> Lookup --> ReplaceReg
```

**Mapping Generation**

The `initRegMapping()` function in [src/SleighAsm.cpp:544-561]() builds the register name map:

1. Clears the existing `reg_mapping` map
2. Calls `trans.getAllRegisters()` to get all Sleigh register names
3. For each register:
   - Converts the name to lowercase using `std::tolower()`
   - Checks for duplicates in a temporary set
   - Appends "_dup" suffix if the lowercase name already exists
   - Inserts the mapping into `reg_mapping`

The duplicate detection is necessary because some architectures have registers with names that differ only in case (e.g., "R0" and "r0" might both exist in the Sleigh specification).

**Register Profile Generation**

The `getRegs()` function in [src/SleighAsm.cpp:563-587]() generates a list of Rizin register definitions:

1. Calls `trans.getAllRegisters()` to get VarnodeData structures
2. Computes Rizin register offsets by packing registers sequentially
3. Handles gaps in Sleigh's register offset space by tracking `sleigh_offset` and `sleigh_last`
4. Returns a vector of `RizinReg` structures containing:
   - Register name (original Sleigh name)
   - Register size in bytes
   - Offset in Rizin's register file

The offset computation logic in [src/SleighAsm.cpp:574-584]() assumes:
- Registers in Sleigh's address space may have gaps
- Rizin expects a contiguous register file
- Registers are processed in order of their Sleigh offset
- When a gap is detected (`sleigh_last <= p->first.offset`), the Rizin offset advances

Sources: [src/SleighAsm.cpp:544-587]()

## Pcode Generation Support

In addition to disassembly, the plugin provides pcode generation capabilities for use by the analysis plugin.

```mermaid
graph TB
    subgraph "Pcode Generation Entry"
        GenOpcode["genOpcode(PcodeSlg &pcode_slg,<br/>Address &addr, buf, size)"]
        ResetBuf2["resetBuffer(addr.getOffset(),<br/>buf, size)"]
        OneInst["trans.oneInstruction(pcode_slg, addr)"]
    end
    
    subgraph "PcodeSlg Callback"
        PcodeSlg["PcodeSlg class<br/>(in analysis plugin)"]
        ParseVardata["parse_vardata(VarnodeData)"]
        DumpOp["dump(Address, OpCode, VarnodeData)"]
    end
    
    subgraph "Varnode Parsing"
        CheckSpace{"AddrSpace type?"}
        RegSpace["'register' or 'mem'<br/>PcodeOperand::REGISTER"]
        RamSpace["'ram' or 'DATA' or 'code'<br/>PcodeOperand::RAM"]
        ConstSpace["'const'<br/>PcodeOperand::CONST"]
        UniqSpace["'unique'<br/>PcodeOperand::UNIQUE"]
    end
    
    GenOpcode --> ResetBuf2 --> OneInst
    OneInst --> PcodeSlg
    PcodeSlg --> DumpOp
    DumpOp --> ParseVardata
    ParseVardata --> CheckSpace
    CheckSpace --> RegSpace
    CheckSpace --> RamSpace
    CheckSpace --> ConstSpace
    CheckSpace --> UniqSpace
```

**genOpcode() Function**

The `genOpcode()` method in [src/SleighAsm.cpp:523-542]() generates pcode operations:

1. Updates the instruction buffer via `resetBuffer()`
2. Calls `trans.oneInstruction()` with a `PcodeSlg` callback object
3. Returns the instruction length or -1 on error
4. Catches `BadDataError` and `UnimplError` exceptions

This function is called by the analysis plugin to obtain pcode operations for semantic analysis.

**Varnode Data Parsing**

The `parse_vardata()` helper in [src/SleighAsm.cpp:636-667]() converts Ghidra's `VarnodeData` structures into `PcodeOperand` objects:

| Address Space | PcodeOperand Type | Description |
|---------------|-------------------|-------------|
| "register" or "mem" | `REGISTER` | Processor register |
| "ram", "DATA", or "code" | `RAM` | Memory address |
| "const" | `CONST` | Immediate constant |
| "unique" | `UNIQUE` | Temporary variable |

For register operands, the function:
- Looks up the register name via `space->getTrans()->getRegisterName()`
- Uses the lowercase name from `reg_mapping`
- Stores the register name, size, and type

**Pcode Operand Output**

The `operator<<` overload in [src/SleighAsm.cpp:589-601]() formats pcode operands for display:

- **REGISTER**: Prints the register name directly
- **UNIQUE**: Prints `unique(offset, size)`
- **RAM**: Prints the memory offset
- **CONST**: Prints the numeric value

The `operator<<` for `Pcodeop` in [src/SleighAsm.cpp:603-613]() formats complete pcode operations as:
```
<output> = <opname> <input0> <input1>
```

Sources: [src/SleighAsm.cpp:523-667]()

## Configuration Interface

The plugin integrates with Rizin's configuration system through the `SleighAsm::getConfig()` methods.

**Configuration Retrieval Methods**

Two overloaded methods retrieve the `RzConfig` object:

```mermaid
graph LR
    FromAsm["getConfig(RzAsm *a)"]
    FromAnal["getConfig(RzAnalysis *a)"]
    
    AsmChain["a->num->userptr<br/>(RzCore)"]
    AnalChain["a->coreb.core<br/>(RzCore)"]
    
    GetCoreConfig["core->config<br/>(RzConfig)"]
    
    FromAsm --> AsmChain --> GetCoreConfig
    FromAnal --> AnalChain --> GetCoreConfig
```

The method for `RzAsm` in [src/SleighAsm.cpp:429-435]():
1. Navigates from `RzAsm` to `RzCore` via `a->num->userptr`
2. Returns `core->config` if core is valid
3. Returns `nullptr` if no core is available

The method for `RzAnalysis` in [src/SleighAsm.cpp:437-443]():
1. Navigates from `RzAnalysis` to `RzCore` via `a->coreb.core`
2. Returns `core->config` if core is valid
3. Returns `nullptr` if no core is available

These methods enable access to configuration variables (especially `ghidra.sleighhome`) from both the assembly and analysis plugin contexts.

**Configuration Variable Usage**

The primary configuration variable used by the assembly plugin is:

| Variable | Purpose | Default Sources |
|----------|---------|-----------------|
| `ghidra.sleighhome` | Path to Sleigh specification directory | `.rizinrc`, `SLEIGHHOME` env, compile-time default, package manager path |

This variable is read by `getSleighHome()` during initialization to locate processor specification files.

Sources: [src/SleighAsm.cpp:429-487]()

---

## Summary

The Sleigh Assembly Plugin provides architecture-independent disassembly for Rizin by integrating Ghidra's Sleigh processor specification engine. Key components include:

- **Plugin Interface**: Implements `RzAsmPlugin` with lifecycle management and disassembly entry point
- **SleighAsm Class**: Orchestrates Sleigh initialization, specification loading, and disassembly
- **AsmLoadImage Class**: Provides byte access through sparse buffers
- **Specification Loading**: Hierarchical directory scanning and XML parsing of `.ldefs`, `.pspec`, `.cspec`, and `.sla` files
- **Configuration Parsing**: Extracts processor registers, calling conventions, and context data
- **Register Mapping**: Normalizes Sleigh register names to lowercase Rizin equivalents
- **Disassembly Execution**: Translates bytes to assembly with error handling
- **Pcode Generation**: Supports semantic analysis through pcode operation extraction

The plugin maintains a global `SleighAsm` instance that lazily initializes on first use and reconfigures when the target architecture changes, providing efficient multi-architecture disassembly support.

---

# Page: Sleigh Analysis Plugin

# Sleigh Analysis Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis_ghidra.cpp](src/analysis_ghidra.cpp)

</details>



## Purpose and Scope

The Sleigh Analysis Plugin (`analysis_ghidra`) implements Rizin's analysis interface using Ghidra's Sleigh processor specification language. This plugin performs instruction-level semantic analysis by converting Sleigh pcode operations into Rizin analysis structures and ESIL (Evaluable Strings Intermediate Language) for emulation support.

For information about Sleigh-based disassembly, see [Sleigh Assembly Plugin](#2.2). For details on the decompilation features, see [Core Ghidra Plugin](#2.1).

**Sources:** [src/analysis_ghidra.cpp:1-3318]()

---

## Plugin Architecture

The analysis plugin integrates with Rizin's analysis framework through the `RzAnalysisPlugin` structure, providing four main capabilities:

| Capability | Function | Purpose |
|------------|----------|---------|
| Architecture Info | `archinfo()` | Returns alignment and architecture properties |
| Instruction Analysis | `sleigh_op()` | Analyzes individual instructions and populates `RzAnalysisOp` |
| Register Profile | `get_reg_profile()` | Generates register definitions for Rizin |
| ESIL Support | `esil_sleigh_init()`/`esil_sleigh_fini()` | Initializes custom ESIL operations |

```mermaid
graph TB
    subgraph "Rizin Analysis Interface"
        RzAnalysis["RzAnalysis"]
        RzAnalysisOp["RzAnalysisOp<br/>Instruction Semantics"]
        RzAnalysisEsil["RzAnalysisEsil<br/>Emulation Engine"]
        RzReg["RzReg<br/>Register Database"]
    end
    
    subgraph "analysis_ghidra Plugin"
        PluginStruct["rz_analysis_plugin_ghidra<br/>(RzAnalysisPlugin)"]
        ArchInfo["archinfo()<br/>Architecture Queries"]
        SleighOp["sleigh_op()<br/>Instruction Analysis"]
        RegProfile["get_reg_profile()<br/>Register Definitions"]
        EsilInit["esil_sleigh_init()<br/>ESIL Setup"]
    end
    
    subgraph "Sleigh Components"
        SAnalysis["SleighAsm sanalysis<br/>(Global Instance)"]
        PcodeSlg["PcodeSlg<br/>Pcode Generator"]
        AssemblySlg["AssemblySlg<br/>Assembly Printer"]
        SleighInstruction["SleighInstruction<br/>Flow Analysis"]
    end
    
    RzAnalysis -->|"Query"| ArchInfo
    RzAnalysis -->|"Analyze Instruction"| SleighOp
    RzAnalysis -->|"Request Profile"| RegProfile
    RzAnalysisEsil -->|"Initialize"| EsilInit
    
    PluginStruct --> ArchInfo
    PluginStruct --> SleighOp
    PluginStruct --> RegProfile
    PluginStruct --> EsilInit
    
    SleighOp --> SAnalysis
    SleighOp --> PcodeSlg
    SleighOp --> AssemblySlg
    SleighOp --> SleighInstruction
    
    RegProfile --> SAnalysis
    ArchInfo --> SAnalysis
    
    SleighOp -->|"Populates"| RzAnalysisOp
    RegProfile -->|"Populates"| RzReg
```

**Analysis Plugin Structure**

The plugin is registered via `rz_analysis_plugin_ghidra` with the following key fields:

- `name`: "ghidra"
- `arch`: "sleigh" 
- `esil`: true (supports emulation)
- `op`: `sleigh_op` (main analysis callback)
- `get_reg_profile`: `get_reg_profile` (register profile generation)
- `archinfo`: `archinfo` (architecture information)
- `esil_init`/`esil_fini`: ESIL initialization/cleanup

**Sources:** [src/analysis_ghidra.cpp:3284-3306](), [src/analysis_ghidra.cpp:18](), [src/analysis_ghidra.cpp:20-45]()

---

## Instruction Analysis Pipeline

The `sleigh_op()` function is the main entry point for instruction analysis. It processes a single instruction at a given address and populates an `RzAnalysisOp` structure with semantic information.

```mermaid
flowchart TD
    Start["sleigh_op(analysis, op, addr, data, len, mask)"]
    Init["sanalysis.init()<br/>Initialize Sleigh"]
    GenPcode["pcode_slg.genOpcode()<br/>Generate Pcode"]
    PrintAsm["trans.printAssembly()<br/>Get Assembly String"]
    CheckEmpty{"pcode_slg.pcodes.empty()?"}
    NOP["Set op->type = NOP"]
    GetInstruction["trans.getInstruction()<br/>Get SleighInstruction"]
    GetFlow["ins.getFlowType()<br/>Analyze Control Flow"]
    CheckFlow{"Flow Type?"}
    
    ClassifyFlow["Classify Flow Type:<br/>RET, CALL, JMP, etc."]
    AnalyzeType["analysis_type()<br/>Classify Data Operations"]
    
    CheckMask{"mask & ESIL?"}
    GenEsil["sleigh_esil()<br/>Generate ESIL"]
    Return["Return op->size"]
    
    Start --> Init
    Init --> GenPcode
    GenPcode --> PrintAsm
    PrintAsm --> CheckEmpty
    CheckEmpty -->|Yes| NOP
    CheckEmpty -->|No| GetInstruction
    NOP --> Return
    GetInstruction --> GetFlow
    GetFlow --> CheckFlow
    CheckFlow -->|"FALL_THROUGH"| AnalyzeType
    CheckFlow -->|"Other"| ClassifyFlow
    ClassifyFlow --> CheckMask
    AnalyzeType --> CheckMask
    CheckMask -->|Yes| GenEsil
    CheckMask -->|No| Return
    GenEsil --> Return
```

**Analysis Pipeline Steps**

1. **Initialize Sleigh**: Call `sanalysis.init()` with CPU, bits, and endianness from `RzAnalysis`
2. **Generate Pcode**: Call `sanalysis.genOpcode()` to produce pcode operations from instruction bytes
3. **Get Assembly**: Call `trans.printAssembly()` to get disassembly string
4. **Handle NOP**: If no pcode generated, classify as `RZ_ANALYSIS_OP_TYPE_NOP`
5. **Analyze Flow**: Get `SleighInstruction` and examine flow type for control flow instructions
6. **Classify Type**: For non-control-flow instructions, call `analysis_type()` to determine operation type
7. **Generate ESIL**: If `RZ_ANALYSIS_OP_MASK_ESIL` flag set, call `sleigh_esil()` to generate emulation code

**Sources:** [src/analysis_ghidra.cpp:1388-1631](), [src/analysis_ghidra.cpp:1399-1410](), [src/analysis_ghidra.cpp:1413-1418]()

---

## Control Flow Classification

Control flow instructions are identified by their `FlowType` from the `SleighInstruction` and mapped to Rizin analysis types.

**Flow Type Mapping**

| Sleigh FlowType | Rizin Type | Description |
|-----------------|------------|-------------|
| `TERMINATOR` | `RZ_ANALYSIS_OP_TYPE_RET` | Function return |
| `CONDITIONAL_TERMINATOR` | `RZ_ANALYSIS_OP_TYPE_CRET` | Conditional return |
| `UNCONDITIONAL_JUMP` | `RZ_ANALYSIS_OP_TYPE_JMP` | Unconditional jump |
| `CONDITIONAL_JUMP` | `RZ_ANALYSIS_OP_TYPE_CJMP` | Conditional jump |
| `COMPUTED_JUMP` | `RZ_ANALYSIS_OP_TYPE_IJMP`/`IRJMP`/`MJMP` | Indirect jump |
| `UNCONDITIONAL_CALL` | `RZ_ANALYSIS_OP_TYPE_CALL` | Function call |
| `CONDITIONAL_CALL` | `RZ_ANALYSIS_OP_TYPE_CCALL` | Conditional call |
| `COMPUTED_CALL` | `RZ_ANALYSIS_OP_TYPE_ICALL`/`IRCALL` | Indirect call |

```mermaid
graph TB
    FlowType["SleighInstruction::getFlowType()"]
    
    subgraph "Jump Operations"
        UncondJump["UNCONDITIONAL_JUMP<br/>→ RZ_ANALYSIS_OP_TYPE_JMP"]
        CondJump["CONDITIONAL_JUMP<br/>→ RZ_ANALYSIS_OP_TYPE_CJMP"]
        CompJump["COMPUTED_JUMP<br/>→ IJMP/IRJMP/MJMP"]
    end
    
    subgraph "Call Operations"
        UncondCall["UNCONDITIONAL_CALL<br/>→ RZ_ANALYSIS_OP_TYPE_CALL"]
        CondCall["CONDITIONAL_CALL<br/>→ RZ_ANALYSIS_OP_TYPE_CCALL"]
        CompCall["COMPUTED_CALL<br/>→ ICALL/IRCALL"]
    end
    
    subgraph "Return Operations"
        Term["TERMINATOR<br/>→ RZ_ANALYSIS_OP_TYPE_RET"]
        CondTerm["CONDITIONAL_TERMINATOR<br/>→ RZ_ANALYSIS_OP_TYPE_CRET"]
    end
    
    GetIndirect["getIndirectReg()<br/>Extract register operand"]
    
    FlowType --> UncondJump
    FlowType --> CondJump
    FlowType --> CompJump
    FlowType --> UncondCall
    FlowType --> CondCall
    FlowType --> CompCall
    FlowType --> Term
    FlowType --> CondTerm
    
    CompJump --> GetIndirect
    CompCall --> GetIndirect
```

**Indirect Register Detection**

For computed jumps and calls, `getIndirectReg()` extracts the register operand:

- Sets `analysis_op->reg` for direct register reference
- Sets `analysis_op->ireg` for indirect (dereferenced) register reference
- Returns `nullptr` if not register-based

**Sources:** [src/analysis_ghidra.cpp:1419-1544](), [src/analysis_ghidra.cpp:783-798]()

---

## Data Operation Classification

The `analysis_type()` function classifies non-control-flow instructions by analyzing their pcode operations. It builds a register set from the assembly string and examines pcode patterns to determine the operation type.

```mermaid
flowchart TD
    Start["analysis_type(analysis, op, pcode_slg, assem)"]
    
    BuildRegSet["Build reg_set from<br/>assembly string tokens"]
    
    BuildDefMap["Build midvar_op map:<br/>Track unique varnode definitions"]
    
    TryClassifiers["Try classifiers in order:"]
    
    XCHG["analysis_type_XCHG()<br/>Exchange pattern"]
    SINGLE["analysis_type_SINGLE()<br/>Cast/New/Abs"]
    XSWI["analysis_type_XSWI()<br/>System call"]
    XCMP["analysis_type_XCMP()<br/>Compare"]
    NOR["analysis_type_NOR()<br/>Nor operation"]
    XPUSH["analysis_type_XPUSH()<br/>Push to stack"]
    POP["analysis_type_POP()<br/>Pop from stack"]
    STORE["analysis_type_STORE()<br/>Store to memory"]
    LOAD["analysis_type_LOAD()<br/>Load from memory"]
    XXX["analysis_type_XXX()<br/>Arithmetic/Logic ops"]
    NOT["analysis_type_NOT()<br/>Bitwise not"]
    MOV["analysis_type_MOV()<br/>Move/Copy"]
    
    Unknown["type = RZ_ANALYSIS_OP_TYPE_UNK"]
    
    Start --> BuildRegSet
    BuildRegSet --> BuildDefMap
    BuildDefMap --> TryClassifiers
    TryClassifiers --> XCHG
    XCHG -->|Success| Return
    XCHG -->|Fail| SINGLE
    SINGLE -->|Success| Return
    SINGLE -->|Fail| XSWI
    XSWI -->|Success| Return
    XSWI -->|Fail| XCMP
    XCMP -->|Success| Return
    XCMP -->|Fail| NOR
    NOR -->|Success| Return
    NOR -->|Fail| XPUSH
    XPUSH -->|Success| Return
    XPUSH -->|Fail| POP
    POP -->|Success| Return
    POP -->|Fail| STORE
    STORE -->|Success| Return
    STORE -->|Fail| LOAD
    LOAD -->|Success| Return
    LOAD -->|Fail| XXX
    XXX -->|Success| Return
    XXX -->|Fail| NOT
    NOT -->|Success| Return
    NOT -->|Fail| MOV
    MOV -->|Success| Return
    MOV -->|Fail| Unknown
    Unknown --> Return["Return"]
```

**Classification Strategy**

Each classifier function examines pcode operations for specific patterns:

1. **Register Set Construction**: Parse assembly string to identify which registers are operands ([src/analysis_ghidra.cpp:697-711]())
2. **Unique Varnode Tracking**: Build `midvar_op` map to track definitions of temporary variables ([src/analysis_ghidra.cpp:713-751]())
3. **Pattern Matching**: Try classifiers in priority order, returning on first match

**Key Classifier Functions**

| Function | Pcode Pattern | Rizin Type |
|----------|---------------|------------|
| `analysis_type_MOV()` | `CPUI_COPY` or `CPUI_STORE` const→mem | `RZ_ANALYSIS_OP_TYPE_MOV` |
| `analysis_type_LOAD()` | `CPUI_LOAD` mem→reg | `RZ_ANALYSIS_OP_TYPE_LOAD` |
| `analysis_type_STORE()` | `CPUI_STORE` reg/const→mem | `RZ_ANALYSIS_OP_TYPE_STORE` |
| `analysis_type_XPUSH()` | `CPUI_STORE` to SP-relative location | `RZ_ANALYSIS_OP_TYPE_UPUSH`/`RPUSH` |
| `analysis_type_POP()` | `CPUI_LOAD` from SP-relative location | `RZ_ANALYSIS_OP_TYPE_POP` |
| `analysis_type_XCMP()` | `CPUI_INT_SUB` or `CPUI_INT_AND` + `CPUI_INT_EQUAL` | `RZ_ANALYSIS_OP_TYPE_CMP`/`ACMP` |
| `analysis_type_XXX()` | `CPUI_INT_ADD/SUB/MULT/DIV/...` | `RZ_ANALYSIS_OP_TYPE_ADD`/... |

**Sources:** [src/analysis_ghidra.cpp:695-781](), [src/analysis_ghidra.cpp:91-273](), [src/analysis_ghidra.cpp:459-542]()

---

## Memory Operation Detection

Memory operations (LOAD/STORE/MOV) are distinguished by operand types and direction.

**MOV Classification Rules**

```mermaid
graph TD
    CheckCopy["CPUI_COPY found"]
    CheckStore["CPUI_STORE found"]
    
    In0Type{"input0 type?"}
    OutType{"output type?"}
    
    ConstToMem["CONST → MEM<br/>MOV"]
    RegToReg["REG → REG<br/>MOV"]
    ConstToReg["CONST → REG<br/>MOV"]
    
    CheckCopy --> In0Type
    In0Type -->|"IMM or REG"| OutType
    OutType -->|"REG"| RegToReg
    OutType -->|"REG"| ConstToReg
    
    CheckStore --> ConstToMem
```

**LOAD Classification Rules**

- Pcode: `CPUI_LOAD` with input1 as memory operand
- Alternative: `CPUI_COPY` from memory operand
- Result: `RZ_ANALYSIS_OP_TYPE_LOAD`
- Populates `analysis_op->src[0]` (memory) and `analysis_op->dst` (register)

**STORE Classification Rules**

- Pcode: `CPUI_STORE` with output as value, input1 as address
- Alternative: `CPUI_COPY` to memory operand
- Result: `RZ_ANALYSIS_OP_TYPE_STORE`
- Populates `analysis_op->src[0]` (register/constant) and `analysis_op->dst` (memory)

**Sources:** [src/analysis_ghidra.cpp:75-150](), [src/analysis_ghidra.cpp:152-202](), [src/analysis_ghidra.cpp:204-273]()

---

## Stack Operation Detection

Stack operations are identified by checking if memory access is relative to the stack pointer.

**Push Detection**

The `analysis_type_XPUSH()` function looks for:
1. `CPUI_STORE` operation
2. Memory address using stack pointer (`sanalysis.sp_name`)
3. Value source (register or constant)

Classification results:
- `RZ_ANALYSIS_OP_TYPE_UPUSH`: Generic push (unspecified)
- `RZ_ANALYSIS_OP_TYPE_RPUSH`: Register push (if source is register in `reg_set`)
- Sets `analysis_op->stackop = RZ_ANALYSIS_STACK_INC`

**Pop Detection**

The `analysis_type_POP()` function looks for:
1. `CPUI_LOAD` operation
2. Memory address using stack pointer
3. Destination register

**Stack Pointer Matching**

```mermaid
graph LR
    MemOperand["Memory Operand<br/>(reg or regdelta)"]
    SPName["sanalysis.sp_name<br/>(Architecture SP)"]
    RegMapping["sanalysis.reg_mapping<br/>(Name Translation)"]
    
    Check["Compare mapped names"]
    Match["Stack operation detected"]
    
    MemOperand -->|"reg->name or<br/>regdelta->name"| RegMapping
    SPName --> RegMapping
    RegMapping --> Check
    Check -->|"Match"| Match
```

**Sources:** [src/analysis_ghidra.cpp:303-348](), [src/analysis_ghidra.cpp:350-392](), [src/analysis_ghidra.cpp:325-326](), [src/analysis_ghidra.cpp:369-370]()

---

## Arithmetic and Logic Operations

The `analysis_type_XXX()` function handles arithmetic and bitwise logic operations by examining pcode opcodes.

**Operation Mapping**

| Pcode Opcode | Rizin Type | Operation |
|--------------|------------|-----------|
| `CPUI_INT_ADD` | `RZ_ANALYSIS_OP_TYPE_ADD` | Addition |
| `CPUI_INT_SUB` | `RZ_ANALYSIS_OP_TYPE_SUB` | Subtraction |
| `CPUI_INT_MULT` | `RZ_ANALYSIS_OP_TYPE_MUL` | Multiplication |
| `CPUI_INT_DIV` | `RZ_ANALYSIS_OP_TYPE_DIV` | Division |
| `CPUI_INT_REM` / `CPUI_INT_SREM` | `RZ_ANALYSIS_OP_TYPE_MOD` | Modulo |
| `CPUI_INT_OR` | `RZ_ANALYSIS_OP_TYPE_OR` | Bitwise OR |
| `CPUI_INT_AND` | `RZ_ANALYSIS_OP_TYPE_AND` | Bitwise AND |
| `CPUI_INT_XOR` | `RZ_ANALYSIS_OP_TYPE_XOR` | Bitwise XOR |
| `CPUI_INT_RIGHT` | `RZ_ANALYSIS_OP_TYPE_SHR` | Logical shift right |
| `CPUI_INT_LEFT` | `RZ_ANALYSIS_OP_TYPE_SHL` | Shift left |
| `CPUI_INT_SRIGHT` | `RZ_ANALYSIS_OP_TYPE_SAR` | Arithmetic shift right |

**Detection Logic**

The function searches for pcode operations matching the above opcodes where:
1. At least one input operand (`input0` or `input1`) is a register from `reg_set`
2. The output operand is also a register from `reg_set`
3. Both input operands are resolved using `SleighAnalysisValue::resolve_arg()`

When a match is found:
- `analysis_op->src[0]` = first operand
- `analysis_op->src[1]` = second operand
- `analysis_op->dst` = output operand
- `analysis_op->type` = corresponding Rizin type

**Sources:** [src/analysis_ghidra.cpp:459-542](), [src/analysis_ghidra.cpp:477-534]()

---

## ESIL Generation

The `sleigh_esil()` function converts pcode operations into ESIL strings for emulation. It maintains an `esil_stack` to track intermediate values from unique varnodes.

```mermaid
flowchart TD
    Start["sleigh_esil(analysis, op, addr, data, len, pcodes)"]
    
    InitStack["esil_stack = vector<PcodeOperand*><br/>ss = stringstream"]
    
    IterPcode["For each pcode in pcodes:"]
    
    CheckType{"Pcode Type?"}
    
    Unsupported["Unsupported:<br/>CPOOLREF, CALLOTHER,<br/>MULTIEQUAL, INDIRECT, etc."]
    ClearStack["ss.str(''), esil_stack.clear()<br/>Jump out of loop"]
    
    Copy["CPUI_COPY:<br/>Generate '=' assignment"]
    Load["CPUI_LOAD:<br/>Generate '[size]' dereference"]
    Store["CPUI_STORE:<br/>Generate '=[size]' write"]
    Branch["CPUI_BRANCH/CBRANCH:<br/>Generate PC assignment"]
    Arith["Arithmetic/Logic:<br/>Generate operator"]
    Float["Float ops:<br/>Generate F+, F-, F*, F/"]
    
    CheckUnique{"output is unique?"}
    PushStack["push_stack(output)"]
    GenAssign["Generate ',reg,=' assignment"]
    
    Append["Append to ss"]
    
    ClearEnd["Append ',CLEAR'<br/>if stack not empty"]
    SetEsil["esilprintf(op, ss.str())"]
    
    Start --> InitStack
    InitStack --> IterPcode
    IterPcode --> CheckType
    
    CheckType --> Unsupported
    CheckType --> Copy
    CheckType --> Load
    CheckType --> Store
    CheckType --> Branch
    CheckType --> Arith
    CheckType --> Float
    
    Unsupported --> ClearStack
    ClearStack --> ClearEnd
    
    Copy --> CheckUnique
    Load --> CheckUnique
    Arith --> CheckUnique
    Float --> CheckUnique
    
    CheckUnique -->|Yes| PushStack
    CheckUnique -->|No| GenAssign
    
    PushStack --> Append
    GenAssign --> Append
    Store --> Append
    Branch --> Append
    
    Append --> IterPcode
    IterPcode --> ClearEnd
    ClearEnd --> SetEsil
```

**Unique Varnode Handling**

Unique varnodes (temporary variables) are tracked on `esil_stack`. When a unique varnode is referenced:
1. `index_of_unique()` searches the stack for the varnode
2. `print_if_unique()` generates `"N,PICK"` to retrieve the value (N = stack index)
3. `push_stack()` adds new unique varnode outputs to the stack

**ESIL Generation Examples**

| Pcode | ESIL Output |
|-------|-------------|
| `(register, x, 4) = COPY (register, y, 4)` | `y,NUM,x,=` |
| `(register, x, 4) = LOAD (const, ram, 4) (register, y, 4)` | `y,NUM,[4],x,=` |
| `STORE (const, ram, 4) (register, y, 4) (register, x, 4)` | `x,NUM,y,NUM,=[4]` |
| `(register, z, 4) = INT_ADD (register, x, 4) (register, y, 4)` | `y,NUM,x,NUM,+,z,=` |
| `BRANCH (register, pc, 4) (register, x, 4)` | `x,NUM,pc,=` |

**Sources:** [src/analysis_ghidra.cpp:810-1370](), [src/analysis_ghidra.cpp:800-808](), [src/analysis_ghidra.cpp:816-830](), [src/analysis_ghidra.cpp:889-912]()

---

## Custom ESIL Operations

The plugin extends ESIL with custom operations for floating-point arithmetic, special instructions, and helper functions not available in standard ESIL.

**Custom ESIL Operations Table**

| ESIL Op | Function | Inputs | Outputs | Purpose |
|---------|----------|--------|---------|---------|
| `PICK` | `sleigh_esil_consts_pick()` | 1 | 1 | Pick element from stack (constants only) |
| `NUM` | `sleigh_esil_reg_num()` | 1 | 1 | Resolve register to value immediately |
| `NAN` | `sleigh_esil_is_nan()` | 1 | 1 | Check if value is NaN |
| `I2F` | `sleigh_esil_int_to_float()` | 1 | 1 | Convert integer to float |
| `F2I` | `sleigh_esil_float_to_int()` | 1 | 1 | Convert float to integer |
| `F2F` | `sleigh_esil_float_to_float()` | 2 | 1 | Convert float size |
| `F==` | `sleigh_esil_float_cmp()` | 2 | 1 | Float equality comparison |
| `F!=` | `sleigh_esil_float_negcmp()` | 2 | 1 | Float inequality comparison |
| `F<` | `sleigh_esil_float_less()` | 2 | 1 | Float less-than comparison |
| `F<=` | `sleigh_esil_float_lesseq()` | 2 | 1 | Float less-or-equal comparison |
| `F+` | `sleigh_esil_float_add()` | 2 | 1 | Float addition |
| `F-` | `sleigh_esil_float_sub()` | 2 | 1 | Float subtraction |
| `F*` | `sleigh_esil_float_mul()` | 2 | 1 | Float multiplication |
| `F/` | `sleigh_esil_float_div()` | 2 | 1 | Float division |
| `-F` | `sleigh_esil_float_neg()` | 1 | 1 | Float negation |
| `CEIL` | `sleigh_esil_float_ceil()` | 1 | 1 | Float ceiling |
| `FLOOR` | `sleigh_esil_float_floor()` | 1 | 1 | Float floor |
| `ROUND` | `sleigh_esil_float_round()` | 1 | 1 | Float round |
| `SQRT` | `sleigh_esil_float_sqrt()` | 1 | 1 | Float square root |
| `SIGN` | `sleigh_esil_signext()` | 2 | 1 | Sign extension |
| `POPCOUNT` | `sleigh_esil_popcount()` | 1 | 1 | Count set bits |
| `=[4]` | `sleigh_esil_poke4()` | 2 | 0 | Write 4 bytes (float-aware) |
| `=[8]` | `sleigh_esil_poke8()` | 2 | 0 | Write 8 bytes (float-aware) |
| `[4]` | `sleigh_esil_peek4()` | 1 | 1 | Read 4 bytes (float-aware) |
| `[8]` | `sleigh_esil_peek8()` | 1 | 1 | Read 8 bytes (float-aware) |
| `=` | `sleigh_esil_eq()` | 2 | 0 | Assignment (float-aware) |
| `==` | `sleigh_esil_cmp()` | 2 | 1 | Comparison (sets flags) |

```mermaid
graph TB
    subgraph "ESIL Initialization"
        Init["esil_sleigh_init()"]
        SetOps["Register custom operations<br/>via rz_analysis_esil_set_op()"]
    end
    
    subgraph "Floating-Point Operations"
        FloatOps["F+, F-, F*, F/, -F<br/>F==, F!=, F<, F<="]
        FloatConv["I2F, F2I, F2F"]
        FloatMath["CEIL, FLOOR, ROUND, SQRT"]
        FloatMem["float_mem set<br/>Tracks float memory locations"]
    end
    
    subgraph "Enhanced Memory Operations"
        Peek4["[4] sleigh_esil_peek4()"]
        Peek8["[8] sleigh_esil_peek8()"]
        Poke4["=[4] sleigh_esil_poke4()"]
        Poke8["=[8] sleigh_esil_poke8()"]
        CheckFloat["Check if addr in float_mem"]
    end
    
    subgraph "Helper Operations"
        NUM["NUM: Resolve register immediately"]
        PICK["PICK: Constants-only stack access"]
        SIGN["SIGN: Sign extension"]
        POPCOUNT["POPCOUNT: Count set bits"]
    end
    
    Init --> SetOps
    SetOps --> FloatOps
    SetOps --> FloatConv
    SetOps --> FloatMath
    SetOps --> Peek4
    SetOps --> Peek8
    SetOps --> Poke4
    SetOps --> Poke8
    SetOps --> NUM
    SetOps --> PICK
    SetOps --> SIGN
    SetOps --> POPCOUNT
    
    Peek4 --> CheckFloat
    Peek8 --> CheckFloat
    Poke4 --> CheckFloat
    Poke8 --> CheckFloat
    CheckFloat --> FloatMem
```

**Floating-Point Support**

Floating-point values in ESIL are represented as strings ending with 'F' (e.g., `"3.14F"`). The plugin:
1. Detects float values via `esil_get_parm_type_float()` checking for 'F' suffix
2. Maintains `float_mem` set to track which memory addresses contain floats
3. Routes memory operations through float-aware peek/poke functions
4. Handles NaN and infinity propagation in arithmetic operations
5. Uses `long double` internally for maximum precision

**Sources:** [src/analysis_ghidra.cpp:3235-3276](), [src/analysis_ghidra.cpp:1883-1906](), [src/analysis_ghidra.cpp:2358-2401](), [src/analysis_ghidra.cpp:3057]()

---

## Register Profile Generation

The `get_reg_profile()` function generates a register profile string that Rizin uses to configure its register database. The profile includes register names, sizes, types, and special registers.

```mermaid
flowchart TD
    Start["get_reg_profile(analysis)"]
    
    CheckCPU{"analysis->cpu exists?"}
    RetNull["Return nullptr"]
    
    InitSleigh["sanalysis.init()<br/>Initialize Sleigh"]
    
    GetRegs["reg_list = sanalysis.getRegs()"]
    
    IterRegs["For each register in reg_list:"]
    
    CheckGroup{"Has register group?"}
    
    MapGroup["Map group to Rizin type:<br/>gpr, drx, fpu, mmx,<br/>xmm, ymm, flg, seg"]
    DefaultGPR["Default: gpr"]
    
    WriteReg["Write to buffer:<br/>type\\tname\\t.size\\toffset\\t0"]
    
    WritePC["=PC\\tpc_register"]
    WriteSP["=SP\\tsp_register"]
    WriteArgs["=A0...=A9\\targ_registers"]
    WriteRets["=R0...=R3\\tret_registers"]
    
    Hardcoded["append_hardcoded_regs()<br/>Architecture-specific registers<br/>e.g., =SN, =BP"]
    
    RetProfile["Return strdup(buffer)"]
    
    Start --> CheckCPU
    CheckCPU -->|No| RetNull
    CheckCPU -->|Yes| InitSleigh
    InitSleigh --> GetRegs
    GetRegs --> IterRegs
    
    IterRegs --> CheckGroup
    CheckGroup -->|Yes| MapGroup
    CheckGroup -->|No| DefaultGPR
    
    MapGroup --> WriteReg
    DefaultGPR --> WriteReg
    
    WriteReg --> IterRegs
    IterRegs -->|Done| WritePC
    WritePC --> WriteSP
    WriteSP --> WriteArgs
    WriteArgs --> WriteRets
    WriteRets --> Hardcoded
    Hardcoded --> RetProfile
```

**Register Type Mapping**

The plugin maps Sleigh register groups to Rizin register types:

| Sleigh Group | Rizin Type | Description |
|--------------|------------|-------------|
| PC, Cx, DCR, STATUS, SVE, CONTROL | `gpr` | General purpose / control registers |
| SPR, SPR_UNNAMED, Alt, NEON | `gpr` | Special purpose registers |
| FLAGS, Flags | `flg` | Flag registers |
| AVX, VSX | `ymm` | 256-bit vector registers |
| MMX | `mmx` | MMX registers |
| ST, FPU | `fpu` | Floating-point registers |
| DEBUG | `drx` | Debug registers |

**Register Profile Format**

Each line in the profile follows this format:
```
type\tname\t.size\toffset\t0
```

For example:
```
gpr  rax  .64  0  0
flg  ZF   .1   64  0
=PC  rip
=SP  rsp
```

**Special Registers**

The profile includes mappings for:
- `=PC`: Program counter (`sanalysis.pc_name`)
- `=SP`: Stack pointer (`sanalysis.sp_name`)
- `=A0` through `=A9`: Argument registers (`sanalysis.arg_names`)
- `=R0` through `=R3`: Return value registers (`sanalysis.ret_names`)
- `=SN`, `=BP`: Syscall number and base pointer (architecture-specific via `append_hardcoded_regs()`)

**Architecture-Specific Registers**

The `append_hardcoded_regs()` function adds architecture-specific special registers based on the Sleigh ID:

| Architecture | Special Registers |
|--------------|-------------------|
| ARM (32-bit) | `=SN r7`, `=BP r11` |
| ARM (64-bit) | `=SN x16`, `=BP x29` |
| x86 (32-bit) | `=SN eax`, `=BP ebp` |
| x86 (64-bit) | `=SN rax`, `=BP rbp` |
| MIPS | `=SN v0`, `=BP f30` |
| PowerPC (32-bit) | `=SN r3`, `=BP r31` |
| RISCV | `=BP s0` |

**Sources:** [src/analysis_ghidra.cpp:1795-1875](), [src/analysis_ghidra.cpp:1815-1870](), [src/analysis_ghidra.cpp:1652-1684](), [src/analysis_ghidra.cpp:1686-1793]()

---

## Architecture Information

The `archinfo()` function provides architecture-specific information to Rizin's analysis system. Currently, it supports querying the text alignment requirement.

**Architecture Information Flow**

```mermaid
graph LR
    Query["RzAnalysis query:<br/>archinfo(analysis, RZ_ANALYSIS_ARCHINFO_TEXT_ALIGN)"]
    
    CheckCPU{"analysis->cpu valid?"}
    ParseCPU["Parse cpu string<br/>for ':' separator"]
    
    InitSleigh["sanalysis.init()<br/>Configure Sleigh"]
    
    GetAlign["Return sanalysis.alignment"]
    
    Error["Return -1"]
    
    Query --> CheckCPU
    CheckCPU -->|No| Error
    CheckCPU -->|Yes| ParseCPU
    ParseCPU -->|Valid| InitSleigh
    ParseCPU -->|Invalid| Error
    InitSleigh -->|Success| GetAlign
    InitSleigh -->|Fail| Error
```

**Supported Queries**

- `RZ_ANALYSIS_ARCHINFO_TEXT_ALIGN`: Returns instruction alignment requirement from `sanalysis.alignment`
- Other query types: Return -1 (not supported)

**CPU String Format**

The `analysis->cpu` string must be in Sleigh ID format:
```
Architecture:Endianness:Size:Variant
```

For example:
- `x86:LE:64:default`
- `ARM:LE:32:v7`
- `MIPS:BE:32:default`

The function validates this format by checking for the presence of a ':' separator.

**Sources:** [src/analysis_ghidra.cpp:20-45]()

---

## SleighAnalysisValue Helper Class

The `SleighAnalysisValue` class (defined in a separate header) provides helper methods for resolving pcode operands to Rizin analysis values (`RzAnalysisValue`).

**Key Methods**

| Method | Purpose |
|--------|---------|
| `resolve_arg()` | Convert single pcode operand to `SleighAnalysisValue` |
| `resolve_out()` | Trace output operand through subsequent operations |
| `is_reg()` | Check if value represents a register |
| `is_mem()` | Check if value represents memory |
| `is_imm()` | Check if value is an immediate constant |
| `is_valid()` | Check if value was successfully resolved |
| `dup()` | Create `RzAnalysisValue*` for use in `RzAnalysisOp` |
| `mem()` | Mark value as memory dereference with given size |

**Value Resolution Process**

```mermaid
graph TD
    Operand["PcodeOperand*<br/>(input0, input1, output)"]
    
    ResolveArg["SleighAnalysisValue::resolve_arg()"]
    
    CheckType{"Operand Type?"}
    
    Register["Register:<br/>Create reg value"]
    Const["Constant:<br/>Create imm value"]
    Unique["Unique:<br/>Trace definition"]
    Ram["RAM:<br/>Create memref value"]
    
    ResolveOut["resolve_out():<br/>Follow COPY chain"]
    
    Return["SleighAnalysisValue"]
    
    Operand --> ResolveArg
    ResolveArg --> CheckType
    
    CheckType --> Register
    CheckType --> Const
    CheckType --> Unique
    CheckType --> Ram
    
    Unique --> ResolveOut
    
    Register --> Return
    Const --> Return
    ResolveOut --> Return
    Ram --> Return
```

**Unique Varnode Resolution**

For unique varnodes (temporary variables), `resolve_out()` traces forward through pcode operations:
1. Find the definition operation in `midvar_op` map
2. If the operation is `CPUI_COPY`, recursively resolve the input
3. Continue until reaching a non-unique operand or explicit register assignment

This allows the classifier to determine the ultimate destination of a value that passes through temporary variables.

**Sources:** [src/analysis_ghidra.cpp:14]() (header reference), classifier functions throughout file

---

## Plugin Registration and Lifecycle

The plugin is registered with Rizin through the `RzLibStruct` structure and follows Rizin's plugin lifecycle.

**Plugin Structure Definition**

```c++
RzAnalysisPlugin rz_analysis_plugin_ghidra = {
    .name = "ghidra",
    .desc = "SLEIGH Disassembler from Ghidra",
    .license = "GPL3",
    .arch = "sleigh",
    .author = "FXTi",
    .version = nullptr,
    .bits = 0,
    .esil = true,
    .fileformat_type = 0,
    .init = nullptr,
    .fini = nullptr,
    .archinfo = &archinfo,
    .analysis_mask = nullptr,
    .preludes = nullptr,
    .address_bits = nullptr,
    .op = &sleigh_op,
    .get_reg_profile = &get_reg_profile,
    .esil_init = esil_sleigh_init,
    .esil_post_loop = nullptr,
    .esil_trap = nullptr,
    .esil_fini = esil_sleigh_fini,
};
```

**Library Export Structure**

```c++
RZ_API RzLibStruct rizin_plugin = {
    .type = RZ_LIB_TYPE_ANALYSIS,
    .data = &rz_analysis_plugin_ghidra,
    .version = RZ_VERSION,
    .free = nullptr,
};
```

**Lifecycle Callbacks**

| Callback | Function | When Called |
|----------|----------|-------------|
| `init` | Not used | Plugin load time |
| `fini` | Not used | Plugin unload time |
| `esil_init` | `esil_sleigh_init()` | ESIL engine initialization |
| `esil_fini` | `esil_sleigh_fini()` | ESIL engine cleanup |

**ESIL Lifecycle**

1. **Initialization** (`esil_sleigh_init()`):
   - Clear `float_mem` set
   - Register all custom ESIL operations via `rz_analysis_esil_set_op()`
   - Return true on success

2. **Cleanup** (`esil_sleigh_fini()`):
   - Clear `float_mem` set
   - Return true on success

**Global State**

The plugin maintains one global variable:
- `SleighAsm sanalysis`: Shared Sleigh instance for all analysis operations
- `std::unordered_set<uintm> float_mem`: Tracks memory addresses containing floating-point values

**Sources:** [src/analysis_ghidra.cpp:3284-3306](), [src/analysis_ghidra.cpp:3308-3317](), [src/analysis_ghidra.cpp:3235-3282](), [src/analysis_ghidra.cpp:18](), [src/analysis_ghidra.cpp:3057]()

---

# Page: Cutter GUI Plugin

# Cutter GUI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cutter-plugin/CMakeLists.txt](cutter-plugin/CMakeLists.txt)
- [cutter-plugin/RzGhidraPlugin.h](cutter-plugin/RzGhidraPlugin.h)

</details>



## Purpose and Scope

The Cutter GUI plugin provides graphical user interface integration for rz-ghidra's decompilation capabilities within the Cutter reverse engineering framework. This plugin is optional and only built when Cutter is detected during compilation. It acts as a bridge between Cutter's GUI decompiler infrastructure and the core_ghidra plugin's command-line functionality.

For documentation on the underlying decompilation system, see [Core Ghidra Plugin](#2.1). For command-line usage, see [Command Interface and Configuration](#4.1).

---

## Plugin Architecture Overview

The Cutter plugin is implemented as a Qt-based module that conforms to Cutter's plugin architecture. It consists of two primary components: the plugin interface class and the decompiler implementation class.

### Component Structure

```mermaid
graph TB
    subgraph "Cutter Framework"
        CutterMainWindow["MainWindow<br/>(Cutter GUI)"]
        CutterPlugin["CutterPlugin Interface"]
        CutterDecompiler["Decompiler Interface"]
        CutterCore["CutterCore<br/>(Rizin Interface)"]
    end
    
    subgraph "rz_ghidra_cutter Plugin"
        RzGhidraPlugin["RzGhidraPlugin<br/>QObject + CutterPlugin"]
        RzGhidraDecompiler["RzGhidraDecompiler<br/>Decompiler Implementation"]
    end
    
    subgraph "rz-ghidra Core"
        CoreGhidra["core_ghidra Plugin<br/>pdg Commands"]
    end
    
    CutterPlugin <|.. RzGhidraPlugin
    RzGhidraPlugin --> RzGhidraDecompiler
    RzGhidraPlugin --> CutterMainWindow
    
    RzGhidraDecompiler --> CutterCore
    CutterCore --> CoreGhidra
    
    CutterDecompiler <|.. RzGhidraDecompiler
```

**Diagram: Cutter Plugin Component Relationships**

The plugin uses Qt's meta-object system to implement Cutter's plugin interface, enabling dynamic loading at runtime.

**Sources:** [cutter-plugin/RzGhidraPlugin.h:1-29]()

---

## RzGhidraPlugin Class

The `RzGhidraPlugin` class is the entry point for the Cutter plugin. It implements the `CutterPlugin` interface and handles plugin lifecycle management.

### Class Declaration

The plugin class inherits from both `QObject` (for Qt's signal/slot mechanism) and `CutterPlugin` (for Cutter integration):

| Component | Purpose |
|-----------|---------|
| `Q_OBJECT` | Enables Qt meta-object features (signals, slots, properties) |
| `Q_PLUGIN_METADATA` | Declares plugin metadata with IID "re.rizin.cutter.plugins.rz-ghidra" |
| `Q_INTERFACES` | Declares implementation of `CutterPlugin` interface |

**Sources:** [cutter-plugin/RzGhidraPlugin.h:11-15]()

### Plugin Lifecycle Methods

```mermaid
graph LR
    PluginLoad["Plugin Load"] --> setupPlugin["setupPlugin()"]
    setupPlugin --> setupInterface["setupInterface(MainWindow*)"]
    setupInterface --> registerDecompilers["registerDecompilers()"]
    registerDecompilers --> Ready["Plugin Ready"]
```

**Diagram: Plugin Initialization Sequence**

The three lifecycle methods are called by Cutter during plugin initialization:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `setupPlugin()` | `void setupPlugin() override` | Early initialization phase, no GUI access |
| `setupInterface()` | `void setupInterface(MainWindow *main) override` | GUI integration, receives main window pointer |
| `registerDecompilers()` | `void registerDecompilers() override` | Registers `RzGhidraDecompiler` with Cutter's decompiler system |

**Sources:** [cutter-plugin/RzGhidraPlugin.h:18-20]()

### Plugin Metadata

The plugin provides identification metadata through virtual methods:

| Method | Returns | Value |
|--------|---------|-------|
| `getName()` | `QString` | "Ghidra Decompiler (rz-ghidra)" |
| `getAuthor()` | `QString` | "thestr4ng3r" |
| `getDescription()` | `QString` | "GUI Integration of rz-ghidra." |
| `getVersion()` | `QString` | "1.0" |

This metadata appears in Cutter's plugin manager interface.

**Sources:** [cutter-plugin/RzGhidraPlugin.h:22-25]()

---

## RzGhidraDecompiler Class

The `RzGhidraDecompiler` class implements Cutter's `Decompiler` interface, providing the actual decompilation functionality to the GUI. This class acts as an adapter between Cutter's decompiler API and the core_ghidra plugin's command-line interface.

### Decompiler Interface

```mermaid
graph TB
    subgraph "Cutter GUI"
        DecompilerWidget["Decompiler Widget<br/>(User Interface)"]
    end
    
    subgraph "RzGhidraDecompiler"
        DecompileFunc["decompileAt(RVA)<br/>Decompilation Entry Point"]
        GenerateCode["generateCode()<br/>Command Execution"]
        ParseResult["parseResult()<br/>Result Processing"]
    end
    
    subgraph "Core Communication"
        CutterCore["CutterCore<br/>Rizin Command Interface"]
        PdgCommand["pdgj @ address<br/>(JSON Output)"]
    end
    
    DecompilerWidget --> DecompileFunc
    DecompileFunc --> GenerateCode
    GenerateCode --> CutterCore
    CutterCore --> PdgCommand
    PdgCommand --> ParseResult
    ParseResult --> DecompilerWidget
```

**Diagram: Decompilation Request Flow**

The decompiler receives decompilation requests from Cutter's GUI, translates them into core_ghidra commands, and returns structured results.

**Sources:** [cutter-plugin/RzGhidraDecompiler.h](), [cutter-plugin/RzGhidraDecompiler.cpp]()

### Command Translation

The `RzGhidraDecompiler` uses Cutter's command execution API to invoke the core_ghidra plugin. The typical flow:

1. Cutter requests decompilation at a specific address (RVA)
2. `RzGhidraDecompiler` constructs a `pdgj` command (JSON output format)
3. Command is executed through `CutterCore`
4. JSON response is parsed and converted to Cutter's `AnnotatedCode` format
5. Result is displayed in Cutter's decompiler widget

This approach leverages the existing core_ghidra infrastructure without duplicating decompilation logic.

**Sources:** [cutter-plugin/RzGhidraDecompiler.cpp]()

---

## Build Configuration

The Cutter plugin has a separate CMake configuration that conditionally builds when Cutter is available.

### CMake Build Process

```mermaid
graph TB
    RootCMake["Root CMakeLists.txt"] --> FindCutter["find_package(Cutter)"]
    FindCutter -->|Found| AddSubdir["add_subdirectory(cutter-plugin)"]
    FindCutter -->|Not Found| SkipBuild["Skip Cutter Plugin"]
    
    AddSubdir --> CutterCMake["cutter-plugin/CMakeLists.txt"]
    
    CutterCMake --> Sources["SOURCE:<br/>RzGhidraPlugin.cpp<br/>RzGhidraDecompiler.cpp"]
    CutterCMake --> AutoMoc["CMAKE_AUTOMOC ON"]
    CutterCMake --> CreateLib["add_library(rz_ghidra_cutter MODULE)"]
    
    CreateLib --> LinkCutter["target_link_libraries(Cutter::Cutter)"]
    CreateLib --> LinkCore["target_link_libraries(core_ghidra)"]
    CreateLib --> Install["install(CUTTER_INSTALL_PLUGDIR)"]
```

**Diagram: Cutter Plugin Build Flow**

**Sources:** [cutter-plugin/CMakeLists.txt:1-13]()

### Build Configuration Details

The CMake configuration creates a MODULE library (loadable plugin):

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Target Name | `rz_ghidra_cutter` | Plugin binary name |
| Library Type | `MODULE` | Dynamic plugin loaded at runtime |
| Qt Processing | `CMAKE_AUTOMOC ON` | Automatic Meta-Object Compiler invocation |
| Dependencies | `Cutter::Cutter`, `core_ghidra` | Links against Cutter and core plugin |
| Install Path | `${CUTTER_INSTALL_PLUGDIR}` | Cutter's plugin directory |

**Sources:** [cutter-plugin/CMakeLists.txt:2-12]()

### Source Files

The plugin consists of two compilation units:

| File | Purpose |
|------|---------|
| `RzGhidraPlugin.h` / `.cpp` | Plugin interface, lifecycle management |
| `RzGhidraDecompiler.h` / `.cpp` | Decompiler implementation, command translation |

**Sources:** [cutter-plugin/CMakeLists.txt:2-6]()

---

## Qt Integration

The Cutter plugin uses Qt's plugin system for dynamic loading and lifecycle management.

### Qt Meta-Object System

```mermaid
graph LR
    MOC["Qt Meta-Object Compiler<br/>(moc)"] --> Generated["moc_RzGhidraPlugin.cpp<br/>(Generated)"]
    
    RzGhidraPluginH["RzGhidraPlugin.h<br/>Q_OBJECT macro"] --> MOC
    
    Generated --> LinkPlugin["Linked into<br/>rz_ghidra_cutter.so"]
```

**Diagram: Qt MOC Processing**

The `CMAKE_AUTOMOC ON` directive instructs CMake to automatically run Qt's Meta-Object Compiler on sources containing Qt macros (`Q_OBJECT`). This generates additional C++ code for Qt's reflection and signal/slot mechanisms.

**Sources:** [cutter-plugin/CMakeLists.txt:8]()

### Plugin Identification

The plugin uses Qt's plugin metadata system for identification:

```
Q_PLUGIN_METADATA(IID "re.rizin.cutter.plugins.rz-ghidra")
```

The IID (Interface Identifier) `"re.rizin.cutter.plugins.rz-ghidra"` uniquely identifies this plugin within Cutter's plugin system. Cutter uses this identifier to:

1. Distinguish between different plugins
2. Verify plugin interface compatibility
3. Enable/disable plugins through configuration

**Sources:** [cutter-plugin/RzGhidraPlugin.h:14]()

---

## Integration Points

The Cutter plugin integrates with multiple system components.

### Dependency Graph

```mermaid
graph TB
    subgraph "External Dependencies"
        QtCore["Qt Core<br/>(QObject, QString)"]
        QtPlugins["Qt Plugins<br/>(Plugin System)"]
        CutterAPI["Cutter API<br/>(CutterPlugin, Decompiler)"]
    end
    
    subgraph "rz-ghidra Components"
        CoreGhidraLib["core_ghidra Library<br/>(Decompilation Engine)"]
    end
    
    subgraph "Plugin Implementation"
        PluginInterface["RzGhidraPlugin<br/>(Plugin Lifecycle)"]
        DecompilerImpl["RzGhidraDecompiler<br/>(Decompiler API)"]
    end
    
    QtCore --> PluginInterface
    QtPlugins --> PluginInterface
    CutterAPI --> PluginInterface
    CutterAPI --> DecompilerImpl
    
    CoreGhidraLib --> DecompilerImpl
    
    PluginInterface --> DecompilerImpl
```

**Diagram: Plugin Dependency Structure**

**Sources:** [cutter-plugin/CMakeLists.txt:10-11](), [cutter-plugin/RzGhidraPlugin.h:7-15]()

### Communication Flow

The plugin establishes a communication path between Cutter's GUI and rz-ghidra's decompilation backend:

| Layer | Component | Role |
|-------|-----------|------|
| GUI | Cutter Decompiler Widget | User interface for decompilation |
| Adapter | `RzGhidraDecompiler` | Translates GUI requests to commands |
| Interface | `CutterCore` | Executes Rizin commands |
| Backend | `core_ghidra` Plugin | Performs actual decompilation |
| Engine | Ghidra Libraries | Decompiler and Sleigh processors |

This layered architecture allows the GUI plugin to remain lightweight, delegating all decompilation logic to the core_ghidra plugin.

**Sources:** [cutter-plugin/RzGhidraPlugin.h](), [cutter-plugin/RzGhidraDecompiler.h]()

---

## Installation

The plugin is installed to Cutter's plugin directory when building with Cutter support enabled.

### Installation Path Resolution

```mermaid
graph LR
    CMake["CMake Configuration"] --> FindCutter["find_package(Cutter)"]
    FindCutter --> CutterVars["Cutter::Cutter target<br/>CUTTER_INSTALL_PLUGDIR"]
    CutterVars --> InstallCmd["install(TARGETS ... DESTINATION)"]
    InstallCmd --> PluginDir["${CUTTER_INSTALL_PLUGDIR}/<br/>rz_ghidra_cutter.so"]
```

**Diagram: Plugin Installation Path Resolution**

The `CUTTER_INSTALL_PLUGDIR` variable is provided by Cutter's CMake package configuration and points to the appropriate plugin directory based on the platform and Cutter installation location.

**Sources:** [cutter-plugin/CMakeLists.txt:12]()

### Platform-Specific Considerations

| Platform | Typical Plugin Extension | Loading Mechanism |
|----------|-------------------------|-------------------|
| Linux | `.so` | `dlopen()` via Qt plugin loader |
| macOS | `.dylib` | `dlopen()` via Qt plugin loader |
| Windows | `.dll` | `LoadLibrary()` via Qt plugin loader |

The MODULE library type ensures the correct extension and loading attributes for each platform.

**Sources:** [cutter-plugin/CMakeLists.txt:9]()

---

## Summary

The Cutter GUI plugin provides a thin integration layer between Cutter's graphical interface and rz-ghidra's decompilation engine. Key characteristics:

- **Optional Build**: Only compiled when Cutter is detected
- **Lightweight Design**: Delegates decompilation to core_ghidra plugin
- **Qt-Based**: Uses Qt's plugin system for dynamic loading
- **Standard Integration**: Implements Cutter's `CutterPlugin` and `Decompiler` interfaces
- **Command Translation**: Converts GUI requests to `pdg` command invocations

The plugin architecture ensures that GUI functionality is separated from core decompilation logic, allowing the core_ghidra plugin to function independently in command-line environments while still providing full GUI integration when Cutter is available.

**Sources:** [cutter-plugin/CMakeLists.txt:1-13](), [cutter-plugin/RzGhidraPlugin.h:1-29]()

---

# Page: Integration Bridge Components

# Integration Bridge Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)
- [src/RizinScope.cpp](src/RizinScope.cpp)
- [src/RizinScope.h](src/RizinScope.h)
- [src/RizinTypeFactory.cpp](src/RizinTypeFactory.cpp)
- [src/RizinTypeFactory.h](src/RizinTypeFactory.h)
- [src/RizinUtils.h](src/RizinUtils.h)
- [test/bins/jni-simplified.h](test/bins/jni-simplified.h)

</details>



## Purpose and Scope

This document explains the C++ classes that serve as the integration bridge between Rizin's internal data structures and Ghidra's decompiler components. These bridge classes translate Rizin's representation of programs, symbols, types, and architectures into the corresponding Ghidra abstractions required for decompilation and disassembly.

The integration bridge consists of five main components:
- **RizinScope**: Symbol and function registration (detailed in [Symbol Management](#3.1))
- **RizinTypeFactory**: Type system conversion (detailed in [Type Conversion](#3.2))
- **ArchMap**: Architecture and processor mapping (detailed in [Architecture Mapping](#3.3))
- **CodeXMLParse**: Decompiler output parsing (detailed in [Code XML Parsing and Annotations](#3.4))
- **RizinArchitecture**: Core architecture integration (detailed in [Overview](#1))

For information about how these components are used during decompilation, see [Decompilation System](#4). For details on Sleigh processor support, see [Sleigh Architecture Support](#5).

## Bridge Architecture Overview

The integration bridge operates as a bidirectional translation layer. Rizin maintains analysis data (functions, variables, types, flags) in its own format, while Ghidra's decompiler expects data in specific C++ class hierarchies. The bridge components translate between these representations on-demand during decompilation.

```mermaid
graph TB
    subgraph "Rizin Data Structures"
        RzCore["RzCore<br/>Analysis State"]
        RzAnalysisFunction["RzAnalysisFunction<br/>Function Information"]
        RzAnalysisVar["RzAnalysisVar<br/>Variable Information"]
        RzType["RzType<br/>Type Definitions"]
        RzBaseType["RzBaseType<br/>Named Types"]
        RzFlagItem["RzFlagItem<br/>Flags/Symbols"]
        RzConfig["RzConfig<br/>asm.arch, asm.bits, etc."]
    end
    
    subgraph "Integration Bridge Classes"
        RizinScope["RizinScope<br/>(database.hh)"]
        RizinTypeFactory["RizinTypeFactory<br/>(type.hh)"]
        ArchMap["ArchMap<br/>SleighIdFromCore()"]
        RizinArchitecture["RizinArchitecture<br/>(architecture.hh)"]
    end
    
    subgraph "Ghidra Data Structures"
        GhidraScope["ghidra::Scope<br/>Symbol Database"]
        FunctionSymbol["ghidra::FunctionSymbol<br/>Function Metadata"]
        Datatype["ghidra::Datatype<br/>Type System"]
        TypeStruct["ghidra::TypeStruct"]
        TypePointer["ghidra::TypePointer"]
        LanguageDescription["ghidra::LanguageDescription<br/>Sleigh Processor"]
        Architecture["ghidra::Architecture<br/>Processor Config"]
    end
    
    RzAnalysisFunction --> RizinScope
    RzAnalysisVar --> RizinScope
    RzFlagItem --> RizinScope
    RzType --> RizinTypeFactory
    RzBaseType --> RizinTypeFactory
    RzConfig --> ArchMap
    
    RizinScope --> GhidraScope
    RizinScope --> FunctionSymbol
    RizinTypeFactory --> Datatype
    RizinTypeFactory --> TypeStruct
    RizinTypeFactory --> TypePointer
    ArchMap --> LanguageDescription
    
    RizinArchitecture --> Architecture
    RizinScope -.uses.-> RizinArchitecture
    RizinTypeFactory -.uses.-> RizinArchitecture
    ArchMap -.configures.-> RizinArchitecture
```

**Sources:** [src/RizinScope.h:24-96](), [src/RizinTypeFactory.h:15-42](), [src/ArchMap.h:14-26]()

## Component Class Hierarchy

The bridge components integrate into Ghidra's class hierarchy by extending base classes and implementing required virtual methods. This design allows Ghidra's decompiler to query Rizin data through standard interfaces without modification to Ghidra's core code.

```mermaid
classDiagram
    class ghidra_Scope {
        <<abstract>>
        +findAddr()
        +findContainer()
        +findFunction()
        +addSymbol()
    }
    
    class ghidra_TypeFactory {
        <<abstract>>
        +findById()
        +findByName()
        +getTypeStruct()
        +getTypePointer()
    }
    
    class RizinScope {
        -RizinArchitecture* arch
        -ScopeInternal* cache
        -uint8* next_id
        +registerFunction(RzAnalysisFunction*)
        +registerFlag(RzFlagItem*)
        +registerGlobalVar(RzAnalysisVarGlobal*)
        +queryRizin(Address, bool)
        +findAddr(Address, Address)
        +findContainer(Address, int4, Address)
        +findFunction(Address)
    }
    
    class RizinTypeFactory {
        -RizinArchitecture* arch
        -set~Datatype*~ prototypes
        +fromRzType(RzType*, string*)
        +queryRizin(string&, StackTypes&, bool)
        +addRizinStruct(RzBaseType*, StackTypes&, bool)
        +addRizinEnum(RzBaseType*)
        +addRizinTypedef(RzBaseType*, StackTypes&)
        +addRizinAtomicType(RzBaseType*, StackTypes&)
    }
    
    class ArchMap {
        <<static>>
        +SleighIdFromCore(RzCore*)
        +SleighIdFromSleighAsmConfig(cpu, bits, bigendian, langs)
        -arch_map : map~string ArchMapper~
        -compiler_map : map~string string~
    }
    
    class ArchMapper {
        -Mapper~string~ arch
        -Mapper~string~ flavor
        -Mapper~ut64~ bits
        -Mapper~bool~ big_endian
        +Map(RzCore*)
    }
    
    ghidra_Scope <|-- RizinScope
    ghidra_TypeFactory <|-- RizinTypeFactory
    ArchMap ..> ArchMapper : uses
```

**Sources:** [src/RizinScope.h:24-96](), [src/RizinTypeFactory.h:15-42](), [src/ArchMap.cpp:59-86]()

## Integration Flow During Decompilation

When decompilation occurs, the bridge components are queried in a specific sequence. The `RizinArchitecture` coordinates the overall process, while specialized components handle specific translation tasks.

```mermaid
sequenceDiagram
    participant Core as core_ghidra Plugin
    participant RArch as RizinArchitecture
    participant RScope as RizinScope
    participant RType as RizinTypeFactory
    participant AMap as ArchMap
    participant Ghidra as Ghidra Decompiler
    
    Core->>RArch: Create for function address
    RArch->>AMap: SleighIdFromCore(core)
    AMap->>AMap: Query asm.arch, asm.bits, cfg.bigendian
    AMap-->>RArch: Sleigh ID string
    
    RArch->>RArch: Configure Sleigh processor
    RArch->>RType: Create factory
    RArch->>RScope: Create scope
    
    Ghidra->>RScope: findFunction(addr)
    RScope->>RScope: queryRizin(addr)
    RScope->>RScope: registerFunction(RzAnalysisFunction)
    
    RScope->>RType: fromRzType(var->type)
    RType->>RType: queryRizin(type_name)
    RType->>RType: addRizinStruct/Enum/etc
    RType-->>RScope: ghidra::Datatype*
    
    RScope->>RScope: Build XML for function symbols
    RScope->>RScope: cache->addMapSym(xml)
    RScope-->>Ghidra: ghidra::FunctionSymbol*
    
    Ghidra->>Ghidra: Run decompilation pipeline
```

**Sources:** [src/RizinScope.cpp:98-424](), [src/RizinTypeFactory.cpp:155-189](), [src/ArchMap.cpp:198-213]()

## Component Responsibilities

### RizinScope: Symbol Database Bridge

The `RizinScope` class extends `ghidra::Scope` to provide on-demand symbol registration from Rizin's analysis database. It maintains a `ScopeInternal` cache to avoid re-querying Rizin for already-registered symbols.

**Key methods:**
- `registerFunction(RzAnalysisFunction*)` - Converts Rizin function to Ghidra `FunctionSymbol` with parameters and local variables
- `registerFlag(RzFlagItem*)` - Converts Rizin flags to Ghidra symbols with appropriate types
- `registerGlobalVar(RzAnalysisVarGlobal*)` - Registers global variables with their types
- `queryRizin(Address, bool)` - Main entry point for symbol lookup, delegates to specific register methods
- `findFunction(Address)`, `findAddr(Address)`, `findContainer(Address)` - Required Scope interface implementations

The registration process involves building XML documents that describe symbols in Ghidra's format, then parsing them through Ghidra's internal XML decoder.

For detailed information on symbol registration algorithms and recursion detection, see [Symbol Management (RizinScope)](#3.1).

**Sources:** [src/RizinScope.cpp:16-28](), [src/RizinScope.cpp:98-424](), [src/RizinScope.h:24-96]()

### RizinTypeFactory: Type System Bridge

The `RizinTypeFactory` class extends `ghidra::TypeFactory` to convert between Rizin's `RzType` system and Ghidra's `Datatype` hierarchy. It handles structs, enums, typedefs, pointers, arrays, and function types.

**Key methods:**
- `fromRzType(RzType*, string*)` - Main conversion entry point, handles all type kinds
- `queryRizin(string&, StackTypes&, bool)` - Looks up named types in Rizin's type database
- `addRizinStruct(RzBaseType*, StackTypes&, bool)` - Converts struct with field-by-field translation
- `addRizinEnum(RzBaseType*)` - Converts enum with case-by-case translation
- `addRizinTypedef(RzBaseType*, StackTypes&)` - Resolves and creates typedef aliases
- `addRizinAtomicType(RzBaseType*, StackTypes&)` - Maps primitive types

**Recursion detection:** The `StackTypes` parameter tracks types currently being processed to prevent infinite loops when types reference themselves (e.g., linked lists). The `prototypes` set manages forward declarations for incomplete types.

For detailed information on type conversion algorithms and recursion handling, see [Type Conversion (RizinTypeFactory)](#3.2).

**Sources:** [src/RizinTypeFactory.cpp:14-22](), [src/RizinTypeFactory.cpp:24-153](), [src/RizinTypeFactory.h:15-42]()

### ArchMap: Processor Architecture Mapping

The `ArchMap` system translates Rizin's architecture configuration (from `asm.arch`, `asm.bits`, `asm.cpu`, `cfg.bigendian`) into Ghidra's Sleigh language ID format. Sleigh IDs follow the pattern: `processor:endian:bits:flavor:compiler`.

**Key functions:**
- `SleighIdFromCore(RzCore*)` - Main entry point, queries Rizin config and maps to Sleigh ID
- `SleighIdFromSleighAsmConfig(cpu, bits, bigendian, langs)` - Direct Sleigh ID construction
- `CompilerFromCore(RzCore*)` - Detects compiler from binary format (ELF→gcc, PE→windows, Mach-O→gcc)

**Architecture mappings:** The `arch_map` contains `ArchMapper` instances for supported architectures including x86, ARM/AARCH64, MIPS, PowerPC, SPARC, AVR, M68K, and many others. Each mapper can use custom logic to determine the appropriate Sleigh flavor based on Rizin settings.

For detailed information on architecture mappings and custom mappers, see [Architecture Mapping](#3.3).

**Sources:** [src/ArchMap.cpp:59-86](), [src/ArchMap.cpp:93-174](), [src/ArchMap.cpp:198-213](), [src/ArchMap.h:14-26]()

## Utility Functions for Rizin Data Access

The bridge components frequently iterate over Rizin's list and vector data structures. The `RizinUtils.h` header provides C++ template wrappers that convert C-style iteration into lambda-based iteration compatible with modern C++ code.

**Available utilities:**
- `rz_list_foreach_cpp<T>(RzList*, lambda)` - Iterate `RzList` with type casting
- `rz_vector_foreach_cpp<T>(RzVector*, lambda)` - Iterate `RzVector` with type casting
- `rz_pvector_foreach_cpp<T>(RzPVector*, lambda)` - Iterate `RzPVector` with type casting and early exit support

**Usage example from RizinScope:**
```cpp
rz_pvector_foreach_cpp<RzAnalysisVar>(&fcn->vars, [&](RzAnalysisVar *var) {
    Datatype *type = arch->getTypeFactory()->fromRzType(var->type, &typeError);
    // ... process variable
    return true; // continue iteration
});
```

**Sources:** [src/RizinUtils.h:12-48](), [src/RizinScope.cpp:204-233]()

## Thread Safety and Core Locking

All bridge components that access Rizin's `RzCore` structure must use `RzCoreLock` to ensure thread-safe access. This RAII wrapper acquires a lock on construction and releases it on destruction.

**Lock usage pattern:**
```cpp
{
    RzCoreLock core(arch->getCore());
    // Safe to access core->analysis, core->flags, core->config, etc.
    RzAnalysisFunction *fcn = rz_analysis_get_function_at(core->analysis, addr);
}
// Lock automatically released
```

The lock is critical because Rizin's data structures are not inherently thread-safe, and the core_ghidra plugin may be called from multiple threads in GUI environments like Cutter.

**Sources:** [src/RizinScope.cpp:100](), [src/RizinTypeFactory.cpp:31](), [src/RizinTypeFactory.cpp:149]()

## Error Handling and Warning Propagation

When bridge components encounter errors during translation (e.g., unknown types, invalid configurations), they use `RizinArchitecture::addWarning()` to log warnings that are displayed to the user alongside the decompiled code. This non-fatal error handling allows partial decompilation even when some symbols or types cannot be fully translated.

**Warning examples:**
- Type conversion failures: "Failed to match type X for variable Y to Decompiler type: error"
- Symbol registration issues: "Variable X extends beyond the stackframe"
- Architecture mismatches: "Failed to match register R for arg A"

**Sources:** [src/RizinScope.cpp:165-168](), [src/RizinScope.cpp:210-211](), [src/RizinTypeFactory.cpp:48-50]()

---

# Page: Symbol Management (RizinScope)

# Symbol Management (RizinScope)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RizinScope.cpp](src/RizinScope.cpp)
- [src/RizinScope.h](src/RizinScope.h)

</details>



## Purpose and Scope

RizinScope serves as the primary adapter between Rizin's analysis database (functions, variables, flags, relocations) and Ghidra's symbol system. It implements Ghidra's `Scope` interface to provide on-demand symbol resolution during decompilation, converting Rizin entities into Ghidra symbols with proper type information, calling conventions, and parameter bindings. 

This page documents the symbol management system. For type conversion between Rizin and Ghidra, see [Type Conversion (RizinTypeFactory)](#3.2). For the overall architecture integration, see [Integration Bridge Components](#3).

## Architecture Overview

### Class Structure and Relationships

RizinScope inherits from Ghidra's `Scope` class and delegates most storage operations to an internal cache. It queries Rizin's analysis data structures on-demand when symbols are not found in the cache.

```mermaid
graph TD
    GhidraScope["ghidra::Scope<br/>(Abstract Base)"]
    RizinScope["RizinScope"]
    ScopeInternal["ghidra::ScopeInternal<br/>(cache)"]
    RizinArch["RizinArchitecture<br/>(arch)"]
    
    GhidraScope -->|"inherits"| RizinScope
    RizinScope -->|"owns"| ScopeInternal
    RizinScope -->|"references"| RizinArch
    
    subgraph "Rizin Data Sources"
        RzAnalysisFunction["RzAnalysisFunction"]
        RzFlagItem["RzFlagItem"]
        RzAnalysisVarGlobal["RzAnalysisVarGlobal"]
        RzBinReloc["RzBinReloc"]
    end
    
    subgraph "Ghidra Symbol Types"
        FunctionSymbol["FunctionSymbol"]
        Symbol["Symbol"]
        LabSymbol["LabSymbol"]
        ExternRefSymbol["ExternRefSymbol"]
    end
    
    RizinScope -->|"queries"| RzAnalysisFunction
    RizinScope -->|"queries"| RzFlagItem
    RizinScope -->|"queries"| RzAnalysisVarGlobal
    RizinScope -->|"queries"| RzBinReloc
    
    RizinScope -->|"creates"| FunctionSymbol
    RizinScope -->|"creates"| Symbol
    RizinScope -->|"creates"| LabSymbol
    RizinScope -->|"creates"| ExternRefSymbol
    
    ScopeInternal -->|"stores"| FunctionSymbol
    ScopeInternal -->|"stores"| Symbol
    ScopeInternal -->|"stores"| LabSymbol
    ScopeInternal -->|"stores"| ExternRefSymbol
```

**Sources:** [src/RizinScope.h:24-96](), [src/RizinScope.cpp:16-28]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `arch` | `RizinArchitecture*` | Reference to parent architecture for accessing Rizin core, type factory, and address spaces |
| `cache` | `ScopeInternal*` | Ghidra internal scope for storing registered symbols and avoiding repeated Rizin queries |
| `next_id` | `std::unique_ptr<uint8>` | Auto-incrementing ID generator for symbol uniqueness |

**Sources:** [src/RizinScope.h:27-31](), [src/RizinScope.cpp:16-23]()

## Symbol Registration System

### Registration Methods

RizinScope provides four specialized registration methods that convert Rizin entities to Ghidra symbols:

```mermaid
graph LR
    subgraph "Registration Entry Points"
        registerFunction["registerFunction()"]
        registerFlag["registerFlag()"]
        registerGlobalVar["registerGlobalVar()"]
        registerRelocTarget["registerRelocTarget()"]
    end
    
    subgraph "Rizin Inputs"
        RzFunc["RzAnalysisFunction*"]
        RzFlag["RzFlagItem*"]
        RzGlobal["RzAnalysisVarGlobal*"]
        RzReloc["RzBinReloc*"]
    end
    
    subgraph "Ghidra Outputs"
        FuncSym["FunctionSymbol*"]
        GenSym["Symbol*"]
    end
    
    RzFunc -->|"fcn"| registerFunction
    RzFlag -->|"flag"| registerFlag
    RzGlobal -->|"glob"| registerGlobalVar
    RzReloc -->|"reloc"| registerRelocTarget
    
    registerFunction -->|"returns"| FuncSym
    registerFlag -->|"returns"| GenSym
    registerGlobalVar -->|"returns"| GenSym
    registerRelocTarget -->|"returns"| FuncSym
    
    FuncSym -->|"stored in"| Cache["cache (ScopeInternal)"]
    GenSym -->|"stored in"| Cache
```

**Sources:** [src/RizinScope.h:33-36](), [src/RizinScope.cpp:98-518]()

### Flag Symbol Registration

Flags are registered with specialized type handling for string constants:

```mermaid
graph TD
    registerFlag["registerFlag(RzFlagItem* flag)"]
    CheckSpace{"flag->space ==<br/>RZ_FLAGS_FS_STRINGS?"}
    GetString["rz_bin_object_get_string_at()"]
    DetermineCharType{"Determine char type<br/>based on encoding"}
    CreateArrayType["arch->types->getTypeArray()"]
    GetCodeType["arch->types->getTypeCode()"]
    CreateSymbol["cache->addSymbol()"]
    SetAttrs["cache->setAttribute()"]
    ReturnSymbol["Return Symbol*"]
    
    registerFlag --> CheckSpace
    CheckSpace -->|"Yes<br/>(string)"| GetString
    CheckSpace -->|"No"| GetCodeType
    GetString --> DetermineCharType
    DetermineCharType -->|"char/char16_t/char32_t"| CreateArrayType
    CreateArrayType --> CreateSymbol
    GetCodeType --> CreateSymbol
    CreateSymbol --> SetAttrs
    SetAttrs --> ReturnSymbol
```

The flag registration handles different string encodings:

| Encoding | Type Used |
|----------|-----------|
| `RZ_STRING_ENC_UTF16LE` / `RZ_STRING_ENC_UTF16BE` | `char16_t` array |
| `RZ_STRING_ENC_UTF32LE` / `RZ_STRING_ENC_UTF32BE` | `char32_t` array |
| Default / ASCII | `char` array |
| Non-string flags | `TypeCode` (function pointer) |

**Sources:** [src/RizinScope.cpp:434-497]()

### Global Variable Registration

Global variables are registered with type conversion:

```mermaid
graph TD
    registerGlobalVar["registerGlobalVar(RzAnalysisVarGlobal* glob)"]
    CheckType{"glob->type<br/>exists?"}
    ConvertType["arch->getTypeFactory()->fromRzType()"]
    TypeSuccess{"Type conversion<br/>successful?"}
    AddWarning["arch->addWarning()"]
    AddSymbol["cache->addSymbol()"]
    SetAttrs["cache->setAttribute(namelock|typelock)"]
    Return["Return Symbol*"]
    
    registerGlobalVar --> CheckType
    CheckType -->|"No"| Return
    CheckType -->|"Yes"| ConvertType
    ConvertType --> TypeSuccess
    TypeSuccess -->|"Failed"| AddWarning
    AddWarning --> Return
    TypeSuccess -->|"Success"| AddSymbol
    AddSymbol --> SetAttrs
    SetAttrs --> Return
```

**Sources:** [src/RizinScope.cpp:499-518]()

## Symbol Query System

### Query Flow and Caching Strategy

RizinScope implements a two-tier lookup system: first checking the cache, then querying Rizin if not found:

```mermaid
graph TD
    QueryStart["Query Request<br/>(address, usepoint)"]
    CheckCache{"Check cache"}
    CacheHit["Return cached symbol"]
    QueryRizin["queryRizin(addr, contain)"]
    CheckFunction["rz_analysis_get_function_at()"]
    CheckGlobal["rz_analysis_var_global_get_byaddr_*()"]
    CheckReloc["rz_core_get_reloc_to()"]
    CheckFlags["rz_flag_get_list()"]
    Register["Register new symbol"]
    StoreCache["Store in cache"]
    ReturnSymbol["Return symbol"]
    ReturnNull["Return nullptr"]
    
    QueryStart --> CheckCache
    CheckCache -->|"Found"| CacheHit
    CheckCache -->|"Not found"| QueryRizin
    QueryRizin --> CheckFunction
    CheckFunction -->|"Found"| Register
    CheckFunction -->|"Not found"| CheckGlobal
    CheckGlobal -->|"Found"| Register
    CheckGlobal -->|"Not found"| CheckReloc
    CheckReloc -->|"Found"| Register
    CheckReloc -->|"Not found"| CheckFlags
    CheckFlags -->|"Found"| Register
    CheckFlags -->|"Not found"| ReturnNull
    Register --> StoreCache
    StoreCache --> ReturnSymbol
```

**Sources:** [src/RizinScope.cpp:520-594](), [src/RizinScope.cpp:596-684]()

### Address Space Handling

The query system handles different address spaces:

```mermaid
graph LR
    Query["queryRizin(Address& addr, bool contain)"]
    CheckSpace{"addr.getSpace()"}
    CodeSpace["DefaultCodeSpace"]
    DataSpace["DefaultDataSpace"]
    OtherSpace["Other space"]
    QueryAbsolute["queryRizinAbsolute(offset, contain)"]
    ReturnNull["return nullptr"]
    
    Query --> CheckSpace
    CheckSpace -->|"Code space"| CodeSpace
    CheckSpace -->|"Data space"| DataSpace
    CheckSpace -->|"Register/Stack/etc"| OtherSpace
    CodeSpace --> QueryAbsolute
    DataSpace --> QueryAbsolute
    OtherSpace --> ReturnNull
```

**Sources:** [src/RizinScope.cpp:574-579]()

### Lookup Operations

RizinScope provides specialized lookup methods with different semantics:

| Method | Purpose | Cache Check | Rizin Query | Contains Match |
|--------|---------|-------------|-------------|----------------|
| `findAddr()` | Find symbol at exact address | Yes | Yes (exact) | No |
| `findContainer()` | Find symbol containing address range | Yes | Yes (contain) | Yes |
| `findFunction()` | Find function at address | Yes | Yes (exact) | No |
| `findCodeLabel()` | Find label within function | Yes | Yes (function labels) | No |
| `findExternalRef()` | Find external reference | Yes | Yes (exact) | No |

**Sources:** [src/RizinScope.cpp:596-684]()

## Function Registration Details

### XML Document Generation

Function registration uses XML internally because Ghidra's public API doesn't support the required scope parenting. The process constructs a complete function descriptor:

```mermaid
graph TD
    Start["registerFunction(RzAnalysisFunction* fcn)"]
    CreateDoc["Create XML Document<br/>name='mapsym'"]
    SetTMode{"ARM 16-bit mode?"}
    SetContext["Set TMode context variable"]
    GetName["Get function name<br/>(handle realnames)"]
    CreateFuncElement["Create <function> element"]
    CreateLocalDb["Create <localdb> element"]
    CreateScope["Create <scope> element"]
    ProcessVars["Process variables"]
    CreatePrototype["Create <prototype> element"]
    DecodeXML["XmlDecode and cache->addMapSym()"]
    Return["Return FunctionSymbol*"]
    
    Start --> CreateDoc
    CreateDoc --> SetTMode
    SetTMode -->|"Yes"| SetContext
    SetTMode -->|"No"| GetName
    SetContext --> GetName
    GetName --> CreateFuncElement
    CreateFuncElement --> CreateLocalDb
    CreateLocalDb --> CreateScope
    CreateScope --> ProcessVars
    ProcessVars --> CreatePrototype
    CreatePrototype --> DecodeXML
    DecodeXML --> Return
```

**Sources:** [src/RizinScope.cpp:98-424]()

### Variable and Parameter Processing

Function variable registration involves complex type handling, calling convention matching, and overlap detection:

```mermaid
graph TD
    IterateVars["Iterate fcn->vars"]
    ConvertType["fromRzType(var->type)"]
    TypeValid{"Type valid &<br/>size > 0?"}
    CheckArg{"Is argument?"}
    ComputeAddr["addrForVar()<br/>(stack/register)"]
    RegisterTrial["params.registerTrial()"]
    CheckOverlap{"Overlaps with<br/>existing var?"}
    SetTypelock["Set typelock=false<br/>(or skip if arg)"]
    DetermineIndex["Determine param index"]
    CreateSymbol["Create <mapsym> element"]
    AddPlaceholder["Add placeholder args<br/>for gaps"]
    
    IterateVars --> ConvertType
    ConvertType --> TypeValid
    TypeValid -->|"No"| IterateVars
    TypeValid -->|"Yes"| CheckArg
    CheckArg -->|"No (local)"| ComputeAddr
    CheckArg -->|"Yes"| ComputeAddr
    ComputeAddr --> RegisterTrial
    RegisterTrial --> CheckOverlap
    CheckOverlap -->|"Yes"| SetTypelock
    CheckOverlap -->|"No"| DetermineIndex
    SetTypelock --> DetermineIndex
    DetermineIndex --> CreateSymbol
    CreateSymbol --> IterateVars
    IterateVars -->|"Done"| AddPlaceholder
```

**Sources:** [src/RizinScope.cpp:200-379]()

### Address Computation for Variables

Variables are mapped to addresses based on storage type:

| Storage Type | Address Calculation |
|--------------|-------------------|
| `RZ_ANALYSIS_VAR_STORAGE_STACK` | `stackSpace` with offset: if `delta >= 0` use `delta`, else `stackSpace->getHighest() + delta + 1` |
| `RZ_ANALYSIS_VAR_STORAGE_REG` | Call `arch->registerAddressFromRizinReg(var->storage.reg)` |
| Other | Invalid address (warning issued) |

**Sources:** [src/RizinScope.cpp:173-198]()

### Calling Convention Integration

The registration process integrates Rizin's calling conventions with Ghidra's ProtoModel:

```mermaid
graph TD
    GetCC["Get fcn->cc"]
    LookupProto["arch->protoModelFromRizinCC(cc)"]
    ProtoFound{"ProtoModel found?"}
    AddWarning["Add warning:<br/>'args may be inaccurate'"]
    ProcessArgs["Process arguments"]
    DeriveInputMap["proto->deriveInputMap(&params)"]
    ValidateParam["proto->possibleInputParam()"]
    GetExtraPop["proto->getExtraPop()"]
    GetReturnAddr["Get return address from proto"]
    CreatePrototypeElement["Create <prototype> element"]
    
    GetCC --> LookupProto
    LookupProto --> ProtoFound
    ProtoFound -->|"No"| AddWarning
    ProtoFound -->|"Yes"| ProcessArgs
    AddWarning --> ProcessArgs
    ProcessArgs --> DeriveInputMap
    DeriveInputMap --> ValidateParam
    ValidateParam --> GetExtraPop
    GetExtraPop --> GetReturnAddr
    GetReturnAddr --> CreatePrototypeElement
```

**Sources:** [src/RizinScope.cpp:161-412]()

### Overlap Detection System

RizinScope detects variable overlaps to prevent decompilation issues:

```mermaid
graph LR
    VarRanges["RangeList varRanges"]
    ComputeRange["Compute var range:<br/>first = addr.getOffset()<br/>last = first + size - 1"]
    CheckOverlap["Check existing ranges"]
    OverlapDetected{"Overlap?"}
    InsertRange["varRanges.insertRange()"]
    SetTypelock["Set typelock=false<br/>(or skip if arg)"]
    
    VarRanges --> ComputeRange
    ComputeRange --> CheckOverlap
    CheckOverlap --> OverlapDetected
    OverlapDetected -->|"No"| InsertRange
    OverlapDetected -->|"Yes"| SetTypelock
    SetTypelock --> InsertRange
```

When overlaps are detected:
- For local variables: set `typelock=false` to allow Ghidra to adjust types
- For arguments: skip registration (prevents decompiler segfaults)
- Warning is issued: `"Detected overlap for variable <name>"`

**Sources:** [src/RizinScope.cpp:170-293]()

## Symbol Lookup Implementation

### findAddr Implementation

Exact address lookup with three-tier fallback:

```mermaid
graph TD
    findAddr["findAddr(addr, usepoint)"]
    CacheFind["cache->findAddr()"]
    ExactMatch{"entry->getAddr()<br/>== addr?"}
    CheckContainer["cache->findContainer()"]
    ContainerFound{"Container found?"}
    QueryRizin["queryRizin(addr, false)"]
    GetMapEntry["sym->getMapEntry(addr)"]
    ValidateExact{"entry->getAddr()<br/>== addr?"}
    ReturnEntry["Return entry"]
    ReturnNull["Return nullptr"]
    
    findAddr --> CacheFind
    CacheFind --> ExactMatch
    ExactMatch -->|"Yes"| ReturnEntry
    ExactMatch -->|"No"| CheckContainer
    CheckContainer --> ContainerFound
    ContainerFound -->|"Yes"| ReturnNull
    ContainerFound -->|"No"| QueryRizin
    QueryRizin --> GetMapEntry
    GetMapEntry --> ValidateExact
    ValidateExact -->|"Yes"| ReturnEntry
    ValidateExact -->|"No"| ReturnNull
```

**Sources:** [src/RizinScope.cpp:596-610]()

### findContainer Implementation

Container lookup validates that the symbol fully contains the requested range:

```mermaid
graph TD
    findContainer["findContainer(addr, size, usepoint)"]
    FindClosest["cache->findClosestFit()"]
    Found{"entry found?"}
    QueryRizin["queryRizin(addr, true)"]
    GetMapEntry["sym->getMapEntry(addr)"]
    ValidateSize["Check if entry contains<br/>addr + size"]
    SizeValid{"last >= addr + size - 1?"}
    ReturnEntry["Return entry"]
    ReturnNull["Return nullptr"]
    
    findContainer --> FindClosest
    FindClosest --> Found
    Found -->|"No"| QueryRizin
    Found -->|"Yes"| ValidateSize
    QueryRizin --> GetMapEntry
    GetMapEntry --> ValidateSize
    ValidateSize --> SizeValid
    SizeValid -->|"Yes"| ReturnEntry
    SizeValid -->|"No"| ReturnNull
```

**Sources:** [src/RizinScope.cpp:612-631]()

### findFunction Implementation

Function lookup with duplicate prevention:

```mermaid
graph TD
    findFunction["findFunction(addr)"]
    CacheCheck["cache->findFunction(addr)"]
    Found{"Function found?"}
    ContainerCheck["cache->findContainer(addr, 1)"]
    AlreadyQueried{"Container exists?"}
    QueryRizin["queryRizin(addr, false)"]
    CastToFuncSym["dynamic_cast<FunctionSymbol*>()"]
    GetFuncdata["sym->getFunction()"]
    ReturnFuncdata["Return Funcdata*"]
    ReturnNull["Return nullptr"]
    
    findFunction --> CacheCheck
    CacheCheck --> Found
    Found -->|"Yes"| ReturnFuncdata
    Found -->|"No"| ContainerCheck
    ContainerCheck --> AlreadyQueried
    AlreadyQueried -->|"Yes (non-function)"| ReturnNull
    AlreadyQueried -->|"No"| QueryRizin
    QueryRizin --> CastToFuncSym
    CastToFuncSym --> GetFuncdata
    GetFuncdata --> ReturnFuncdata
```

The container check prevents re-querying addresses that returned non-function symbols (e.g., a flag or global variable), avoiding duplicate registrations.

**Sources:** [src/RizinScope.cpp:633-650]()

### findCodeLabel Implementation

Code label lookup queries Rizin's function label database:

```mermaid
graph TD
    findCodeLabel["findCodeLabel(addr)"]
    CacheCheck["cache->findCodeLabel(addr)"]
    Found{"Label found?"}
    AddrCheck["cache->findAddr(addr)"]
    AlreadyQueried{"Symbol exists?"}
    GetFunction["rz_analysis_get_fcn_in()"]
    GetLabel["rz_analysis_function_get_label_at()"]
    LabelExists{"Label exists?"}
    AddCodeLabel["cache->addCodeLabel()"]
    ReturnLabel["Return LabSymbol*"]
    ReturnNull["Return nullptr"]
    
    findCodeLabel --> CacheCheck
    CacheCheck --> Found
    Found -->|"Yes"| ReturnLabel
    Found -->|"No"| AddrCheck
    AddrCheck --> AlreadyQueried
    AlreadyQueried -->|"Yes (non-label)"| ReturnNull
    AlreadyQueried -->|"No"| GetFunction
    GetFunction --> GetLabel
    GetLabel --> LabelExists
    LabelExists -->|"Yes"| AddCodeLabel
    LabelExists -->|"No"| ReturnNull
    AddCodeLabel --> ReturnLabel
```

**Sources:** [src/RizinScope.cpp:666-679]()

## Special Handling

### ARM Thumb Mode Context

For ARM 16-bit functions, RizinScope sets the Ghidra context variable `TMode` to indicate Thumb mode:

```mermaid
graph LR
    CheckBits{"fcn->bits == 16 &&<br/>asm.arch == 'arm'?"}
    GetContextDB["arch->getContextDatabase()"]
    SetTMode["cdb->setVariable('TMode', addr, 1)"]
    Continue["Continue registration"]
    
    CheckBits -->|"Yes"| GetContextDB
    CheckBits -->|"No"| Continue
    GetContextDB --> SetTMode
    SetTMode --> Continue
```

**Sources:** [src/RizinScope.cpp:110-113]()

### Realname Handling

RizinScope respects the `flags->realnames` setting to display demangled/real names instead of mangled names:

```mermaid
graph TD
    GetFcnName["fcn_name = fcn->name"]
    CheckRealnames{"core->flags->realnames?"}
    GetFlags["rz_flag_get_list(fcn->addr)"]
    IterateFlags["Iterate flags"]
    CheckSection{"flag->space ==<br/>RZ_FLAGS_FS_SECTIONS?"}
    CheckMatch{"flag->name == fcn->name &&<br/>flag->realname exists?"}
    UseRealname["fcn_name = flag->realname"]
    UseName["fcn_name unchanged"]
    
    GetFcnName --> CheckRealnames
    CheckRealnames -->|"No"| UseName
    CheckRealnames -->|"Yes"| GetFlags
    GetFlags --> IterateFlags
    IterateFlags --> CheckSection
    CheckSection -->|"Yes (skip)"| IterateFlags
    CheckSection -->|"No"| CheckMatch
    CheckMatch -->|"Yes"| UseRealname
    CheckMatch -->|"No"| IterateFlags
```

**Sources:** [src/RizinScope.cpp:116-134]()

### Placeholder Arguments

When gaps exist in the argument index sequence (due to filtered or invalid arguments), RizinScope inserts placeholder arguments to maintain correct parameter ordering:

```mermaid
graph LR
    CheckGaps["Iterate argsByIndex"]
    GapFound{"argsByIndex[i] == nullptr?"}
    GetTrial["params.getTrial(i)"]
    CreateType["arch->types->getBase(trial.getSize())"]
    CreatePlaceholder["Create placeholder symbol:<br/>name='placeholder_i'<br/>typelock=true"]
    NextIndex["Next index"]
    
    CheckGaps --> GapFound
    GapFound -->|"Yes"| GetTrial
    GapFound -->|"No"| NextIndex
    GetTrial --> CreateType
    CreateType --> CreatePlaceholder
    CreatePlaceholder --> NextIndex
```

**Sources:** [src/RizinScope.cpp:352-379]()

---

# Page: Type Conversion (RizinTypeFactory)

# Type Conversion (RizinTypeFactory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RizinTypeFactory.cpp](src/RizinTypeFactory.cpp)
- [src/RizinTypeFactory.h](src/RizinTypeFactory.h)
- [src/RizinUtils.h](src/RizinUtils.h)
- [test/bins/jni-simplified.h](test/bins/jni-simplified.h)

</details>



## Purpose and Scope

The `RizinTypeFactory` class provides bidirectional type conversion between Rizin's type system (`RzType`, `RzBaseType`) and Ghidra's decompiler type system (`ghidra::Datatype`). This conversion is essential for the decompiler to display accurate type information from Rizin's analysis database in decompiled code output.

For information about how converted types are used during symbol registration, see [Symbol Management (RizinScope)](#3.1). For architecture-specific type configurations, see [Architecture Mapping](#3.3).

Sources: [src/RizinTypeFactory.h:1-44](), [src/RizinTypeFactory.cpp:1-308]()

## Class Architecture

`RizinTypeFactory` extends Ghidra's `ghidra::TypeFactory` base class to query Rizin's type database when Ghidra requests type information by name. The class maintains state to handle recursive type definitions and forward declarations.

### Class Hierarchy and Members

```mermaid
classDiagram
    class TypeFactory {
        <<ghidra>>
        +findById(string n, uint8 id, int4 sz)
        +getTypePointer()
        +getTypeArray()
        +getTypeCode()
        +getBase()
        +getTypeStruct()
        +getTypeEnum()
        +getTypedef()
    }
    
    class RizinTypeFactory {
        -RizinArchitecture* arch
        -set~Datatype*~ prototypes
        +fromRzType(RzType* ctype)
        -fromRzTypeInternal(RzType* ctype, bool prototype, bool refd)
        -queryRizin(string n, StackTypes& stack_types, bool prototype)
        -addRizinStruct(RzBaseType* type, StackTypes& stack_types, bool prototype)
        -addRizinEnum(RzBaseType* type)
        -addRizinTypedef(RzBaseType* type, StackTypes& stack_types)
        -addRizinAtomicType(RzBaseType* type, StackTypes& stack_types)
        -findById(string n, uint8 id, int4 sz, StackTypes& stack_types, bool prototype)
        -findByName(string n, StackTypes& stack_types, bool prototype)
    }
    
    class RizinArchitecture {
        +getCore() RzCore*
        +addWarning(string msg)
        +getDefaultCodeSpace()
        +protoModelFromRizinCC(string cc)
    }
    
    TypeFactory <|-- RizinTypeFactory
    RizinTypeFactory --> RizinArchitecture : uses
```

Sources: [src/RizinTypeFactory.h:15-42](), [src/RizinTypeFactory.cpp:14-22]()

### Key Member Variables

| Member | Type | Purpose |
|--------|------|---------|
| `arch` | `RizinArchitecture*` | Pointer to parent architecture for accessing Rizin core and configuration |
| `prototypes` | `std::set<ghidra::Datatype*>` | Tracks types that have been created as prototypes (incomplete definitions) to support forward declarations |
| `StackTypes` | `std::set<std::string>` (typedef) | Tracks type names currently being converted to detect and prevent infinite recursion |

Sources: [src/RizinTypeFactory.h:18-22](), [src/RizinTypeFactory.cpp:24-79]()

## Type Conversion Flow

The type conversion process begins with `fromRzType()`, which handles all `RzType` kinds and delegates to specialized converters for base types.

### Conversion Entry Points

```mermaid
flowchart TD
    fromRzType["fromRzType(RzType* ctype)"] --> fromRzTypeInternal["fromRzTypeInternal(ctype, error, stack_types,<br/>prototype=false, refd=false)"]
    
    fromRzTypeInternal --> CheckKind{"ctype->kind"}
    
    CheckKind -->|"IDENTIFIER"| FindByName["findByName(name, stack_types, prototype)"]
    CheckKind -->|"POINTER"| RecursePointer["Recurse: fromRzTypeInternal(pointer.type, ..., refd=true)"]
    CheckKind -->|"ARRAY"| RecurseArray["Recurse: fromRzTypeInternal(array.type, ...)"]
    CheckKind -->|"CALLABLE"| ProcessCallable["Process callable signature"]
    
    FindByName --> findById["findById(name, id, sz, stack_types, prototype)"]
    findById --> CheckCache{"Type in cache?"}
    CheckCache -->|"Yes (not prototype)"| ReturnCached["Return cached Datatype"]
    CheckCache -->|"No or prototype"| queryRizin["queryRizin(name, stack_types, prototype)"]
    
    queryRizin --> CheckStack{"name in stack_types?"}
    CheckStack -->|"Yes"| WarnRecursion["addWarning('Recursion detected')<br/>return nullptr"]
    CheckStack -->|"No"| InsertStack["stack_types.insert(name)"]
    
    InsertStack --> GetRzBaseType["rz_type_db_get_base_type(typedb, name)"]
    GetRzBaseType --> RouteKind{"type->kind"}
    
    RouteKind -->|"STRUCT"| addRizinStruct["addRizinStruct(type, stack_types, prototype)"]
    RouteKind -->|"ENUM"| addRizinEnum["addRizinEnum(type)"]
    RouteKind -->|"TYPEDEF"| addRizinTypedef["addRizinTypedef(type, stack_types)"]
    RouteKind -->|"ATOMIC"| addRizinAtomicType["addRizinAtomicType(type, stack_types)"]
    
    addRizinStruct --> EraseStack["stack_types.erase(name)"]
    addRizinEnum --> EraseStack
    addRizinTypedef --> EraseStack
    addRizinAtomicType --> EraseStack
    
    RecursePointer --> getTypePointer["getTypePointer(size, sub_type, wordsize)"]
    RecurseArray --> getTypeArray["getTypeArray(count, sub_type)"]
    ProcessCallable --> getTypeCode["getTypeCode(proto_model, return_type, param_types)"]
    
    ReturnCached --> Return["Return Datatype*"]
    EraseStack --> Return
    getTypePointer --> Return
    getTypeArray --> Return
    getTypeCode --> Return
    WarnRecursion --> Return
```

Sources: [src/RizinTypeFactory.cpp:208-307](), [src/RizinTypeFactory.cpp:155-203]()

### RzType Kind Handling

The `fromRzTypeInternal()` method handles four `RzType` kinds:

| RzType Kind | Handling | Code Reference |
|-------------|----------|----------------|
| `RZ_TYPE_KIND_IDENTIFIER` | Looks up named type via `findByName()`, validates kind (struct/enum/union), unions are rejected | [src/RizinTypeFactory.cpp:212-241]() |
| `RZ_TYPE_KIND_POINTER` | Recursively converts pointed-to type, creates `TypePointer` with architecture word size | [src/RizinTypeFactory.cpp:242-249]() |
| `RZ_TYPE_KIND_ARRAY` | Recursively converts element type, creates `TypeArray` with element count | [src/RizinTypeFactory.cpp:250-256]() |
| `RZ_TYPE_KIND_CALLABLE` | Converts return type and parameter types, resolves calling convention, creates `TypeCode` | [src/RizinTypeFactory.cpp:257-299]() |

Sources: [src/RizinTypeFactory.cpp:208-302]()

## Recursion Detection Mechanism

The `StackTypes` mechanism prevents infinite recursion when converting self-referential types like linked lists or trees.

### Recursion Detection Flow

```mermaid
stateDiagram-v2
    [*] --> CheckStack: fromRzType("Node")
    
    CheckStack --> InsertStack: "Node" not in stack_types
    InsertStack --> ConvertStruct: stack_types.insert("Node")
    
    ConvertStruct --> ProcessMember1: Convert member "data"
    ProcessMember1 --> ProcessMember2: Success
    
    ProcessMember2 --> RecursiveCall: Convert member "next"<br/>type = "Node*"
    RecursiveCall --> CheckPointer: fromRzTypeInternal(pointer)
    CheckPointer --> RecursiveIdentifier: Recurse for "Node"
    
    RecursiveIdentifier --> DetectRecursion: "Node" already in stack_types!
    DetectRecursion --> ReturnCached: Return cached prototype<br/>from first call
    
    ReturnCached --> CreatePointer: Create pointer to prototype
    CreatePointer --> FinishStruct: Complete struct with pointer member
    FinishStruct --> EraseStack: stack_types.erase("Node")
    EraseStack --> [*]: Return completed type
```

Sources: [src/RizinTypeFactory.cpp:155-189](), [src/RizinTypeFactory.h:18]()

### Prototype vs Full Type Creation

The `prototype` parameter controls whether a type is created fully or as a forward declaration:

- **`prototype=false`**: Creates the complete type with all members/fields populated
- **`prototype=true`**: Creates a minimal type definition (struct shell without fields)
- **`refd=true`**: Indicates type is referenced through a pointer, allowing prototype use

When a typedef or member references a struct by pointer, the system:
1. Calls `fromRzTypeInternal()` with `prototype=true, refd=true` to get a shell struct
2. Stores the shell in the `prototypes` set
3. Later calls again with `prototype=false` to fill in the struct fields
4. Removes the struct from the `prototypes` set

Sources: [src/RizinTypeFactory.cpp:205-207](), [src/RizinTypeFactory.cpp:34-39](), [src/RizinTypeFactory.cpp:114-119]()

## Base Type Converters

Four specialized methods handle conversion of Rizin base types (`RzBaseType`) to Ghidra datatypes.

### Struct Conversion: addRizinStruct

Converts `RZ_BASE_TYPE_KIND_STRUCT` by iterating through members and creating a `TypeStruct`:

```mermaid
flowchart TD
    Start["addRizinStruct(RzBaseType* type, StackTypes& stack_types, bool prototype)"] --> CheckPrototype{"prototype?"}
    
    CheckPrototype -->|"true"| GetShell["getTypeStruct(type->name)"]
    GetShell --> AddToProtos["prototypes.insert(struct)"]
    AddToProtos --> ReturnShell["return struct shell"]
    
    CheckPrototype -->|"false"| GetStruct["r = getTypeStruct(type->name)"]
    GetStruct --> RemoveProto["prototypes.erase(r)"]
    
    RemoveProto --> IterMembers["Iterate struct_data.members"]
    IterMembers --> ForEachMember["For each RzTypeStructMember"]
    
    ForEachMember --> ConvertMemberType["member_type = fromRzType(member->type, ..., stack_types)"]
    ConvertMemberType --> CheckSuccess{"Conversion<br/>successful?"}
    
    CheckSuccess -->|"No"| LogWarning["addWarning('Failed to match type ... of member ...')"]
    LogWarning --> NextMember
    
    CheckSuccess -->|"Yes"| CreateField["Create TypeField:<br/>- offset (tracked manually)<br/>- name (member->name)<br/>- type (member_type)"]
    CreateField --> AddToList["fields.push_back(tf)"]
    AddToList --> UpdateOffset["offset += member type bitsize / 8"]
    UpdateOffset --> NextMember["Next member"]
    
    NextMember --> CheckDone{"More members?"}
    CheckDone -->|"Yes"| ForEachMember
    CheckDone -->|"No"| SetFields["setFields(fields, r, 0, 0)"]
    
    SetFields --> ReturnStruct["return r"]
    ReturnShell --> End["Return"]
    ReturnStruct --> End
```

**Key Details:**
- Member offsets are tracked manually by accumulating type sizes (assumes packed structs)
- Failed member type conversions generate warnings but don't abort the entire struct
- Uses `rz_vector_foreach_cpp` template helper to iterate members

Sources: [src/RizinTypeFactory.cpp:24-79]()

### Enum Conversion: addRizinEnum

Converts `RZ_BASE_TYPE_KIND_ENUM` by extracting case names and values:

```mermaid
flowchart LR
    Start["addRizinEnum(RzBaseType* type)"] --> CreateVectors["Create vectors:<br/>- namelist<br/>- vallist<br/>- assignlist"]
    CreateVectors --> Iterate["Iterate enum_data.cases"]
    Iterate --> ForEach["For each RzTypeEnumCase"]
    ForEach --> AddCase["namelist.push_back(case->name)<br/>vallist.push_back(case->val)<br/>assignlist.push_back(true)"]
    AddCase --> CheckMore{"More cases?"}
    CheckMore -->|"Yes"| ForEach
    CheckMore -->|"No"| CheckEmpty{"namelist empty?"}
    CheckEmpty -->|"Yes"| ReturnNull["return nullptr"]
    CheckEmpty -->|"No"| GetEnum["enumType = getTypeEnum(type->name)"]
    GetEnum --> SetValues["setEnumValues(namelist, vallist, assignlist, enumType)"]
    SetValues --> Return["return enumType"]
    ReturnNull --> End["End"]
    Return --> End
```

**Key Details:**
- All enum values have `assignlist[i] = true` because Rizin enums always have explicit values
- Empty enums return `nullptr`
- Errors during `setEnumValues()` are caught and logged as warnings

Sources: [src/RizinTypeFactory.cpp:81-107]()

### Typedef Conversion: addRizinTypedef

Converts `RZ_BASE_TYPE_KIND_TYPEDEF` by resolving the aliased type:

```mermaid
flowchart TD
    Start["addRizinTypedef(RzBaseType* type, StackTypes& stack_types)"] --> CheckType{"type->type<br/>exists?"}
    CheckType -->|"No"| ReturnNull1["return nullptr"]
    CheckType -->|"Yes"| FirstResolve["resolved = fromRzTypeInternal(type->type, ..., stack_types,<br/>prototype=true, refd=false)"]
    FirstResolve --> CheckResolved{"resolved?"}
    CheckResolved -->|"No"| ReturnNull2["return nullptr"]
    CheckResolved -->|"Yes"| CreateTypedef["typedefd = getTypedef(resolved, type->name, 0, 0)"]
    CreateTypedef --> SecondResolve["fromRzTypeInternal(type->type, ..., stack_types,<br/>prototype=false, refd=false)"]
    SecondResolve --> Return["return typedefd"]
    ReturnNull1 --> End["End"]
    ReturnNull2 --> End
    Return --> End
```

**Key Details:**
- Calls `fromRzTypeInternal()` twice: first with `prototype=true` to avoid recursion, then with `prototype=false` to fully create the aliased type
- This two-phase approach handles cases like `typedef struct Node* NodePtr;` where the struct may reference itself

Sources: [src/RizinTypeFactory.cpp:109-120]()

### Atomic Type Conversion: addRizinAtomicType

Converts `RZ_BASE_TYPE_KIND_ATOMIC` by mapping Rizin type classes to Ghidra metatypes:

```mermaid
flowchart TD
    Start["addRizinAtomicType(RzBaseType* type, StackTypes& stack_types)"] --> Validate{"Valid type?<br/>name && size >= 8"}
    Validate -->|"No"| Warning["addWarning('Invalid atomic type ...')"]
    Warning --> ReturnNull["return nullptr"]
    Validate -->|"Yes"| GetTypeclass["tc = rz_base_type_typeclass(typedb, type)"]
    GetTypeclass --> MapMetatype["mt = metatypeOfTypeclass(tc)"]
    MapMetatype --> GetBase["return getBase(type->size / 8, mt, type->name)"]
    ReturnNull --> End["End"]
    GetBase --> End
```

**Type Class Mapping Table:**

| RzTypeTypeclass | Ghidra Metatype | Description |
|-----------------|-----------------|-------------|
| `RZ_TYPE_TYPECLASS_NUM`<br/>`RZ_TYPE_TYPECLASS_INTEGRAL`<br/>`RZ_TYPE_TYPECLASS_INTEGRAL_UNSIGNED` | `TYPE_UINT` | Unsigned integer types |
| `RZ_TYPE_TYPECLASS_INTEGRAL_SIGNED` | `TYPE_INT` | Signed integer types |
| `RZ_TYPE_TYPECLASS_FLOATING` | `TYPE_FLOAT` | Floating-point types |
| `RZ_TYPE_TYPECLASS_NONE` | `TYPE_VOID` | Void type |
| Other | `TYPE_UNKNOWN` | Unknown/unsupported type |

Sources: [src/RizinTypeFactory.cpp:141-153](), [src/RizinTypeFactory.cpp:122-139]()

## Callable Type Conversion

Function signature types (`RZ_TYPE_KIND_CALLABLE`) require special handling to extract return type, parameter types, and calling convention.

### Callable Conversion Process

```mermaid
flowchart TD
    Start["Process RZ_TYPE_KIND_CALLABLE"] --> GetCC["pm = arch->protoModelFromRizinCC(callable->cc)"]
    GetCC --> CheckPM{"pm valid?"}
    CheckPM -->|"No"| GetDefault["cc = rz_analysis_cc_default(analysis)<br/>pm = arch->protoModelFromRizinCC(cc)"]
    GetDefault --> CheckPM2{"pm valid?"}
    CheckPM2 -->|"No"| Error["*error = 'Failed to get calling convention...'<br/>return nullptr"]
    CheckPM -->|"Yes"| ConvertReturn
    CheckPM2 -->|"Yes"| ConvertReturn["outtype = fromRzTypeInternal(callable->ret, ...)"]
    ConvertReturn --> CheckReturnSuccess{"outtype valid?"}
    CheckReturnSuccess -->|"No"| Error
    CheckReturnSuccess -->|"Yes"| IterateParams["Iterate callable->args (RzPVector)"]
    IterateParams --> ForEachArg["For each RzCallableArg"]
    ForEachArg --> ConvertArg["at = fromRzTypeInternal(arg->type, ...)"]
    ConvertArg --> CheckArgSuccess{"at valid?"}
    CheckArgSuccess -->|"No"| Error
    CheckArgSuccess -->|"Yes"| AddParam["intypes.push_back(at)"]
    AddParam --> MoreArgs{"More args?"}
    MoreArgs -->|"Yes"| ForEachArg
    MoreArgs -->|"No"| CreateTypeCode["return getTypeCode(pm, outtype, intypes, false)"]
    CreateTypeCode --> End["End"]
    Error --> End
```

**Key Details:**
- Calling convention resolution tries `callable->cc` first, then falls back to default
- The `dotdotdot` parameter (varargs) is hardcoded to `false` (may be supported when Rizin adds vararg callables)
- All parameter types must convert successfully or the entire callable conversion fails

Sources: [src/RizinTypeFactory.cpp:257-299]()

## Integration with RizinArchitecture

`RizinTypeFactory` is owned by `RizinArchitecture` and uses it for several operations:

```mermaid
flowchart LR
    subgraph "RizinTypeFactory Operations"
        QueryDB["Query Type Database"]
        LogWarnings["Log Warnings"]
        GetSpaceInfo["Get Address Space Info"]
        ResolveCC["Resolve Calling Convention"]
    end
    
    subgraph "RizinArchitecture Services"
        GetCore["getCore()<br/>→ RzCore*"]
        AddWarning["addWarning(string msg)<br/>→ void"]
        GetDefaultCodeSpace["getDefaultCodeSpace()<br/>→ AddrSpace*"]
        ProtoModelFromCC["protoModelFromRizinCC(string cc)<br/>→ ProtoModel*"]
    end
    
    QueryDB --> GetCore
    LogWarnings --> AddWarning
    GetSpaceInfo --> GetDefaultCodeSpace
    ResolveCC --> ProtoModelFromCC
```

**Usage Examples:**
- `RzCoreLock core(arch->getCore())` - Acquires Rizin core lock for thread-safe access
- `arch->addWarning("Failed to match type...")` - Reports type conversion issues to user
- `arch->getDefaultCodeSpace()` - Gets pointer size for architecture
- `arch->protoModelFromRizinCC(cc)` - Converts Rizin calling convention string to Ghidra ProtoModel

Sources: [src/RizinTypeFactory.cpp:31](), [src/RizinTypeFactory.cpp:48-50](), [src/RizinTypeFactory.cpp:247-248](), [src/RizinTypeFactory.cpp:260-277]()

## Thread Safety

Type conversion operations acquire `RzCoreLock` before accessing Rizin's type database to ensure thread-safe access to shared Rizin state. This lock is acquired at multiple points:

- In `addRizinStruct()` when iterating struct members [src/RizinTypeFactory.cpp:31]()
- In `addRizinAtomicType()` when querying type class [src/RizinTypeFactory.cpp:149]()
- In `queryRizin()` when looking up base types [src/RizinTypeFactory.cpp:165]()
- In callable conversion when getting default calling convention [src/RizinTypeFactory.cpp:263](), [src/RizinTypeFactory.cpp:270]()

Sources: [src/RizinTypeFactory.cpp:31](), [src/RizinTypeFactory.cpp:149](), [src/RizinTypeFactory.cpp:165](), [src/RizinTypeFactory.cpp:263-271]()

## Utility Templates

The conversion process uses C++ template helpers from `RizinUtils.h` to iterate over Rizin's C data structures:

| Template Function | Purpose | Code Reference |
|-------------------|---------|----------------|
| `rz_vector_foreach_cpp<T>` | Iterate `RzVector` with type-safe callback | [src/RizinUtils.h:30-37]() |
| `rz_pvector_foreach_cpp<T>` | Iterate `RzPVector` with early-exit support | [src/RizinUtils.h:39-48]() |

**Example Usage:**
```cpp
rz_vector_foreach_cpp<RzTypeStructMember>(&type->struct_data.members, [&](RzTypeStructMember *member) {
    // Process member
});
```

Sources: [src/RizinTypeFactory.cpp:41-70](), [src/RizinTypeFactory.cpp:87-93](), [src/RizinTypeFactory.cpp:286-297](), [src/RizinUtils.h:30-48]()

## Error Handling

The type factory handles errors at multiple levels:

1. **Recursion Detection**: Returns `nullptr` and logs warning when circular reference detected
2. **Missing Types**: Returns `nullptr` when type not found in Rizin database  
3. **Conversion Failures**: Returns `nullptr` and optionally sets error string for caller
4. **Member Failures**: In structs, logs warning but continues with remaining members
5. **Callable Failures**: Returns `nullptr` if any parameter fails to convert

All errors are reported through `arch->addWarning()` to provide diagnostic information without crashing the decompilation process.

Sources: [src/RizinTypeFactory.cpp:158-161](), [src/RizinTypeFactory.cpp:223-226](), [src/RizinTypeFactory.cpp:46-51](), [src/RizinTypeFactory.cpp:272-276]()

---

# Page: Architecture Mapping

# Architecture Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)

</details>



## Purpose and Scope

The Architecture Mapping system translates Rizin's architecture configuration settings into Ghidra Sleigh language identifiers. This translation is necessary because Rizin and Ghidra use different naming conventions and configuration approaches for processor architectures. The `ArchMap` component bridges this gap, enabling the Sleigh disassembly and analysis plugins to initialize Ghidra's processor specifications correctly.

This document covers the Sleigh ID format, architecture mapping tables, the mapper class system, and compiler detection. For information about how Sleigh specifications are compiled and loaded, see [Processor Specifications](#5.3). For details on how Sleigh is used for disassembly, see [Sleigh Assembly Plugin](#2.2).

**Sources:** [src/ArchMap.h:14-24](), [src/ArchMap.cpp:1-241]()

---

## Sleigh Language ID Format

Ghidra identifies processor specifications using a structured string format called a Sleigh ID. The format consists of five colon-separated components:

```
processor:endian:bits:flavor:compiler
```

| Component | Description | Example Values |
|-----------|-------------|----------------|
| `processor` | Processor family name | `x86`, `ARM`, `AARCH64`, `MIPS`, `PowerPC` |
| `endian` | Byte order | `LE` (little-endian), `BE` (big-endian) |
| `bits` | Address space size | `16`, `32`, `64` |
| `flavor` | Architecture variant | `default`, `v7`, `v8A`, `Real Mode` |
| `compiler` | Compiler convention | `gcc`, `windows`, or empty string |

**Example Sleigh IDs:**
- `x86:LE:64:default:gcc` - 64-bit x86 with GCC conventions
- `ARM:LE:32:v7:` - 32-bit ARM v7 with no specific compiler
- `AARCH64:BE:64:v8A:` - 64-bit ARM v8 big-endian
- `MIPS:BE:32:default:gcc` - 32-bit MIPS big-endian with GCC conventions

The `SleighIdFromCore()` function constructs these identifiers from Rizin's configuration variables (`asm.arch`, `asm.bits`, `cfg.bigendian`, `asm.cpu`, etc.) and binary format information.

**Sources:** [src/ArchMap.cpp:78-84](), [src/ArchMap.cpp:235-236]()

---

## Architecture Translation Flow

The following diagram illustrates how Rizin configuration flows through the ArchMap system to produce a Sleigh ID:

```mermaid
flowchart TD
    RzConfig["RzCore Configuration<br/>asm.arch, asm.bits,<br/>cfg.bigendian, asm.cpu"]
    BinFormat["Binary Format<br/>RzBinInfo->rclass"]
    
    SleighIdFromCore["SleighIdFromCore()<br/>Main Entry Point"]
    
    CheckArch{"asm.arch == 'ghidra'?"}
    
    SleighAsmPath["SleighIdFromSleighAsmConfig()<br/>Direct Sleigh Config"]
    
    ArchMapLookup["arch_map.find(asm.arch)<br/>Lookup ArchMapper"]
    
    ArchMapperMap["ArchMapper::Map()<br/>Apply Mappers"]
    
    ProcessorMapper["arch.Map(core)<br/>Get Processor"]
    EndianMapper["big_endian.Map(core)<br/>Get Endian"]
    BitsMapper["bits.Map(core)<br/>Get Bits"]
    FlavorMapper["flavor.Map(core)<br/>Get Flavor"]
    
    CompilerFromCore["CompilerFromCore()<br/>Detect Compiler"]
    
    CompilerMapLookup["compiler_map.find(rclass)<br/>Format -> Compiler"]
    
    SleighID["Sleigh ID String<br/>processor:endian:bits:flavor:compiler"]
    
    RzConfig --> SleighIdFromCore
    SleighIdFromCore --> CheckArch
    
    CheckArch -->|Yes| SleighAsmPath
    CheckArch -->|No| ArchMapLookup
    
    ArchMapLookup --> ArchMapperMap
    
    ArchMapperMap --> ProcessorMapper
    ArchMapperMap --> EndianMapper
    ArchMapperMap --> BitsMapper
    ArchMapperMap --> FlavorMapper
    ArchMapperMap --> CompilerFromCore
    
    BinFormat --> CompilerFromCore
    CompilerFromCore --> CompilerMapLookup
    
    ProcessorMapper --> SleighID
    EndianMapper --> SleighID
    BitsMapper --> SleighID
    FlavorMapper --> SleighID
    CompilerMapLookup --> SleighID
    
    SleighAsmPath --> SleighID
```

**Sources:** [src/ArchMap.cpp:198-213](), [src/ArchMap.cpp:222-240](), [src/ArchMap.cpp:182-196]()

---

## Architecture Mapping Table

The `arch_map` static map defines how each Rizin architecture name translates to Sleigh parameters. Many architectures use custom lambda functions to determine the correct Sleigh ID based on additional configuration like `asm.bits` or `asm.cpu`.

### Supported Architectures

| Rizin Arch | Sleigh Processor | Special Mapping Logic |
|------------|------------------|----------------------|
| `x86` | `x86` | Flavor is `Real Mode` for 16-bit, `default` otherwise |
| `arm` | `ARM` or `AARCH64` | Processor changes at 64-bit; flavor is `v7` (32-bit) or `v8A` (64-bit) |
| `mips` | `MIPS` | Direct mapping |
| `ppc` | `PowerPC` | Direct mapping |
| `sparc` | `sparc` | Direct mapping |
| `m68k` | `68000` | Flavor varies based on `asm.cpu`: `MC68020`, `MC68030`, `Coldfire` |
| `avr` | `avr8` or `avr32a` | Processor and bits change at 32-bit boundary |
| `pic` | `PIC-12`, `PIC-16`, `PIC-18` | Both processor and flavor determined by `analysis.cpu` |
| `v850` | `V850` | Fixed 32-bit |
| `dalvik` | `Dalvik` | Direct mapping |
| `6502` | `6502` | Fixed 16-bit |
| `8051` | `8051` | Fixed 16-bit, big-endian |
| `java` | `JVM` | Big-endian, variable bits |
| `hppa` | `pa-risc` | Direct mapping |
| `sh` | `SuperH4` | Direct mapping |
| `msp430` | `TI_MSP430` | Direct mapping |
| `tricore` | `tricore` | Direct mapping |

**Sources:** [src/ArchMap.cpp:93-174]()

### Custom Mapping Examples

**x86 Real Mode Detection:**
```cpp
{ "x86", { "x86", CUSTOM_FLAVOR((RzCore *core) {
    return BITS == 16 ? "Real Mode" : "default";
}) } }
```
When `asm.bits` is 16, the flavor becomes `Real Mode` to use Ghidra's 16-bit x86 specification.

**ARM/AARCH64 Selection:**
```cpp
{ "arm",
  { CUSTOM_BASEID((RzCore *core) { return BITS == 64 ? "AARCH64" : "ARM"; }),
    CUSTOM_FLAVOR((RzCore *core) { return BITS == 64 ? "v8A" : "v7"; }),
    CUSTOM_BITS((RzCore *core) { return BITS == 64 ? 64 : 32; }) } }
```
The processor name, flavor, and bits all change based on whether `asm.bits` is 64.

**Motorola 68k Variants:**
```cpp
{ "m68k",
  { "68000", CUSTOM_FLAVOR((RzCore *core) {
      const char *cpu = rz_config_get(core->config, "asm.cpu");
      if (!cpu) return "default";
      if (strcmp(cpu, "68020") == 0) return "MC68020";
      if (strcmp(cpu, "68030") == 0) return "MC68030";
      if (strcmp(cpu, "68060") == 0) return "Coldfire";
      return "default";
  }), 32 } }
```
The flavor is determined by the `asm.cpu` configuration variable, allowing selection of specific 68k variants.

**Sources:** [src/ArchMap.cpp:94-96](), [src/ArchMap.cpp:123-127](), [src/ArchMap.cpp:108-121]()

---

## Mapper Class System

The ArchMap implementation uses a template-based mapper system that provides flexibility in how configuration values are determined. Mappers can hold either constant values or functions that query the `RzCore` at runtime.

```mermaid
classDiagram
    class BaseMapper~T~ {
        -function~T(RzCore*)~ func
        +BaseMapper(function~T(RzCore*)~)
        +BaseMapper(T constant)
        +T Map(RzCore* core)
    }
    
    class Mapper~ut64~ {
        +using BaseMapper~ut64~
    }
    
    class Mapper~bool~ {
        +using BaseMapper~bool~
    }
    
    class Mapper~string~ {
        +using BaseMapper~string~
        +Mapper(const char* constant)
    }
    
    class ArchMapper {
        -Mapper~string~ arch
        -Mapper~string~ flavor
        -Mapper~bool~ big_endian
        -Mapper~ut64~ bits
        +ArchMapper(...)
        +string Map(RzCore* core)
    }
    
    BaseMapper~T~ <|-- Mapper~ut64~
    BaseMapper~T~ <|-- Mapper~bool~
    BaseMapper~T~ <|-- Mapper~string~
    
    ArchMapper *-- Mapper~string~
    ArchMapper *-- Mapper~bool~
    ArchMapper *-- Mapper~ut64~
```

### Mapper Template Classes

**`BaseMapper<T>`** is the base template that stores either a constant value or a function. When `Map(core)` is called, it evaluates the function or returns the constant.

```cpp
// Example: Constant mapper
Mapper<ut64> bits_constant(32);  // Always returns 32

// Example: Function mapper
Mapper<bool> big_endian_func([](RzCore *core) {
    return rz_config_get_i(core->config, "cfg.bigendian") != 0;
});
```

**Default Mappers** are provided for common cases:
- `big_endian_mapper_default` - Reads `cfg.bigendian` configuration
- `bits_mapper_default` - Reads `asm.bits` configuration

**Sources:** [src/ArchMap.cpp:14-50](), [src/ArchMap.cpp:52-57]()

### ArchMapper Class

The `ArchMapper` class combines four mappers to produce a complete Sleigh ID:

| Field | Type | Purpose |
|-------|------|---------|
| `arch` | `Mapper<string>` | Determines processor name |
| `flavor` | `Mapper<string>` | Determines architecture variant |
| `big_endian` | `Mapper<bool>` | Determines endianness |
| `bits` | `Mapper<ut64>` | Determines address space size |

The `ArchMapper::Map()` method concatenates these components with the compiler name:

```
return arch.Map(core) + ":" + 
       (big_endian.Map(core) ? "BE" : "LE") + ":" +
       to_string(bits.Map(core)) + ":" + flavor.Map(core) + ":" +
       CompilerFromCore(core);
```

**Sources:** [src/ArchMap.cpp:59-85]()

---

## Compiler Detection

The `CompilerFromCore()` function determines the compiler convention based on the binary format. This information is appended to the Sleigh ID and affects calling conventions, register usage, and other ABI details.

```mermaid
flowchart LR
    RzCore --> RzBin
    RzBin --> RzBinObject["rz_bin_cur_object()"]
    RzBinObject --> RzBinInfo["rz_bin_object_get_info()"]
    RzBinInfo --> RClass["info->rclass"]
    
    RClass --> CompilerMap["compiler_map<br/>lookup"]
    
    CompilerMap --> |"elf"| GCC["gcc"]
    CompilerMap --> |"pe"| Windows["windows"]
    CompilerMap --> |"mach0"| GCC2["gcc"]
    CompilerMap --> |"other"| Empty["empty string"]
```

### Compiler Mapping Table

| Binary Format (`rclass`) | Compiler String |
|-------------------------|----------------|
| `elf` | `gcc` |
| `pe` | `windows` |
| `mach0` | `gcc` |
| Others | ` ` (empty) |

If the binary object is not available or the format is unrecognized, an empty string is returned. This allows Ghidra to use default calling conventions.

**Sources:** [src/ArchMap.cpp:176-196]()

---

## Sleigh Plugin Direct Configuration

When `asm.arch` is set to `"ghidra"`, the architecture mapping bypasses the `arch_map` table and calls `SleighIdFromSleighAsmConfig()` instead. This function provides direct control over the Sleigh ID.

The function accepts a CPU string that can be:

1. **Complete Sleigh ID** (contains `:`): Used directly
   - Example: `"x86:LE:64:default:gcc"`

2. **Short-form processor name**: Matched against available language descriptions
   - Example: `"x86"` → expands to `"x86:LE:64:default"` based on `bits` and `bigendian` parameters
   - Case-insensitive matching against processor names in loaded `.sla` files

The function queries the available Sleigh language descriptions using `SleighArchitecture::getLanguageDescriptions()` and performs case-insensitive matching on processor names.

**Sources:** [src/ArchMap.cpp:198-213](), [src/ArchMap.cpp:222-240](), [src/ArchMap.cpp:215-220]()

---

## Usage by Plugins

The ArchMap functions are called by multiple plugins during initialization:

### Assembly Plugin (asm_ghidra)

The Sleigh assembly plugin calls `SleighIdFromCore()` when initializing the `SleighAsm` disassembler. This ensures the Sleigh engine loads the correct processor specification for disassembly operations.

### Analysis Plugin (analysis_ghidra)

The Sleigh analysis plugin calls `SleighIdFromCore()` when setting up instruction semantic analysis. This ensures pcode generation and ESIL translation use the correct processor semantics.

### Core Plugin (core_ghidra)

The core decompilation plugin uses `SleighIdFromCore()` when constructing a `RizinArchitecture` instance. The Sleigh ID is passed to Ghidra's decompiler to configure the target architecture for decompilation.

All three plugins share the same architecture configuration by calling the same `SleighIdFromCore()` function, ensuring consistency across disassembly, analysis, and decompilation.

**Sources:** [src/ArchMap.h:14-24](), [src/ArchMap.cpp:198-213]()

---

## API Reference

### Primary Functions

**`SleighIdFromCore(RzCore *core)`**
- **Purpose**: Main entry point for architecture translation
- **Returns**: Sleigh ID string in format `processor:endian:bits:flavor:compiler`
- **Behavior**: 
  - If `asm.arch == "ghidra"`, delegates to `SleighIdFromSleighAsmConfig()`
  - Otherwise, looks up architecture in `arch_map` and applies mappers
  - Throws `LowlevelError` if architecture not found in map

**`SleighIdFromSleighAsmConfig(const char *cpu, int bits, bool bigendian, const vector<LanguageDescription> &langs)`**
- **Purpose**: Translate Sleigh plugin-specific configuration to Sleigh ID
- **Parameters**:
  - `cpu`: Processor name or complete Sleigh ID
  - `bits`: Address space size
  - `bigendian`: Endianness flag
  - `langs`: Available language descriptions from Sleigh
- **Returns**: Sleigh ID string or empty string if not found

**`CompilerFromCore(RzCore *core)`**
- **Purpose**: Determine compiler convention from binary format
- **Returns**: Compiler string (`"gcc"`, `"windows"`) or empty string
- **Behavior**: Queries current binary object's format class (`rclass`)

**Sources:** [src/ArchMap.h:19](), [src/ArchMap.h:24](), [src/ArchMap.cpp:182-196]()

---

# Page: Code XML Parsing and Annotations

# Code XML Parsing and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeXMLParse.cpp](src/CodeXMLParse.cpp)
- [src/CodeXMLParse.h](src/CodeXMLParse.h)
- [src/rz_ghidra.h](src/rz_ghidra.h)

</details>



## Purpose and Scope

This document describes the `ParseCodeXML` system, which converts Ghidra's XML-formatted decompiler output into Rizin's `RzAnnotatedCode` structure. The parser extracts semantic information from Ghidra's annotated AST and translates it into annotations that support syntax highlighting, cross-references, variable tracking, and offset mapping.

For information about the overall decompilation flow, see [Decompilation Pipeline](#4.2). For information about how `RzAnnotatedCode` is formatted and displayed to users, see [Output Formats and Annotations](#4.3).

**Sources:** [src/CodeXMLParse.h:1-16](), [src/CodeXMLParse.cpp:1-366]()

---

## System Overview

The `ParseCodeXML` function serves as the bridge between Ghidra's internal representation and Rizin's annotated code system. Ghidra's decompiler generates an XML document containing both the decompiled C code and metadata about each token (instruction offsets, variable references, type information, etc.). This parser performs a depth-first traversal of the XML AST, extracting text content while building annotations that preserve semantic information.

```mermaid
graph TB
    GhidraDecomp["Ghidra Decompiler<br/>docFunction()"]
    XMLOutput["XML AST<br/>&lt;function&gt;<br/>&lt;statement opref=...&gt;<br/>&lt;variable varref=...&gt;"]
    ParseEntry["ParseCodeXML()<br/>Entry Point"]
    ParseContext["ParseCodeXMLContext<br/>Maps: ops, varnodes, symbols"]
    ParseNode["ParseNode()<br/>DFS Traversal"]
    Annotators["Annotation Functions<br/>AnnotateOpref<br/>AnnotateVariable<br/>AnnotateColor<br/>..."]
    RzCode["RzAnnotatedCode<br/>code: char*<br/>annotations: RzVector"]
    
    GhidraDecomp --> XMLOutput
    XMLOutput --> ParseEntry
    ParseEntry --> ParseContext
    ParseEntry --> ParseNode
    ParseNode --> Annotators
    ParseContext --> Annotators
    Annotators --> RzCode
    
    style ParseEntry fill:#ff9,stroke:#333,stroke-width:2px
    style ParseContext fill:#f96,stroke:#333,stroke-width:2px
    style Annotators fill:#9cf,stroke:#333,stroke-width:2px
```

**Sources:** [src/CodeXMLParse.cpp:341-365](), [src/CodeXMLParse.h:13]()

---

## ParseCodeXMLContext

The `ParseCodeXMLContext` structure provides efficient lookup of Ghidra's internal objects during XML parsing. It pre-builds three maps from the `Funcdata` object to avoid repeated traversals during annotation generation.

### Context Structure

| Field | Type | Purpose |
|-------|------|---------|
| `func` | `Funcdata*` | Pointer to the Ghidra function being decompiled |
| `ops` | `std::map<uintm, PcodeOp*>` | Maps operation timestamps to pcode operations |
| `varnodes` | `std::map<unsigned long long, Varnode*>` | Maps creation indices to varnodes |
| `symbols` | `std::map<unsigned long long, Symbol*>` | Maps symbol IDs to local symbols |

### Context Initialization

```mermaid
graph LR
    Funcdata["Funcdata*<br/>func"]
    BuildOps["Build ops map<br/>beginOpAll() to endOpAll()"]
    BuildVarnodes["Build varnodes map<br/>beginLoc() to endLoc()"]
    BuildSymbols["Build symbols map<br/>ScopeLocal iterator"]
    Context["ParseCodeXMLContext<br/>Ready for lookup"]
    
    Funcdata --> BuildOps
    Funcdata --> BuildVarnodes
    Funcdata --> BuildSymbols
    BuildOps --> Context
    BuildVarnodes --> Context
    BuildSymbols --> Context
```

The constructor [src/CodeXMLParse.cpp:28-44]() performs three passes:

1. **Operations Map**: Iterates through all pcode operations, indexing them by their timestamp (`SeqNum::getTime()`)
2. **Varnodes Map**: Iterates through all varnodes in the function's local scope, indexing by creation index
3. **Symbols Map**: Iterates through the `ScopeLocal` symbol table, indexing symbols by their unique ID

**Sources:** [src/CodeXMLParse.cpp:21-45]()

---

## XML Structure and Node Types

Ghidra's XML output represents the decompiled code as an annotated AST. Each XML element corresponds to a semantic construct in the decompiled code.

### Recognized XML Elements

| Element | Attributes | Purpose | Annotation Types Generated |
|---------|------------|---------|---------------------------|
| `<function>` | - | Root element containing entire function | None |
| `<statement>` | `opref` | Statement mapped to pcode operation | `OFFSET` |
| `<op>` | `opref`, `color` | Operator (e.g., `+`, `*`, `->`) | `OFFSET`, `SYNTAX_HIGHLIGHT` |
| `<variable>` | `varref`, `color` | Variable reference | `LOCAL_VARIABLE`, `FUNCTION_PARAMETER`, `GLOBAL_VARIABLE`, `CONSTANT_VARIABLE`, `SYNTAX_HIGHLIGHT` |
| `<funcname>` | `opref`, `color` | Function name/call | `FUNCTION_NAME`, `OFFSET`, `SYNTAX_HIGHLIGHT` |
| `<type>` | `color` | Type name | `SYNTAX_HIGHLIGHT` |
| `<syntax>` | `color` | Syntactic elements (braces, semicolons) | `SYNTAX_HIGHLIGHT` |
| `<value>` | `color` | Literal values | `SYNTAX_HIGHLIGHT` |
| `<comment>` | `off`, `color` | Comment text | `OFFSET`, `SYNTAX_HIGHLIGHT` |
| `<break>` | `indent` | Line break with indentation | None (outputs newline) |

**Sources:** [src/CodeXMLParse.cpp:260-269](), [src/CodeXMLParse.cpp:297-301]()

---

## Annotation Generation

The parser supports eight distinct annotation types, each providing different semantic information about tokens in the decompiled code.

### Annotation Type Mapping

```mermaid
graph TB
    subgraph "XML Attributes"
        Opref["opref<br/>(operation reference)"]
        Varref["varref<br/>(varnode reference)"]
        Symref["symref<br/>(symbol reference)"]
        Color["color<br/>(syntax class)"]
        Off["off<br/>(raw offset)"]
    end
    
    subgraph "Annotation Functions"
        AnnOpref["AnnotateOpref"]
        AnnVar["AnnotateVariable"]
        AnnFunc["AnnotateFunctionName"]
        AnnColor["AnnotateColor"]
        AnnCommentOff["AnnotateCommentOffset"]
    end
    
    subgraph "RzCodeAnnotation Types"
        TypeOffset["OFFSET<br/>(instruction address)"]
        TypeFunc["FUNCTION_NAME<br/>(call target)"]
        TypeLocal["LOCAL_VARIABLE<br/>(stack/register var)"]
        TypeParam["FUNCTION_PARAMETER<br/>(argument)"]
        TypeGlobal["GLOBAL_VARIABLE<br/>(memory location)"]
        TypeConst["CONSTANT_VARIABLE<br/>(const pointer)"]
        TypeSyntax["SYNTAX_HIGHLIGHT<br/>(token class)"]
    end
    
    Opref --> AnnOpref
    Varref --> AnnVar
    Symref --> AnnVar
    Color --> AnnColor
    Off --> AnnCommentOff
    
    AnnOpref --> TypeOffset
    AnnFunc --> TypeFunc
    AnnFunc --> TypeOffset
    AnnVar --> TypeLocal
    AnnVar --> TypeParam
    AnnVar --> TypeGlobal
    AnnVar --> TypeConst
    AnnColor --> TypeSyntax
    AnnCommentOff --> TypeOffset
    
    style AnnOpref fill:#ff9,stroke:#333,stroke-width:2px
    style AnnVar fill:#f96,stroke:#333,stroke-width:2px
    style AnnColor fill:#9cf,stroke:#333,stroke-width:2px
```

**Sources:** [src/CodeXMLParse.cpp:47-269]()

### Offset Annotations

Offset annotations map tokens in the decompiled code to instruction addresses in the binary. Three annotation functions generate offset annotations:

1. **`AnnotateOpref`** [src/CodeXMLParse.cpp:60-78](): Reads the `opref` attribute, looks up the `PcodeOp` in the context's `ops` map, and extracts the instruction address via `op->getAddr().getOffset()`

2. **`AnnotateFunctionName`** [src/CodeXMLParse.cpp:79-120](): For function calls, uses the `opref` to retrieve `FuncCallSpecs` and extracts both the function name and entry address. For the current function name, generates both a `FUNCTION_NAME` annotation and an `OFFSET` annotation.

3. **`AnnotateCommentOffset`** [src/CodeXMLParse.cpp:122-135](): Reads the `off` attribute directly from comment nodes

### Variable Annotations

The `AnnotateVariable` function [src/CodeXMLParse.cpp:221-258]() determines variable types through a multi-step process:

```mermaid
flowchart TD
    Start["&lt;variable&gt; node"]
    CheckVarref{"Has varref<br/>attribute?"}
    CheckVardecl{"Parent is<br/>&lt;vardecl&gt;?"}
    LookupVarnode["Lookup in<br/>varnodes map"]
    GetHigh["Get HighVariable<br/>from Varnode"]
    
    CheckType{"Variable<br/>Category"}
    
    IsPersistAddrTied{"isPersist() &&<br/>isAddrTied()"}
    IsConstPtr{"isConstant() &&<br/>TYPE_PTR"}
    
    Global["GLOBAL_VARIABLE<br/>(memory-mapped)"]
    Constant["CONSTANT_VARIABLE<br/>(const pointer)"]
    Local["LOCAL_VARIABLE or<br/>FUNCTION_PARAMETER<br/>(from symbol category)"]
    
    Start --> CheckVarref
    CheckVarref -->|No| CheckVardecl
    CheckVarref -->|Yes| LookupVarnode
    CheckVardecl -->|Yes| Local
    CheckVardecl -->|No| Return
    
    LookupVarnode --> GetHigh
    GetHigh --> CheckType
    
    CheckType --> IsPersistAddrTied
    IsPersistAddrTied -->|Yes| Global
    IsPersistAddrTied -->|No| IsConstPtr
    
    IsConstPtr -->|Yes| Constant
    IsConstPtr -->|No| Local
```

The function distinguishes variable types based on `HighVariable` properties:
- **Global variables**: `isPersist() && isAddrTied()` - persistent and tied to a specific address
- **Constant variables**: `isConstant() && TYPE_PTR` - constant pointer values
- **Local/Parameter**: Symbol category 0 indicates parameter, non-zero indicates local variable

**Sources:** [src/CodeXMLParse.cpp:191-258]()

### Syntax Highlighting Annotations

The `AnnotateColor` function [src/CodeXMLParse.cpp:141-189]() translates Ghidra's color codes to Rizin's syntax highlighting types:

| Ghidra Color | Constant | Rizin Type | Purpose |
|--------------|----------|------------|---------|
| `keyword_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_KEYWORD` | C keywords (if, while, return) |
| `comment_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_COMMENT` | Comment text |
| `type_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_DATATYPE` | Type names |
| `funcname_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_FUNCTION_NAME` | Function names |
| `var_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_LOCAL_VARIABLE` | Local variables |
| `const_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_CONSTANT_VARIABLE` | Constants |
| `param_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_FUNCTION_PARAMETER` | Parameters |
| `global_color` | (from Emit) | `RZ_SYNTAX_HIGHLIGHT_TYPE_GLOBAL_VARIABLE` | Global variables |

**Sources:** [src/CodeXMLParse.cpp:141-189]()

---

## Parsing Algorithm

The `ParseNode` function [src/CodeXMLParse.cpp:282-339]() performs a depth-first traversal of the XML AST, simultaneously building the output text stream and generating annotations.

### DFS Traversal Process

```mermaid
flowchart TD
    Start["ParseNode(node)"]
    CheckType{"Node Type"}
    IsPCData["node_pcdata<br/>(text content)"]
    IsBreak["&lt;break&gt;<br/>(line break)"]
    IsElement["Element node"]
    
    OutputText["Write node.value()<br/>to stream"]
    OutputBreak["Write newline +<br/>indentation"]
    
    LookupAnnotators["Lookup in<br/>annotators map"]
    CallCallbacks["Call annotation<br/>callbacks"]
    SetStart["Set annotation.start<br/>= stream.tellp()"]
    
    ProcessChildren["Recursively process<br/>child nodes"]
    
    SetEnd["Set annotation.end<br/>= stream.tellp()"]
    AddAnnotations["Add annotations to<br/>RzAnnotatedCode"]
    
    Start --> CheckType
    CheckType --> IsPCData
    CheckType --> IsBreak
    CheckType --> IsElement
    
    IsPCData --> OutputText
    IsBreak --> OutputBreak
    IsElement --> LookupAnnotators
    
    LookupAnnotators --> CallCallbacks
    CallCallbacks --> SetStart
    SetStart --> ProcessChildren
    
    ProcessChildren --> SetEnd
    SetEnd --> AddAnnotations
    
    OutputText --> End
    OutputBreak --> ProcessChildren
    AddAnnotations --> End
```

### Annotation Span Calculation

Annotations track their position in the output text using start/end offsets from the output stream [src/CodeXMLParse.cpp:311-332]():

1. **Start position**: Recorded before processing child nodes using `stream.tellp()`
2. **Child processing**: All child nodes contribute to the output text
3. **End position**: Recorded after processing all children
4. **Span**: The annotation covers `[start, end)` in the final output string

This ensures that annotations correctly span multi-token constructs (e.g., a function name plus its parameters).

**Sources:** [src/CodeXMLParse.cpp:282-339]()

---

## Annotator Registry

The parser uses a static map [src/CodeXMLParse.cpp:260-269]() that associates XML element names with annotation callback functions:

```cpp
static const std::map<std::string, std::vector<void (*)(ANNOTATOR_PARAMS)>> annotators = {
    { "statement", { AnnotateOpref } },
    { "op", { AnnotateOpref, AnnotateColor } },
    { "comment", { AnnotateCommentOffset, AnnotateColor } },
    { "variable", { AnnotateVariable, AnnotateColor } },
    { "funcname", { AnnotateFunctionName, AnnotateColor } },
    { "type", { AnnotateColor } },
    { "syntax", { AnnotateColor } },
    { "value", { AnnotateColor } }
};
```

Each XML element type can have multiple annotators that execute in sequence. For example, `<op>` nodes generate both offset and syntax highlighting annotations.

**Sources:** [src/CodeXMLParse.cpp:260-269]()

---

## API and Usage

### Primary Entry Point

The `ParseCodeXML` function [src/CodeXMLParse.cpp:341-365]() provides the public API:

```cpp
RZ_API RzAnnotatedCode *ParseCodeXML(Funcdata *func, const char *xml)
```

**Parameters:**
- `func`: Ghidra's `Funcdata` object for the decompiled function
- `xml`: String containing the XML output from Ghidra's decompiler

**Returns:**
- `RzAnnotatedCode*`: Annotated code structure containing the decompiled text and annotations, or `nullptr` on failure

### Processing Steps

1. **XML Parsing** [src/CodeXMLParse.cpp:343-345](): Uses `pugixml` to parse the XML string with `pugi::parse_ws_pcdata` to preserve whitespace
2. **Context Creation** [src/CodeXMLParse.cpp:348-352](): Allocates `RzAnnotatedCode` and builds `ParseCodeXMLContext`
3. **AST Traversal** [src/CodeXMLParse.cpp:353](): Calls `ParseNode` on the `<function>` root element
4. **String Allocation** [src/CodeXMLParse.cpp:355-363](): Copies the stringstream content into the `code->code` field

**Sources:** [src/CodeXMLParse.cpp:341-365](), [src/CodeXMLParse.h:13]()

---

## Integration with Decompilation Pipeline

The `ParseCodeXML` function is called from the core decompilation pipeline when generating formatted output (DEFAULT, JSON, OFFSET, or COMMENT modes).

```mermaid
sequenceDiagram
    participant Core as "Core Plugin"
    participant Arch as "RizinArchitecture"
    participant Ghidra as "Ghidra Decompiler"
    participant Print as "Emit::print"
    participant Parser as "ParseCodeXML"
    participant Output as "rz_core_annotated_code_print*"
    
    Core->>Arch: Setup architecture
    Core->>Ghidra: Run action pipeline
    Ghidra->>Ghidra: Generate high-level C
    
    alt XML/DEBUG_XML mode
        Core->>Ghidra: func->encode()
        Ghidra-->>Core: Return XML string
    else DEFAULT/JSON/OFFSET mode
        Core->>Print: docFunction()
        Print->>Print: Generate XML internally
        Print-->>Parser: XML string
        Parser->>Parser: Parse XML AST
        Parser->>Parser: Generate annotations
        Parser-->>Core: RzAnnotatedCode*
        Core->>Output: Format and display
    end
```

The parser acts as a translator, converting Ghidra's internal XML representation into Rizin's native annotation format, enabling features like:
- Interactive navigation (clicking on addresses)
- Type information display
- Cross-referencing
- Syntax highlighting in both CLI and GUI

**Sources:** [src/CodeXMLParse.cpp:1-366](), [src/rz_ghidra.h:14]()

---

## Memory Management

All dynamically allocated strings in annotations use Rizin's memory allocation functions (`rz_mem_alloc`) to ensure proper integration with Rizin's memory management [src/CodeXMLParse.cpp:50-58]():

- **`strdup_rz`**: Custom string duplication using `rz_mem_alloc` instead of `malloc`
- **Symbol names**: Duplicated for `FUNCTION_NAME`, `LOCAL_VARIABLE`, and `FUNCTION_PARAMETER` annotations
- **Final code string**: Allocated via `rz_mem_alloc` and copied from the stringstream

The returned `RzAnnotatedCode` structure and all its contents must be freed using `rz_annotated_code_free` to avoid memory leaks.

**Sources:** [src/CodeXMLParse.cpp:50-58](), [src/CodeXMLParse.cpp:356-363]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeXMLParse.cpp](src/CodeXMLParse.cpp)
- [src/CodeXMLParse.h](src/CodeXMLParse.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [src/rz_ghidra.h](src/rz_ghidra.h)

</details>



## Purpose and Scope

The decompilation system is the core functionality of rz-ghidra that transforms binary machine code into high-level C-like source code. This system orchestrates the interaction between Rizin's analysis database and Ghidra's decompilation engine, converting functions from binary form through intermediate pcode representation into annotated, human-readable code.

This page documents the overall architecture and components of the decompilation system. For details on specific aspects, see:
- [Command Interface and Configuration](#4.1) - Command handlers and configuration variables
- [Decompilation Pipeline](#4.2) - Detailed step-by-step decompilation flow
- [Output Formats and Annotations](#4.3) - Output formatting and annotation system
- [Integration Bridge Components](#3) - RizinArchitecture, RizinScope, and type conversion

## System Architecture

The decompilation system consists of four primary layers that work together to produce decompiled code:

```mermaid
graph TB
    subgraph "Command Layer"
        PDGCmd["pdg Command Handlers<br/>(pdg, pdgj, pdgx, pdgo, pdg*)"]
        DecompileCmd["DecompileCmd()<br/>src/core_ghidra.cpp:250"]
    end
    
    subgraph "Orchestration Layer"
        Decompile["Decompile()<br/>src/core_ghidra.cpp:127"]
        DecompilerLock["DecompilerLock<br/>Thread Synchronization"]
        ConfigVars["ConfigVar System<br/>ghidra.* variables"]
    end
    
    subgraph "Integration Layer"
        RizinArch["RizinArchitecture<br/>Bridge to Ghidra"]
        RizinScope["RizinScope<br/>Symbol Management"]
        TypeFactory["RizinTypeFactory<br/>Type Conversion"]
        PcodeFixup["PcodeFixupPreprocessor<br/>x86-specific fixes"]
    end
    
    subgraph "Ghidra Engine"
        Funcdata["Funcdata<br/>Function representation"]
        ActionPipeline["Action Pipeline<br/>Decompilation transforms"]
        PrintC["PrintC<br/>Code generation"]
    end
    
    subgraph "Output Processing"
        XMLOutput["XML Generation<br/>func->encode()"]
        ParseCodeXML["ParseCodeXML()<br/>src/CodeXMLParse.cpp:341"]
        RzAnnotatedCode["RzAnnotatedCode<br/>Final output structure"]
    end
    
    PDGCmd --> DecompileCmd
    DecompileCmd --> DecompilerLock
    DecompileCmd --> Decompile
    Decompile --> ConfigVars
    Decompile --> RizinArch
    RizinArch --> RizinScope
    RizinArch --> TypeFactory
    RizinArch --> Funcdata
    Decompile --> PcodeFixup
    PcodeFixup --> Funcdata
    Funcdata --> ActionPipeline
    ActionPipeline --> PrintC
    PrintC --> XMLOutput
    XMLOutput --> ParseCodeXML
    ParseCodeXML --> RzAnnotatedCode
```

**Sources:** [src/core_ghidra.cpp:1-750](), [src/CodeXMLParse.cpp:1-366]()

## Core Components

### Decompilation Entry Point

The main decompilation function `Decompile()` [src/core_ghidra.cpp:127-223]() coordinates the entire decompilation process:

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | Function Retrieval | Get `RzAnalysisFunction` from Rizin at specified address |
| 2 | Architecture Setup | Create `RizinArchitecture` with Sleigh ID and configuration |
| 3 | Initialization | Call `arch.init()` to set up decompiler environment |
| 4 | Function Lookup | Find `Funcdata` in global scope for the target function |
| 5 | Print Configuration | Apply `PrintC` configuration from `ghidra.*` variables |
| 6 | Fixup Processing | Run `PcodeFixupPreprocessor` for x86 architectures |
| 7 | Action Execution | Execute Ghidra's decompilation action pipeline |
| 8 | Output Generation | Generate XML or annotated code based on mode |

**Sources:** [src/core_ghidra.cpp:127-223]()

### DecompilerLock: Thread Safety

The decompilation system uses a recursive mutex `decompiler_mutex` [src/core_ghidra.cpp:81]() to ensure thread-safe operation. The `DecompilerLock` class [src/core_ghidra.cpp:84-101]() provides RAII-based locking with console sleep integration:

```mermaid
graph LR
    subgraph "Thread Safety Mechanism"
        TryLock["try_lock()"]
        ConsSleep["rz_cons_sleep_begin()"]
        Lock["mutex.lock()"]
        ConsWake["rz_cons_sleep_end()"]
        Unlock["mutex.unlock()"]
    end
    
    TryLock -->|fails| ConsSleep
    ConsSleep --> Lock
    Lock --> ConsWake
    TryLock -->|succeeds| DecompOps["Decompilation Operations"]
    ConsWake --> DecompOps
    DecompOps --> Unlock
```

This mechanism prevents multiple threads from accessing Ghidra's decompiler simultaneously while allowing the console to sleep during blocking operations.

**Sources:** [src/core_ghidra.cpp:81-101]()

### Configuration System

The decompilation system is controlled by configuration variables in the `ghidra.*` namespace [src/core_ghidra.cpp:35-77]():

| Variable | Type | Purpose |
|----------|------|---------|
| `ghidra.sleighhome` | string | Path to Sleigh specification files |
| `ghidra.lang` | string | Override Sleigh ID (e.g. "x86:LE:32:default") |
| `ghidra.cmt.cpp` | bool | Use C++ style comments (`//`) |
| `ghidra.cmt.indent` | int | Comment indentation level |
| `ghidra.nl.brace` | bool | Newline before opening brace |
| `ghidra.nl.else` | bool | Newline before else keyword |
| `ghidra.indent` | int | Indentation increment |
| `ghidra.linelen` | int | Maximum line length |
| `ghidra.maximplref` | int | Max references before explicit variable |
| `ghidra.rawptr` | bool | Show unknown globals as raw addresses |
| `ghidra.ropropagate` | bool | Propagate read-only memory as constants |
| `ghidra.verbose` | bool | Show verbose warnings |

These variables are applied through the `ApplyPrintCConfig()` function [src/core_ghidra.cpp:107-125]() which configures the `PrintC` object that generates output.

**Sources:** [src/core_ghidra.cpp:64-77](), [src/core_ghidra.cpp:107-125]()

## Decompilation Modes

The system supports multiple output modes defined by the `DecompileMode` enum [src/core_ghidra.cpp:103]():

```mermaid
graph TD
    DecompileMode["DecompileMode Enum"]
    
    DecompileMode --> DEFAULT["DEFAULT<br/>Standard C code with annotations"]
    DecompileMode --> XML["XML<br/>Raw XML with function data"]
    DecompileMode --> DEBUG_XML["DEBUG_XML<br/>Full architecture state dump"]
    DecompileMode --> OFFSET["OFFSET<br/>Code with address offsets"]
    DecompileMode --> STATEMENTS["STATEMENTS<br/>Comment commands format"]
    DecompileMode --> JSON["JSON<br/>Structured JSON output"]
    
    DEFAULT --> ParseCode["ParseCodeXML()"]
    OFFSET --> ParseCode
    STATEMENTS --> ParseCode
    JSON --> ParseCode
    
    XML --> DirectOutput["Direct XML string"]
    DEBUG_XML --> DirectOutput
    
    ParseCode --> RzAnnotatedCode["RzAnnotatedCode"]
    RzAnnotatedCode --> PrintFuncs["rz_core_annotated_code_print_*()"]
    DirectOutput --> Console["rz_cons_printf()"]
```

Each mode determines how the decompiler output is processed and formatted before presentation to the user.

**Sources:** [src/core_ghidra.cpp:103](), [src/core_ghidra.cpp:181-223]()

## XML to Annotated Code Conversion

The `ParseCodeXML()` function [src/CodeXMLParse.cpp:341-365]() converts Ghidra's XML output into `RzAnnotatedCode`:

```mermaid
graph TB
    subgraph "XML Parsing"
        XMLDoc["pugi::xml_document<br/>Parse XML string"]
        RootNode["<function> root node"]
        ParseContext["ParseCodeXMLContext<br/>ops, varnodes, symbols maps"]
    end
    
    subgraph "DFS Traversal"
        ParseNode["ParseNode()<br/>Recursive traversal"]
        Annotators["Annotator Callbacks<br/>statement, op, variable, etc."]
    end
    
    subgraph "Annotation Types"
        OprefAnnot["OFFSET<br/>AnnotateOpref()"]
        FuncAnnot["FUNCTION_NAME<br/>AnnotateFunctionName()"]
        VarAnnot["VARIABLE<br/>AnnotateVariable()"]
        ColorAnnot["SYNTAX_HIGHLIGHT<br/>AnnotateColor()"]
        CommentAnnot["OFFSET<br/>AnnotateCommentOffset()"]
    end
    
    subgraph "Output"
        CodeStream["stringstream<br/>Text accumulation"]
        AnnotationList["vector<RzCodeAnnotation><br/>Annotation collection"]
        FinalCode["RzAnnotatedCode<br/>code + annotations"]
    end
    
    XMLDoc --> RootNode
    RootNode --> ParseContext
    ParseContext --> ParseNode
    ParseNode --> Annotators
    
    Annotators --> OprefAnnot
    Annotators --> FuncAnnot
    Annotators --> VarAnnot
    Annotators --> ColorAnnot
    Annotators --> CommentAnnot
    
    ParseNode --> CodeStream
    OprefAnnot --> AnnotationList
    FuncAnnot --> AnnotationList
    VarAnnot --> AnnotationList
    ColorAnnot --> AnnotationList
    CommentAnnot --> AnnotationList
    
    CodeStream --> FinalCode
    AnnotationList --> FinalCode
```

The parser performs a depth-first traversal of the XML AST, extracting text content into a string stream while building annotations that mark semantic regions (offsets, variables, function names, syntax highlighting).

**Sources:** [src/CodeXMLParse.cpp:282-339](), [src/CodeXMLParse.cpp:341-365]()

## Annotation System

Annotations are generated by specialized functions that extract semantic information from Ghidra's XML:

| Annotation Type | XML Element | Extractor Function | Information Extracted |
|----------------|-------------|-------------------|----------------------|
| `RZ_CODE_ANNOTATION_TYPE_OFFSET` | `<statement>`, `<op>`, `<comment>` | `AnnotateOpref()` [src/CodeXMLParse.cpp:60-78]() | Assembly offset from pcode op |
| `RZ_CODE_ANNOTATION_TYPE_FUNCTION_NAME` | `<funcname>` | `AnnotateFunctionName()` [src/CodeXMLParse.cpp:79-120]() | Function name and address |
| `RZ_CODE_ANNOTATION_TYPE_VARIABLE` | `<variable>` | `AnnotateVariable()` [src/CodeXMLParse.cpp:221-258]() | Variable name, scope, type |
| `RZ_CODE_ANNOTATION_TYPE_SYNTAX_HIGHLIGHT` | All elements with `color` attribute | `AnnotateColor()` [src/CodeXMLParse.cpp:141-189]() | Token class (keyword, type, etc.) |

The `ParseCodeXMLContext` structure [src/CodeXMLParse.cpp:21-45]() maintains lookup tables that map Ghidra internal IDs to objects:

```cpp
struct ParseCodeXMLContext {
    Funcdata *func;
    std::map<uintm, PcodeOp *> ops;                    // opref -> PcodeOp
    std::map<unsigned long long, Varnode *> varnodes;   // varref -> Varnode
    std::map<unsigned long long, Symbol *> symbols;     // symref -> Symbol
};
```

**Sources:** [src/CodeXMLParse.cpp:21-45](), [src/CodeXMLParse.cpp:60-258](), [src/CodeXMLParse.cpp:260-269]()

## Public API

The system exposes a single public C API function [src/rz_ghidra.h:14]():

```c
RZ_API RzAnnotatedCode *rz_ghidra_decompile_annotated_code(RzCore *core, ut64 addr);
```

This function [src/core_ghidra.cpp:225-248]() provides a simplified interface for external consumers (like Cutter) that:
1. Acquires the decompiler lock
2. Calls `Decompile()` with `DecompileMode::DEFAULT`
3. Returns `RzAnnotatedCode` on success
4. Returns error message in `RzAnnotatedCode` on failure

**Sources:** [src/rz_ghidra.h:14](), [src/core_ghidra.cpp:225-248]()

## Library Initialization

The Ghidra decompiler library requires initialization before use. Reference counting is used to handle multiple plugin instances [src/core_ghidra.cpp:82](), [src/core_ghidra.cpp:670-685]():

| Function | Purpose | Called By |
|----------|---------|-----------|
| `rz_ghidra_lib_init()` [src/core_ghidra.cpp:670-675]() | Increment refcount, call `startDecompilerLibrary()` | Plugin initialization |
| `rz_ghidra_lib_fini()` [src/core_ghidra.cpp:677-685]() | Decrement refcount, call `shutdownDecompilerLibrary()` when zero | Plugin cleanup |

The `lib_init_refcount` variable [src/core_ghidra.cpp:82]() tracks how many plugin instances are active, ensuring the library is only shut down when no instances remain.

**Sources:** [src/core_ghidra.cpp:82](), [src/core_ghidra.cpp:670-685]()

## Error Handling

The decompilation system uses exception handling to report errors. The main error type is `LowlevelError` from Ghidra's library:

```mermaid
graph TD
    TryBlock["try { Decompile() }"]
    DecompOps["Decompilation Operations"]
    Success["Return RzAnnotatedCode"]
    
    TryBlock --> DecompOps
    DecompOps -->|Success| Success
    DecompOps -->|LowlevelError| Catch["catch(LowlevelError &error)"]
    
    Catch --> CheckMode{Output Mode?}
    CheckMode -->|JSON| JSONError["PJ error object"]
    CheckMode -->|Other| StdError["eprintf() to stderr"]
    CheckMode -->|Annotated| ErrorCode["RzAnnotatedCode with error message"]
    
    JSONError --> Return["Return/Exit"]
    StdError --> Return
    ErrorCode --> Return
```

In debug builds, exceptions can be disabled with `#define DEBUG_EXCEPTIONS` [src/core_ghidra.cpp:105]() to allow debugger breakpoints on error conditions.

**Sources:** [src/core_ghidra.cpp:153-166](), [src/core_ghidra.cpp:229-247](), [src/core_ghidra.cpp:254-309]()

## Integration with Rizin

The decompilation system integrates into Rizin through the `RzCorePlugin` structure [src/core_ghidra.cpp:731-739]():

```cpp
RzCorePlugin rz_core_plugin_ghidra = {
    .name = "ghidra",
    .desc = "Ghidra integration",
    .license = "LGPL3",
    .author = "thestr4ng3r",
    .init = rz_ghidra_init,    // Register commands and config vars
    .fini = rz_ghidra_fini     // Cleanup and unregister
};
```

The initialization function [src/core_ghidra.cpp:687-718]() registers all `pdg` commands and `ghidra.*` configuration variables with Rizin's command and configuration systems.

**Sources:** [src/core_ghidra.cpp:687-739]()

---

# Page: Command Interface and Configuration

# Command Interface and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

This document describes the user-facing command interface and configuration system provided by the core_ghidra plugin. It covers the `pdg` command family used to invoke decompilation and related operations, as well as the `ghidra.*` configuration variables that control decompilation behavior, output formatting, and Sleigh architecture selection.

For details about the internal decompilation pipeline that these commands trigger, see [Decompilation Pipeline](#4.2). For information about output format options and annotation generation, see [Output Formats and Annotations](#4.3).

## Command Family Overview

The core_ghidra plugin registers a command group under the `pdg` prefix that provides various decompilation and disassembly operations. All commands operate on the current seek position (`core->offset`) or function at that address.

### Command Tree Structure

```mermaid
graph TB
    pd["pd<br/>(Rizin Print Disassembly)"]
    pdg["pdg<br/>Decompile Function"]
    pdgd["pdgd<br/>Debug XML Dump"]
    pdgx["pdgx<br/>Decompile to XML"]
    pdgj["pdgj<br/>Decompile to JSON"]
    pdgo["pdgo<br/>Decompile with Offsets"]
    pdgstar["pdg*<br/>Decompile as Comments"]
    pdgs["pdgs<br/>List Sleigh Languages"]
    pdgss["pdgss<br/>Show Auto-Detected Language"]
    pdgsd["pdgsd N<br/>Disassemble with Sleigh"]
    pdga["pdga<br/>Enable Sleigh Plugins"]
    
    pd --> pdg
    pdg --> pdgd
    pdg --> pdgx
    pdg --> pdgj
    pdg --> pdgo
    pdg --> pdgstar
    pdg --> pdgs
    pdg --> pdgss
    pdg --> pdgsd
    pdg --> pdga
    
    style pdg fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/core_ghidra.cpp:30-31](), [src/core_ghidra.cpp:554-668](), [src/core_ghidra.cpp:706-715]()

## Command Descriptions

### Core Decompilation Commands

| Command | Handler | DecompileMode | Purpose |
|---------|---------|---------------|---------|
| `pdg` | `pdg_handler` | `DEFAULT` | Standard C-style decompilation output |
| `pdgj` | `pdgj_handler` | `JSON` | JSON-formatted output with annotations |
| `pdgx` | `pdgx_handler` | `XML` | Raw XML output from Ghidra decompiler |
| `pdgd` | `pdgd_handler` | `DEBUG_XML` | Debug XML dump of entire architecture state |
| `pdgo` | `pdgo_handler` | `OFFSET` | C code with assembly offsets side-by-side |
| `pdg*` | `pdgstar_handler` | `STATEMENTS` | Generate Rizin comment commands |

**Sources:** [src/core_ghidra.cpp:103](), [src/core_ghidra.cpp:250-310](), [src/core_ghidra.cpp:565-668]()

### Command Implementation Details

```mermaid
graph LR
    User["User Input:<br/>pdg, pdgj, etc."]
    Handler["Command Handler<br/>(pdg_handler, etc.)"]
    DecompileCmd["DecompileCmd()<br/>Core Orchestration"]
    Decompile["Decompile()<br/>Pipeline Execution"]
    Output["Output Formatting<br/>rz_core_annotated_code_print*"]
    
    User -->|"Command Dispatch"| Handler
    Handler -->|"mode = DEFAULT/JSON/XML..."| DecompileCmd
    DecompileCmd -->|"addr = core->offset"| Decompile
    Decompile -->|"RzAnnotatedCode*"| DecompileCmd
    DecompileCmd -->|"Format based on mode"| Output
    
    style DecompileCmd fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Decompile fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Each command handler follows the same pattern:

1. **Handler Function** ([src/core_ghidra.cpp:565-668]()): Receives command arguments, calls `DecompileCmd` with appropriate `DecompileMode`
2. **DecompileCmd** ([src/core_ghidra.cpp:250-310]()): Acquires `DecompilerLock`, invokes `Decompile` function, handles output formatting based on mode
3. **Output Selection** ([src/core_ghidra.cpp:261-285]()): Routes to appropriate printer (`rz_core_annotated_code_print`, `rz_core_annotated_code_print_json`, etc.)

**Sources:** [src/core_ghidra.cpp:250-310](), [src/core_ghidra.cpp:565-668]()

### Utility Commands

#### pdgs - List Sleigh Languages

The `pdgs` command displays all available Sleigh language specifications detected in the `ghidra.sleighhome` path.

```mermaid
graph TD
    pdgs["pdgs command"]
    Lock["DecompilerLock"]
    Collect["SleighArchitecture::<br/>collectSpecFiles()"]
    GetLangs["SleighArchitecture::<br/>getLanguageDescriptions()"]
    Sort["Sort Language IDs"]
    Print["Print to Console"]
    
    pdgs --> Lock
    Lock --> Collect
    Collect --> GetLangs
    GetLangs --> Sort
    Sort --> Print
```

Implementation: [src/core_ghidra.cpp:450-468]()

**Sources:** [src/core_ghidra.cpp:450-468](), [src/core_ghidra.cpp:615-618]()

#### pdgss - Show Auto-Detected Language

The `pdgss` command shows the Sleigh language ID that would be automatically selected for the current architecture based on Rizin's analysis configuration.

Implementation details:
- Calls `SleighIdFromCore(core)` to perform architecture mapping
- Uses `ArchMap` system to translate Rizin's arch/bits/endian to Sleigh ID
- Displays error if no suitable mapping exists

**Sources:** [src/core_ghidra.cpp:470-482](), [src/core_ghidra.cpp:625-628]()

#### pdgsd - Sleigh Disassembly with Pcode

The `pdgsd [N]` command disassembles N instructions using the Sleigh engine and displays both assembly and pcode representation.

```
[0x00001000]> pdgsd 3
00001000: push ebp
    ESP = INT_SUB ESP, 4
    store ram[ESP], EBP
00001001: mov ebp, esp
    EBP = ESP
00001003: sub esp, 0x10
    ESP = INT_SUB ESP, 0x10
```

**Sources:** [src/core_ghidra.cpp:419-448](), [src/core_ghidra.cpp:644-648]()

#### pdga - Enable Sleigh Plugins

The `pdga` command automatically configures Rizin to use the Sleigh-based assembly and analysis plugins (`asm_ghidra` and `analysis_ghidra`) by setting:
- `ghidra.lang` to auto-detected Sleigh ID
- `asm.cpu` to the same Sleigh ID
- `asm.arch` to "ghidra"

**Sources:** [src/core_ghidra.cpp:484-490](), [src/core_ghidra.cpp:655-658]()

## Configuration System

### ConfigVar Class Architecture

The configuration system is built around the `ConfigVar` class, which manages individual configuration variables with a consistent naming convention and registration system.

```mermaid
classDiagram
    class ConfigVar {
        -string name
        -const char* defval
        -const char* desc
        -ConfigVarCb callback
        -static vector~ConfigVar*~ vars_all
        +ConfigVar(var, defval, desc, callback)
        +GetName() const char*
        +GetDefault() const char*
        +GetDesc() const char*
        +GetInt(cfg) ut64
        +GetBool(cfg) bool
        +GetString(cfg) string
        +Set(cfg, value) void
        +static GetAll() vector
    }
    
    class RzConfig {
        <<Rizin>>
    }
    
    class ConfigVarCb {
        <<callback>>
        bool function(void* user, void* data)
    }
    
    ConfigVar --> RzConfig : "reads/writes"
    ConfigVar --> ConfigVarCb : "optional callback"
    
    note for ConfigVar "All variables prefixed with 'ghidra.'\nStored in static vars_all vector"
```

**Sources:** [src/core_ghidra.cpp:31](), [src/core_ghidra.cpp:35-62]()

### Configuration Variables

All configuration variables use the `ghidra.*` prefix. The following table lists all available variables:

| Variable | Default | Type | Description |
|----------|---------|------|-------------|
| `ghidra.sleighhome` | (auto) | string | Path to Sleigh specification directory |
| `ghidra.lang` | "" | string | Custom Sleigh ID (overrides auto-detection) |
| `ghidra.cmt.cpp` | "true" | bool | Use C++ comment style (//) instead of C (/* */) |
| `ghidra.cmt.indent` | "4" | int | Indentation level for comments |
| `ghidra.nl.brace` | "false" | bool | Insert newline before opening brace |
| `ghidra.nl.else` | "false" | bool | Insert newline before else keyword |
| `ghidra.indent` | "4" | int | Code indentation increment |
| `ghidra.linelen` | "120" | int | Maximum line length for code |
| `ghidra.maximplref` | "2" | int | Max implicit references before showing explicit variable |
| `ghidra.rawptr` | "true" | bool | Show unknown globals as raw addresses vs variables |
| `ghidra.ropropagate` | "true" | bool | Propagate read-only memory as constants |
| `ghidra.verbose` | "true" | bool | Display verbose warning messages during decompilation |

**Sources:** [src/core_ghidra.cpp:66-77]()

### Configuration Variable Usage

Configuration variables are accessed during decompilation in two main contexts:

#### 1. Architecture Setup

```mermaid
graph LR
    Decompile["Decompile() function"]
    GetConfig["cfg_var_sleighid.GetString()"]
    RizinArch["RizinArchitecture<br/>constructor"]
    SetFlags["Set arch.max_implied_ref<br/>arch.readonlypropagate<br/>arch.setRawPtr()"]
    
    Decompile --> GetConfig
    GetConfig -->|"sleigh ID"| RizinArch
    Decompile --> SetFlags
    
    style RizinArch fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Implementation at [src/core_ghidra.cpp:132-136]():
- `ghidra.lang` specifies Sleigh ID for architecture initialization
- `ghidra.maximplref` sets `arch.max_implied_ref`
- `ghidra.ropropagate` sets `arch.readonlypropagate`
- `ghidra.rawptr` calls `arch.setRawPtr()`

**Sources:** [src/core_ghidra.cpp:132-136]()

#### 2. Output Formatting

```mermaid
graph TB
    Apply["ApplyPrintCConfig()"]
    Check1{"ghidra.cmt.cpp?"}
    Check2{"ghidra.nl.brace?"}
    Check3{"ghidra.nl.else?"}
    SetCpp["setCPlusPlusStyleComments()"]
    SetC["setCStyleComments()"]
    SetBrace["setNewlineBeforeOpeningBrace(true)"]
    SetElse["setNewlineBeforeElse(true)"]
    SetOther["setIndentIncrement()<br/>setLineCommentIndent()<br/>setMaxLineSize()"]
    
    Apply --> Check1
    Check1 -->|"true"| SetCpp
    Check1 -->|"false"| SetC
    Apply --> Check2
    Check2 -->|"true"| SetBrace
    Apply --> Check3
    Check3 -->|"true"| SetElse
    Apply --> SetOther
```

The `ApplyPrintCConfig` function ([src/core_ghidra.cpp:107-125]()) applies formatting configuration to Ghidra's `PrintC` instance:
- `ghidra.cmt.cpp`: Controls comment style
- `ghidra.cmt.indent`: Sets comment indentation
- `ghidra.nl.brace`: Controls brace positioning
- `ghidra.nl.else`: Controls else positioning
- `ghidra.indent`: Sets code indentation
- `ghidra.linelen`: Sets maximum line length

**Sources:** [src/core_ghidra.cpp:107-125](), [src/core_ghidra.cpp:141]()

## Configuration Initialization

### Sleigh Home Detection

The `ghidra.sleighhome` variable requires special initialization logic to locate Sleigh specification files. The `SetInitialSleighHome` function implements a priority-based search:

```mermaid
graph TD
    Start["SetInitialSleighHome()"]
    Check1{"User set<br/>in .rizinrc?"}
    Check2{"SLEIGHHOME<br/>env var?"}
    Check3{"RZ_GHIDRA_SLEIGHHOME_DEFAULT<br/>directory exists?"}
    Check4{"~/.local/share/rizin/<br/>rz-pm/git/ghidra<br/>exists?"}
    
    SetUser["Use existing value"]
    SetEnv["Set from SLEIGHHOME"]
    SetDefault["Set to RZ_GHIDRA_SLEIGHHOME_DEFAULT"]
    SetRzpm["Set to rz-pm path"]
    Done["Done"]
    
    Start --> Check1
    Check1 -->|"Yes"| SetUser
    Check1 -->|"No"| Check2
    Check2 -->|"Yes"| SetEnv
    Check2 -->|"No"| Check3
    Check3 -->|"Yes"| SetDefault
    Check3 -->|"No"| Check4
    Check4 -->|"Yes"| SetRzpm
    Check4 -->|"No"| Done
    
    SetUser --> Done
    SetEnv --> Done
    SetDefault --> Done
    SetRzpm --> Done
```

Priority order:
1. User-configured value (e.g., from `.rizinrc`)
2. `SLEIGHHOME` environment variable
3. Compile-time default (`RZ_GHIDRA_SLEIGHHOME_DEFAULT`)
4. Rizin package manager path (`~/.local/share/rizin/rz-pm/git/ghidra`)

**Sources:** [src/core_ghidra.cpp:503-532]()

### Configuration Callback System

The `ghidra.sleighhome` variable uses a callback mechanism to reinitialize the Sleigh architecture system when changed:

```mermaid
sequenceDiagram
    participant User
    participant RzConfig
    participant Callback as SleighHomeConfig
    participant Sleigh as SleighArchitecture
    
    User->>RzConfig: Set ghidra.sleighhome
    RzConfig->>Callback: Invoke callback
    Callback->>Sleigh: shutdown()
    Callback->>Sleigh: specpaths = FileManage()
    Callback->>Sleigh: scanForSleighDirectories(path)
    Callback-->>RzConfig: return true
    RzConfig-->>User: Configuration updated
```

The `SleighHomeConfig` callback ([src/core_ghidra.cpp:492-501]()):
1. Acquires `decompiler_mutex` lock
2. Calls `SleighArchitecture::shutdown()` to clean up previous state
3. Resets `SleighArchitecture::specpaths`
4. Scans new directory for Sleigh specifications

**Sources:** [src/core_ghidra.cpp:64](), [src/core_ghidra.cpp:492-501]()

## Command Registration

### Registration Flow

Commands are registered during plugin initialization in the `rz_ghidra_init` function:

```mermaid
graph TB
    Init["rz_ghidra_init()"]
    Lock["Acquire decompiler_mutex"]
    LibInit["rz_ghidra_lib_init()"]
    ConfigReg["Register Configuration Variables"]
    CmdGroup["Create 'pdg' Command Group"]
    RegCmds["Register Subcommands"]
    SetHome["SetInitialSleighHome()"]
    Done["Return true"]
    
    Init --> Lock
    Lock --> LibInit
    LibInit --> ConfigReg
    ConfigReg --> CmdGroup
    CmdGroup --> RegCmds
    RegCmds --> SetHome
    SetHome --> Done
    
    ConfigReg -.->|"For each ConfigVar"| ConfigLoop["rz_config_set() or<br/>rz_config_set_cb()"]
    RegCmds -.->|"For each command"| CmdLoop["rz_cmd_desc_argv_new()"]
```

**Sources:** [src/core_ghidra.cpp:687-718]()

### Configuration Registration

```mermaid
sequenceDiagram
    participant Init as rz_ghidra_init
    participant Vars as ConfigVar::GetAll()
    participant Config as RzConfig
    
    Init->>Config: rz_config_lock(cfg, false)
    Init->>Vars: Get all ConfigVar instances
    loop For each ConfigVar
        alt Has callback
            Init->>Config: rz_config_set_cb(name, default, callback)
        else No callback
            Init->>Config: rz_config_set(name, default)
        end
        Init->>Config: rz_config_node_desc(node, description)
    end
    Init->>Config: rz_config_lock(cfg, true)
```

All configuration variables are iterated from the static `ConfigVar::vars_all` vector ([src/core_ghidra.cpp:38]()) and registered with Rizin's configuration system using either `rz_config_set` or `rz_config_set_cb` for variables with callbacks.

**Sources:** [src/core_ghidra.cpp:692-703]()

### Command Descriptor Registration

Each command is registered using Rizin's command descriptor API:

1. **Root Command Group**: Created with `rz_cmd_desc_group_new` for `pdg` ([src/core_ghidra.cpp:706]())
2. **Subcommands**: Registered with `rz_cmd_desc_argv_new` ([src/core_ghidra.cpp:707-715]())

Each command descriptor includes:
- **Handler function**: Function pointer to command implementation
- **Help structure**: `RzCmdDescHelp` with summary and argument descriptions
- **Argument descriptors**: `RzCmdDescArg` array defining expected arguments

Example for `pdgsd` with optional numeric argument:

```c
static const RzCmdDescArg pdgsd_args[] = {
    {
        .name = "N",
        .optional = true,
        .type = RZ_CMD_ARG_TYPE_NUM
    },
    {},
};
```

**Sources:** [src/core_ghidra.cpp:630-642](), [src/core_ghidra.cpp:706-715]()

## Thread Safety

The command interface uses a recursive mutex (`decompiler_mutex`) to ensure thread-safe access to the Ghidra decompiler library:

```mermaid
graph TB
    Mutex["static recursive_mutex<br/>decompiler_mutex"]
    Lock["DecompilerLock RAII"]
    TryLock["try_lock()"]
    SleepBegin{"Lock acquired?"}
    RegLock["lock()"]
    SleepEnd["rz_cons_sleep_end()"]
    Execute["Execute decompilation"]
    Unlock["Destructor: unlock()"]
    
    Lock --> TryLock
    TryLock --> SleepBegin
    SleepBegin -->|"Yes"| Execute
    SleepBegin -->|"No"| Sleep["rz_cons_sleep_begin()"]
    Sleep --> RegLock
    RegLock --> SleepEnd
    SleepEnd --> Execute
    Execute --> Unlock
    
    style Lock fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `DecompilerLock` class ([src/core_ghidra.cpp:84-101]()) implements RAII-style locking:
- Constructor attempts non-blocking lock with `try_lock()`
- If lock unavailable, calls `rz_cons_sleep_begin()` before blocking
- This prevents Rizin console from appearing frozen during concurrent operations
- Destructor automatically releases lock

**Sources:** [src/core_ghidra.cpp:81-101](), [src/core_ghidra.cpp:227](), [src/core_ghidra.cpp:252](), [src/core_ghidra.cpp:452]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

The decompilation pipeline is the complete multi-stage process that transforms a binary function into decompiled C code. This document describes the execution flow from command invocation through Ghidra's decompilation engine to final output generation.

For information about the command interface and configuration variables that trigger the pipeline, see [Command Interface and Configuration](#4.1). For details about output format options and the annotation system, see [Output Formats and Annotations](#4.3).

## Pipeline Overview

The decompilation pipeline consists of the following stages:

1. **Function Retrieval** - Locating the target function in Rizin's analysis database
2. **Architecture Initialization** - Creating and configuring a `RizinArchitecture` instance
3. **Scope Population** - Querying symbols, variables, and flags via `RizinScope`
4. **Pcode Preprocessing** - Applying architecture-specific fixups (x86 only)
5. **Ghidra Action Pipeline** - Running Ghidra's decompilation transformations
6. **Output Generation** - Formatting and returning results to the user

```mermaid
flowchart TD
    Entry["Command Handler<br/>(pdg_handler, pdgj_handler, etc.)"] --> Lock["DecompilerLock<br/>Acquire Mutex"]
    Lock --> DecompileCmd["DecompileCmd()<br/>src/core_ghidra.cpp:250-310"]
    DecompileCmd --> Decompile["Decompile()<br/>src/core_ghidra.cpp:127-223"]
    
    Decompile --> GetFunc["rz_analysis_get_fcn_in()<br/>Retrieve RzAnalysisFunction"]
    GetFunc --> CreateArch["RizinArchitecture(...)<br/>Initialize with Sleigh ID"]
    CreateArch --> ConfigArch["Configure Architecture<br/>max_implied_ref, readonlypropagate, rawptr"]
    ConfigArch --> InitArch["arch.init(store)<br/>Initialize Sleigh, Type System"]
    
    InitArch --> FindFunc["symboltab->getGlobalScope()->findFunction()<br/>Locate Funcdata in Ghidra Scope"]
    FindFunc --> ConfigPrint["Configure PrintC Output<br/>ApplyPrintCConfig()"]
    
    ConfigPrint --> CheckArch{"core->analysis->arch_target->arch<br/>== 'x86'?"}
    CheckArch -->|"Yes"| Fixup["PcodeFixupPreprocessor<br/>::fixupSharedReturnJumpToRelocs()"]
    CheckArch -->|"No"| ActionPipeline
    
    Fixup --> ActionPipeline["arch.allacts.getCurrent()<br/>action->reset(*func)<br/>action->perform(*func)"]
    
    ActionPipeline --> Warnings["arch.getWarnings()<br/>func->warningHeader()"]
    Warnings --> OutputBranch{"DecompileMode?"}
    
    OutputBranch -->|"XML"| EncodeXML["func->encode(enc, 0, true)<br/>Generate XML directly"]
    OutputBranch -->|"DEBUG_XML"| EncodeDebug["arch.encode(enc)<br/>Full debug XML"]
    OutputBranch -->|"DEFAULT/JSON/<br/>OFFSET/STATEMENTS"| PrintDoc["arch.print->docFunction(func)<br/>Generate C code with markup"]
    
    PrintDoc --> ParseXML["ParseCodeXML()<br/>src/CodeXMLParse.cpp"]
    ParseXML --> CreateCode["RzAnnotatedCode*<br/>with offsets and annotations"]
    
    EncodeXML --> Return["Return to Command Handler"]
    EncodeDebug --> Return
    CreateCode --> Return
    
    Return --> Format["Format and Display<br/>(JSON, offset, default, comment)"]
    
    style Decompile fill:#f9f9f9
    style ActionPipeline fill:#e8e8e8
    style ParseXML fill:#f0f0f0
```

**Sources:** [src/core_ghidra.cpp:127-310]()

## Entry Points and Thread Safety

### Command Handlers

The pipeline is invoked through command handlers registered in the Rizin command system. Each handler corresponds to a specific output mode:

| Handler Function | Command | Mode | Description |
|-----------------|---------|------|-------------|
| `pdg_handler` | `pdg` | `DEFAULT` | Standard C code output |
| `pdgj_handler` | `pdgj` | `JSON` | JSON-formatted output |
| `pdgx_handler` | `pdgx` | `XML` | XML output with function metadata |
| `pdgd_handler` | `pdgd` | `DEBUG_XML` | Full architecture debug dump |
| `pdgo_handler` | `pdgo` | `OFFSET` | C code with address offsets |
| `pdgstar_handler` | `pdg*` | `STATEMENTS` | Rizin commands as comments |

All handlers call `DecompileCmd(core, mode)` which wraps the core decompilation logic with exception handling.

**Sources:** [src/core_ghidra.cpp:565-668]()

### Thread Safety and Locking

The `DecompilerLock` class provides thread-safe access to Ghidra's decompiler library:

```mermaid
graph TB
    Handler["Command Handler"] --> Lock["DecompilerLock Constructor<br/>src/core_ghidra.cpp:87-95"]
    Lock --> TryLock{"decompiler_mutex<br/>.try_lock()"}
    TryLock -->|"Success"| Proceed["Proceed with Decompilation"]
    TryLock -->|"Blocked"| Sleep["rz_cons_sleep_begin()<br/>Sleep Console"]
    Sleep --> Block["decompiler_mutex.lock()<br/>Wait for Lock"]
    Block --> Wake["rz_cons_sleep_end()<br/>Wake Console"]
    Wake --> Proceed
    
    Proceed --> Decompile["Execute Decompilation"]
    Decompile --> Unlock["~DecompilerLock()<br/>decompiler_mutex.unlock()"]
    
    style Lock fill:#f9f9f9
    style TryLock fill:#e8e8e8
```

The `std::recursive_mutex decompiler_mutex` [81]() ensures that only one decompilation can execute at a time. When a lock is blocked, the console is put to sleep to avoid wasting CPU cycles.

**Sources:** [src/core_ghidra.cpp:81-101]()

## Stage 1: Function Retrieval

The pipeline begins by locating the target function in Rizin's analysis database:

```cpp
RzAnalysisFunction *function = rz_analysis_get_fcn_in(core->analysis, addr, RZ_ANALYSIS_FCN_TYPE_NULL);
if(!function)
    throw LowlevelError("No function at this offset");
```

This retrieves an `RzAnalysisFunction` structure containing:
- Function address and size
- Basic block information
- Variables and arguments
- Cross-references

**Sources:** [src/core_ghidra.cpp:129-131]()

## Stage 2: Architecture Initialization

### Creating RizinArchitecture

A `RizinArchitecture` instance bridges Rizin's data structures with Ghidra's decompiler:

```cpp
RizinArchitecture arch(core, cfg_var_sleighid.GetString(core->config));
DocumentStorage store;
```

The constructor takes:
- `RzCore *core` - Rizin's core context
- `sleigh_id` - Sleigh language identifier (e.g., "x86:LE:64:default")

The `DocumentStorage` stores XML configuration documents used by Ghidra.

**Sources:** [src/core_ghidra.cpp:132-133]()

### Configuration Parameters

Configuration variables control decompilation behavior:

| Variable | Default | Purpose |
|----------|---------|---------|
| `ghidra.maximplref` | `2` | Max expression references before creating explicit variable |
| `ghidra.ropropagate` | `true` | Propagate read-only memory as constants |
| `ghidra.rawptr` | `true` | Show unknown globals as raw addresses |

These are applied before initialization:

```cpp
arch.max_implied_ref = cfg_var_maximplref.GetInt(core->config);
arch.readonlypropagate = cfg_var_ropropagate.GetBool(core->config);
arch.setRawPtr(cfg_var_rawptr.GetBool(core->config));
arch.init(store);
```

**Sources:** [src/core_ghidra.cpp:134-137]()

### Print Configuration

Output formatting is configured through the `PrintC` class:

```mermaid
graph LR
    Config["RzConfig Variables"] --> Apply["ApplyPrintCConfig()<br/>src/core_ghidra.cpp:107-125"]
    Apply --> PrintC["PrintC Instance<br/>arch.print"]
    
    Apply --> Style["Comment Style<br/>C++ vs C"]
    Apply --> Brace["Newline Before Brace"]
    Apply --> Else["Newline Before Else"]
    Apply --> Indent["Indent Increment"]
    Apply --> Linelen["Max Line Length"]
    
    PrintC --> Output["Formatted Output Stream"]
```

Key configuration mappings:
- `ghidra.cmt.cpp` → `setCPlusPlusStyleComments()` / `setCStyleComments()`
- `ghidra.nl.brace` → `setNewlineBeforeOpeningBrace()`
- `ghidra.nl.else` → `setNewlineBeforeElse()`
- `ghidra.indent` → `setIndentIncrement()`
- `ghidra.linelen` → `setMaxLineSize()`

**Sources:** [src/core_ghidra.cpp:107-141]()

## Stage 3: Scope Population

After architecture initialization, the pipeline locates the function in Ghidra's symbol table:

```cpp
Funcdata *func = arch.symboltab->getGlobalScope()->findFunction(
    Address(arch.getDefaultCodeSpace(), function->addr)
);
if(!func)
    throw LowlevelError("No function in Scope");
```

The `RizinScope` class (part of `RizinArchitecture`) has already populated Ghidra's symbol table during `arch.init()` by:
1. Querying all functions from `RzAnalysis`
2. Registering global variables and flags
3. Converting type information via `RizinTypeFactory`

For detailed information on symbol management, see [Symbol Management (RizinScope)](#3.1).

**Sources:** [src/core_ghidra.cpp:138-143]()

## Stage 4: Pcode Preprocessing (x86 Only)

### Architecture-Specific Fixups

For x86 architectures, a preprocessing step handles shared return jump patterns and relocations:

```cpp
if (strcmp(core->analysis->arch_target->arch, "x86") == 0)
    PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs(function, func, core, arch);
```

This fixup addresses x86-specific patterns where:
- Multiple functions share a common return sequence
- Jump tables use relocations that need special handling
- Indirect jumps require pcode transformation

The preprocessor must run **after** `arch.init()` but **before** the decompilation action pipeline.

**Sources:** [src/core_ghidra.cpp:145-148]()

### Sleep Management

Before running the action pipeline, the architecture enters sleep mode to allow Rizin console operations:

```cpp
arch.getCore()->sleepBegin();
```

This is balanced with `sleepEnd()` or `sleepEndForce()` after decompilation completes or fails.

**Sources:** [src/core_ghidra.cpp:150]()

## Stage 5: Ghidra Action Pipeline

### Action Execution

The core decompilation happens through Ghidra's action system:

```cpp
auto action = arch.allacts.getCurrent();
int res;
action->reset(*func);
res = action->perform(*func);
```

The action pipeline performs transformations including:
1. **Data-flow analysis** - Variable liveness, reaching definitions
2. **Type propagation** - Inferring variable types
3. **Expression simplification** - Constant folding, algebraic simplification
4. **Control flow structuring** - Converting to if/while/for constructs
5. **Variable naming** - Generating meaningful variable names

```mermaid
flowchart LR
    Start["Funcdata (Raw Pcode)"] --> Reset["action->reset(*func)"]
    Reset --> Perform["action->perform(*func)"]
    
    Perform --> Phase1["Data-flow Analysis"]
    Phase1 --> Phase2["Type Propagation"]
    Phase2 --> Phase3["Expression Simplification"]
    Phase3 --> Phase4["Control Flow Structuring"]
    Phase4 --> Phase5["Variable Naming"]
    Phase5 --> Result["Structured C Code"]
    
    style Perform fill:#f0f0f0
```

The return value indicates:
- `< 0` - Error or break condition
- `0` - No change
- `> 0` - Transformation applied

**Sources:** [src/core_ghidra.cpp:151-169]()

### Exception Handling

The action pipeline is wrapped in exception handling (when `DEBUG_EXCEPTIONS` is not defined):

```cpp
try {
    action->reset(*func);
    res = action->perform(*func);
}
catch(const LowlevelError &error) {
    arch.getCore()->sleepEndForce();
    throw error;
}
arch.getCore()->sleepEnd();
```

If an exception occurs, `sleepEndForce()` ensures the console is properly restored before re-throwing.

**Sources:** [src/core_ghidra.cpp:154-167]()

### Warning Collection

After decompilation, warnings generated during analysis are attached to the function:

```cpp
if(cfg_var_verbose.GetBool(core->config)) {
    for(const auto &warning : arch.getWarnings())
        func->warningHeader("[rz-ghidra] " + warning);
}
```

Warnings are only displayed if `ghidra.verbose` is enabled.

**Sources:** [src/core_ghidra.cpp:176-180]()

## Stage 6: Output Generation

### Markup Configuration

For modes that generate annotated code, markup is enabled in the printer:

```cpp
switch (mode) {
    case DecompileMode::XML:
    case DecompileMode::DEFAULT:
    case DecompileMode::JSON:
    case DecompileMode::OFFSET:
    case DecompileMode::STATEMENTS:
        arch.print->setMarkup(true);
        break;
    default:
        break;
}
```

Markup embeds XML tags in the output that are later parsed to generate annotations.

**Sources:** [src/core_ghidra.cpp:181-192]()

### Output Mode Branching

```mermaid
graph TD
    Mode{"DecompileMode"} --> XML["XML Mode"]
    Mode --> DebugXML["DEBUG_XML Mode"]
    Mode --> Structured["DEFAULT/JSON/OFFSET/STATEMENTS"]
    
    XML --> EncodeFunc["func->encode(enc, 0, true)<br/>Encode function metadata"]
    XML --> DocFunc1["arch.print->docFunction(func)<br/>Generate C code"]
    XML --> Wrap["Wrap in &lt;result&gt;&lt;function&gt;...&lt;/function&gt;&lt;code&gt;...&lt;/code&gt;&lt;/result&gt;"]
    
    DebugXML --> EncodeArch["arch.encode(enc)<br/>Encode entire architecture state"]
    
    Structured --> DocFunc2["arch.print->docFunction(func)<br/>Generate C code with markup"]
    Structured --> Parse["ParseCodeXML()<br/>Extract annotations from XML"]
    Structured --> CreateAnnot["Create RzAnnotatedCode*"]
    
    Wrap --> Stream["std::stringstream out_stream"]
    EncodeArch --> Stream
    CreateAnnot --> AnnotCode["RzAnnotatedCode*<br/>with offsets, types, highlighting"]
    
    style Parse fill:#f0f0f0
    style CreateAnnot fill:#f0f0f0
```

**Sources:** [src/core_ghidra.cpp:193-223]()

### XML Mode

In XML mode, the function metadata and code are wrapped in XML:

```cpp
if(mode == DecompileMode::XML) {
    out_stream << "<result><function>";
    PrettyXmlEncode enc(out_stream);
    func->encode(enc, 0, true);
    out_stream << "</function><code>";
}
```

The `func->encode()` method serializes:
- Function signature
- Variable declarations
- Type information
- Control flow structure

After printing the code, the XML is closed:

```cpp
out_stream << "</code></result>";
```

**Sources:** [src/core_ghidra.cpp:193-199, 279-280]()

### DEBUG_XML Mode

Debug mode encodes the entire architecture state including:
- All symbols and types
- Memory map
- Register definitions
- Sleigh configuration

```cpp
case DecompileMode::DEBUG_XML: {
    PrettyXmlEncode enc(out_stream);
    arch.encode(enc);
    break;
}
```

**Sources:** [src/core_ghidra.cpp:215-219]()

### Structured Modes (DEFAULT, JSON, OFFSET, STATEMENTS)

For structured output modes, the pipeline:

1. **Generates marked-up C code:**
   ```cpp
   arch.print->docFunction(func);
   ```

2. **Parses XML to extract annotations:**
   ```cpp
   *out_code = ParseCodeXML(func, out_stream.str().c_str());
   if (!*out_code)
       throw LowlevelError("Failed to parse XML code from Decompiler");
   ```

3. **Returns RzAnnotatedCode:**
   The resulting structure contains:
   - Source code string
   - Offset annotations (mapping code lines to addresses)
   - Type annotations (variable and function types)
   - Syntax highlighting annotations

For detailed information on annotation parsing and formatting, see [Output Formats and Annotations](#4.3).

**Sources:** [src/core_ghidra.cpp:202-213]()

## Error Handling and Recovery

### Exception Propagation

The `Decompile()` function can throw `LowlevelError` exceptions from:
- Function not found [131]()
- Function not in scope [143]()
- XML parse failure [212]()
- Ghidra internal errors [161-165]()

These are caught at the command handler level in `DecompileCmd()`:

```cpp
try {
    std::stringstream out_stream;
    Decompile(core, core->offset, mode, out_stream, &code);
    // ... format output ...
}
catch(const LowlevelError &error) {
    std::string s = "Ghidra Decompiler Error: " + error.explain;
    if(mode == DecompileMode::JSON) {
        // Format as JSON error
    } else {
        eprintf("%s\n", s.c_str());
    }
}
```

**Sources:** [src/core_ghidra.cpp:254-309]()

### JSON Error Formatting

When output mode is JSON, errors are formatted as JSON objects:

```cpp
if(mode == DecompileMode::JSON) {
    PJ *pj = pj_new();
    pj_o(pj);
    pj_k(pj, "errors");
    pj_a(pj);
    pj_s(pj, s.c_str());
    pj_end(pj);
    pj_end(pj);
    rz_cons_printf("%s\n", pj_string(pj));
    pj_free(pj);
}
```

This ensures consistent error reporting across output formats.

**Sources:** [src/core_ghidra.cpp:292-305]()

## API Entry Point

### Public Decompilation API

The `rz_ghidra_decompile_annotated_code()` function provides a public C API for decompilation:

```cpp
RZ_API RzAnnotatedCode *rz_ghidra_decompile_annotated_code(RzCore *core, ut64 addr)
{
    DecompilerLock lock;
    RzAnnotatedCode *code = nullptr;
    try {
        std::stringstream out_stream;
        Decompile(core, addr, DecompileMode::DEFAULT, out_stream, &code);
        return code;
    }
    catch(const LowlevelError &error) {
        std::string s = "Ghidra Decompiler Error: " + error.explain;
        char *err = strdup(s.c_str());
        code = rz_annotated_code_new(err);
        return code;
    }
}
```

This function:
1. Acquires the decompiler lock
2. Decompiles the function at the given address
3. Returns `RzAnnotatedCode` on success
4. On error, returns an `RzAnnotatedCode` containing the error message

This API is used by Cutter and other tools that integrate with rz-ghidra programmatically.

**Sources:** [src/core_ghidra.cpp:225-248]()

## Pipeline Performance Considerations

### Mutex Contention

The global `decompiler_mutex` serializes all decompilation operations. This design:
- **Prevents** concurrent access to Ghidra's non-thread-safe internals
- **Allows** console sleep during blocking to avoid CPU waste
- **Limits** throughput in multi-threaded scenarios

**Sources:** [src/core_ghidra.cpp:81-101]()

### Memory Management

Key memory considerations:
- `DocumentStorage store` is stack-allocated and scoped to decompilation
- `RizinArchitecture` is stack-allocated, cleaned up automatically
- `RzAnnotatedCode*` must be freed by caller using `rz_annotated_code_free()`
- String streams (`std::stringstream`) handle temporary output buffers

**Sources:** [src/core_ghidra.cpp:127-223]()

### Caching

The pipeline does **not** cache decompilation results. Each invocation:
1. Recreates the `RizinArchitecture`
2. Re-queries symbols and types
3. Re-runs the full Ghidra action pipeline

This ensures decompilation always reflects current analysis state but may impact performance for repeated decompilations.

---

# Page: Output Formats and Annotations

# Output Formats and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeXMLParse.cpp](src/CodeXMLParse.cpp)
- [src/CodeXMLParse.h](src/CodeXMLParse.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [src/rz_ghidra.h](src/rz_ghidra.h)

</details>



## Purpose and Scope

This page documents the various output formats available from the Ghidra decompiler and the annotation system that enriches decompiled code with semantic information such as offsets, type information, and syntax highlighting. This page focuses on the final output stage of decompilation and how decompiled code is presented to the user.

For information about the decompilation process itself, see [Decompilation Pipeline](#4.2). For command-line interface details, see [Command Interface and Configuration](#4.1).

---

## Output Formats Overview

The decompiler supports multiple output formats controlled by the `DecompileMode` enumeration. Each format serves different use cases, from human-readable C code to machine-parseable structured data.

### DecompileMode Enumeration

The system defines six output modes:

```cpp
enum class DecompileMode { DEFAULT, XML, DEBUG_XML, OFFSET, STATEMENTS, JSON };
```

| Mode | Command | Purpose |
|------|---------|---------|
| `DEFAULT` | `pdg` | Clean C code with annotations for display |
| `JSON` | `pdgj` | JSON-formatted annotated code for programmatic access |
| `XML` | `pdgx` | Raw XML output from Ghidra with function metadata |
| `DEBUG_XML` | `pdgd` | Complete debug XML dump of decompiler state |
| `OFFSET` | `pdgo` | C code with assembly offsets displayed side-by-side |
| `STATEMENTS` | `pdg*` | Generates Rizin comment commands from statements |

Sources: [src/core_ghidra.cpp:103](), [src/core_ghidra.cpp:560-668]()

---

### Output Format Flow Diagram

```mermaid
graph TD
    UserCmd["User Command<br/>(pdg, pdgj, pdgx, etc.)"] --> DecompileCmd["DecompileCmd()<br/>src/core_ghidra.cpp:250"]
    DecompileCmd --> Decompile["Decompile()<br/>src/core_ghidra.cpp:127"]
    
    Decompile --> GhidraAction["Ghidra Action Pipeline<br/>func->perform()"]
    GhidraAction --> ModeSwitch{"Output Mode?"}
    
    ModeSwitch -->|"XML"| EncodeXML["func->encode()<br/>Direct XML encoding"]
    ModeSwitch -->|"DEBUG_XML"| EncodeDebug["arch.encode()<br/>Complete state dump"]
    ModeSwitch -->|"DEFAULT/JSON/OFFSET/STATEMENTS"| PrintDoc["arch.print->docFunction()<br/>Generate XML internally"]
    
    EncodeXML --> XMLOut["XML String Output"]
    EncodeDebug --> XMLOut
    
    PrintDoc --> ParseXML["ParseCodeXML()<br/>src/CodeXMLParse.cpp:341"]
    ParseXML --> RzCode["RzAnnotatedCode<br/>with annotations"]
    
    RzCode --> FormatChoice{"Format?"}
    FormatChoice -->|"DEFAULT"| PrintDefault["rz_core_annotated_code_print()"]
    FormatChoice -->|"JSON"| PrintJSON["rz_core_annotated_code_print_json()"]
    FormatChoice -->|"OFFSET"| PrintOffset["rz_core_annotated_code_print()<br/>with line offsets"]
    FormatChoice -->|"STATEMENTS"| PrintComment["rz_core_annotated_code_print_comment_cmds()"]
    
    XMLOut --> Display["Display to User"]
    PrintDefault --> Display
    PrintJSON --> Display
    PrintOffset --> Display
    PrintComment --> Display
```

Sources: [src/core_ghidra.cpp:127-223](), [src/core_ghidra.cpp:250-310]()

---

## Output Format Details

### DEFAULT Mode (`pdg`)

Produces clean, readable C code with embedded annotations. The output stream contains markup tags that enable:
- Clickable offsets for navigation
- Syntax highlighting for token types
- Variable and function reference information

The decompiler enables markup mode and calls `arch.print->docFunction(func)` to generate XML internally, which is then parsed into `RzAnnotatedCode`.

Sources: [src/core_ghidra.cpp:188-207](), [src/core_ghidra.cpp:270-271]()

### JSON Mode (`pdgj`)

Returns a JSON object containing the decompiled code and all annotations. Uses Rizin's `rz_core_annotated_code_print_json()` function to serialize the `RzAnnotatedCode` structure. On error, returns a JSON object with an `errors` array.

Sources: [src/core_ghidra.cpp:276-278](), [src/core_ghidra.cpp:292-304]()

### XML Mode (`pdgx`)

Outputs raw XML in the format:
```xml
<result>
  <function>
    [Function metadata XML from func->encode()]
  </function>
  <code>
    [Annotated code XML]
  </code>
</result>
```

This format provides direct access to Ghidra's internal XML representation without parsing into `RzAnnotatedCode`.

Sources: [src/core_ghidra.cpp:193-199](), [src/core_ghidra.cpp:279-284]()

### DEBUG_XML Mode (`pdgd`)

Generates a complete XML dump of the decompiler's internal state by calling `arch.encode()`. This includes:
- All pcode operations
- Variable mappings
- Type information
- Control flow structures

Used primarily for debugging the decompiler itself.

Sources: [src/core_ghidra.cpp:215-218]()

### OFFSET Mode (`pdgo`)

Displays decompiled C code with corresponding assembly offsets shown side-by-side. Calls `rz_annotated_code_line_offsets()` to extract offset information from annotations, then passes it to `rz_core_annotated_code_print()` for display.

Sources: [src/core_ghidra.cpp:263-268]()

### STATEMENTS Mode (`pdg*`)

Generates Rizin comment commands that can be executed to annotate the disassembly with decompiled statements. Uses `rz_core_annotated_code_print_comment_cmds()` to format output as Rizin commands.

Sources: [src/core_ghidra.cpp:273-274]()

---

## RzAnnotatedCode Structure

The `RzAnnotatedCode` structure is Rizin's standard representation for annotated decompiled code. It contains:

- **`char *code`**: The decompiled source code as a string
- **Annotations**: A collection of `RzCodeAnnotation` structures that mark ranges within the code with semantic information

### RzAnnotatedCode Generation

The `ParseCodeXML()` function is the bridge between Ghidra's XML output and Rizin's annotation system:

```mermaid
graph LR
    GhidraXML["Ghidra XML Output<br/>from docFunction()"] --> ParseCodeXML["ParseCodeXML()<br/>src/CodeXMLParse.cpp:341"]
    
    ParseCodeXML --> ParseDoc["pugi::xml_document<br/>XML Parser"]
    ParseDoc --> DFS["ParseNode() DFS Traversal<br/>src/CodeXMLParse.cpp:282"]
    
    DFS --> ExtractText["Extract Text Content<br/>from XML nodes"]
    DFS --> ExtractAnnotations["Extract Annotations<br/>from XML attributes"]
    
    ExtractText --> CodeString["Concatenated<br/>Code String"]
    ExtractAnnotations --> AnnotationList["Vector of<br/>RzCodeAnnotation"]
    
    CodeString --> RzCode["RzAnnotatedCode<br/>Structure"]
    AnnotationList --> RzCode
```

Sources: [src/CodeXMLParse.cpp:341-365]()

---

## Annotation Types

Annotations add semantic information to decompiled code. Each annotation type serves a specific purpose:

### Annotation Type Enumeration

| Type | Purpose | Contains |
|------|---------|----------|
| `RZ_CODE_ANNOTATION_TYPE_OFFSET` | Map code to assembly address | Offset value |
| `RZ_CODE_ANNOTATION_TYPE_FUNCTION_NAME` | Function call or declaration | Function name and address |
| `RZ_CODE_ANNOTATION_TYPE_GLOBAL_VARIABLE` | Global variable reference | Variable address |
| `RZ_CODE_ANNOTATION_TYPE_CONSTANT_VARIABLE` | Constant expression | Constant value |
| `RZ_CODE_ANNOTATION_TYPE_LOCAL_VARIABLE` | Local variable reference | Variable name |
| `RZ_CODE_ANNOTATION_TYPE_FUNCTION_PARAMETER` | Function parameter | Parameter name |
| `RZ_CODE_ANNOTATION_TYPE_SYNTAX_HIGHLIGHT` | Token type for coloring | Syntax highlight type |

Sources: [src/CodeXMLParse.cpp:60-258]()

---

### Annotation Extraction Process

```mermaid
graph TD
    XMLNode["XML Node<br/>(e.g., &lt;op&gt;, &lt;variable&gt;, &lt;funcname&gt;)"] --> LookupAnnotator["Lookup Annotator Callbacks<br/>annotators map<br/>src/CodeXMLParse.cpp:260-269"]
    
    LookupAnnotator --> HasAnnotator{"Callbacks<br/>found?"}
    
    HasAnnotator -->|"Yes"| ProcessCallbacks["Execute Callbacks<br/>for this node type"]
    HasAnnotator -->|"No"| SkipNode["Skip annotation<br/>for this node"]
    
    ProcessCallbacks --> OprefCallback["AnnotateOpref()<br/>Extract opref attribute"]
    ProcessCallbacks --> ColorCallback["AnnotateColor()<br/>Extract color attribute"]
    ProcessCallbacks --> VarCallback["AnnotateVariable()<br/>Extract varref attribute"]
    ProcessCallbacks --> FuncCallback["AnnotateFunctionName()<br/>Extract function info"]
    
    OprefCallback --> CreateAnnot["Create RzCodeAnnotation<br/>Set start position"]
    ColorCallback --> CreateAnnot
    VarCallback --> CreateAnnot
    FuncCallback --> CreateAnnot
    
    CreateAnnot --> Recurse["Recurse into<br/>child nodes"]
    Recurse --> SetEnd["Set end position<br/>Add to RzAnnotatedCode"]
    
    SkipNode --> Recurse
```

Sources: [src/CodeXMLParse.cpp:282-339](), [src/CodeXMLParse.cpp:260-269]()

---

## XML Node to Annotation Mapping

The parser maintains a mapping from XML node types to annotation extraction callbacks:

### Annotator Callback Mapping

| XML Node | Callbacks | Produces |
|----------|-----------|----------|
| `<statement>` | `AnnotateOpref` | Offset annotation for statement |
| `<op>` | `AnnotateOpref`, `AnnotateColor` | Offset and syntax highlight |
| `<comment>` | `AnnotateCommentOffset`, `AnnotateColor` | Offset from comment and syntax |
| `<variable>` | `AnnotateVariable`, `AnnotateColor` | Variable type and syntax |
| `<funcname>` | `AnnotateFunctionName`, `AnnotateColor` | Function reference and syntax |
| `<type>` | `AnnotateColor` | Syntax highlight only |
| `<syntax>` | `AnnotateColor` | Syntax highlight only |
| `<value>` | `AnnotateColor` | Syntax highlight only |

Sources: [src/CodeXMLParse.cpp:260-269]()

---

## Detailed Annotation Extractors

### AnnotateOpref - Offset Annotations

Maps decompiled code back to assembly addresses using the `opref` XML attribute:

1. Extract `opref` attribute (references a pcode operation by time index)
2. Lookup operation in `ctx->ops` map
3. Extract address from `op->getAddr().getOffset()`
4. Create `RZ_CODE_ANNOTATION_TYPE_OFFSET` annotation

Sources: [src/CodeXMLParse.cpp:60-78]()

### AnnotateFunctionName - Function References

Handles function name annotations for both the current function and called functions:

**Current Function:**
- No `opref` attribute
- Name matches `ctx->func->getName()`
- Creates function name annotation + offset annotation

**Called Functions:**
- Has `opref` attribute pointing to CALL operation
- Retrieves `FuncCallSpecs` via `ctx->func->getCallSpecs(op)`
- Extracts called function's name and entry address

Sources: [src/CodeXMLParse.cpp:79-120]()

### AnnotateVariable - Variable Classifications

Classifies variables by analyzing varnode properties through Ghidra's `HighVariable`:

```mermaid
graph TD
    VarNode["XML &lt;variable&gt; Node"] --> GetVarref["Extract varref attribute<br/>Line 236"]
    GetVarref --> LookupVarnode["Lookup in ctx->varnodes<br/>Line 239-241"]
    
    LookupVarnode --> GetHigh["varnode->getHigh()<br/>Line 246"]
    GetHigh --> ClassifyHigh{"Classify HighVariable"}
    
    ClassifyHigh -->|"high->isPersist() &&<br/>high->isAddrTied()"| GlobalVar["AnnotateGlobalVariable<br/>GLOBAL_VARIABLE<br/>Line 253"]
    
    ClassifyHigh -->|"high->isConstant() &&<br/>type == TYPE_PTR"| ConstVar["AnnotateConstantVariable<br/>CONSTANT_VARIABLE<br/>Line 254-255"]
    
    ClassifyHigh -->|"!high->isPersist()"| LocalVar["AnnotateLocalVariable<br/>Check symbol category<br/>Line 256-257"]
    
    LocalVar --> CheckCategory{"symbol->getCategory()"}
    CheckCategory -->|"== 0"| ParamAnnot["FUNCTION_PARAMETER<br/>Line 215"]
    CheckCategory -->|"!= 0"| LocalAnnot["LOCAL_VARIABLE<br/>Line 217"]
    
    GlobalVar --> OutputAnnot["RzCodeAnnotation"]
    ConstVar --> OutputAnnot
    ParamAnnot --> OutputAnnot
    LocalAnnot --> OutputAnnot
```

Sources: [src/CodeXMLParse.cpp:221-258](), [src/CodeXMLParse.cpp:191-219]()

### AnnotateColor - Syntax Highlighting

Translates Ghidra's color codes to Rizin's syntax highlight types:

| Ghidra Color | Rizin Type |
|--------------|------------|
| `keyword_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_KEYWORD` |
| `comment_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_COMMENT` |
| `type_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_DATATYPE` |
| `funcname_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_FUNCTION_NAME` |
| `var_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_LOCAL_VARIABLE` |
| `const_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_CONSTANT_VARIABLE` |
| `param_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_FUNCTION_PARAMETER` |
| `global_color` | `RZ_SYNTAX_HIGHLIGHT_TYPE_GLOBAL_VARIABLE` |

Sources: [src/CodeXMLParse.cpp:141-189]()

---

## XML Parsing Implementation

### ParseCodeXML Function

The main entry point that orchestrates the entire parsing process:

1. **Load XML**: Uses `pugi::xml_document` to parse the XML string
2. **Initialize Context**: Creates `ParseCodeXMLContext` containing:
   - Map of pcode operations by time index
   - Map of varnodes by creation index
   - Map of symbols by ID
3. **Traverse AST**: Calls `ParseNode()` on root `<function>` element
4. **Build Output**: Constructs `RzAnnotatedCode` with extracted code and annotations

Sources: [src/CodeXMLParse.cpp:341-365]()

### ParseCodeXMLContext

Provides lookup tables for quick access to Ghidra entities during parsing:

- **`ops`**: Maps time indices to `PcodeOp*` (built from `func->beginOpAll()`)
- **`varnodes`**: Maps creation indices to `Varnode*` (built from `func->beginLoc()`)
- **`symbols`**: Maps symbol IDs to `Symbol*` (built from scope's local symbols)

Sources: [src/CodeXMLParse.cpp:21-45]()

### ParseNode - Recursive Traversal

Depth-first traversal of the XML AST:

```mermaid
graph TD
    ParseNode["ParseNode(node, ctx, stream, code)"] --> CheckType{"node.type()"}
    
    CheckType -->|"node_pcdata<br/>(text leaf)"| AppendText["Append text to stream<br/>Line 287"]
    
    CheckType -->|"element node"| CheckBreak{"node.name<br/>== 'break'?"}
    
    CheckBreak -->|"Yes"| InsertNewline["Insert newline + indent<br/>Line 299-300"]
    
    CheckBreak -->|"No"| LookupAnnotators["Lookup annotators<br/>for node.name<br/>Line 304"]
    
    LookupAnnotators --> HasAnnotators{"Found<br/>annotators?"}
    
    HasAnnotators -->|"Yes"| ExecuteCallbacks["Execute callbacks<br/>Line 308-309"]
    ExecuteCallbacks --> RecordStart["Record annotation.start<br/>= stream.tellp()<br/>Line 311"]
    
    HasAnnotators -->|"No"| RecurseChildren
    RecordStart --> RecurseChildren["Recurse into children<br/>Line 325-326"]
    InsertNewline --> RecurseChildren
    
    RecurseChildren --> RecordEnd["Record annotation.end<br/>= stream.tellp()<br/>Line 331"]
    RecordEnd --> AddAnnotation["rz_annotated_code_add_annotation<br/>Line 332"]
    
    AppendText --> Return["Return"]
    AddAnnotation --> Return
```

Sources: [src/CodeXMLParse.cpp:282-339]()

---

## Output Printing Configuration

The decompiler applies user configuration to control output formatting via `PrintC` settings:

### PrintC Configuration Mapping

| Config Variable | PrintC Method | Purpose |
|-----------------|---------------|---------|
| `ghidra.cmt.cpp` | `setCPlusPlusStyleComments()` | C++ (`//`) vs C (`/* */`) comments |
| `ghidra.nl.brace` | `setNewlineBeforeOpeningBrace()` | Brace placement style |
| `ghidra.nl.else` | `setNewlineBeforeElse()` | Else clause formatting |
| `ghidra.indent` | `setIndentIncrement()` | Spaces per indent level |
| `ghidra.cmt.indent` | `setLineCommentIndent()` | Comment indentation |
| `ghidra.linelen` | `setMaxLineSize()` | Maximum line length |

The function `ApplyPrintCConfig()` translates Rizin configuration variables to Ghidra's `PrintC` settings before decompilation.

Sources: [src/core_ghidra.cpp:107-125](), [src/core_ghidra.cpp:141]()

---

## Error Handling

### Decompilation Errors

When decompilation fails, the system handles errors differently based on output mode:

**JSON Mode:**
```json
{
  "errors": [
    "Ghidra Decompiler Error: [error message]"
  ]
}
```

**Other Modes:**
- Creates an `RzAnnotatedCode` containing the error message as code
- Prints error message to stderr

Sources: [src/core_ghidra.cpp:229-246](), [src/core_ghidra.cpp:288-308]()

### XML Parsing Errors

If XML parsing fails, `ParseCodeXML()` returns `nullptr`, which is detected in the `Decompile()` function and results in a `LowlevelError` exception.

Sources: [src/CodeXMLParse.cpp:344-345](), [src/core_ghidra.cpp:211-212]()

---

## Integration with Rizin Display Functions

Once `RzAnnotatedCode` is generated, Rizin's core functions handle the actual display:

- **`rz_core_annotated_code_print()`**: Renders annotated code to console with optional offset column
- **`rz_core_annotated_code_print_json()`**: Serializes to JSON format
- **`rz_core_annotated_code_print_comment_cmds()`**: Generates Rizin commands
- **`rz_annotated_code_line_offsets()`**: Extracts offset information per line

These functions interpret the annotations and format the output accordingly.

Sources: [src/core_ghidra.cpp:266-278]()

---

# Page: Sleigh Architecture Support

# Sleigh Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/analysis_ghidra.cpp](src/analysis_ghidra.cpp)
- [src/asm_ghidra.cpp](src/asm_ghidra.cpp)

</details>



## Purpose and Scope

This page explains Ghidra's Sleigh processor specification language and its role in rz-ghidra's multi-architecture support. Sleigh provides a unified framework for describing instruction semantics that enables both disassembly and analysis across diverse architectures without architecture-specific code.

For implementation details of disassembly operations, see [Sleigh Disassembly System](#5.1). For instruction analysis and ESIL generation, see [Sleigh Analysis and ESIL](#5.2). For specification file formats and architecture coverage, see [Processor Specifications](#5.3).

## What is Sleigh?

Sleigh is a domain-specific language developed by the NSA for Ghidra that describes processor instruction sets and their semantics. Each instruction is specified declaratively with:

- **Instruction encoding**: Bit patterns that identify the instruction
- **Operand extraction**: How operands are decoded from instruction bytes
- **Semantic behavior**: What the instruction does, expressed as p-code operations

This single specification serves multiple purposes:
1. **Disassembly**: Decoding instruction bytes into human-readable assembly
2. **Analysis**: Understanding instruction effects through p-code semantics
3. **Decompilation**: Providing semantic information to the decompiler

The key advantage is that adding support for a new architecture requires only writing Sleigh specifications, not modifying the core disassembly or analysis engines.

Sources: [src/SleighAsm.cpp:1-683]()

## Sleigh Architecture in rz-ghidra

```mermaid
graph TB
    subgraph "Rizin Plugins"
        AsmPlugin["asm_ghidra Plugin<br/>rz_asm_plugin_ghidra<br/>Disassembly Interface"]
        AnalysisPlugin["analysis_ghidra Plugin<br/>rz_analysis_plugin_ghidra<br/>Analysis Interface"]
    end
    
    subgraph "SleighAsm Bridge Layer"
        SleighAsmDis["SleighAsm sasm<br/>Disassembly Instance<br/>Global Static"]
        SleighAsmAnal["SleighAsm sanalysis<br/>Analysis Instance<br/>Global Static"]
    end
    
    subgraph "Sleigh Core Components"
        Translator["Sleigh trans<br/>ghidra::Sleigh<br/>Instruction Translator"]
        LoadImage["AsmLoadImage loader<br/>Byte Provider"]
        Context["ContextInternal context<br/>Processor Context"]
        DocStorage["DocumentStorage docstorage<br/>Parsed Specifications"]
    end
    
    subgraph "Specification Files"
        LDEFS[".ldefs Files<br/>Language Definitions<br/>Architecture Metadata"]
        SLA[".sla Files<br/>Compiled Sleigh<br/>Binary Specifications"]
        CSPEC[".cspec Files<br/>Compiler Specifications<br/>Calling Conventions"]
        PSPEC[".pspec Files<br/>Processor Specifications<br/>Registers & Context"]
    end
    
    subgraph "File Management"
        FileManage["FileManage specpaths<br/>Specification Path Manager"]
        LangDesc["vector<LanguageDescription><br/>Available Languages"]
    end
    
    AsmPlugin --> SleighAsmDis
    AnalysisPlugin --> SleighAsmAnal
    
    SleighAsmDis --> Translator
    SleighAsmAnal --> Translator
    
    SleighAsmDis --> LoadImage
    SleighAsmAnal --> LoadImage
    
    Translator --> Context
    Translator --> LoadImage
    
    SleighAsmDis --> DocStorage
    SleighAsmAnal --> DocStorage
    
    DocStorage --> SLA
    DocStorage --> CSPEC
    DocStorage --> PSPEC
    
    SleighAsmDis --> FileManage
    SleighAsmAnal --> FileManage
    
    FileManage --> LDEFS
    
    SleighAsmDis --> LangDesc
    SleighAsmAnal --> LangDesc
    
    LangDesc --> LDEFS
    
    style SleighAsmDis fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SleighAsmAnal fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Translator fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Architecture Overview**: rz-ghidra maintains two separate `SleighAsm` instances: `sasm` for disassembly (in asm_ghidra) and `sanalysis` for analysis (in analysis_ghidra). Both instances wrap Ghidra's `Sleigh` translator and manage specification files through `FileManage` and `DocumentStorage`. The `AsmLoadImage` provides instruction bytes to the translator. Specification files (.ldefs, .sla, .cspec, .pspec) are loaded during initialization and parsed into `DocumentStorage` for use by the translator.

Sources: [src/asm_ghidra.cpp:11-40](), [src/analysis_ghidra.cpp:18-45](), [src/SleighAsm.cpp:26-59]()

## Core Components

```mermaid
graph LR
    subgraph "SleighAsm Class"
        Init["init(cpu, bits, bigendian, cfg)<br/>Entry Point"]
        InitInner["initInner(sleigh_id)<br/>Core Initialization"]
        Disasm["disassemble(op, offset, buf, size)<br/>Returns instruction length"]
        GenOpcode["genOpcode(pcode_slg, addr, buf, size)<br/>Generates p-code"]
        ResetBuf["resetBuffer(offset, buf, size)<br/>Updates AsmLoadImage"]
    end
    
    subgraph "Specification Loading"
        ScanSleigh["scanSleigh(rootpath)<br/>Find spec directories"]
        CollectSpec["collectSpecfiles()<br/>Load all .ldefs"]
        LoadLangDesc["loadLanguageDescription(specfile)<br/>Parse single .ldefs"]
        ResolveArch["resolveArch(archid)<br/>Find LanguageDescription"]
        BuildSpec["buildSpecfile(store)<br/>Load .sla/.cspec/.pspec"]
    end
    
    subgraph "Configuration Parsing"
        ParseProc["parseProcConfig(store)<br/>Parse .pspec<br/>Extract pc_name, context"]
        ParseComp["parseCompConfig(store)<br/>Parse .cspec<br/>Extract sp_name, arg_names, ret_names"]
    end
    
    subgraph "Register Handling"
        InitRegMap["initRegMapping()<br/>Normalize register names"]
        GetRegs["getRegs()<br/>Return RizinReg vector"]
    end
    
    Init --> InitInner
    InitInner --> ResolveArch
    InitInner --> BuildSpec
    InitInner --> ParseProc
    InitInner --> ParseComp
    InitInner --> InitRegMap
    
    Init --> ScanSleigh
    ScanSleigh --> CollectSpec
    CollectSpec --> LoadLangDesc
    
    ResolveArch --> LoadLangDesc
    BuildSpec --> ResolveArch
    
    Disasm --> ResetBuf
    GenOpcode --> ResetBuf
    
    style Init fill:#ffe8e8,stroke:#333,stroke-width:2px
    style InitInner fill:#ffe8e8,stroke:#333,stroke-width:2px
    style Disasm fill:#e8ffe8,stroke:#333,stroke-width:2px
    style GenOpcode fill:#e8ffe8,stroke:#333,stroke-width:2px
```

**Core Component Mapping**: The `SleighAsm` class orchestrates all Sleigh operations. The `init()` method is the public entry point called by plugins, which delegates to `initInner()` for actual initialization. Specification loading happens in stages: `scanSleigh()` finds directories, `collectSpecfiles()` loads .ldefs metadata, `resolveArch()` matches the requested architecture, and `buildSpecfile()` loads the actual specification files. Configuration parsing extracts architecture-specific details like register names and calling conventions. The `disassemble()` and `genOpcode()` methods provide the primary functionality, both using `resetBuffer()` to supply instruction bytes.

Sources: [src/SleighAsm.cpp:26-59](), [src/SleighAsm.cpp:329-427](), [src/SleighAsm.cpp:185-219](), [src/SleighAsm.cpp:122-139](), [src/SleighAsm.cpp:544-587]()

## SleighAsm Class

The `SleighAsm` class is defined in [src/SleighAsm.h]() and implemented in [src/SleighAsm.cpp](). It serves as the primary interface between Rizin and Ghidra's Sleigh engine. Key member variables:

| Member | Type | Purpose |
|--------|------|---------|
| `trans` | `ghidra::Sleigh` | Core Sleigh translator that performs disassembly and p-code generation |
| `loader` | `AsmLoadImage` | Provides instruction bytes to the translator |
| `context` | `ContextInternal` | Processor-specific context state (e.g., mode bits) |
| `docstorage` | `DocumentStorage` | Parsed XML specification files |
| `specpaths` | `FileManage` | Manages paths to specification files |
| `description` | `vector<LanguageDescription>` | List of available Sleigh languages |
| `sleigh_id` | `string` | Current architecture identifier (e.g., "x86:LE:64:default") |
| `languageindex` | `int4` | Index into `description` for current language |
| `reg_mapping` | `unordered_map<string, string>` | Maps Ghidra register names to Rizin names |
| `pc_name`, `sp_name` | `string` | Names of program counter and stack pointer registers |
| `arg_names`, `ret_names` | `vector<string>` | Registers used for function arguments and return values |
| `alignment` | `int4` | Instruction alignment requirement |

The class maintains state across disassembly operations, caching the initialized translator for performance.

Sources: [src/SleighAsm.cpp:26-683]()

## Sleigh Translator Initialization

```mermaid
sequenceDiagram
    participant Plugin as "asm_ghidra or<br/>analysis_ghidra"
    participant SleighAsm
    participant FileManage
    participant LanguageDescription
    participant DocumentStorage
    participant Sleigh as "ghidra::Sleigh trans"
    
    Plugin->>SleighAsm: init(cpu, bits, bigendian, cfg)
    
    alt First initialization
        SleighAsm->>SleighAsm: scanSleigh(sleighhome)
        SleighAsm->>FileManage: scanDirectoryRecursive()
        FileManage-->>SleighAsm: spec directory paths
        SleighAsm->>SleighAsm: collectSpecfiles()
        SleighAsm->>FileManage: matchList(".ldefs")
        FileManage-->>SleighAsm: .ldefs file paths
        loop For each .ldefs file
            SleighAsm->>SleighAsm: loadLanguageDescription(file)
            SleighAsm->>LanguageDescription: decode()
            LanguageDescription-->>SleighAsm: Populated description
        end
    end
    
    SleighAsm->>SleighAsm: initInner(sleigh_id)
    SleighAsm->>SleighAsm: resolveArch(sleigh_id)
    SleighAsm->>LanguageDescription: Match sleigh_id to entry
    LanguageDescription-->>SleighAsm: languageindex
    
    SleighAsm->>SleighAsm: buildSpecfile(docstorage)
    SleighAsm->>FileManage: findFile(.pspec)
    FileManage-->>SleighAsm: processor spec path
    SleighAsm->>DocumentStorage: openDocument(.pspec)
    SleighAsm->>FileManage: findFile(.cspec)
    FileManage-->>SleighAsm: compiler spec path
    SleighAsm->>DocumentStorage: openDocument(.cspec)
    SleighAsm->>FileManage: findFile(.sla)
    FileManage-->>SleighAsm: sleigh spec path
    SleighAsm->>DocumentStorage: openDocument(.sla)
    
    SleighAsm->>Sleigh: initialize(docstorage)
    Sleigh-->>SleighAsm: Translator ready
    
    SleighAsm->>SleighAsm: parseProcConfig(docstorage)
    Note over SleighAsm: Extract pc_name, context
    
    SleighAsm->>SleighAsm: parseCompConfig(docstorage)
    Note over SleighAsm: Extract sp_name, calling convention
    
    SleighAsm->>SleighAsm: initRegMapping()
    Note over SleighAsm: Normalize register names
    
    SleighAsm-->>Plugin: Ready for disassembly/analysis
```

**Initialization Sequence**: On first use, `SleighAsm` scans the sleigh home directory for specification files and loads all .ldefs files to build a catalog of available languages. When `init()` is called with specific architecture parameters, `resolveArch()` matches these to a `LanguageDescription`. Then `buildSpecfile()` loads the three required XML files (.pspec, .cspec, .sla) into `DocumentStorage`. The Sleigh translator is initialized with these files. Finally, configuration parsing extracts architecture-specific details like register names and calling conventions, and `initRegMapping()` normalizes register names for Rizin compatibility.

Sources: [src/SleighAsm.cpp:26-59](), [src/SleighAsm.cpp:329-372](), [src/SleighAsm.cpp:417-427](), [src/SleighAsm.cpp:305-323](), [src/SleighAsm.cpp:225-298]()

## Specification File Types

Sleigh uses multiple file types that work together:

| File Type | Extension | Purpose | Format | Generated By |
|-----------|-----------|---------|--------|--------------|
| **Language Definition** | `.ldefs` | Lists available processor languages with metadata | XML | Manual |
| **Sleigh Specification** | `.slaspec` | Source specification of instruction semantics | Sleigh DSL | Manual |
| **Compiled Sleigh** | `.sla` | Binary compiled instruction semantics | Binary XML | `sleighc` compiler |
| **Processor Specification** | `.pspec` | Processor details: registers, context, program counter | XML | Manual |
| **Compiler Specification** | `.cspec` | Calling conventions, stack pointer, prototype defaults | XML | Manual |

The `.ldefs` file is the entry point. It references other files:

```xml
<language_definitions>
  <language processor="x86"
            endian="little"
            size="64"
            variant="default"
            version="2.9"
            slafile="x86-64.sla"
            processorspec="x86-64.pspec"
            id="x86:LE:64:default">
    <description>x86 64-bit</description>
    <compiler name="gcc" spec="x86-64-gcc.cspec" id="gcc"/>
    <compiler name="windows" spec="x86-64-win.cspec" id="windows"/>
  </language>
</language_definitions>
```

The Sleigh ID (e.g., `"x86:LE:64:default"` or `"x86:LE:64:gcc"`) uniquely identifies a language and compiler combination. rz-ghidra uses `ArchMap` (see [Architecture Mapping](#3.3)) to translate Rizin's architecture configuration into Sleigh IDs.

Sources: [src/SleighAsm.cpp:378-411](), [src/SleighAsm.cpp:225-298]()

## Multi-Architecture Support

rz-ghidra leverages Sleigh's extensive architecture coverage. The Ghidra submodule at [ghidra/ghidra]() contains processor specifications for numerous architectures. The build system compiles .slaspec files into .sla files:

```mermaid
graph LR
    subgraph "Build Time"
        SLASPEC[".slaspec Files<br/>Source Specifications<br/>Processors/*/*.slaspec"]
        SleighC["sleighc Executable<br/>Sleigh Compiler"]
        SLA[".sla Files<br/>Compiled Binary<br/>Build Output"]
        OTHERSPECS["Support Files<br/>.cspec, .pspec, .ldefs"]
        
        SLASPEC --> SleighC
        SleighC --> SLA
    end
    
    subgraph "Installation"
        InstallDir["${SLEIGH_INSTALL_DEST}<br/>e.g., /usr/lib/rizin/plugins/rz_ghidra_sleigh"]
        SLA --> InstallDir
        OTHERSPECS --> InstallDir
    end
    
    subgraph "Runtime"
        Config["RzConfig<br/>ghidra.sleighhome"]
        SleighHome["SLEIGHHOME env var<br/>or default path"]
        SleighAsm["SleighAsm::getSleighHome()"]
        
        Config --> SleighAsm
        SleighHome --> SleighAsm
        InstallDir --> SleighAsm
    end
    
    style SleighC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style InstallDir fill:#e8ffe8,stroke:#333,stroke-width:2px
```

**Build and Runtime Flow**: At build time, CMake finds all .slaspec files and uses the `sleighc` compiler to generate .sla files. These compiled specifications, along with .cspec, .pspec, and .ldefs files, are installed to a dedicated directory. At runtime, `SleighAsm::getSleighHome()` determines the specification directory by checking (in order): the `ghidra.sleighhome` configuration variable, the `SLEIGHHOME` environment variable, the default installation path, or the rz-pm git directory.

Sources: [ghidra/CMakeLists.txt:239-269](), [src/SleighAsm.cpp:445-487]()

## Architecture Selection Flow

```mermaid
flowchart TD
    Start["Rizin calls plugin<br/>with asm.cpu, asm.bits, asm.big_endian"]
    --> GetCPU["Plugin: Extract CPU string<br/>e.g., 'x86:gcc'"]
    --> CallInit["SleighAsm::init(cpu, bits, bigendian, cfg)"]
    
    CallInit --> BuildID["Build Sleigh ID from parameters<br/>SleighIdFromSleighAsmConfig()"]
    
    BuildID --> CheckCache{"Cached?<br/>sleigh_id == new_sleigh_id"}
    CheckCache -->|Yes| Return["Return (reuse cached translator)"]
    CheckCache -->|No| Continue["Continue initialization"]
    
    Continue --> RescanCheck{"description empty?"}
    RescanCheck -->|Yes| ScanSpecs["scanSleigh(sleighhome)<br/>collectSpecfiles()"]
    RescanCheck -->|No| SkipScan["Use cached description"]
    
    ScanSpecs --> Resolve
    SkipScan --> Resolve["resolveArch(sleigh_id)"]
    
    Resolve --> FindLang{"Find matching<br/>LanguageDescription?"}
    FindLang -->|No| Error["Throw LowlevelError<br/>'No sleigh specification'"]
    FindLang -->|Yes| SetIndex["Set languageindex"]
    
    SetIndex --> InitTrans["initInner(sleigh_id)<br/>- buildSpecfile()<br/>- trans.initialize()<br/>- parseProcConfig()<br/>- parseCompConfig()<br/>- initRegMapping()"]
    
    InitTrans --> SaveID["Store sleigh_id for caching"]
    SaveID --> Return
    
    style CallInit fill:#ffe8e8,stroke:#333,stroke-width:2px
    style InitTrans fill:#e8ffe8,stroke:#333,stroke-width:2px
    style Error fill:#ffe8e8,stroke:#333,stroke-width:2px
```

**Architecture Selection**: Rizin plugins provide CPU configuration (e.g., `"x86:gcc"`), bit width (e.g., 64), and endianness to `SleighAsm::init()`. This is converted to a Sleigh ID like `"x86:LE:64:gcc"`. If this matches the cached `sleigh_id`, initialization is skipped for performance. Otherwise, `resolveArch()` searches the `description` vector for a matching `LanguageDescription`. If found, `initInner()` loads the specification files and initializes the Sleigh translator. The resolved `sleigh_id` is cached to avoid reinitialization on subsequent calls with the same architecture.

Sources: [src/SleighAsm.cpp:26-59](), [src/SleighAsm.cpp:305-323](), [src/ArchMap.cpp]()

## Register Handling

Sleigh uses Ghidra's register naming conventions, which may differ from Rizin's. The `initRegMapping()` function creates a mapping:

```cpp
void SleighAsm::initRegMapping(void)
{
    reg_mapping.clear();
    std::map<VarnodeData, std::string> reglist;
    std::set<std::string> S;
    trans.getAllRegisters(reglist);
    
    for(auto iter = reglist.cbegin(); iter != reglist.cend(); ++iter)
    {
        std::string tmp;
        // Convert to lowercase
        for(auto p = iter->second.cbegin(); p != iter->second.cend(); ++p)
            tmp.push_back(std::tolower(*p));
        // Handle duplicates by appending "_dup"
        while(S.count(tmp))
            tmp += "_dup";
        S.insert(tmp);
        reg_mapping[iter->second] = tmp;
    }
}
```

This mapping is used during disassembly (in `AssemblySlg::dump()`) and analysis (in p-code to ESIL conversion) to translate register references. The `getRegs()` method provides a complete register profile for Rizin, including register sizes and offsets.

Sources: [src/SleighAsm.cpp:544-587](), [src/SleighAsm.cpp:615-634]()

## P-code: The Semantic Intermediate Representation

Sleigh specifications define instruction semantics as p-code operations. P-code is a RISC-like intermediate representation with approximately 60 operation types (e.g., `CPUI_INT_ADD`, `CPUI_LOAD`, `CPUI_BRANCH`). Each p-code operation has:

- **Output varnode**: Destination (optional for branches/stores)
- **Input varnodes**: Up to 2 operands (some operations have more)

Varnodes represent data values and can be:
- **Registers**: Named processor registers
- **Memory (RAM)**: Memory locations
- **Constants**: Immediate values
- **Unique**: Temporary values (intermediate computation results)

Example: The x86 instruction `add eax, ebx` generates p-code like:
```
eax = INT_ADD eax, ebx
```

For analysis, rz-ghidra uses p-code to classify instruction types (see [Sleigh Analysis and ESIL](#5.2)) and translate to ESIL.

Sources: [src/analysis_ghidra.cpp:810-1283](), [src/SleighAsm.cpp:589-614]()

## Disassembly and Analysis Entry Points

The `SleighAsm` class provides two main operations:

### Disassembly

```cpp
int SleighAsm::disassemble(RzAsmOp *op, ut64 offset, const ut8 *buf, size_t size)
{
    resetBuffer(offset, buf, size);
    AssemblySlg assem(this);
    Address addr(trans.getDefaultCodeSpace(), offset);
    int length = 0;
    try {
        length = trans.printAssembly(assem, addr);
        rz_strbuf_set(&op->buf_asm, assem.str);
    }
    catch(BadDataError &err) {
        rz_strbuf_set(&op->buf_asm, "invalid");
        length = alignment;
    }
    return length;
}
```

This is called by the asm_ghidra plugin to decode instruction bytes into assembly text.

### P-code Generation

```cpp
int SleighAsm::genOpcode(PcodeSlg &pcode_slg, Address &addr, const ut8 *buf, size_t size)
{
    resetBuffer(addr.getOffset(), buf, size);
    int length = 0;
    try {
        length = trans.oneInstruction(pcode_slg, addr);
    }
    catch(BadDataError &err) {
        length = -1;
    }
    return length;
}
```

This is called by the analysis_ghidra plugin to generate p-code for instruction analysis and type classification.

Sources: [src/SleighAsm.cpp:489-542]()

## Configuration Variables

rz-ghidra uses configuration variables to control Sleigh behavior:

| Variable | Type | Purpose | Default |
|----------|------|---------|---------|
| `ghidra.sleighhome` | string | Path to Sleigh specification files | Auto-detected |
| `ghidra.lang` | string | Override architecture selection | (none) |

The `ghidra.sleighhome` variable can be set in `.rizinrc` or at runtime to specify a custom location for Sleigh specifications. This is useful for using custom or modified processor specifications.

The `ghidra.lang` variable (handled by `ArchMap`) allows manual override of architecture selection when automatic detection is insufficient.

Sources: [src/SleighAsm.cpp:445-487](), [src/ArchMap.cpp]()

## Error Handling

Sleigh operations can throw Ghidra exceptions:

| Exception Type | Meaning | Handling |
|----------------|---------|----------|
| `LowlevelError` | Generic error (file not found, parse error) | Propagated with explanation |
| `BadDataError` | Invalid instruction bytes | Returns "invalid" opcode |
| `UnimplError` | Unimplemented instruction | Returns "invalid" opcode |
| `DecoderError` | XML parsing error | Wrapped in `SleighError` with context |

The asm_ghidra plugin wraps disassembly in a try-catch block to gracefully handle invalid instructions without crashing Rizin.

Sources: [src/asm_ghidra.cpp:16-40](), [src/SleighAsm.cpp:489-542]()

## Performance Considerations

`SleighAsm` implements several optimizations:

1. **Caching**: The `sleigh_id` is cached to avoid reinitialization when the same architecture is used repeatedly
2. **Parser Context Cache**: The Sleigh translator caches parsed instructions at each address, with cache invalidation when buffer contents change [src/SleighAsm.cpp:669-682]()
3. **Shared Instances**: Separate static instances for disassembly (`sasm`) and analysis (`sanalysis`) avoid mutual interference
4. **Lazy Loading**: Specification files are only loaded when needed, and the description catalog is only built once

These optimizations are critical since disassembly and analysis operations are called frequently during reverse engineering workflows.

Sources: [src/SleighAsm.cpp:26-59](), [src/SleighAsm.cpp:669-682]()

---

# Page: Sleigh Disassembly System

# Sleigh Disassembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/asm_ghidra.cpp](src/asm_ghidra.cpp)

</details>



## Purpose and Scope

The Sleigh Disassembly System provides architecture-independent instruction disassembly through Ghidra's Sleigh processor specification language. This system implements the `asm_ghidra` plugin for Rizin, enabling disassembly of binary instructions across multiple architectures using precompiled Sleigh specification files (`.sla`).

This page documents the disassembly functionality specifically. For instruction semantic analysis and ESIL generation, see [Sleigh Analysis and ESIL](#5.2). For details on Sleigh specification file formats and compilation, see [Processor Specifications](#5.3). For the broader plugin architecture context, see [Sleigh Assembly Plugin](#2.2).

## System Architecture

The Sleigh Disassembly System consists of three primary components that work together to transform binary bytes into human-readable assembly instructions:

**Diagram: Sleigh Disassembly Components**

```mermaid
graph TB
    subgraph "Rizin Interface"
        RzAsmPlugin["rz_asm_plugin_ghidra<br/>(RzAsmPlugin)"]
        disassemble["disassemble()<br/>Entry Point"]
        init["init()<br/>Plugin Init"]
        fini["fini()<br/>Plugin Cleanup"]
    end
    
    subgraph "SleighAsm Engine"
        SleighAsm["SleighAsm<br/>Main Engine"]
        initMethod["init(cpu, bits, bigendian, cfg)<br/>Architecture Setup"]
        initInner["initInner(sleigh_id)<br/>Sleigh Initialization"]
        disasmMethod["disassemble(op, offset, buf, size)<br/>Instruction Translation"]
        resetBuffer["resetBuffer(offset, buf, size)<br/>Cache Management"]
    end
    
    subgraph "Byte Provider"
        AsmLoadImage["AsmLoadImage<br/>LoadImage"]
        buf["rz_buf_t*<br/>Sparse Buffer"]
        loadFill["loadFill(ptr, size, addr)<br/>Memory Access"]
    end
    
    subgraph "Ghidra Components"
        Sleigh["Sleigh<br/>trans"]
        printAssembly["printAssembly(assem, addr)<br/>Instruction Decoding"]
        AssemblySlg["AssemblySlg<br/>Output Formatter"]
        dump["dump(addr, mnem, body)<br/>Register Name Mapping"]
    end
    
    subgraph "Configuration"
        ArchMap["ArchMap<br/>Architecture Mapping"]
        SleighIdFromConfig["SleighIdFromSleighAsmConfig()<br/>ID Resolution"]
        getSleighHome["getSleighHome(cfg)<br/>Path Resolution"]
        scanSleigh["scanSleigh(rootpath)<br/>Directory Scanning"]
    end
    
    disassemble --> initMethod
    initMethod --> SleighIdFromConfig
    initMethod --> getSleighHome
    getSleighHome --> scanSleigh
    SleighIdFromConfig --> initInner
    
    disassemble --> disasmMethod
    disasmMethod --> resetBuffer
    resetBuffer --> buf
    disasmMethod --> printAssembly
    
    printAssembly --> loadFill
    loadFill --> buf
    printAssembly --> dump
    dump --> AssemblySlg
    
    SleighAsm --> AsmLoadImage
    SleighAsm --> Sleigh
    
    init --> rz_ghidra_lib_init["rz_ghidra_lib_init()"]
    fini --> rz_ghidra_lib_fini["rz_ghidra_lib_fini()"]
    
    style SleighAsm fill:#f9f9f9
    style AsmLoadImage fill:#f9f9f9
    style Sleigh fill:#e8e8e8
```

Sources: [src/asm_ghidra.cpp:1-86](), [src/SleighAsm.cpp:1-683]()

## Plugin Interface

The `rz_asm_plugin_ghidra` structure defines the Rizin assembly plugin interface. The plugin registers itself with architecture name `"sleigh"` and provides disassembly capabilities for all bit widths (8, 16, 32, 64).

**Key Plugin Components:**

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"ghidra"` | Plugin identifier |
| `arch` | `"sleigh"` | Architecture family name |
| `desc` | `"SLEIGH Disassembler from Ghidra"` | Human-readable description |
| `bits` | `8 \| 16 \| 32 \| 64` | Supported bit widths |
| `disassemble` | `&disassemble` | Main disassembly function |
| `init` | `&init` | Plugin initialization |
| `fini` | `&fini` | Plugin cleanup |

The plugin maintains a static `SleighAsm` instance (`sasm`) that persists across disassembly calls, enabling architecture configuration caching and avoiding repeated initialization.

Sources: [src/asm_ghidra.cpp:57-74]()

### Disassembly Entry Point

The `disassemble()` function serves as the primary entry point for instruction disassembly:

**Diagram: Disassembly Call Flow**

```mermaid
flowchart TD
    Start["disassemble(RzAsm *a, RzAsmOp *op,<br/>const ut8 *buf, int len)"]
    CheckCPU{"a->cpu<br/>configured?"}
    TryCatch["try-catch block<br/>(exception handling)"]
    
    Init["sasm.init(a->cpu, a->bits,<br/>a->big_endian, SleighAsm::getConfig(a))"]
    Disasm["sasm.disassemble(op, a->pc,<br/>buf, len)"]
    
    SetSize["op->size = r"]
    Return["return r"]
    
    CatchError["catch(LowlevelError &e)"]
    SetError["rz_strbuf_set(&op->buf_asm,<br/>e.explain.c_str())"]
    SetMinSize["r = 1"]
    
    Start --> CheckCPU
    CheckCPU -->|No| SetMinSize
    CheckCPU -->|Yes| TryCatch
    TryCatch --> Init
    Init --> Disasm
    Disasm --> SetSize
    SetSize --> Return
    
    TryCatch -.exception.-> CatchError
    CatchError --> SetError
    SetError --> SetMinSize
    SetMinSize --> SetSize
```

Sources: [src/asm_ghidra.cpp:16-40]()

The function performs minimal validation (checking if `a->cpu` is set) before delegating to the `SleighAsm` engine. Exception handling catches `LowlevelError` exceptions and displays error messages in the disassembly output buffer.

## SleighAsm Initialization

The `SleighAsm` class manages the complete Sleigh disassembly engine lifecycle, including specification file discovery, architecture configuration, and translator initialization.

### Architecture Configuration

The `init()` method establishes the Sleigh architecture context based on Rizin's current configuration:

**Process Flow:**

1. **First-time setup**: If `description` vector is empty, scan for Sleigh specification files
2. **Sleigh ID resolution**: Convert Rizin's `(cpu, bits, bigendian)` tuple to a Sleigh language ID
3. **Cached check**: Compare new Sleigh ID with currently loaded ID to avoid reinitialization
4. **Full initialization**: Call `initInner()` if architecture changed

```cpp
// Example Sleigh ID: "x86:LE:64:default"
//                     ^    ^  ^  ^
//                     |    |  |  +-- compiler spec
//                     |    |  +----- bit width  
//                     |    +-------- endianness
//                     +------------- processor family
```

The `SleighIdFromSleighAsmConfig()` function (from `ArchMap`) translates Rizin architecture parameters into Ghidra's Sleigh identification scheme.

Sources: [src/SleighAsm.cpp:26-41]()

### Sleigh Home Discovery

The `getSleighHome()` method locates Sleigh specification files using a priority hierarchy:

**Diagram: Sleigh Home Resolution**

```mermaid
flowchart TD
    Start["getSleighHome(RzConfig *cfg)"]
    
    CheckConfig{"cfg &&<br/>rz_config_node_get<br/>('ghidra.sleighhome')?"}
    GetConfig["path = rz_config_get(cfg,<br/>'ghidra.sleighhome')"]
    CheckConfigPath{"path &&<br/>*path?"}
    ReturnConfig["return path"]
    
    CheckEnv["path = getenv('SLEIGHHOME')"]
    CheckEnvPath{"path &&<br/>*path?"}
    SetConfigEnv["rz_config_set(cfg,<br/>'ghidra.sleighhome', path)"]
    ReturnEnv["return path"]
    
    CheckDefault{"RZ_GHIDRA_SLEIGHHOME_DEFAULT<br/>is directory?"}
    SetConfigDefault["rz_config_set(cfg,<br/>'ghidra.sleighhome',<br/>RZ_GHIDRA_SLEIGHHOME_DEFAULT)"]
    ReturnDefault["return RZ_GHIDRA_SLEIGHHOME_DEFAULT"]
    
    CheckHome["path = rz_str_home<br/>('.local/share/rizin/rz-pm/git/ghidra')"]
    CheckHomePath{"rz_file_is_directory<br/>(path)?"}
    SetConfigHome["rz_config_set(cfg,<br/>'ghidra.sleighhome', path)"]
    ReturnHome["return path"]
    
    ThrowError["throw LowlevelError<br/>('No Sleigh Home found!')"]
    
    Start --> CheckConfig
    CheckConfig -->|Yes| GetConfig
    GetConfig --> CheckConfigPath
    CheckConfigPath -->|Yes| ReturnConfig
    CheckConfigPath -->|No| CheckEnv
    
    CheckConfig -->|No| CheckEnv
    CheckEnv --> CheckEnvPath
    CheckEnvPath -->|Yes| SetConfigEnv
    SetConfigEnv --> ReturnEnv
    CheckEnvPath -->|No| CheckDefault
    
    CheckDefault -->|Yes| SetConfigDefault
    SetConfigDefault --> ReturnDefault
    CheckDefault -->|No| CheckHome
    
    CheckHome --> CheckHomePath
    CheckHomePath -->|Yes| SetConfigHome
    SetConfigHome --> ReturnHome
    CheckHomePath -->|No| ThrowError
```

**Priority Order:**

1. `ghidra.sleighhome` configuration variable (user-set, e.g., from `.rizinrc`)
2. `SLEIGHHOME` environment variable
3. `RZ_GHIDRA_SLEIGHHOME_DEFAULT` compile-time default
4. `~/.local/share/rizin/rz-pm/git/ghidra` (package manager location)

Sources: [src/SleighAsm.cpp:445-487]()

### Specification File Loading

The `initInner()` method orchestrates the complete Sleigh translator initialization:

**Initialization Stages:**

| Stage | Method | Description |
|-------|--------|-------------|
| 1. Storage Reset | `docstorage = DocumentStorage()` | Create fresh document storage |
| 2. Architecture Resolution | `resolveArch(sleigh_id)` | Find language index in `description` vector |
| 3. Spec File Building | `buildSpecfile(docstorage)` | Load `.pspec`, `.cspec`, `.sla` files |
| 4. Context Creation | `context = ContextInternal()` | Initialize context register state |
| 5. Translator Setup | `trans.initialize(docstorage)` | Configure Sleigh translator |
| 6. Processor Config | `parseProcConfig(docstorage)` | Parse `<processor_spec>` (PC register, context data) |
| 7. Compiler Config | `parseCompConfig(docstorage)` | Parse `<compiler_spec>` (SP register, calling convention) |
| 8. Register Mapping | `initRegMapping()` | Build register name normalization map |

Sources: [src/SleighAsm.cpp:43-59]()

### Directory Scanning

The `scanSleigh()` method discovers Sleigh specification directories by recursively searching for Ghidra's standard directory structure:

**Expected Directory Structure:**
```
<rootpath>/
├── Ghidra/
│   └── Processors/
│       ├── x86/
│       │   └── data/
│       │       └── languages/
│       │           ├── x86.ldefs
│       │           ├── x86-64.sla
│       │           └── x86.pspec
│       ├── ARM/
│       └── ...
└── contrib/
    └── ...
```

The scanner adds all discovered `languages/` directories to `specpaths` (a `FileManage` instance) for later file resolution. If the standard structure isn't found, it falls back to using `rootpath` directly.

Sources: [src/SleighAsm.cpp:329-372]()

### Language Description Files

The `collectSpecfiles()` and `loadLanguageDescription()` methods parse `.ldefs` files that catalog available processor specifications:

**Example `.ldefs` Structure:**
```xml
<language_definitions>
  <language processor="x86"
            endian="little"
            size="64"
            variant="default"
            version="2.9"
            slafile="x86-64.sla"
            processorspec="x86.pspec"
            id="x86:LE:64:default">
    <compiler name="gcc" spec="x86-64-gcc.cspec" id="gcc"/>
    <compiler name="Visual Studio" spec="x86-64-vs.cspec" id="windows"/>
  </language>
</language_definitions>
```

Each `<language>` entry is parsed into a `LanguageDescription` object and stored in the `description` vector. The `resolveArch()` method later searches this vector to find the matching architecture.

Sources: [src/SleighAsm.cpp:378-411](), [src/SleighAsm.cpp:417-427](), [src/SleighAsm.cpp:305-323]()

## Specification File Building

The `buildSpecfile()` method loads three types of specification files into `DocumentStorage`:

**File Types and Roles:**

| File Type | Extension | Purpose | Example |
|-----------|-----------|---------|---------|
| Processor Spec | `.pspec` | Defines processor-specific settings (PC register, context defaults, register groups) | `x86.pspec` |
| Compiler Spec | `.cspec` | Defines ABI/calling conventions (stack pointer, argument registers, return registers) | `x86-64-gcc.cspec` |
| Sleigh Binary | `.sla` | Contains compiled instruction patterns and semantics | `x86-64.sla` |

**File Resolution Process:**

1. Extract compiler name from Sleigh ID (e.g., `"x86:LE:64:gcc"` → `"gcc"`)
2. Get file names from `LanguageDescription` and `CompilerTag` objects
3. Use `specpaths.findFile()` to locate full paths
4. Parse XML files and register root elements with `DocumentStorage`

All three files must be successfully loaded or a `SleighError` is thrown with details about which file failed and why.

Sources: [src/SleighAsm.cpp:225-298]()

## Configuration Parsing

### Processor Configuration

The `parseProcConfig()` method extracts processor-specific settings from the `<processor_spec>` document:

**Parsed Elements:**

```mermaid
graph LR
    ProcSpec["<processor_spec>"]
    
    PC["<programcounter><br/>register='...'"]
    ContextData["<context_data><br/>Default Context"]
    RegData["<register_data><br/>Register Metadata"]
    
    PCName["pc_name<br/>member variable"]
    ContextInternal["context.decodeFromSpec()<br/>Context Initialization"]
    RegGroups["Register Groups<br/>(currently unused)"]
    
    ProcSpec --> PC
    ProcSpec --> ContextData
    ProcSpec --> RegData
    
    PC --> PCName
    ContextData --> ContextInternal
    RegData --> RegGroups
```

The context data initialization is critical for architectures that require mode-specific decoding (e.g., ARM Thumb vs. ARM mode, x86 16/32/64-bit modes).

Sources: [src/SleighAsm.cpp:185-219]()

### Compiler Configuration

The `parseCompConfig()` method extracts ABI/calling convention information from the `<compiler_spec>` document:

**Extracted Information:**

1. **Stack Pointer Register**: `<stackpointer register="..."/>` → stored in `sp_name`
2. **Default Prototype**: `<default_proto>` → parsed to extract argument and return registers

The `parseProto()` helper function extracts register names from `<input>` (arguments) and `<output>` (return values) entries, excluding floating-point registers (which have `metatype="float"`). These lists are stored in `arg_names` and `ret_names` vectors for later use.

Sources: [src/SleighAsm.cpp:122-139](), [src/SleighAsm.cpp:107-120](), [src/SleighAsm.cpp:61-105]()

## Byte Provider (AsmLoadImage)

The `AsmLoadImage` class implements Ghidra's `LoadImage` interface, providing memory access for the disassembler:

**Class Structure:**

```cpp
class AsmLoadImage : public LoadImage {
    std::unique_ptr<RzBuffer, decltype(&rz_buf_free)> buf;
    
public:
    void loadFill(uint1 *ptr, int4 size, const Address &addr);
    void resetBuffer(ut64 offset, const ut8 *data, size_t size);
};
```

**Key Characteristics:**

- **Sparse Buffer**: Uses `rz_buf_new_sparse()` to efficiently handle non-contiguous memory regions
- **On-demand Loading**: The `loadFill()` method is called by Sleigh when it needs to read instruction bytes
- **Buffer Reset**: `resetBuffer()` clears and repopulates the buffer for each disassembly operation

The sparse buffer design allows efficient disassembly of instructions at arbitrary addresses without requiring a full memory image.

Sources: [src/SleighAsm.cpp:10-24]()

## Disassembly Process

The `disassemble()` method in `SleighAsm` orchestrates instruction decoding and formatting:

**Disassembly Pipeline:**

```mermaid
flowchart TD
    Entry["disassemble(RzAsmOp *op, ut64 offset,<br/>const ut8 *buf, size_t size)"]
    
    Reset["resetBuffer(offset, buf, size)<br/>Load instruction bytes"]
    CreateAssem["AssemblySlg assem(this)<br/>Create output formatter"]
    CreateAddr["Address addr(trans.getDefaultCodeSpace(),<br/>offset)"]
    
    TryBlock["try {"]
    PrintAsm["length = trans.printAssembly<br/>(assem, addr)"]
    SetBuf["rz_strbuf_set(&op->buf_asm,<br/>assem.str)"]
    
    CatchBad["} catch(BadDataError &err) {"]
    CatchUnimp["} catch(UnimplError &err) {"]
    SetInvalid["rz_strbuf_set(&op->buf_asm,<br/>'invalid')"]
    SetAlign["length = alignment"]
    
    Return["return length"]
    
    Entry --> Reset
    Reset --> CreateAssem
    CreateAssem --> CreateAddr
    CreateAddr --> TryBlock
    
    TryBlock --> PrintAsm
    PrintAsm --> SetBuf
    SetBuf --> Return
    
    TryBlock -.BadDataError.-> CatchBad
    TryBlock -.UnimplError.-> CatchUnimp
    CatchBad --> SetInvalid
    CatchUnimp --> SetInvalid
    SetInvalid --> SetAlign
    SetAlign --> Return
```

**Error Handling:**

| Exception | Meaning | Recovery |
|-----------|---------|----------|
| `BadDataError` | Instruction pattern doesn't match any Sleigh rule | Set `"invalid"`, return `alignment` bytes |
| `UnimplError` | Instruction matched but semantics unimplemented | Set `"invalid"`, return `alignment` bytes |

The `alignment` value (typically 1, 2, or 4 bytes depending on architecture) ensures forward progress even when encountering invalid data.

Sources: [src/SleighAsm.cpp:489-521]()

### Assembly Output Formatting

The `AssemblySlg` class formats disassembled instructions with normalized register names:

**Formatting Process:**

```mermaid
flowchart TD
    Dump["dump(const Address &addr,<br/>const string &mnem,<br/>const string &body)"]
    
    ParseBody["Parse body string:<br/>Extract alphanumeric tokens"]
    CheckMapping{"Token in<br/>sasm->reg_mapping?"}
    
    UseMapping["Use normalized name<br/>from reg_mapping"]
    UseOriginal["Use original token"]
    
    BuildResult["Concatenate tokens<br/>with non-alphanumeric chars"]
    Format["Format as:<br/>mnem + ' ' + result"]
    Store["Store in str member"]
    
    Dump --> ParseBody
    ParseBody --> CheckMapping
    CheckMapping -->|Yes| UseMapping
    CheckMapping -->|No| UseOriginal
    UseMapping --> BuildResult
    UseOriginal --> BuildResult
    BuildResult --> Format
    Format --> Store
```

This normalization ensures register names are lowercase and handles potential duplicates by appending `"_dup"` suffixes. For example, Sleigh's `"RAX"` becomes `"rax"` for consistency with Rizin's conventions.

Sources: [src/SleighAsm.cpp:615-634]()

## Register Mapping

The `initRegMapping()` method builds a normalization map for register names:

**Mapping Algorithm:**

1. **Retrieve all registers**: Call `trans.getAllRegisters()` to get map of `VarnodeData` → register name
2. **Lowercase conversion**: Convert each register name to lowercase
3. **Duplicate detection**: If lowercase name already exists, append `"_dup"` repeatedly until unique
4. **Store mapping**: Save original name → normalized name in `reg_mapping`

**Example Mappings:**

| Original | Normalized | Notes |
|----------|------------|-------|
| `RAX` | `rax` | Simple lowercase |
| `EAX` | `eax` | Distinct from `rax` |
| `AH` | `ah` | High byte of `ax` |
| `AL` | `al` | Low byte of `ax` |

The mapping is used during both disassembly (via `AssemblySlg::dump()`) and analysis (when generating ESIL or register profiles).

Sources: [src/SleighAsm.cpp:544-561]()

### Register Profile Generation

The `getRegs()` method generates a complete register list suitable for creating Rizin register profiles:

**Return Type:**
```cpp
struct RizinReg {
    std::string name;      // Normalized register name
    size_t size;          // Size in bytes
    size_t offset;        // Offset within register file
};
```

**Offset Calculation:**

The method computes Rizin-style offsets by tracking both Sleigh offsets (from the `register` address space) and cumulative Rizin offsets. When Sleigh registers are non-contiguous, it adjusts the Rizin offset to maintain a contiguous layout.

**Algorithm:**
1. Start with first register's Sleigh offset and size
2. For each subsequent register:
   - If it starts beyond the previous register's end, update base offsets
   - Calculate Rizin offset as: `sleigh_offset - sleigh_base + rizin_base`
3. Return sorted list of `RizinReg` structures

Sources: [src/SleighAsm.cpp:563-587]()

## Cache Management

The `resetBuffer()` method manages both byte buffer loading and instruction cache invalidation:

**Cache Invalidation Logic:**

```mermaid
flowchart TD
    Reset["resetBuffer(ut64 offset,<br/>const ut8 *buf, size_t size)"]
    
    LoadBuf["loader.resetBuffer(offset,<br/>buf, size)"]
    GetContext["ctx = trans.getContext(addr,<br/>ParserContext::uninitialized)"]
    
    CheckState{"ctx->getParserState() ><br/>uninitialized?"}
    GetCached["cached = ctx->getBuffer()"]
    
    CompareBufs["Compare cached[i]<br/>with buf[i]<br/>for i in [0, size)"]
    CheckMatch{"All bytes<br/>match?"}
    
    Invalidate["ctx->setParserState<br/>(ParserContext::uninitialized)"]
    Done["return"]
    
    Reset --> LoadBuf
    LoadBuf --> GetContext
    GetContext --> CheckState
    CheckState -->|No| Done
    CheckState -->|Yes| GetCached
    GetCached --> CompareBufs
    CompareBufs --> CheckMatch
    CheckMatch -->|No| Invalidate
    CheckMatch -->|Yes| Done
    Invalidate --> Done
```

This cache invalidation is crucial when file contents are modified in Rizin (e.g., via patching). Without it, Sleigh would continue using cached decoded instructions even though the underlying bytes changed.

Sources: [src/SleighAsm.cpp:669-682]()

## Thread Safety

The `asm_ghidra` plugin uses a static `SleighAsm` instance (`sasm`) that is shared across all disassembly calls. This design has important concurrency implications:

**Concurrency Constraints:**

- **Not thread-safe**: Multiple threads cannot safely call `disassemble()` concurrently
- **Architecture switching overhead**: Changing architectures (e.g., from x86 to ARM) triggers full reinitialization
- **Cache benefits**: Repeated disassembly of the same architecture avoids reloading specification files

**Rizin Context:**

Rizin's plugin system assumes plugins are not called concurrently from multiple threads. The static instance approach is therefore acceptable and provides performance benefits through cached initialization.

Sources: [src/asm_ghidra.cpp:11-12]()

## Error Handling Strategies

The disassembly system employs multiple error handling strategies depending on the failure type:

**Exception-Based Handling:**

| Error Type | Location | Handling |
|------------|----------|----------|
| `LowlevelError` | Initialization | Propagate to caller (fatal) |
| `SleighError` | Spec file loading | Propagate to caller (fatal) |
| `DecoderError` | XML parsing | Propagate to caller (fatal) |
| `BadDataError` | Disassembly | Catch, return `"invalid"` (recoverable) |
| `UnimplError` | Disassembly | Catch, return `"invalid"` (recoverable) |

**Debug Mode:**

The `DEBUG_EXCEPTIONS` macro can be defined to disable exception catching during disassembly, allowing debuggers to catch exceptions at their source:

```cpp
#ifndef DEBUG_EXCEPTIONS
try {
    // disassembly code
} catch(const LowlevelError &e) {
    // error handling
}
#endif
```

This is useful when debugging Sleigh specification issues or investigating why particular byte sequences fail to disassemble.

Sources: [src/asm_ghidra.cpp:14-36]()

## Integration with RzCore

The `getConfig()` methods provide bridge access to Rizin's configuration system:

**RzAsm Bridge:**
```cpp
RzConfig *SleighAsm::getConfig(RzAsm *a)
{
    RzCore *core = a->num ? (RzCore *)(a->num->userptr) : NULL;
    return core ? core->config : nullptr;
}
```

**RzAnalysis Bridge:**
```cpp
RzConfig *SleighAsm::getConfig(RzAnalysis *a)
{
    RzCore *core = a ? (RzCore *)a->coreb.core : nullptr;
    return core ? core->config : nullptr;
}
```

These methods navigate Rizin's internal structure to access the `RzConfig` object, enabling the plugin to read user-configured settings like `ghidra.sleighhome` and `ghidra.lang`.

Sources: [src/SleighAsm.cpp:429-443]()

---

# Page: Sleigh Analysis and ESIL

# Sleigh Analysis and ESIL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis_ghidra.cpp](src/analysis_ghidra.cpp)

</details>



This document describes the `analysis_ghidra` plugin, which provides instruction semantic analysis and ESIL (Evaluable Strings Intermediate Language) generation using Ghidra's Sleigh processor specifications. The plugin translates Sleigh's pcode intermediate representation into Rizin's ESIL, classifies instruction types, and generates register profiles.

For information about Sleigh-based disassembly, see [5.1](#5.1). For details on Sleigh processor specifications, see [5.3](#5.3).

## Purpose and Scope

The `analysis_ghidra` plugin implements Rizin's `RzAnalysisPlugin` interface to provide:

1. **Instruction semantic analysis**: Determining instruction types (MOV, LOAD, STORE, arithmetic operations, etc.) by analyzing pcode patterns
2. **ESIL generation**: Translating pcode operations into ESIL for emulation and symbolic execution
3. **Register profile generation**: Creating Rizin register profiles from Sleigh processor specifications
4. **Custom ESIL operations**: Extending ESIL with floating-point operations and other features not natively supported

Sources: [src/analysis_ghidra.cpp:3284-3306]()

## Plugin Architecture

```mermaid
graph TD
    RzAnalysis["RzAnalysis<br/>(Rizin Framework)"]
    AnalysisPlugin["rz_analysis_plugin_ghidra<br/>Plugin Structure"]
    
    AnalysisPlugin --> archinfo["archinfo()<br/>Alignment Info"]
    AnalysisPlugin --> sleigh_op["sleigh_op()<br/>Main Analysis"]
    AnalysisPlugin --> get_reg_profile["get_reg_profile()<br/>Register Profiles"]
    AnalysisPlugin --> esil_sleigh_init["esil_sleigh_init()<br/>ESIL Setup"]
    AnalysisPlugin --> esil_sleigh_fini["esil_sleigh_fini()<br/>ESIL Cleanup"]
    
    sanalysis["SleighAsm sanalysis<br/>Global Sleigh Engine"]
    
    sleigh_op --> SleighInit["sanalysis.init()<br/>Initialize Sleigh"]
    sleigh_op --> GenPcode["sanalysis.genOpcode()<br/>Generate Pcode"]
    sleigh_op --> FlowAnalysis["SleighInstruction<br/>Flow Type Analysis"]
    sleigh_op --> TypeAnalysis["analysis_type()<br/>Operation Classification"]
    sleigh_op --> EsilGen["sleigh_esil()<br/>ESIL Generation"]
    
    RzAnalysis --> AnalysisPlugin
    
    style AnalysisPlugin fill:#f9f9f9
    style sleigh_op fill:#e8f4f8
    style sanalysis fill:#fff4e6
```

**Plugin Registration Flow**

The plugin is registered with Rizin through the `RzAnalysisPlugin` structure, which defines callbacks for various analysis operations. The global `SleighAsm sanalysis` object manages the Sleigh engine state across all analysis operations.

Sources: [src/analysis_ghidra.cpp:3284-3306](), [src/analysis_ghidra.cpp:18]()

## Instruction Analysis Pipeline

The `sleigh_op` function is the main entry point for analyzing a single instruction. It orchestrates pcode generation, instruction classification, and ESIL translation.

```mermaid
graph TD
    Start["sleigh_op()"]
    Init["sanalysis.init()<br/>Initialize with arch/bits/endian"]
    GenPcode["sanalysis.genOpcode(pcode_slg)<br/>Generate Pcode"]
    CheckEmpty{"pcode_slg.pcodes<br/>empty?"}
    IsNOP["Set type = RZ_ANALYSIS_OP_TYPE_NOP"]
    
    GetInsn["sanalysis.trans.getInstruction()<br/>Get SleighInstruction"]
    GetFlow["ins.getFlowType()<br/>Control Flow Type"]
    
    CheckFlow{"FlowType ==<br/>FALL_THROUGH?"}
    
    ClassifyFlow["Classify Control Flow<br/>JMP/CALL/RET/CJMP/etc."]
    ClassifyOp["analysis_type()<br/>Classify Operation Type"]
    
    CheckMask{"RZ_ANALYSIS_OP_MASK_ESIL<br/>requested?"}
    GenEsil["sleigh_esil()<br/>Generate ESIL"]
    
    Return["Return instruction size"]
    
    Start --> Init
    Init --> GenPcode
    GenPcode --> CheckEmpty
    CheckEmpty -->|Yes| IsNOP
    CheckEmpty -->|No| GetInsn
    IsNOP --> Return
    
    GetInsn --> GetFlow
    GetFlow --> CheckFlow
    
    CheckFlow -->|No| ClassifyFlow
    CheckFlow -->|Yes| ClassifyOp
    
    ClassifyFlow --> CheckMask
    ClassifyOp --> CheckMask
    
    CheckMask -->|Yes| GenEsil
    CheckMask -->|No| Return
    GenEsil --> Return
    
    style sleigh_op fill:#e8f4f8
    style GenPcode fill:#fff4e6
    style ClassifyOp fill:#f0f8ff
    style GenEsil fill:#f0fff4
```

**Analysis Process**

1. **Initialization**: The Sleigh engine is initialized with architecture, bit width, and endianness from the `RzAnalysis` context
2. **Pcode generation**: The instruction bytes are translated to pcode operations
3. **Control flow analysis**: For non-fallthrough instructions, the flow type determines the operation type (CALL, RET, JMP, etc.)
4. **Operation classification**: For fallthrough instructions, pcode patterns are analyzed to determine operation type
5. **ESIL generation**: If requested, pcode is translated to ESIL for emulation

Sources: [src/analysis_ghidra.cpp:1388-1631]()

## Pcode-Based Instruction Classification

The `analysis_type` function analyzes pcode sequences to classify instruction operations. It invokes specialized analysis functions in priority order to identify specific operation patterns.

### Classification Priority

```mermaid
graph TD
    Start["analysis_type()"]
    
    BuildContext["Build Analysis Context:<br/>- Extract register names from assembly<br/>- Build midvar_op map for unique varnodes<br/>- Create reg_set of referenced registers"]
    
    Start --> BuildContext
    
    BuildContext --> XCHG["analysis_type_XCHG()<br/>3 COPY pattern"]
    XCHG -->|Match| Done["Return type"]
    XCHG -->|No Match| SINGLE
    
    SINGLE["analysis_type_SINGLE()<br/>CAST/NEW/FLOAT_ABS"]
    SINGLE -->|Match| Done
    SINGLE -->|No Match| XSWI
    
    XSWI["analysis_type_XSWI()<br/>SWI/CSWI with CALLOTHER"]
    XSWI -->|Match| Done
    XSWI -->|No Match| XCMP
    
    XCMP["analysis_type_XCMP()<br/>CMP/ACMP with INT_SUB/INT_AND"]
    XCMP -->|Match| Done
    XCMP -->|No Match| NOR
    
    NOR["analysis_type_NOR()<br/>INT_OR + INT_NEGATE"]
    NOR -->|Match| Done
    NOR -->|No Match| XPUSH
    
    XPUSH["analysis_type_XPUSH()<br/>STORE to stack pointer"]
    XPUSH -->|Match| Done
    XPUSH -->|No Match| POP
    
    POP["analysis_type_POP()<br/>LOAD from stack pointer"]
    POP -->|Match| Done
    POP -->|No Match| STORE
    
    STORE["analysis_type_STORE()<br/>Write to memory"]
    STORE -->|Match| Done
    STORE -->|No Match| LOAD
    
    LOAD["analysis_type_LOAD()<br/>Read from memory"]
    LOAD -->|Match| Done
    LOAD -->|No Match| XXX
    
    XXX["analysis_type_XXX()<br/>Arithmetic: ADD/SUB/MUL/DIV/etc."]
    XXX -->|Match| Done
    XXX -->|No Match| NOT
    
    NOT["analysis_type_NOT()<br/>INT_NEGATE"]
    NOT -->|Match| Done
    NOT -->|No Match| MOV
    
    MOV["analysis_type_MOV()<br/>COPY or immediate STORE"]
    MOV -->|Match| Done
    MOV -->|No Match| UNK["type = RZ_ANALYSIS_OP_TYPE_UNK"]
    
    UNK --> Done
    
    style BuildContext fill:#fff4e6
    style Done fill:#d4edda
```

**Analysis Strategy**

Each `analysis_type_*` function examines pcode sequences for specific patterns:

- **MOV/LOAD/STORE**: Analyzed by tracking data flow from source to destination, distinguishing register-to-register, memory-to-register, and register-to-memory transfers
- **PUSH/POP**: Identified by memory operations using the stack pointer register
- **Arithmetic**: Matched by pcode operation type (CPUI_INT_ADD, CPUI_INT_SUB, etc.) with register operands
- **Comparisons**: Detected by SUB/AND followed by EQUAL comparison with zero
- **Exchange**: Recognized by a specific 3-COPY pattern

Sources: [src/analysis_ghidra.cpp:695-781]()

### Example: MOV Classification

The `analysis_type_MOV` function demonstrates the pattern-matching approach:

| Pattern | Pcode | Classification |
|---------|-------|----------------|
| REG → REG | COPY | RZ_ANALYSIS_OP_TYPE_MOV |
| IMM → REG | COPY | RZ_ANALYSIS_OP_TYPE_MOV |
| IMM → MEM | STORE | RZ_ANALYSIS_OP_TYPE_MOV |

The function iterates through pcode operations, looking for COPY or STORE operations where:
- For COPY: Output is a register and input is immediate or register
- For STORE: Input is immediate

Sources: [src/analysis_ghidra.cpp:91-150]()

### Example: LOAD/STORE Classification

Memory operations are classified based on data flow direction:

**LOAD (Memory → Register)**
```
CPUI_LOAD [space, address] → register
CPUI_COPY memory_location → register
```

**STORE (Register/Immediate → Memory)**
```
CPUI_STORE [space, address, value]
CPUI_COPY register → memory_location
```

Sources: [src/analysis_ghidra.cpp:152-202](), [src/analysis_ghidra.cpp:204-273]()

### Stack Operation Detection

Stack operations are identified by checking if memory access uses the stack pointer register:

**PUSH Detection**
- CPUI_STORE operation
- Destination address uses stack pointer register
- Classified as RZ_ANALYSIS_OP_TYPE_UPUSH or RZ_ANALYSIS_OP_TYPE_RPUSH

**POP Detection**
- CPUI_LOAD operation  
- Source address uses stack pointer register
- Classified as RZ_ANALYSIS_OP_TYPE_POP

The stack pointer name is obtained from `sanalysis.sp_name` and compared against the register used in the memory operation.

Sources: [src/analysis_ghidra.cpp:303-392]()

## Pcode to ESIL Translation

The `sleigh_esil` function translates pcode operations into ESIL strings. ESIL is a stack-based intermediate language used by Rizin for emulation and symbolic execution.

### ESIL Translation Architecture

```mermaid
graph TD
    Input["Pcode Operations<br/>std::vector<Pcodeop>"]
    
    Stack["ESIL Stack<br/>std::vector<PcodeOperand*><br/>Tracks unique varnodes"]
    
    Stream["String Stream<br/>std::stringstream ss<br/>Builds ESIL output"]
    
    Input --> Iterate["Iterate Pcodes"]
    
    Iterate --> Switch{"Pcode Type"}
    
    Switch --> Copy["CPUI_COPY<br/>Push/Store operand"]
    Switch --> Load["CPUI_LOAD<br/>Memory read [size]"]
    Switch --> Store["CPUI_STORE<br/>Memory write =[size]"]
    Switch --> Branch["CPUI_BRANCH/CALL<br/>PC assignment"]
    Switch --> CBranch["CPUI_CBRANCH<br/>Conditional ?{}"]
    Switch --> Arithmetic["Arithmetic Ops<br/>+, -, *, /, &, |, ^, <<, >>"]
    Switch --> Compare["Comparison Ops<br/>==, <, <="]
    Switch --> FloatOp["Float Ops<br/>F+, F-, F*, F/, F==, F<"]
    Switch --> Extend["ZEXT/SEXT<br/>Sign extension"]
    Switch --> Piece["PIECE/SUBPIECE<br/>Bit manipulation"]
    Switch --> Unsupported["Unsupported<br/>Clear and exit"]
    
    Copy --> CheckUnique{"Output is<br/>unique varnode?"}
    CheckUnique -->|Yes| PushStack["Push to esil_stack"]
    CheckUnique -->|No| Assign["Generate: src,dst,="]
    
    PushStack --> Stream
    Assign --> Stream
    
    Load --> Stream
    Store --> Stream
    Branch --> Stream
    CBranch --> Stream
    Arithmetic --> Stream
    Compare --> Stream
    FloatOp --> Stream
    Extend --> Stream
    Piece --> Stream
    
    Stream --> Next["Next pcode"]
    Next --> Iterate
    
    Unsupported --> Clear["Clear stream and stack"]
    Clear --> Done
    
    Iterate -->|Complete| Output["Set analysis_op->esil<br/>Return ESIL string"]
    Output --> Done["Done"]
    
    style Stack fill:#fff4e6
    style Stream fill:#f0f8ff
    style FloatOp fill:#ffe6f0
```

**Translation Strategy**

The translator maintains:
1. **ESIL stack tracking**: Unique varnodes (temporary values) are tracked on a stack to enable proper PICK operations
2. **String stream**: ESIL operations are appended sequentially with comma separators
3. **Conditional handling**: Branch operations within pcode sequences abort translation to avoid incorrect behavior

Sources: [src/analysis_ghidra.cpp:810-1370]()

### Unique Varnode Handling

Sleigh uses "unique" varnodes as temporaries within instruction semantics. The translator tracks these on a simulated stack:

**Example: Multi-step arithmetic**
```
(unique, 0x100, 4) = INT_ADD r1, r2
(unique, 0x200, 4) = INT_MULT (unique, 0x100, 4), 3
r3 = COPY (unique, 0x200, 4)
```

**ESIL Output**
```
r1,NUM,r2,NUM,+,3,*,r3,=
```

The `print_if_unique` lambda checks if an operand is a unique varnode and generates a PICK operation to retrieve it from the stack.

Sources: [src/analysis_ghidra.cpp:816-830](), [src/analysis_ghidra.cpp:800-808]()

### Memory Operations

Memory operations are translated to ESIL's bracket notation:

| Pcode | ESIL | Description |
|-------|------|-------------|
| CPUI_LOAD [space, addr] → dst | `addr,[size],dst,=` | Load size bytes from addr to dst |
| CPUI_STORE [space, addr, src] | `src,addr,=[size]` | Store src to addr |
| CPUI_COPY mem → reg | `mem,[size],reg,=` | Copy from memory to register |
| CPUI_COPY reg → mem | `reg,mem,=[size]` | Copy from register to memory |

The size is obtained from the varnode size, and address space word size is accounted for (multiplied if not byte-addressable).

Sources: [src/analysis_ghidra.cpp:914-955]()

### Control Flow Translation

**Unconditional branches**
```
CPUI_BRANCH addr → "addr,pc,="
CPUI_CALL addr → "addr,pc,="
```

**Conditional branches**
```
CPUI_CBRANCH [addr, condition] → "condition,?{,addr,pc,=,}"
```

**Branch within pcode**: If a branch target is a constant (indicating branching within the instruction's pcode), translation is aborted since this represents complex control flow not expressible in ESIL.

Sources: [src/analysis_ghidra.cpp:959-1003]()

### Arithmetic Translation

Integer arithmetic operations map directly to ESIL:

| Pcode | ESIL | Notes |
|-------|------|-------|
| CPUI_INT_ADD | `+` | Addition with overflow masking |
| CPUI_INT_SUB | `-` | Subtraction |
| CPUI_INT_MULT | `*` | Multiplication |
| CPUI_INT_DIV | `SWAP,DUP,!,?{,1,\|,SWAP,0,&,},/` | Division with zero check |
| CPUI_INT_SDIV | `SIGN,SWAP,SIGN,DUP,!,?{,1,\|,SWAP,0,&,},/` | Signed division |
| CPUI_INT_AND | `&` | Bitwise AND |
| CPUI_INT_OR | `\|` | Bitwise OR |
| CPUI_INT_XOR | `^` | Bitwise XOR |
| CPUI_INT_LEFT | `<<` | Left shift |
| CPUI_INT_RIGHT | `>>` | Logical right shift |
| CPUI_INT_SRIGHT | `size*8,SWAP,SIGN,>>` | Arithmetic right shift |

All operations include result masking to the output varnode size: `size*8,1,<<,1,SWAP,-,&`

Sources: [src/analysis_ghidra.cpp:1113-1172]()

### Comparison Operations

Comparisons produce boolean results:

| Pcode | ESIL | Notes |
|-------|------|-------|
| CPUI_INT_EQUAL | `==` | Equality |
| CPUI_INT_NOTEQUAL | `==,!` | Inequality |
| CPUI_INT_LESS | `<` | Unsigned less than |
| CPUI_INT_LESSEQUAL | `<=` | Unsigned less or equal |
| CPUI_INT_SLESS | `size*8,SWAP,SIGN,SWAP,size*8,SWAP,SIGN,SWAP,<` | Signed less than |
| CPUI_INT_SLESSEQUAL | `size*8,SWAP,SIGN,SWAP,size*8,SWAP,SIGN,SWAP,<=` | Signed less or equal |

Signed comparisons first apply sign extension via the SIGN operation.

Sources: [src/analysis_ghidra.cpp:1060-1111]()

### Carry and Borrow Operations

Special operations for flag computation:

**CPUI_INT_CARRY** - Detects unsigned overflow
```
a,NUM,b,NUM,+,size*8,1,<<,1,SWAP,-,&,  # Compute sum with mask
a,NUM,>                                  # Compare to original
```

**CPUI_INT_SCARRY** - Detects signed overflow
```
# Extract sign bits, check for overflow condition
(a_sign ^ b_sign ^ 1) & (a_sign ^ result_sign)
```

**CPUI_INT_SBORROW** - Detects signed underflow
```
# Similar to SCARRY but for subtraction
```

Sources: [src/analysis_ghidra.cpp:1174-1271]()

## Custom ESIL Operations

The plugin extends ESIL with custom operations to handle features not natively supported by Rizin, particularly floating-point arithmetic.

### Custom Operation Registration

```mermaid
graph LR
    Init["esil_sleigh_init()"]
    
    Init --> PICK["PICK<br/>Const-only stack access"]
    Init --> NUM["NUM<br/>Register to immediate"]
    Init --> Eq["=<br/>Overridden assignment"]
    Init --> FloatConv["I2F, F2I, F2F<br/>Type conversions"]
    Init --> FloatMem["[4], [8], =[4], =[8]<br/>Float-aware memory ops"]
    Init --> FloatCmp["F==, F!=, F<, F<=<br/>Float comparisons"]
    Init --> FloatArith["F+, F-, F*, F/<br/>Float arithmetic"]
    Init --> FloatFunc["-F, CEIL, FLOOR,<br/>ROUND, SQRT, NAN"]
    Init --> Misc["SIGN, POPCOUNT"]
    
    style Init fill:#e8f4f8
    style FloatConv fill:#ffe6f0
    style FloatMem fill:#ffe6f0
    style FloatCmp fill:#ffe6f0
    style FloatArith fill:#ffe6f0
    style FloatFunc fill:#ffe6f0
```

Custom operations are registered in `esil_sleigh_init` using `rz_analysis_esil_set_op`, which replaces or adds operations to the ESIL virtual machine.

Sources: [src/analysis_ghidra.cpp:3235-3276]()

### Floating-Point Type System

Floating-point values in ESIL are represented as strings with an 'F' suffix:

**Format**: `<long_double_value>F`
**Example**: `3.14159265358979323846F`

**Type Detection**
The `esil_get_parm_type_float` function identifies floating-point values:
- Strings ending in 'F' with a decimal point
- Special values: `nanF`, `infF`, `-nanF`, `-infF`

**Register Tracking**
Register items are marked as floating-point using `RzRegItem->is_float`. This enables proper type handling during ESIL evaluation:
- `sleigh_reg_set_float`: Marks a register as holding a float
- `sleigh_reg_get_float`: Checks if a register holds a float

Sources: [src/analysis_ghidra.cpp:1883-1906](), [src/analysis_ghidra.cpp:2730-2741]()

### Floating-Point Memory Tracking

The global `float_mem` set tracks memory addresses known to contain floating-point values:

```cpp
static std::unordered_set<uintm> float_mem;
```

**Read Operations** (`sleigh_esil_peek4`, `sleigh_esil_peek8`):
- If address is in `float_mem`, read as float/double and push with 'F' suffix
- Otherwise, perform standard integer memory read

**Write Operations** (`sleigh_esil_poke4`, `sleigh_esil_poke8`):
- If source is float type, write as float/double and add address to `float_mem`
- Otherwise, perform standard integer write and remove address from `float_mem`

This tracking enables correct interpretation of memory contents for mixed integer/float code.

Sources: [src/analysis_ghidra.cpp:3057](), [src/analysis_ghidra.cpp:3059-3095](), [src/analysis_ghidra.cpp:3135-3233]()

### Floating-Point Arithmetic Operations

Each floating-point arithmetic operation:
1. Pops operands from ESIL stack
2. Extracts floating-point values using `esil_get_parm_float`
3. Performs the operation using C++ floating-point arithmetic
4. Handles special cases (NaN, infinity)
5. Detects overflow using `feclearexcept` and `fetestexcept`
6. Pushes result using `esil_pushnum_float`

**Example: Float Addition (F+)**

```
Operation: F+
Operands: src (top), dst (second)
Result: dst + src

Special handling:
- If either operand is NaN → result is NaN
- If overflow detected → result is NaN
- Otherwise → normal floating-point addition
```

Sources: [src/analysis_ghidra.cpp:2358-2401]()

### Floating-Point Comparison Operations

Comparison operations return boolean results (0 or 1):

| Operation | Function | Special Cases |
|-----------|----------|---------------|
| F== | `sleigh_esil_float_cmp` | NaN operands → 0 |
| F!= | `sleigh_esil_float_negcmp` | NaN operands → 0 |
| F< | `sleigh_esil_float_less` | NaN operands → 0 |
| F<= | `sleigh_esil_float_lesseq` | NaN operands → 0 |

IEEE 754 semantics: All comparisons involving NaN return false (0).

Sources: [src/analysis_ghidra.cpp:2181-2356]()

### Type Conversion Operations

**I2F (Integer to Float)**
Converts an integer to floating-point:
```
Stack: int_value
Result: int_value * 1.0 (as float)
```

**F2I (Float to Integer)**
Truncates float to integer:
```
Stack: float_value
Result: (st64)float_value
Special: NaN/Inf produce error
```

**F2F (Float to Float)**
Changes precision (float ↔ double ↔ long double):
```
Stack: size, float_value
Result: float_value cast to specified size
Sizes: 4 (float), 8 (double), 10/12/16 (long double)
```

Sources: [src/analysis_ghidra.cpp:2093-2179]()

### NUM Operation - Register Resolution

The `NUM` operation forces immediate resolution of register values:

**Problem**: Single-character register names in ESIL may be interpreted as symbols rather than registers in some contexts.

**Solution**: The `NUM` operation explicitly resolves a register to its numeric value:
```
Stack: register_name
Result: numeric_value
```

For floating-point registers, it resolves to the float value with 'F' suffix.

Sources: [src/analysis_ghidra.cpp:2744-2790]()

### PICK Operation Override

The custom `PICK` implementation (`sleigh_esil_consts_pick`) only accepts constant indices, preventing runtime-computed stack access that could cause issues with the unique varnode tracking system.

Sources: [src/analysis_ghidra.cpp:2030-2071]()

### SIGN Operation - Sign Extension

The `SIGN` operation performs sign extension:
```
Stack: value, bit_width
Result: sign-extended value

Example: 
  0xFF, 8, SIGN → 0xFFFFFFFFFFFFFFFF (if value's bit 7 is set)
```

This is used to convert unsigned values to signed for signed arithmetic operations.

Sources: [src/analysis_ghidra.cpp:2691-2728]()

## Register Profile Generation

The `get_reg_profile` function generates a Rizin register profile from Sleigh processor specifications, enabling Rizin to understand the target architecture's register set.

### Profile Generation Flow

```mermaid
graph TD
    Start["get_reg_profile()"]
    
    Init["sanalysis.init()<br/>Initialize Sleigh"]
    GetRegs["sanalysis.getRegs()<br/>Query register list"]
    
    Start --> Init
    Init --> GetRegs
    
    GetRegs --> IterRegs["Iterate registers"]
    
    IterRegs --> CheckGroup{"Register has<br/>group?"}
    
    CheckGroup -->|No| WriteGPR["Write: gpr name .size offset 0"]
    CheckGroup -->|Yes| MapGroup["Map group to RZ type:<br/>PC/Cx/DCR/STATUS → gpr<br/>FLAGS/Flags → flg<br/>AVX/VSX → ymm<br/>MMX → mmx<br/>ST/FPU → fpu<br/>DEBUG → drx"]
    
    WriteGPR --> Next["Next register"]
    MapGroup --> WriteReg["Write: type name .size offset 0"]
    WriteReg --> Next
    
    Next --> IterRegs
    
    IterRegs -->|Complete| WriteSpecial["Write special registers:<br/>=PC, =SP, =A0-A9, =R0-R3"]
    
    WriteSpecial --> AppendHardcoded["append_hardcoded_regs()<br/>Architecture-specific:<br/>=SN, =BP, etc."]
    
    AppendHardcoded --> Return["Return profile string"]
    Return --> Done["Done"]
    
    style GetRegs fill:#fff4e6
    style MapGroup fill:#f0f8ff
    style AppendHardcoded fill:#ffe6f0
```

**Profile Format**

Each register entry:
```
type  name  .size  offset  0
```

Example:
```
gpr  eax  .32  0  0
gpr  rax  .64  0  0
flg  eflags  .32  80  0
=PC  rip
=SP  rsp
=BP  rbp
```

Sources: [src/analysis_ghidra.cpp:1795-1875]()

### Register Group Mapping

Sleigh defines register groups that must be mapped to Rizin's register types:

| Sleigh Group | Rizin Type | Description |
|--------------|------------|-------------|
| PC, Cx, DCR, STATUS, SVE, CONTROL, SPR, SPR_UNNAMED, Alt, NEON | gpr | General purpose |
| FLAGS, Flags | flg | Flags/condition codes |
| AVX, VSX | ymm | 256-bit vector registers |
| MMX | mmx | MMX registers |
| ST, FPU | fpu | Floating-point unit |
| DEBUG | drx | Debug registers |

The mapping arrays `rz_reg_type_arr` and `rz_reg_string_arr` define this correspondence.

Sources: [src/analysis_ghidra.cpp:1645-1651](), [src/analysis_ghidra.cpp:1652-1684]()

### Special Register Assignment

Special registers are assigned from Sleigh metadata:

**Program Counter (=PC)**: `sanalysis.pc_name`
**Stack Pointer (=SP)**: `sanalysis.sp_name`
**Function Arguments (=A0-=A9)**: `sanalysis.arg_names[0..9]`
**Return Values (=R0-=R3)**: `sanalysis.ret_names[0..3]`

These assignments enable Rizin to perform function analysis and understand calling conventions.

Sources: [src/analysis_ghidra.cpp:1851-1860]()

### Architecture-Specific Registers

The `append_hardcoded_regs` function adds architecture-specific register assignments not available in Sleigh specs:

**Examples**:
- **ARM32**: `=SN r7`, `=BP r11`
- **ARM64**: `=SN x16`, `=BP x29`
- **x86-64**: `=SN rax`, `=BP rbp`
- **MIPS**: `=SN v0`, `=BP f30`
- **RISC-V**: `=BP s0`

These are hardcoded based on architecture name detection from the Sleigh ID string.

Sources: [src/analysis_ghidra.cpp:1686-1793]()

### Register Name Mapping

Sleigh register names may not match Rizin conventions. The `sanalysis.reg_mapping` dictionary provides name translation:

```
Sleigh internal name → User-facing name
```

This mapping is used throughout profile generation to ensure correct register references.

Sources: [src/analysis_ghidra.cpp:1818-1848]()

## ESIL Operation Summary

### Standard Operations Overridden

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| `=` | `sleigh_esil_eq` | Float-aware assignment |
| `==` | `sleigh_esil_cmp` | Enhanced comparison with flag updates |
| `[4]` | `sleigh_esil_peek4` | Float-aware 32-bit read |
| `[8]` | `sleigh_esil_peek8` | Float-aware 64-bit read |
| `=[4]` | `sleigh_esil_poke4` | Float-aware 32-bit write |
| `=[8]` | `sleigh_esil_poke8` | Float-aware 64-bit write |
| `PICK` | `sleigh_esil_consts_pick` | Const-only stack access |

### Custom Operations Added

| Category | Operations |
|----------|-----------|
| Type conversion | `I2F`, `F2I`, `F2F` |
| Float arithmetic | `F+`, `F-`, `F*`, `F/`, `-F` |
| Float comparison | `F==`, `F!=`, `F<`, `F<=` |
| Float functions | `CEIL`, `FLOOR`, `ROUND`, `SQRT`, `NAN` |
| Register resolution | `NUM` |
| Bit operations | `SIGN`, `POPCOUNT` |

Sources: [src/analysis_ghidra.cpp:3235-3276]()

## Integration with Rizin Framework

The plugin integrates with Rizin through the `RzAnalysisPlugin` interface:

| Callback | Function | Purpose |
|----------|----------|---------|
| `archinfo` | `archinfo()` | Returns instruction alignment |
| `op` | `sleigh_op()` | Analyzes single instruction |
| `get_reg_profile` | `get_reg_profile()` | Generates register profile |
| `esil_init` | `esil_sleigh_init()` | Initializes custom ESIL ops |
| `esil_fini` | `esil_sleigh_fini()` | Cleans up ESIL state |

The plugin is registered as:
- **Name**: "ghidra"
- **Architecture**: "sleigh"
- **ESIL support**: Enabled
- **License**: GPL3

Sources: [src/analysis_ghidra.cpp:3284-3306]()

---

# Page: Processor Specifications

# Processor Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Sleigh processor specification files used by rz-ghidra to support multiple architectures. It covers the file formats (`.slaspec`, `.sla`, `.cspec`, `.pspec`, `.ldefs`), the `sleighc` compiler that processes them, the build system integration, and the complete set of supported processor architectures.

For information about how these specifications are used during disassembly, see [Sleigh Disassembly System](#5.1). For information about instruction semantic analysis using these specifications, see [Sleigh Analysis and ESIL](#5.2).

---

## Sleigh Specification File Types

Sleigh uses multiple file types to describe processor architectures. These files work together to provide complete processor semantics.

```mermaid
graph TB
    subgraph "Source Files (Human-Readable)"
        SLASPEC["*.slaspec<br/>Instruction Semantics<br/>Pcode Definitions<br/>Addressing Modes"]
        CSPEC["*.cspec<br/>Calling Conventions<br/>Stack Layouts<br/>Return Mechanisms"]
        PSPEC["*.pspec<br/>Processor Metadata<br/>Endianness<br/>Address Sizes"]
        LDEFS["*.ldefs<br/>Language Definitions<br/>Variant Mappings<br/>Compiler IDs"]
    end
    
    subgraph "Compiled Files (Binary)"
        SLA["*.sla<br/>Compiled Sleigh<br/>Binary Format<br/>Fast Loading"]
    end
    
    subgraph "Compiler"
        SLEIGHC["sleighc Executable<br/>Parses .slaspec<br/>Generates .sla"]
    end
    
    SLASPEC --> SLEIGHC
    SLEIGHC --> SLA
    
    subgraph "Runtime Loading"
        SLEIGHASM["SleighAsm<br/>Disassembler"]
        SLEIGHANALYSIS["Sleigh Analysis<br/>Pcode Processor"]
    end
    
    SLA --> SLEIGHASM
    SLA --> SLEIGHANALYSIS
    CSPEC --> SLEIGHASM
    CSPEC --> SLEIGHANALYSIS
    PSPEC --> SLEIGHASM
    LDEFS --> SLEIGHASM
```

**Diagram: Sleigh File Type Relationships**

### File Format Descriptions

| File Type | Format | Purpose | Usage |
|-----------|--------|---------|-------|
| `.slaspec` | Text (Sleigh Language) | Source specification for instruction semantics, register definitions, and pcode operations | Compiled by `sleighc` into `.sla` files |
| `.sla` | Binary | Compiled instruction specifications for fast loading at runtime | Loaded by SleighAsm and Sleigh analysis components |
| `.cspec` | XML | Calling convention specifications including stack growth direction, parameter passing, return value locations | Read at runtime for function analysis |
| `.pspec` | XML | Processor metadata including endianness, pointer sizes, default memory spaces | Read at runtime during architecture initialization |
| `.ldefs` | XML | Language definition files mapping processor variants to specific compiler configurations | Used by ArchMap for architecture selection |

**Sources:** [ghidra/CMakeLists.txt:239-268]()

---

## The sleighc Compiler

The `sleighc` executable compiles human-readable `.slaspec` files into binary `.sla` files for runtime use.

### Build Configuration

```mermaid
graph LR
    subgraph "Source Components"
        COMPILE_CXX["slgh_compile.cc<br/>slgh_compile.hh<br/>Main Compiler Logic"]
        YACC_SRC["slghparse.y<br/>Sleigh Grammar"]
        FLEX_SRC["slghscan.l<br/>Sleigh Lexer"]
    end
    
    subgraph "Parser Generation"
        BISON["Bison<br/>Parser Generator"]
        FLEX["Flex<br/>Lexer Generator"]
        YACC_OUT["slghparse.cpp<br/>slghparse.hpp<br/>Generated Parser"]
        FLEX_OUT["slghscan.cpp<br/>Generated Lexer"]
    end
    
    subgraph "Dependencies"
        SLEIGH_LIB["ghidra_sleigh Library<br/>Sleigh Engine<br/>Symbol Tables<br/>Pattern Matching"]
        BASE_LIB["ghidra_base Library<br/>Core Types<br/>Address Spaces"]
    end
    
    subgraph "Output"
        SLEIGHC_EXE["sleighc Executable<br/>Command Line Compiler"]
    end
    
    YACC_SRC --> BISON
    BISON --> YACC_OUT
    FLEX_SRC --> FLEX
    FLEX --> FLEX_OUT
    
    COMPILE_CXX --> SLEIGHC_EXE
    YACC_OUT --> SLEIGHC_EXE
    FLEX_OUT --> SLEIGHC_EXE
    SLEIGH_LIB --> SLEIGHC_EXE
    BASE_LIB --> SLEIGH_LIB
```

**Diagram: sleighc Compiler Build Pipeline**

The `sleighc` compiler is built from the following components:

- **Compiler Sources**: [ghidra/CMakeLists.txt:129-131]() defines `SLEIGH_COMPILER_SOURCE_CXX` containing `slgh_compile.cc` and `slgh_compile.hh`
- **Grammar Parser**: [ghidra/CMakeLists.txt:133-134]() defines `SLEIGH_COMPILER_SOURCE_YACC` containing `slghparse.y`, which is processed by Bison to generate the parser
- **Lexer**: [ghidra/CMakeLists.txt:136-137]() defines `SLEIGH_COMPILER_SOURCE_FLEX` containing `slghscan.l`, which is processed by Flex to generate the lexer
- **Executable Target**: [ghidra/CMakeLists.txt:235-237]() creates the `sleighc` executable linking against `ghidra_sleigh`

**Sources:** [ghidra/CMakeLists.txt:129-137](), [ghidra/CMakeLists.txt:235-237]()

### Parser Generation Process

When `GENERATE_PARSERS` is enabled, the build system uses Bison and Flex to generate parser code:

1. **Bison Processing** [ghidra/CMakeLists.txt:166-180]():
   - Processes `.y` grammar files
   - Generates `.cpp` parser implementation
   - Uses custom prefix `yy` for `slghparse.y` (other files use their name as prefix)
   - Output directory: `${CMAKE_CURRENT_BINARY_DIR}/bison/`

2. **Flex Processing** [ghidra/CMakeLists.txt:186-188]():
   - Processes `.l` lexer files
   - Generates `slghscan.cpp` lexer implementation
   - Output directory: `${CMAKE_CURRENT_BINARY_DIR}/flex/`
   - Creates compatibility header for parser integration

3. **Pre-generated Files** [ghidra/CMakeLists.txt:189-202]():
   - When `GENERATE_PARSERS` is disabled, uses pre-generated `.hh` and `.cc` files from the Ghidra source tree
   - Allows building without Bison/Flex dependencies

**Sources:** [ghidra/CMakeLists.txt:159-202]()

---

## Supported Architectures

The rz-ghidra plugin supports all processor architectures provided by Ghidra's Sleigh specifications. These are located in the `ghidra/Ghidra/Processors/` directory tree within the Ghidra submodule.

### Architecture Discovery

```mermaid
graph TB
    subgraph "Ghidra Submodule"
        PROC_DIR["ghidra/Ghidra/Processors/<br/>Architecture Directories"]
        
        subgraph "Example: x86 Architecture"
            X86_DIR["x86/"]
            X86_SLASPEC["x86.slaspec<br/>x86-64.slaspec"]
            X86_CSPEC["x86.cspec<br/>x86-64.cspec<br/>x86gcc.cspec"]
            X86_PSPEC["x86.pspec"]
            X86_LDEFS["x86.ldefs"]
        end
        
        subgraph "Example: ARM Architecture"
            ARM_DIR["ARM/"]
            ARM_SLASPEC["ARM7_le.slaspec<br/>ARM8_le.slaspec<br/>Cortex.slaspec"]
            ARM_CSPEC["ARM.cspec<br/>ARM7_le.cspec"]
            ARM_PSPEC["ARM.pspec"]
            ARM_LDEFS["ARM.ldefs"]
        end
    end
    
    PROC_DIR --> X86_DIR
    PROC_DIR --> ARM_DIR
    X86_DIR --> X86_SLASPEC
    X86_DIR --> X86_CSPEC
    X86_DIR --> X86_PSPEC
    X86_DIR --> X86_LDEFS
    ARM_DIR --> ARM_SLASPEC
    ARM_DIR --> ARM_CSPEC
    ARM_DIR --> ARM_PSPEC
    ARM_DIR --> ARM_LDEFS
```

**Diagram: Processor Specification Directory Structure**

### Architecture List

The build system automatically discovers all architectures by scanning for `.slaspec` files:

[ghidra/CMakeLists.txt:240-243]() uses `file(GLOB_RECURSE)` to find all specification files:
- `SLASPEC_FILES`: All `*.slaspec` files
- `CSPEC_FILES`: All `*.cspec` files  
- `LDEFS_FILES`: All `*.ldefs` files
- `PSPEC_FILES`: All `*.pspec` files

Typical architectures include:

| Architecture | Variants | Common Uses |
|--------------|----------|-------------|
| x86 | x86 (32-bit), x86-64 (64-bit) | Desktop, server binaries |
| ARM | ARM7, ARM8, Cortex variants, Thumb mode | Embedded, mobile devices |
| MIPS | MIPS32, MIPS64, little-endian, big-endian | Routers, embedded systems |
| PowerPC | PPC32, PPC64, big-endian, little-endian | Embedded, gaming consoles |
| SPARC | SPARC32, SPARC64 | Servers, workstations |
| AVR | AVR8 | Arduino, microcontrollers |
| 68000 | 68000, 68020, 68030, 68040 | Legacy embedded systems |
| SuperH | SH-1, SH-2, SH-3, SH-4 | Automotive, gaming consoles |
| Z80 | Z80 | Legacy systems |
| 6502 | 6502, 65C02 | Legacy systems, NES |
| JVM | Java bytecode | Java class files |
| Dalvik | Android bytecode | Android DEX files |
| 8051 | Various 8051 variants | Embedded systems |
| PA-RISC | PA-RISC variants | HP servers |

**Sources:** [ghidra/CMakeLists.txt:240-243]()

---

## Build and Compilation Process

The build system compiles all `.slaspec` files into `.sla` files when `BUILD_SLASPECS` is enabled.

```mermaid
flowchart TD
    START[CMake Configure] --> GLOB[Discover All .slaspec Files<br/>file GLOB_RECURSE]
    GLOB --> CHECK{BUILD_SLASPECS<br/>Enabled?}
    CHECK -->|No| SKIP[Skip Compilation<br/>Use System Sleigh Files]
    CHECK -->|Yes| SLEIGHC_CHECK{sleighc Built?}
    
    SLEIGHC_CHECK -->|Yes| LOOP_START[For Each .slaspec File]
    
    LOOP_START --> EXTRACT[Extract File Name<br/>get_filename_component]
    EXTRACT --> OUTPUT[Compute Output Path<br/>SLEIGH_BASE/name.sla]
    OUTPUT --> CUSTOM[Add Custom Command<br/>add_custom_command]
    
    CUSTOM --> SLEIGHC_CMD["Execute: sleighc input.slaspec output.sla<br/>Working Directory: Processor Dir"]
    SLEIGHC_CMD --> DEPEND[Set Dependencies<br/>MAIN_DEPENDENCY: .slaspec<br/>DEPENDS: sleighc]
    
    DEPEND --> APPEND[Append to SLAFILES List]
    APPEND --> LOOP_END{More Files?}
    LOOP_END -->|Yes| LOOP_START
    LOOP_END -->|No| TARGET[Create 'sla' Target<br/>add_custom_target]
    
    TARGET --> INSTALL[Install Rule<br/>.sla, .cspec, .ldefs, .pspec<br/>to SLEIGH_INSTALL_DEST]
    INSTALL --> END[Build Complete]
    SKIP --> END
```

**Diagram: Sleigh Specification Build Flow**

### Build Process Details

1. **File Discovery** [ghidra/CMakeLists.txt:240-243]():
   ```
   file(GLOB_RECURSE SLASPEC_FILES "ghidra/Ghidra/Processors/*.slaspec")
   file(GLOB_RECURSE CSPEC_FILES "ghidra/Ghidra/Processors/*.cspec")
   file(GLOB_RECURSE LDEFS_FILES "ghidra/Ghidra/Processors/*.ldefs")
   file(GLOB_RECURSE PSPEC_FILES "ghidra/Ghidra/Processors/*.pspec")
   ```

2. **Output Directory Setup** [ghidra/CMakeLists.txt:244-246]():
   - Creates `${CMAKE_CURRENT_BINARY_DIR}/sleigh` directory
   - All compiled `.sla` files are placed here

3. **Compilation Commands** [ghidra/CMakeLists.txt:247-257]():
   - For each `.slaspec` file:
     - Extracts base name without extension
     - Determines input directory (for includes)
     - Creates output path: `${SLEIGH_BASE}/${sleigh_name}.sla`
     - Adds custom command: `sleighc "${slaspec}" "${sla_file}"`
     - Sets working directory to processor directory (for relative includes)
     - Declares dependency on source `.slaspec` and `sleighc` executable

4. **Target Creation** [ghidra/CMakeLists.txt:258]():
   - Creates `sla` target with `ALL` flag
   - Ensures all `.sla` files are built by default
   - Dependencies: All `.sla` files in `SLAFILES` list

**Sources:** [ghidra/CMakeLists.txt:239-258]()

---

## Installation Layout

Compiled Sleigh specifications and supporting files are installed to a dedicated directory.

```mermaid
graph TB
    subgraph "Build Directory"
        BUILD_SLEIGH["CMAKE_CURRENT_BINARY_DIR/sleigh/<br/>Compiled .sla Files"]
        BUILD_SOURCES["ghidra/Ghidra/Processors/<br/>Source .cspec, .ldefs, .pspec"]
    end
    
    subgraph "Installation Target"
        INSTALL_DIR["SLEIGH_INSTALL_DEST<br/>Default: RIZIN_INSTALL_PLUGDIR/rz_ghidra_sleigh"]
        
        INSTALLED_SLA["*.sla<br/>Compiled Sleigh Specs<br/>Binary Format"]
        INSTALLED_CSPEC["*.cspec<br/>Calling Conventions<br/>XML Format"]
        INSTALLED_LDEFS["*.ldefs<br/>Language Definitions<br/>XML Format"]
        INSTALLED_PSPEC["*.pspec<br/>Processor Metadata<br/>XML Format"]
    end
    
    subgraph "Runtime Discovery"
        CONFIG["ghidra.sleighhome<br/>Configuration Variable"]
        ARCHMAP["ArchMap::getLanguage<br/>Architecture Selection"]
        SLEIGHASM["SleighAsm Constructor<br/>Loads Specifications"]
    end
    
    BUILD_SLEIGH --> INSTALLED_SLA
    BUILD_SOURCES --> INSTALLED_CSPEC
    BUILD_SOURCES --> INSTALLED_LDEFS
    BUILD_SOURCES --> INSTALLED_PSPEC
    
    INSTALLED_SLA --> CONFIG
    INSTALLED_CSPEC --> CONFIG
    INSTALLED_LDEFS --> CONFIG
    INSTALLED_PSPEC --> CONFIG
    
    CONFIG --> ARCHMAP
    ARCHMAP --> SLEIGHASM
```

**Diagram: Sleigh Installation and Discovery**

### Installation Configuration

[ghidra/CMakeLists.txt:259-269]() handles installation and path configuration:

1. **Installation Destination** [ghidra/CMakeLists.txt:259]():
   - Target: `${RIZIN_INSTALL_PLUGDIR}/rz_ghidra_sleigh`
   - Relative to Rizin's plugin directory

2. **Files Installed** [ghidra/CMakeLists.txt:260]():
   ```
   install(FILES ${SLAFILES} ${CSPEC_FILES} ${LDEFS_FILES} ${PSPEC_FILES} 
           DESTINATION "${SLEIGH_INSTALL_DEST}")
   ```
   - All compiled `.sla` files
   - All `.cspec` calling convention files
   - All `.ldefs` language definition files
   - All `.pspec` processor specification files

3. **Default Path Computation** [ghidra/CMakeLists.txt:261-268]():
   - If `SLEIGH_INSTALL_DEST` is absolute: use as-is
   - If relative: prepend `CMAKE_INSTALL_PREFIX`
   - Result stored in `SLEIGHHOME_DEFAULT`
   - Exported to parent scope for use by plugin configuration

### Runtime Discovery

At runtime, plugins discover Sleigh specifications through:

1. **Configuration Variable**: `ghidra.sleighhome` points to installation directory
2. **Default Path**: Set to `SLEIGHHOME_DEFAULT` if not explicitly configured
3. **File Loading**: `SleighAsm` and Sleigh analysis components load files from this directory

**Sources:** [ghidra/CMakeLists.txt:259-269]()

---

## Specification File Locations

The table below shows where each file type originates and where it's installed:

| File Type | Source Location | Build Artifact | Installation Location | Used By |
|-----------|----------------|----------------|----------------------|---------|
| `.slaspec` | `ghidra/Ghidra/Processors/*/` | — | Not installed (source only) | sleighc compiler |
| `.sla` | — | `${CMAKE_CURRENT_BINARY_DIR}/sleigh/` | `${SLEIGH_INSTALL_DEST}/` | SleighAsm, Sleigh analysis |
| `.cspec` | `ghidra/Ghidra/Processors/*/` | — | `${SLEIGH_INSTALL_DEST}/` | RizinArchitecture, function analysis |
| `.ldefs` | `ghidra/Ghidra/Processors/*/` | — | `${SLEIGH_INSTALL_DEST}/` | ArchMap language selection |
| `.pspec` | `ghidra/Ghidra/Processors/*/` | — | `${SLEIGH_INSTALL_DEST}/` | Architecture initialization |

---

## Ghidra Submodule Source

The Sleigh specifications come from the Ghidra repository embedded as a Git submodule.

[.gitmodules:1-3]() defines the submodule:
```
[submodule "ghidra/ghidra"]
    path = ghidra/ghidra
    url = https://github.com/rizinorg/ghidra.git
```

This is a fork of the official Ghidra repository maintained by the Rizin organization, ensuring compatibility with rz-ghidra's integration layer.

**Sources:** [.gitmodules:1-3](), [ghidra/CMakeLists.txt:139]()

---

# Page: Ghidra Library Components

# Ghidra Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains the embedded Ghidra C++ components that provide the core decompilation and Sleigh disassembly functionality within rz-ghidra. It covers the library architecture, source file organization, and build system that compiles these components into static libraries.

For information about how rz-ghidra plugins interact with these libraries, see [Plugin Architecture](#2). For details on Sleigh processor specifications and their usage, see [Processor Specifications](#5.3).

## Ghidra Submodule

The rz-ghidra project embeds Ghidra's C++ decompiler and Sleigh components as a git submodule rather than requiring a full Ghidra installation. The submodule is located at [ghidra/ghidra]() and points to a fork maintained at https://github.com/rizinorg/ghidra.git.

The embedded components include only the essential C++ source files from Ghidra's decompiler feature, not the entire Java-based Ghidra application. This selective embedding keeps the dependency footprint minimal while providing full decompilation and Sleigh capabilities.

**Sources:** [.gitmodules:1-3]()

## Library Architecture

The Ghidra components are organized into four static libraries with a clear dependency hierarchy:

```mermaid
graph TD
    ghidra_base["ghidra_base<br/>Core Types & Services"]
    ghidra_decompiler["ghidra_decompiler<br/>Decompilation Engine"]
    ghidra_sleigh["ghidra_sleigh<br/>Sleigh Processor Engine"]
    ghidra_libdecomp["ghidra_libdecomp<br/>Unified API Wrapper"]
    
    sleighc["sleighc<br/>Sleigh Compiler Executable"]
    
    core_plugin["core_ghidra.so<br/>Plugin"]
    asm_plugin["asm_ghidra.so<br/>Plugin"]
    analysis_plugin["analysis_ghidra.so<br/>Plugin"]
    
    ghidra_base --> ghidra_decompiler
    ghidra_base --> ghidra_sleigh
    ghidra_base --> sleighc
    
    ghidra_decompiler --> ghidra_libdecomp
    ghidra_sleigh --> ghidra_libdecomp
    
    ghidra_libdecomp --> core_plugin
    ghidra_sleigh --> asm_plugin
    ghidra_sleigh --> analysis_plugin
    
    style ghidra_base fill:#e8e8e8
    style ghidra_decompiler fill:#e8e8e8
    style ghidra_sleigh fill:#e8e8e8
    style ghidra_libdecomp fill:#d0d0d0
```

### ghidra_base

The foundational library providing core services used by all other Ghidra components. Built from [SOURCE_BASE_CXX]() at [ghidra/CMakeLists.txt:6-15]().

| Category | Files |
|----------|-------|
| **XML Parsing** | xml.cc (generated from xml.y) |
| **Memory & Addressing** | marshal.cc, space.cc, address.cc |
| **Core Data Types** | float.cc, pcoderaw.cc |
| **Instruction Translation** | translate.cc, opcodes.cc, globalcontext.cc |

The library is compiled with position-independent code (`POSITION_INDEPENDENT_CODE ON`) to support shared library linking. It includes a generated parser from [xml.y]() processed through Bison.

**Sources:** [ghidra/CMakeLists.txt:6-18, 204-206]()

### ghidra_decompiler

The decompilation engine that transforms low-level pcode into high-level C or Java representations. Built from [SOURCE_DECOMPILER_CXX]() at [ghidra/CMakeLists.txt:21-80]().

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Architecture** | Processor configuration and capabilities | architecture.cc, capability.cc, options.cc |
| **IR Representation** | Pcode operations and varnodes | op.cc, varnode.cc, pcoderaw.cc |
| **Data Flow** | SSA form construction and analysis | flow.cc, heritage.cc, funcdata.cc, funcdata_varnode.cc, funcdata_op.cc |
| **Type System** | Type inference and propagation | type.cc, database.cc, variable.cc, varmap.cc |
| **Control Flow** | Graph construction and structuring | graph.cc, cover.cc, block.cc, blockaction.cc, funcdata_block.cc |
| **Optimization** | Action pipeline and transformations | action.cc, ruleaction.cc, coreaction.cc, transform.cc |
| **Code Generation** | Pretty printing to C/Java | prettyprint.cc, printlanguage.cc, printc.cc, printjava.cc |
| **Emulation** | Symbolic execution support | emulate.cc, emulateutil.cc, memstate.cc, opbehavior.cc |

The engine implements an action-based optimization pipeline where multiple analysis passes refine the intermediate representation progressively.

**Sources:** [ghidra/CMakeLists.txt:20-80, 208-211]()

### ghidra_sleigh

The Sleigh processor specification engine that provides instruction semantics for multiple architectures. Built from [SOURCE_SLEIGH_CXX]() at [ghidra/CMakeLists.txt:101-112]().

| Component | Files | Purpose |
|-----------|-------|---------|
| **Sleigh Architecture** | sleigh_arch.cc | Architecture interface implementation |
| **Instruction Translation** | sleigh.cc | Main translation engine |
| **Semantic Injection** | inject_sleigh.cc | Pcode injection framework |
| **Specification Management** | filemanage.cc | Sleigh file loading |
| **Semantics Processing** | semantics.cc, pcodecompile.cc | Pcode semantic compilation |
| **Pattern Matching** | slghpattern.cc, slghpatexpress.cc | Instruction pattern matching |
| **Symbol Tables** | slghsymbol.cc, context.cc | Sleigh symbol management |
| **Base Implementation** | sleighbase.cc | Core Sleigh functionality |

The library includes parsers generated from [pcodeparse.y]() and [grammar.y]() using Bison.

**Sources:** [ghidra/CMakeLists.txt:100-112, 213-216]()

### ghidra_libdecomp

A unified wrapper library that combines the decompiler and Sleigh engines into a single interface. Built from [SOURCE_LIBDECOMP_CXX]() at [ghidra/CMakeLists.txt:83-84]().

This library links both `ghidra_decompiler` and `ghidra_sleigh` (line 219) and provides the main API surface used by the core_ghidra plugin. It consists primarily of [libdecomp.cc]() which coordinates between the decompilation engine and architecture-specific Sleigh processors.

**Sources:** [ghidra/CMakeLists.txt:83-84, 218-220]()

## Source File Organization

The Ghidra source files are located in the submodule at [ghidra/Ghidra/Features/Decompiler/src/decompile/cpp]() as specified by `SOURCE_DIR` at [ghidra/CMakeLists.txt:139]().

```mermaid
graph TB
    subgraph "ghidra/Ghidra/Features/Decompiler/src/decompile/cpp"
        subgraph "Base Layer"
            xml["xml.y → xml.cc<br/>(generated)"]
            marshal["marshal.cc"]
            space["space.cc"]
            address["address.cc"]
            float["float.cc"]
            translate["translate.cc"]
        end
        
        subgraph "Decompiler Layer"
            architecture["architecture.cc"]
            funcdata["funcdata.cc<br/>funcdata_block.cc<br/>funcdata_varnode.cc<br/>funcdata_op.cc"]
            flow["flow.cc<br/>heritage.cc"]
            action["action.cc<br/>ruleaction.cc<br/>coreaction.cc"]
            print["printc.cc<br/>printjava.cc<br/>prettyprint.cc"]
            type["type.cc<br/>variable.cc<br/>database.cc"]
        end
        
        subgraph "Sleigh Layer"
            sleigh["sleigh.cc<br/>sleigh_arch.cc"]
            patterns["slghpattern.cc<br/>slghpatexpress.cc"]
            semantics["semantics.cc<br/>pcodecompile.cc"]
            parsers["pcodeparse.y → pcodeparse.cc<br/>grammar.y → grammar.cc"]
        end
        
        subgraph "Unified API"
            libdecomp["libdecomp.cc"]
        end
    end
    
    xml --> architecture
    marshal --> architecture
    space --> architecture
    address --> architecture
    
    architecture --> funcdata
    funcdata --> flow
    flow --> action
    action --> print
    architecture --> type
    
    translate --> sleigh
    patterns --> sleigh
    semantics --> sleigh
    parsers --> sleigh
    
    architecture --> libdecomp
    sleigh --> libdecomp
```

**Sources:** [ghidra/CMakeLists.txt:6-112, 139]()

## Build System Overview

The Ghidra components are built through CMake targets defined in [ghidra/CMakeLists.txt](). The build process involves several stages:

### Static Library Compilation

Each library is compiled with specific properties:

```mermaid
graph LR
    sources["Source Files<br/>.cc files"]
    yacc["Parser Specs<br/>.y files"]
    bison["Bison Parser<br/>Generator"]
    generated["Generated<br/>Parsers"]
    compile["C++ Compiler"]
    libs["Static Libraries<br/>.a files"]
    
    sources --> compile
    yacc --> bison
    bison --> generated
    generated --> compile
    compile --> libs
```

| Library | Source Set | Generated Files | Dependencies |
|---------|------------|-----------------|--------------|
| `ghidra_base` | SOURCE_BASE_CXX | xml.cc (from xml.y) | None |
| `ghidra_decompiler` | SOURCE_DECOMPILER_CXX | None | ghidra_base |
| `ghidra_sleigh` | SOURCE_SLEIGH_CXX | pcodeparse.cc, grammar.cc | ghidra_base |
| `ghidra_libdecomp` | SOURCE_LIBDECOMP_CXX | None | ghidra_decompiler, ghidra_sleigh |

All libraries set `POSITION_INDEPENDENT_CODE ON` to enable linking into shared libraries (plugins).

**Sources:** [ghidra/CMakeLists.txt:204-220]()

### Parser Generation

When `GENERATE_PARSERS` is enabled, the build system uses Bison and Flex to generate parsers from specification files:

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| **Bison** | xml.y | xml.cpp | ghidra_base |
| **Bison** | pcodeparse.y | pcodeparse.cpp | ghidra_sleigh |
| **Bison** | grammar.y | grammar.cpp | ghidra_sleigh |
| **Bison** | slghparse.y | slghparse.cpp | sleighc |
| **Flex** | slghscan.l | slghscan.cpp | sleighc |

The `build_bison` macro at [ghidra/CMakeLists.txt:166-180]() handles parser generation with appropriate prefix settings (e.g., `slghparse` uses prefix `yy`).

When `GENERATE_PARSERS` is disabled, the build uses pre-generated parser files included in the Ghidra submodule at [ghidra/CMakeLists.txt:190-202]().

**Sources:** [ghidra/CMakeLists.txt:159-202]()

### Sleigh Compiler (sleighc)

The Sleigh compiler executable is built from [SLEIGH_COMPILER_SOURCE_CXX]() and links against `ghidra_sleigh`:

```mermaid
graph LR
    slgh_compile["slgh_compile.cc<br/>slgh_compile.hh"]
    slghparse_y["slghparse.y"]
    slghscan_l["slghscan.l"]
    
    bison["Bison"]
    flex["Flex"]
    
    slghparse_cpp["slghparse.cpp"]
    slghscan_cpp["slghscan.cpp"]
    
    ghidra_sleigh["ghidra_sleigh<br/>library"]
    
    compile["C++ Compiler"]
    sleighc["sleighc<br/>executable"]
    
    slgh_compile --> compile
    slghparse_y --> bison
    slghscan_l --> flex
    bison --> slghparse_cpp
    flex --> slghscan_cpp
    slghparse_cpp --> compile
    slghscan_cpp --> compile
    ghidra_sleigh --> compile
    compile --> sleighc
```

The executable is defined at [ghidra/CMakeLists.txt:235-237]() and is essential for compiling processor specifications.

**Sources:** [ghidra/CMakeLists.txt:129-137, 235-237]()

## Sleigh Specification Compilation

When `BUILD_SLASPECS` is enabled, the build system compiles all Sleigh processor specifications into binary `.sla` files:

### Specification File Discovery

The build system locates specification files using glob patterns:

```mermaid
graph TD
    ghidra_processors["ghidra/Ghidra/Processors/<br/>Architecture Directories"]
    
    glob_slaspec["GLOB_RECURSE<br/>*.slaspec"]
    glob_cspec["GLOB_RECURSE<br/>*.cspec"]
    glob_ldefs["GLOB_RECURSE<br/>*.ldefs"]
    glob_pspec["GLOB_RECURSE<br/>*.pspec"]
    
    slaspec_files["SLASPEC_FILES<br/>Processor Semantics"]
    cspec_files["CSPEC_FILES<br/>Compiler Specs"]
    ldefs_files["LDEFS_FILES<br/>Language Definitions"]
    pspec_files["PSPEC_FILES<br/>Processor Specs"]
    
    ghidra_processors --> glob_slaspec
    ghidra_processors --> glob_cspec
    ghidra_processors --> glob_ldefs
    ghidra_processors --> glob_pspec
    
    glob_slaspec --> slaspec_files
    glob_cspec --> cspec_files
    glob_ldefs --> ldefs_files
    glob_pspec --> pspec_files
```

**Sources:** [ghidra/CMakeLists.txt:240-243]()

### Compilation Process

Each `.slaspec` file is compiled into a `.sla` file using `sleighc`:

```mermaid
graph LR
    slaspec["Architecture.slaspec<br/>Sleigh Source"]
    sleighc["sleighc<br/>Compiler"]
    sla["Architecture.sla<br/>Binary Spec"]
    install["RIZIN_INSTALL_PLUGDIR/<br/>rz_ghidra_sleigh/"]
    
    slaspec -->|"compile"| sleighc
    sleighc --> sla
    sla -->|"install"| install
    
    cspec["*.cspec files"]
    ldefs["*.ldefs files"]
    pspec["*.pspec files"]
    
    cspec -->|"copy"| install
    ldefs -->|"copy"| install
    pspec -->|"copy"| install
```

The compilation is defined by a custom command at [ghidra/CMakeLists.txt:251-256]():

```
add_custom_command(OUTPUT "${sla_file}"
    COMMAND sleighc "${slaspec}" "${sla_file}"
    MAIN_DEPENDENCY "${slaspec}"
    WORKING_DIRECTORY "${sleigh_dir}"
    DEPENDS sleighc)
```

All compiled `.sla` files and supporting specification files (`.cspec`, `.ldefs`, `.pspec`) are installed to `${RIZIN_INSTALL_PLUGDIR}/rz_ghidra_sleigh` and the path is set as the default `SLEIGHHOME_DEFAULT` value.

**Sources:** [ghidra/CMakeLists.txt:239-269]()

## Optional Executables

The build system supports two optional executables beyond the core libraries:

### ghidra_decompiler_exec (decompile)

Built when `BUILD_DECOMPILE_EXECUTABLE` is enabled, this produces the standalone `decompile` executable that Ghidra itself uses for command-line decompilation. It links against `ghidra_decompiler` and includes Ghidra-specific interface code from [SOURCE_GHIDRA_CXX]() at [ghidra/CMakeLists.txt:87-97]().

**Sources:** [ghidra/CMakeLists.txt:223-227]()

### ghidra_decompiler_cli (decompile_cli)

Built when `BUILD_DECOMPILE_CLI_EXECUTABLE` is enabled, this produces a command-line interface for testing decompilation. It links against `ghidra_libdecomp` and includes console interface code from [SOURCE_CONSOLE_CXX]() at [ghidra/CMakeLists.txt:119-126]().

**Sources:** [ghidra/CMakeLists.txt:229-233]()

---

# Page: Library Architecture

# Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the layered architecture of the embedded Ghidra C++ libraries within rz-ghidra. It covers the four static libraries (`ghidra_base`, `ghidra_decompiler`, `ghidra_sleigh`, `ghidra_libdecomp`), their dependencies, responsibilities, and the source files that comprise each library. For information about how the build system generates parsers and compiles these libraries, see [Build System and Parser Generation](#6.2). For information about how rz-ghidra plugins use these libraries, see [Plugin Architecture](#2).

The Ghidra library components are embedded as a git submodule from https://github.com/rizinorg/ghidra.git and compiled as static libraries that are linked into the rz-ghidra plugins. They do not require a full Ghidra installation.

---

## Library Overview

The Ghidra components are organized into four static libraries with clear separation of concerns:

| Library | Purpose | Dependencies | Primary Role |
|---------|---------|--------------|--------------|
| `ghidra_base` | Foundational types and operations | None | Address spaces, floating-point, XML parsing, pcode primitives, opcodes, global context |
| `ghidra_decompiler` | Decompilation engine | `ghidra_base` | Control flow analysis, dataflow analysis, type inference, high-level C code generation |
| `ghidra_sleigh` | Processor specification system | `ghidra_base` | Sleigh language parsing, instruction semantics, pcode generation from binary instructions |
| `ghidra_libdecomp` | Unified API layer | `ghidra_decompiler`, `ghidra_sleigh` | Single library interface combining decompilation and Sleigh capabilities |

All libraries are compiled with position-independent code (`POSITION_INDEPENDENT_CODE ON`) to support dynamic linking in plugin environments.

**Sources:** [ghidra/CMakeLists.txt:204-220]()

---

## Dependency Hierarchy

The libraries form a three-tier dependency hierarchy:

```mermaid
graph TB
    subgraph "Tier 3: Unified API"
        libdecomp["ghidra_libdecomp<br/>(libdecomp.cc)"]
    end
    
    subgraph "Tier 2: Independent Services"
        decompiler["ghidra_decompiler<br/>(80+ source files)"]
        sleigh["ghidra_sleigh<br/>(12+ source files)"]
    end
    
    subgraph "Tier 1: Foundation"
        base["ghidra_base<br/>(8 source files + xml.y)"]
    end
    
    subgraph "rz-ghidra Plugins"
        core["core_ghidra.so"]
        asm["asm_ghidra.so"]
        analysis["analysis_ghidra.so"]
    end
    
    libdecomp --> decompiler
    libdecomp --> sleigh
    decompiler --> base
    sleigh --> base
    
    core --> libdecomp
    asm --> sleigh
    analysis --> sleigh
    
    style base fill:#f9f9f9
    style decompiler fill:#f9f9f9
    style sleigh fill:#f9f9f9
    style libdecomp fill:#f9f9f9
```

**Key Architectural Principles:**

1. **Foundation Layer** (`ghidra_base`): No external dependencies, provides primitives used by all other libraries
2. **Service Layer** (`ghidra_decompiler`, `ghidra_sleigh`): Independent of each other, both depend only on `ghidra_base`
3. **API Layer** (`ghidra_libdecomp`): Combines both services into a single interface for the core plugin
4. **Plugin Consumption**: Core plugin uses the unified API; asm and analysis plugins use Sleigh directly

**Sources:** [ghidra/CMakeLists.txt:204-220]()

---

## ghidra_base - Foundation Layer

`ghidra_base` provides fundamental data structures and operations used throughout the Ghidra codebase. It has no dependencies and serves as the base for all other libraries.

### Core Components

| Source File | Purpose |
|-------------|---------|
| `marshal.cc` | Serialization and deserialization utilities |
| `space.cc` | Address space management (RAM, registers, unique spaces) |
| `float.cc` | Floating-point representation and operations |
| `address.cc` | Address and address range abstractions |
| `pcoderaw.cc` | Raw pcode operation structures |
| `translate.cc` | Translation context and utilities |
| `opcodes.cc` | Pcode opcode definitions and metadata |
| `globalcontext.cc` | Global context database for instruction semantics |
| `xml.y` / `xml.cc` | XML parsing (generated by Bison or pre-generated) |

### Key Abstractions

The library defines fundamental types referenced throughout the decompiler and Sleigh systems:

- **Address Spaces**: `AddrSpace` hierarchy representing different memory spaces (RAM, register, constant, unique temporary storage)
- **Address Representation**: `Address` class with space ID and offset, supporting arithmetic and comparison
- **Pcode Operations**: `PcodeOpRaw` structure representing low-level operations in the intermediate representation
- **Context Management**: `ContextDatabase` for tracking processor state context during disassembly
- **XML Infrastructure**: Parser for Ghidra's XML-based configuration and communication formats

**Sources:** [ghidra/CMakeLists.txt:6-18](), [ghidra/CMakeLists.txt:190-192](), [ghidra/CMakeLists.txt:204-206]()

---

## ghidra_decompiler - Decompilation Engine

`ghidra_decompiler` implements the complete decompilation pipeline from pcode to high-level C code. It depends only on `ghidra_base`.

### Source File Categories

The library comprises 80+ source files organized by functionality:

```mermaid
graph LR
    subgraph "Architecture & Options"
        capability["capability.cc"]
        architecture["architecture.cc"]
        options["options.cc"]
    end
    
    subgraph "Control Flow"
        graph["graph.cc"]
        cover["cover.cc"]
        block["block.cc"]
        flow["flow.cc"]
        jumptable["jumptable.cc"]
    end
    
    subgraph "Data Flow"
        varnode["varnode.cc"]
        op["op.cc"]
        heritage["heritage.cc"]
        subflow["subflow.cc"]
    end
    
    subgraph "Type System"
        type["type.cc"]
        cast["cast.cc"]
        typeop["typeop.cc"]
        variable["variable.cc"]
        varmap["varmap.cc"]
    end
    
    subgraph "Function Analysis"
        funcdata["funcdata.cc"]
        funcdata_block["funcdata_block.cc"]
        funcdata_varnode["funcdata_varnode.cc"]
        funcdata_op["funcdata_op.cc"]
        fspec["fspec.cc"]
    end
    
    subgraph "Transformation Pipeline"
        action["action.cc"]
        ruleaction["ruleaction.cc"]
        coreaction["coreaction.cc"]
        blockaction["blockaction.cc"]
        transform["transform.cc"]
    end
    
    subgraph "Output Generation"
        prettyprint["prettyprint.cc"]
        printlanguage["printlanguage.cc"]
        printc["printc.cc"]
        printjava["printjava.cc"]
    end
    
    subgraph "Supporting Systems"
        database["database.cc"]
        loadimage["loadimage.cc"]
        emulate["emulate.cc"]
        userop["userop.cc"]
        stringmanage["stringmanage.cc"]
    end
```

### Key Subsystems

1. **Function Data Model** (`funcdata.cc`, `funcdata_block.cc`, `funcdata_varnode.cc`, `funcdata_op.cc`): Represents a function under analysis with its pcode operations, varnodes (data flow nodes), and control flow structure

2. **Transformation Actions** (`action.cc`, `ruleaction.cc`, `coreaction.cc`, `blockaction.cc`): Pipeline of analysis and transformation passes that progressively refine pcode into high-level constructs

3. **Type Inference** (`type.cc`, `variable.cc`, `varmap.cc`, `cast.cc`): Type propagation system that infers and assigns types to variables based on usage patterns

4. **Control Flow Analysis** (`block.cc`, `graph.cc`, `flow.cc`, `jumptable.cc`): Graph-based control flow structuring and jump table recovery

5. **Pretty Printing** (`printc.cc`, `printjava.cc`, `prettyprint.cc`): Code generation backends that emit formatted C or Java source code

**Sources:** [ghidra/CMakeLists.txt:21-80](), [ghidra/CMakeLists.txt:208-211]()

---

## ghidra_sleigh - Processor Specification System

`ghidra_sleigh` implements the Sleigh processor specification language, enabling architecture-independent instruction disassembly and semantic analysis. It depends only on `ghidra_base`.

### Source File Organization

```mermaid
graph TB
    subgraph "Core Sleigh Files"
        sleigh_arch["sleigh_arch.cc<br/>Architecture Integration"]
        sleigh["sleigh.cc<br/>Main Sleigh Engine"]
        sleighbase["sleighbase.cc<br/>Base Sleigh Functionality"]
    end
    
    subgraph "Semantic Processing"
        semantics["semantics.cc<br/>Instruction Semantics"]
        pcodecompile["pcodecompile.cc<br/>Pcode Compilation"]
        inject_sleigh["inject_sleigh.cc<br/>Pcode Injection"]
    end
    
    subgraph "Pattern Matching"
        slghpattern["slghpattern.cc<br/>Pattern Structures"]
        slghpatexpress["slghpatexpress.cc<br/>Pattern Expressions"]
    end
    
    subgraph "Symbol System"
        slghsymbol["slghsymbol.cc<br/>Sleigh Symbols"]
        context["context.cc<br/>Context Variables"]
    end
    
    subgraph "File Management"
        filemanage["filemanage.cc<br/>Specification Loading"]
    end
    
    subgraph "Generated Parsers"
        pcodeparse["pcodeparse.y -> .cc<br/>Pcode Parser"]
        grammar["grammar.y -> .cc<br/>Grammar Parser"]
    end
    
    sleigh_arch --> sleigh
    sleigh --> sleighbase
    sleigh --> semantics
    sleigh --> slghpattern
    sleigh --> slghsymbol
    semantics --> pcodecompile
    pcodecompile --> grammar
    pcodecompile --> pcodeparse
    filemanage --> sleigh
```

### Key Components

| Source File | Purpose |
|-------------|---------|
| `sleigh.cc` | Main Sleigh disassembly engine, instruction decoding |
| `sleigh_arch.cc` | Architecture interface for Sleigh-based systems |
| `semantics.cc` | Instruction semantic translation to pcode |
| `pcodecompile.cc` | Compiler for pcode expressions in Sleigh specs |
| `slghsymbol.cc` | Symbol table for Sleigh specifications (registers, tokens, contexts) |
| `slghpattern.cc` | Pattern matching structures for instruction decoding |
| `slghpatexpress.cc` | Expression evaluation in pattern matching |
| `context.cc` | Context tracking for stateful instruction decoding |
| `filemanage.cc` | Loading and managing `.sla`, `.cspec`, `.pspec` files |
| `inject_sleigh.cc` | Pcode injection mechanism for callother operations |

### Specification File Dependencies

The Sleigh library requires compiled processor specifications:
- **`.sla` files**: Compiled Sleigh specifications (binary format)
- **`.cspec` files**: Compiler specification (calling conventions, stack layout)
- **`.pspec` files**: Processor specification (endianness, word size)
- **`.ldefs` files**: Language definitions (architecture mappings)

**Sources:** [ghidra/CMakeLists.txt:101-116](), [ghidra/CMakeLists.txt:193-197](), [ghidra/CMakeLists.txt:213-216](), [ghidra/CMakeLists.txt:239-260]()

---

## ghidra_libdecomp - Unified API Layer

`ghidra_libdecomp` is a thin wrapper library that provides a single interface combining both decompilation and Sleigh capabilities. This is the primary library used by the core_ghidra plugin.

### Structure

The library consists of a single source file:
- **`libdecomp.cc`**: Unified API entry points

### Dependency Consolidation

```mermaid
graph LR
    libdecomp["ghidra_libdecomp<br/>libdecomp.cc"]
    decompiler["ghidra_decompiler<br/>80+ files"]
    sleigh["ghidra_sleigh<br/>12+ files"]
    base["ghidra_base<br/>9 files"]
    
    libdecomp --> decompiler
    libdecomp --> sleigh
    decompiler --> base
    sleigh --> base
    
    core["core_ghidra.so<br/>Links Once"]
    
    core --> libdecomp
    
    style libdecomp fill:#f9f9f9
```

### Purpose

The unified API layer serves several purposes:

1. **Single Link Target**: Plugins link against `ghidra_libdecomp` instead of managing multiple dependencies
2. **Transitive Dependencies**: Automatically pulls in `ghidra_decompiler`, `ghidra_sleigh`, and `ghidra_base`
3. **API Stability**: Provides a stable interface boundary for rz-ghidra integration code
4. **Simplified Build**: Reduces complexity in plugin CMakeLists.txt files

The core_ghidra plugin links only to `ghidra_libdecomp`, which transitively provides all necessary Ghidra functionality. In contrast, the asm_ghidra and analysis_ghidra plugins link directly to `ghidra_sleigh` since they only need processor specification capabilities, not the full decompilation engine.

**Sources:** [ghidra/CMakeLists.txt:83-84](), [ghidra/CMakeLists.txt:218-220]()

---

## Source File Organization in Build System

The CMakeLists.txt defines separate lists of source files for each library, establishing clear boundaries:

```mermaid
graph TB
    subgraph "Source File Lists (CMakeLists.txt Variables)"
        SOURCE_BASE_CXX["SOURCE_BASE_CXX<br/>9 files"]
        SOURCE_BASE_YACC["SOURCE_BASE_YACC<br/>xml.y"]
        SOURCE_DECOMPILER_CXX["SOURCE_DECOMPILER_CXX<br/>80 files"]
        SOURCE_SLEIGH_CXX["SOURCE_SLEIGH_CXX<br/>12 files"]
        SOURCE_SLEIGH_YACC["SOURCE_SLEIGH_YACC<br/>pcodeparse.y, grammar.y"]
        SOURCE_LIBDECOMP_CXX["SOURCE_LIBDECOMP_CXX<br/>libdecomp.cc"]
    end
    
    subgraph "Static Libraries"
        ghidra_base["ghidra_base"]
        ghidra_decompiler["ghidra_decompiler"]
        ghidra_sleigh["ghidra_sleigh"]
        ghidra_libdecomp["ghidra_libdecomp"]
    end
    
    SOURCE_BASE_CXX --> ghidra_base
    SOURCE_BASE_YACC -.generated.-> ghidra_base
    SOURCE_DECOMPILER_CXX --> ghidra_decompiler
    SOURCE_SLEIGH_CXX --> ghidra_sleigh
    SOURCE_SLEIGH_YACC -.generated.-> ghidra_sleigh
    SOURCE_LIBDECOMP_CXX --> ghidra_libdecomp
```

### File List Definitions

The source file lists are defined at the top of CMakeLists.txt:

- **Lines 6-15**: `SOURCE_BASE_CXX` - Foundation layer sources
- **Lines 17-18**: `SOURCE_BASE_YACC` - XML parser grammar
- **Lines 21-80**: `SOURCE_DECOMPILER_CXX` - Decompilation engine sources
- **Lines 83-84**: `SOURCE_LIBDECOMP_CXX` - Unified API wrapper
- **Lines 101-112**: `SOURCE_SLEIGH_CXX` - Sleigh system sources
- **Lines 114-116**: `SOURCE_SLEIGH_YACC` - Sleigh parser grammars

All source paths are relative to `ghidra/Ghidra/Features/Decompiler/src/decompile/cpp` and are prepended using the `prepend_src_dir()` function (lines 143-149).

**Sources:** [ghidra/CMakeLists.txt:6-137](), [ghidra/CMakeLists.txt:143-157]()

---

## Position Independent Code and Static Linking

All four Ghidra libraries are built with position-independent code (PIC) enabled, allowing them to be linked into shared library plugins:

```cmake
set_target_properties(ghidra_base PROPERTIES POSITION_INDEPENDENT_CODE ON)
set_target_properties(ghidra_decompiler PROPERTIES POSITION_INDEPENDENT_CODE ON)
set_target_properties(ghidra_sleigh PROPERTIES POSITION_INDEPENDENT_CODE ON)
set_target_properties(ghidra_libdecomp PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

### Static vs Dynamic Linking

| Library | Type | Reason |
|---------|------|--------|
| Ghidra libraries | Static (`STATIC`) | Simplified deployment, no ABI compatibility concerns, symbols not exposed |
| rz-ghidra plugins | Shared (`MODULE`) | Loaded dynamically by Rizin plugin system |

The static linking approach means:
1. All Ghidra code is compiled into the rz-ghidra plugin `.so` files
2. No separate Ghidra `.so` files need to be installed or managed
3. Symbol visibility is controlled at the plugin boundary
4. No runtime dependency on Ghidra libraries

**Sources:** [ghidra/CMakeLists.txt:206](), [ghidra/CMakeLists.txt:211](), [ghidra/CMakeLists.txt:216](), [ghidra/CMakeLists.txt:220]()

---

## Ghidra Submodule Source

The Ghidra library source code is maintained as a git submodule pointing to a fork of Ghidra maintained by the Rizin organization:

- **Submodule Path**: `ghidra/ghidra`
- **Repository**: https://github.com/rizinorg/ghidra.git
- **Purpose**: Maintains only the C++ decompiler components, excluding Java-based Ghidra GUI and other components not needed for rz-ghidra

This fork is necessary because:
1. Official Ghidra is primarily Java-based; only the decompiler has C++ source
2. The fork contains build system adaptations for standalone compilation
3. Patches and fixes specific to rz-ghidra integration may be applied

**Sources:** [.gitmodules:1-3]()

---

# Page: Build System and Parser Generation

# Build System and Parser Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the CMake build system used to compile Ghidra's C++ decompiler libraries, the parser generation process using Bison and Flex, and the Sleigh specification compilation pipeline. The build system transforms grammar specifications and Sleigh processor definitions into executable code and binary specification files.

For information about the library architecture and dependencies between Ghidra components, see [Library Architecture](#6.1). For information about Sleigh processor specifications themselves, see [Processor Specifications](#5.3).

**Sources:** [ghidra/CMakeLists.txt:1-270]()

---

## Build System Organization

The Ghidra build system is implemented in [ghidra/CMakeLists.txt]() and orchestrates compilation of four static libraries, one compiler executable, and optional test executables. The build process involves two distinct phases: parser generation (converting grammar files to C++ source) and library compilation.

### Source File Sets

Source files are organized into logical sets based on their role in the library hierarchy:

| Source Set | Purpose | Key Files |
|------------|---------|-----------|
| `SOURCE_BASE_CXX` | Core types, addresses, XML parsing | `marshal.cc`, `space.cc`, `address.cc`, `translate.cc` |
| `SOURCE_BASE_YACC` | Base XML grammar | `xml.y` |
| `SOURCE_DECOMPILER_CXX` | Decompilation engine | `architecture.cc`, `funcdata.cc`, `printc.cc`, `action.cc` |
| `SOURCE_SLEIGH_CXX` | Sleigh processor specs | `sleigh.cc`, `pcodecompile.cc`, `semantics.cc` |
| `SOURCE_SLEIGH_YACC` | Sleigh grammars | `pcodeparse.y`, `grammar.y` |
| `SOURCE_LIBDECOMP_CXX` | Unified API wrapper | `libdecomp.cc` |
| `SLEIGH_COMPILER_SOURCE_CXX` | Sleigh compiler | `slgh_compile.cc` |
| `SLEIGH_COMPILER_SOURCE_YACC` | Sleigh compiler grammar | `slghparse.y` |
| `SLEIGH_COMPILER_SOURCE_FLEX` | Sleigh compiler lexer | `slghscan.l` |

The `prepend_src_dir` function at [ghidra/CMakeLists.txt:143-149]() prepends the Ghidra source directory path to all relative file paths.

**Sources:** [ghidra/CMakeLists.txt:6-137](), [ghidra/CMakeLists.txt:139](), [ghidra/CMakeLists.txt:143-157]()

---

## Parser Generation Pipeline

The build system uses Bison (yacc) and Flex (lex) to generate C++ parsers from grammar specification files. This process is controlled by the `GENERATE_PARSERS` CMake option.

### Bison Parser Generation

When `GENERATE_PARSERS` is enabled, the `build_bison` macro at [ghidra/CMakeLists.txt:166-180]() processes `.y` grammar files:

```mermaid
graph LR
    subgraph "Input Grammar Files"
        xml_y["xml.y<br/>(Base XML grammar)"]
        pcodeparse_y["pcodeparse.y<br/>(Pcode parser)"]
        grammar_y["grammar.y<br/>(Sleigh RTL grammar)"]
        slghparse_y["slghparse.y<br/>(Sleigh spec grammar)"]
    end
    
    subgraph "Bison Processing"
        BISON_TARGET["BISON_TARGET macro"]
        bison_dir["bison/ directory<br/>(generated output)"]
    end
    
    subgraph "Generated C++ Files"
        xml_cpp["xml.cpp + xml.hpp"]
        pcodeparse_cpp["pcodeparse.cpp + pcodeparse.hpp"]
        grammar_cpp["grammar.cpp + grammar.hpp"]
        slghparse_cpp["slghparse.cpp + slghparse.hpp"]
    end
    
    xml_y --> BISON_TARGET
    pcodeparse_y --> BISON_TARGET
    grammar_y --> BISON_TARGET
    slghparse_y --> BISON_TARGET
    
    BISON_TARGET --> bison_dir
    bison_dir --> xml_cpp
    bison_dir --> pcodeparse_cpp
    bison_dir --> grammar_cpp
    bison_dir --> slghparse_cpp
    
    xml_cpp --> ghidra_base["ghidra_base library"]
    pcodeparse_cpp --> ghidra_sleigh["ghidra_sleigh library"]
    grammar_cpp --> ghidra_sleigh
    slghparse_cpp --> sleighc["sleighc executable"]
```

The macro automatically determines the parser prefix: `slghparse.y` uses prefix `yy` (line 170), while other files use their filename as the prefix (line 172).

**Build directory structure:**
- Generated files: `${CMAKE_CURRENT_BINARY_DIR}/bison/${yacc_name}.cpp`
- Include files: `${CMAKE_CURRENT_BINARY_DIR}/bison/${yacc_name}.hpp`

**Sources:** [ghidra/CMakeLists.txt:159-184]()

### Flex Lexer Generation

The Sleigh compiler requires a lexical analyzer generated from `slghscan.l`:

```mermaid
graph LR
    slghscan_l["slghscan.l<br/>(Sleigh lexer spec)"]
    FLEX_TARGET["FLEX_TARGET macro"]
    flex_dir["flex/ directory"]
    slghscan_cpp["slghscan.cpp"]
    shim["slghparse.tab.hh<br/>(shim header)"]
    sleighc["sleighc executable"]
    
    slghscan_l --> FLEX_TARGET
    FLEX_TARGET --> flex_dir
    flex_dir --> slghscan_cpp
    flex_dir --> shim
    slghscan_cpp --> sleighc
```

The build system creates a shim header at [ghidra/CMakeLists.txt:188]() that redirects `slghparse.tab.hh` to the Bison-generated `slghparse.hpp`, ensuring compatibility between Flex and Bison outputs.

**Sources:** [ghidra/CMakeLists.txt:186-188]()

### Pre-generated Parser Fallback

When `GENERATE_PARSERS` is disabled (default for end users), the build system uses pre-generated parser files checked into the repository at [ghidra/CMakeLists.txt:189-202]():

| Grammar | Pre-generated Files |
|---------|-------------------|
| `xml.y` | `xml.hh`, `xml.cc` |
| `pcodeparse.y` | `pcodeparse.hh`, `pcodeparse.cc` |
| `grammar.y` | `grammar.hh`, `grammar.cc` |
| `slghparse.y` | `slghparse.hh`, `slghparse.cc` |
| `slghscan.l` | `slghscan.cc` |

This eliminates Bison/Flex as build dependencies for most users.

**Sources:** [ghidra/CMakeLists.txt:189-202]()

---

## Library Target Definitions

The build system creates four static libraries with a clear dependency hierarchy:

```mermaid
graph TD
    ghidra_base["ghidra_base<br/>xml.cc, marshal.cc, space.cc,<br/>address.cc, translate.cc, etc."]
    ghidra_decompiler["ghidra_decompiler<br/>architecture.cc, funcdata.cc,<br/>printc.cc, action.cc, etc."]
    ghidra_sleigh["ghidra_sleigh<br/>sleigh.cc, pcodecompile.cc,<br/>semantics.cc, slghsymbol.cc, etc."]
    ghidra_libdecomp["ghidra_libdecomp<br/>libdecomp.cc<br/>(Unified API)"]
    
    ghidra_base --> ghidra_decompiler
    ghidra_base --> ghidra_sleigh
    ghidra_decompiler --> ghidra_libdecomp
    ghidra_sleigh --> ghidra_libdecomp
```

### ghidra_base

The foundation library providing core types and XML parsing:

```cmake
add_library(ghidra_base STATIC ${SOURCE_BASE_CXX})
target_include_directories(ghidra_base PUBLIC "${SOURCE_DIR}")
set_target_properties(ghidra_base PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

All libraries are compiled with position-independent code (`-fPIC`) to support shared library linking.

**Sources:** [ghidra/CMakeLists.txt:204-206]()

### ghidra_decompiler

The decompilation engine library, depending on `ghidra_base`:

```cmake
add_library(ghidra_decompiler STATIC ${SOURCE_DECOMPILER_CXX})
target_link_libraries(ghidra_decompiler PUBLIC ghidra_base)
```

Contains 50+ source files implementing the decompilation pipeline, including data flow analysis, type propagation, and C code generation.

**Sources:** [ghidra/CMakeLists.txt:208-211]()

### ghidra_sleigh

The Sleigh processor specification engine, also depending on `ghidra_base`:

```cmake
add_library(ghidra_sleigh STATIC ${SOURCE_SLEIGH_CXX})
target_link_libraries(ghidra_sleigh PUBLIC ghidra_base)
```

Contains the Sleigh interpreter, pcode compiler, and semantic analysis components.

**Sources:** [ghidra/CMakeLists.txt:213-216]()

### ghidra_libdecomp

The unified API library combining decompiler and Sleigh functionality:

```cmake
add_library(ghidra_libdecomp STATIC ${SOURCE_LIBDECOMP_CXX})
target_link_libraries(ghidra_libdecomp PUBLIC ghidra_decompiler ghidra_sleigh)
```

This is the primary interface used by rz-ghidra plugins.

**Sources:** [ghidra/CMakeLists.txt:218-220]()

---

## Sleigh Compiler Executable

The `sleighc` executable compiles Sleigh processor specifications (`.slaspec`) into binary specification files (`.sla`):

```mermaid
graph LR
    slgh_compile["slgh_compile.cc<br/>slgh_compile.hh"]
    slghparse_cpp["slghparse.cpp<br/>(Bison-generated)"]
    slghscan_cpp["slghscan.cpp<br/>(Flex-generated)"]
    ghidra_sleigh["ghidra_sleigh library"]
    sleighc["sleighc executable"]
    
    slgh_compile --> sleighc
    slghparse_cpp --> sleighc
    slghscan_cpp --> sleighc
    ghidra_sleigh --> sleighc
```

**Build configuration:**
```cmake
add_executable(sleighc ${SLEIGH_COMPILER_SOURCE_CXX})
target_link_libraries(sleighc ghidra_sleigh)
target_include_directories(sleighc PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/flex")
```

The `sleighc` executable is essential for the next phase: compiling processor specifications.

**Sources:** [ghidra/CMakeLists.txt:235-237]()

---

## Sleigh Specification Compilation

When `BUILD_SLASPECS` is enabled, the build system compiles all Sleigh processor specifications from the Ghidra submodule:

```mermaid
graph TD
    subgraph "Input Files (Ghidra submodule)"
        slaspec["*.slaspec files<br/>(Processor definitions)"]
        cspec["*.cspec files<br/>(Compiler specs)"]
        pspec["*.pspec files<br/>(Processor specs)"]
        ldefs["*.ldefs files<br/>(Language definitions)"]
    end
    
    subgraph "Build Process"
        GLOB["GLOB_RECURSE<br/>Find all spec files"]
        sleighc_exec["sleighc executable"]
        custom_cmd["add_custom_command<br/>per .slaspec file"]
    end
    
    subgraph "Output Files"
        sla["*.sla files<br/>(Compiled binary specs)<br/>sleigh/ directory"]
        sla_target["sla custom target<br/>(ALL dependency)"]
    end
    
    subgraph "Installation"
        install_dest["RIZIN_INSTALL_PLUGDIR/<br/>rz_ghidra_sleigh/"]
    end
    
    slaspec --> GLOB
    cspec --> GLOB
    pspec --> GLOB
    ldefs --> GLOB
    
    GLOB --> custom_cmd
    sleighc_exec --> custom_cmd
    custom_cmd --> sla
    sla --> sla_target
    
    sla --> install_dest
    cspec --> install_dest
    pspec --> install_dest
    ldefs --> install_dest
```

### Compilation Pipeline

The build system at [ghidra/CMakeLists.txt:239-268]() performs the following steps:

1. **File Discovery**: `GLOB_RECURSE` finds all specification files in `ghidra/Ghidra/Processors/`:
   - `*.slaspec` - Sleigh processor definitions (compile targets)
   - `*.cspec` - Compiler specifications (install only)
   - `*.pspec` - Processor specifications (install only)
   - `*.ldefs` - Language definitions (install only)

2. **Compilation**: For each `.slaspec` file, create a custom command:
   ```cmake
   add_custom_command(OUTPUT "${sla_file}"
       COMMAND sleighc "${slaspec}" "${sla_file}"
       MAIN_DEPENDENCY "${slaspec}"
       WORKING_DIRECTORY "${sleigh_dir}"
       DEPENDS sleighc)
   ```
   
   The `sleighc` compiler runs in the processor's directory, allowing relative includes between specification files.

3. **Target Creation**: All `.sla` files are added as dependencies of the `sla` custom target with the `ALL` flag, ensuring they're built by default.

4. **Installation**: All specification files (`.sla`, `.cspec`, `.pspec`, `.ldefs`) are installed to `${RIZIN_INSTALL_PLUGDIR}/rz_ghidra_sleigh/`.

**Sources:** [ghidra/CMakeLists.txt:239-268]()

### SLEIGHHOME_DEFAULT Configuration

The installation path is propagated to the parent scope as `SLEIGHHOME_DEFAULT`:

```cmake
if(IS_ABSOLUTE "${SLEIGH_INSTALL_DEST}")
    set(SLEIGHHOME_DEFAULT "${SLEIGH_INSTALL_DEST}")
else()
    set(SLEIGHHOME_DEFAULT "${CMAKE_INSTALL_PREFIX}/${SLEIGH_INSTALL_DEST}")
endif()
set(SLEIGHHOME_DEFAULT "${SLEIGHHOME_DEFAULT}" PARENT_SCOPE)
```

This value is used by the root CMakeLists.txt to set the default value for the `ghidra.sleighhome` configuration variable.

**Sources:** [ghidra/CMakeLists.txt:261-269]()

---

## Build Options Summary

| CMake Option | Default | Purpose |
|--------------|---------|---------|
| `GENERATE_PARSERS` | OFF | Generate parsers from `.y` and `.l` files using Bison/Flex |
| `BUILD_SLASPECS` | ON | Compile `.slaspec` files to `.sla` files using sleighc |
| `BUILD_DECOMPILE_EXECUTABLE` | OFF | Build Ghidra's standalone `decompile` executable |
| `BUILD_DECOMPILE_CLI_EXECUTABLE` | OFF | Build test CLI executable |

The default configuration (parser generation disabled, Sleigh compilation enabled) balances build speed with functionality. End users typically don't need to regenerate parsers, but need compiled Sleigh specifications for all supported architectures.

**Sources:** [ghidra/CMakeLists.txt:159-233](), [ghidra/CMakeLists.txt:239-268]()

---

## Submodule Dependencies

The build system depends on two Git submodules defined in [.gitmodules]():

| Submodule | Path | Purpose |
|-----------|------|---------|
| `ghidra` | `ghidra/ghidra` | Ghidra decompiler source code and processor specifications |
| `pugixml` | `third-party/pugixml` | XML parsing library (lightweight DOM parser) |

The Ghidra submodule at `https://github.com/rizinorg/ghidra.git` is a fork of Ghidra's decompiler component, containing only the C++ decompiler sources (`Ghidra/Features/Decompiler/src/decompile/cpp/`) and processor specifications (`Ghidra/Processors/`).

**Sources:** [.gitmodules:1-6]()

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)

</details>



This document explains how to build and install rz-ghidra from source, including dependencies, CMake configuration options, and installation paths. For information about the internal Ghidra library build system and parser generation, see [Ghidra Library Components](#6). For information about the test infrastructure and running tests, see [Testing Infrastructure](#8).

## Prerequisites and Dependencies

rz-ghidra requires the following dependencies to build:

| Dependency | Requirement | Purpose |
|------------|-------------|---------|
| **Rizin** | Required | Core integration framework |
| **CMake** | ≥ 3.0 | Build system |
| **C++ Compiler** | C++11 support | Compilation of plugin code and Ghidra components |
| **Git** | Required | Submodule initialization for Ghidra components |
| **Cutter** | Optional | GUI plugin integration (only if `BUILD_CUTTER_PLUGIN=ON`) |
| **Bison/Flex** | Optional | Parser regeneration (only if `GENERATE_PARSERS=ON`) |

The Ghidra decompiler and Sleigh components are included as a Git submodule and do not require a separate Ghidra installation.

**Sources:** [README.md:42-62](), [CMakeLists.txt:1-30]()

## Build System Architecture

The rz-ghidra build system uses a hierarchical CMake structure that coordinates building both the Ghidra C++ libraries and the Rizin plugin wrappers.

```mermaid
graph TD
    subgraph "Source Repository"
        RootCMake["CMakeLists.txt<br/>(Root)"]
        GhidraSubmodule["ghidra/<br/>(Git Submodule)"]
        PluginSources["src/<br/>Plugin Sources"]
        ThirdParty["third-party/<br/>(pugixml)"]
    end
    
    subgraph "CMake Configuration Phase"
        FindRizin["find_package(Rizin)"]
        FindCutter["find_package(Cutter)<br/>(Optional)"]
        CMakeOptions["CMake Options<br/>BUILD_*"]
    end
    
    subgraph "Ghidra Library Build"
        GhidraCMake["ghidra/CMakeLists.txt"]
        GhidraBase["libghidra_base.a"]
        GhidraDecomp["libghidra_decompiler.a"]
        GhidraSleigh["libghidra_sleigh.a"]
        GhidraLibdecomp["libghidra_libdecomp.a"]
        SleighC["sleighc<br/>(Sleigh Compiler)"]
        SlaFiles["*.sla files<br/>(Compiled Specs)"]
    end
    
    subgraph "Plugin Compilation"
        CoreGhidra["core_ghidra.so"]
        AsmGhidra["asm_ghidra.so"]
        AnalysisGhidra["analysis_ghidra.so"]
        CutterPlugin["rz_ghidra_cutter.so"]
    end
    
    subgraph "Installation"
        RizinPlugDir["RIZIN_INSTALL_PLUGDIR"]
        CutterPlugDir["CUTTER_INSTALL_PLUGDIR"]
        SleighHome["SLEIGHHOME_DEFAULT"]
    end
    
    RootCMake --> FindRizin
    RootCMake --> FindCutter
    RootCMake --> CMakeOptions
    RootCMake --> GhidraCMake
    RootCMake --> ThirdParty
    
    GhidraCMake --> GhidraBase
    GhidraCMake --> GhidraDecomp
    GhidraCMake --> GhidraSleigh
    GhidraBase --> GhidraDecomp
    GhidraBase --> GhidraSleigh
    GhidraDecomp --> GhidraLibdecomp
    GhidraSleigh --> GhidraLibdecomp
    
    GhidraCMake --> SleighC
    SleighC --> SlaFiles
    
    PluginSources --> CoreGhidra
    PluginSources --> AsmGhidra
    PluginSources --> AnalysisGhidra
    
    GhidraLibdecomp --> CoreGhidra
    GhidraSleigh --> AsmGhidra
    GhidraSleigh --> AnalysisGhidra
    ThirdParty --> CoreGhidra
    
    FindCutter --> CutterPlugin
    CoreGhidra --> CutterPlugin
    
    CoreGhidra --> RizinPlugDir
    AsmGhidra --> RizinPlugDir
    AnalysisGhidra --> RizinPlugDir
    CutterPlugin --> CutterPlugDir
    SlaFiles --> SleighHome
```

**Build System Architecture**

The build process begins at the root `CMakeLists.txt`, which detects dependencies and delegates to subdirectories. The Ghidra submodule builds four static libraries in a dependency hierarchy, compiles Sleigh processor specifications, then the root build links these into shared plugin libraries that are installed to Rizin's plugin directory.

**Sources:** [CMakeLists.txt:1-144](), [README.md:42-74]()

## CMake Configuration Options

The root CMakeLists.txt provides several build configuration options that control which components are built:

```mermaid
graph LR
    subgraph "CMake Options"
        BuildCutter["BUILD_CUTTER_PLUGIN<br/>(Default: OFF)"]
        BuildSleigh["BUILD_SLEIGH_PLUGIN<br/>(Default: ON)"]
        BuildSlaspecs["BUILD_SLASPECS<br/>(Default: ON)"]
        BuildDecomp["BUILD_DECOMPILE_EXECUTABLE<br/>(Default: OFF)"]
        BuildDecompCli["BUILD_DECOMPILE_CLI_EXECUTABLE<br/>(Default: OFF)"]
        GenParsers["GENERATE_PARSERS<br/>(Default: OFF)"]
    end
    
    subgraph "Build Outputs"
        CutterOut["rz_ghidra_cutter.so<br/>Cutter GUI plugin"]
        SleighOut["asm_ghidra.so<br/>analysis_ghidra.so<br/>Sleigh plugins"]
        SlaOut["*.sla files<br/>Sleigh specs"]
        DecompExe["decompile<br/>executable"]
        DecompCliExe["decomp_dbg<br/>REPL"]
        Parsers["Regenerated parsers<br/>(Bison/Flex)"]
    end
    
    BuildCutter --> CutterOut
    BuildSleigh --> SleighOut
    BuildSlaspecs --> SlaOut
    BuildDecomp --> DecompExe
    BuildDecompCli --> DecompCliExe
    GenParsers --> Parsers
```

**CMake Build Options**

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CUTTER_PLUGIN` | OFF | Build the Cutter GUI integration plugin. Requires Cutter to be installed. |
| `BUILD_SLEIGH_PLUGIN` | ON | Build `asm_ghidra` and `analysis_ghidra` plugins for Sleigh-based disassembly and analysis. |
| `BUILD_SLASPECS` | ON | Compile Sleigh processor specifications (`.slaspec` → `.sla`) using `sleighc`. |
| `BUILD_DECOMPILE_EXECUTABLE` | OFF | Build standalone `decompile` executable (Ghidra-compatible, not needed for Rizin). |
| `BUILD_DECOMPILE_CLI_EXECUTABLE` | OFF | Build `decomp_dbg` REPL decompiler (debugging tool, not needed for Rizin). |
| `GENERATE_PARSERS` | OFF | Regenerate parsers from grammar files using Bison/Flex instead of using pre-generated versions. |

**Sources:** [CMakeLists.txt:12-17](), [CMakeLists.txt:19-22](), [CMakeLists.txt:65-81](), [CMakeLists.txt:96-123]()

### Configuration Variables

Additional CMake variables control installation paths and build behavior:

| Variable | Purpose | Default/Detection |
|----------|---------|-------------------|
| `CMAKE_INSTALL_PREFIX` | Base installation directory | System-dependent (e.g., `/usr/local`) |
| `CMAKE_PREFIX_PATH` | Hint for finding Rizin/Cutter | Not set (auto-detection) |
| `RIZIN_INSTALL_PLUGDIR` | Rizin plugin installation directory | Detected from `Rizin_PLUGINDIR` |
| `CUTTER_INSTALL_PLUGDIR` | Cutter plugin installation directory | Detected from `Cutter_USER_PLUGINDIR` |
| `SLEIGHHOME_DEFAULT` | Default Sleigh specification directory | Set during Ghidra build |
| `CMAKE_INSTALL_LIBDIR` | Library installation directory | `lib` |
| `CMAKE_CXX_STANDARD` | C++ standard version | 11 (or via `-std=c++11` for CMake < 3.1) |

**Sources:** [CMakeLists.txt:8-10](), [CMakeLists.txt:24-30](), [CMakeLists.txt:133-143]()

## Plugin Build Configuration

The build system compiles three main Rizin plugins from source files, each with specific dependencies and linking requirements:

```mermaid
graph TD
    subgraph "core_ghidra Plugin Sources"
        CoreSrc1["core_ghidra.cpp"]
        CoreSrc2["RizinArchitecture.cpp/h"]
        CoreSrc3["RizinLoadImage.cpp/h"]
        CoreSrc4["RizinScope.cpp/h"]
        CoreSrc5["RizinTypeFactory.cpp/h"]
        CoreSrc6["RizinCommentDatabase.cpp/h"]
        CoreSrc7["CodeXMLParse.cpp/h"]
        CoreSrc8["ArchMap.cpp/h"]
        CoreSrc9["RizinPrintC.cpp/h"]
        CoreSrc10["RzCoreMutex.cpp/h"]
        CoreSrc11["PrettyXmlEncode.cpp/h"]
        CoreSrc12["PcodeFixupPreprocessor.cpp/h"]
        CoreSrc13["rz_ghidra.h"]
    end
    
    subgraph "asm_ghidra Plugin Sources"
        AsmSrc1["asm_ghidra.cpp"]
        AsmSrc2["SleighAsm.cpp/h"]
        AsmSrc3["SleighInstruction.cpp/h"]
    end
    
    subgraph "analysis_ghidra Plugin Sources"
        AnalysisSrc1["analysis_ghidra.cpp"]
        AnalysisSrc2["SleighAsm.cpp/h"]
        AnalysisSrc3["SleighInstruction.cpp/h"]
        AnalysisSrc4["SleighAnalysisValue.cpp/h"]
    end
    
    subgraph "Compiled Plugins"
        CoreLib["core_ghidra.so"]
        AsmLib["asm_ghidra.so"]
        AnalysisLib["analysis_ghidra.so"]
    end
    
    subgraph "Dependencies"
        GhidraLibdecomp["ghidra_libdecomp"]
        Pugixml["pugixml"]
        RizinCore["Rizin::Core"]
    end
    
    CoreSrc1 --> CoreLib
    CoreSrc2 --> CoreLib
    CoreSrc3 --> CoreLib
    CoreSrc4 --> CoreLib
    CoreSrc5 --> CoreLib
    CoreSrc6 --> CoreLib
    CoreSrc7 --> CoreLib
    CoreSrc8 --> CoreLib
    CoreSrc9 --> CoreLib
    CoreSrc10 --> CoreLib
    CoreSrc11 --> CoreLib
    CoreSrc12 --> CoreLib
    CoreSrc13 --> CoreLib
    
    AsmSrc1 --> AsmLib
    AsmSrc2 --> AsmLib
    AsmSrc3 --> AsmLib
    
    AnalysisSrc1 --> AnalysisLib
    AnalysisSrc2 --> AnalysisLib
    AnalysisSrc3 --> AnalysisLib
    AnalysisSrc4 --> AnalysisLib
    
    GhidraLibdecomp --> CoreLib
    Pugixml --> CoreLib
    RizinCore --> CoreLib
    
    CoreLib --> AsmLib
    CoreLib --> AnalysisLib
```

**Plugin Source Organization and Dependencies**

Each plugin is built as a shared library with the `PREFIX ""` property (removing the default `lib` prefix) and platform-specific RPATH settings for runtime library discovery.

**Sources:** [CMakeLists.txt:35-90](), [CMakeLists.txt:107-123]()

### RPATH Configuration

The build system configures runtime library search paths to ensure plugins can locate `core_ghidra.so` when loaded:

```mermaid
graph LR
    subgraph "Platform Detection"
        Darwin["macOS<br/>(Darwin)"]
        Other["Linux/BSD<br/>(Other)"]
    end
    
    subgraph "RPATH Values"
        DarwinPath["@loader_path<br/>(macOS loader path)"]
        OtherPath["$ORIGIN<br/>(Executable directory)"]
    end
    
    subgraph "Applied To"
        AsmRpath["asm_ghidra.so<br/>BUILD_RPATH + INSTALL_RPATH"]
        AnalysisRpath["analysis_ghidra.so<br/>BUILD_RPATH + INSTALL_RPATH"]
    end
    
    Darwin --> DarwinPath
    Other --> OtherPath
    
    DarwinPath --> AsmRpath
    DarwinPath --> AnalysisRpath
    OtherPath --> AsmRpath
    OtherPath --> AnalysisRpath
```

**Runtime Path Configuration**

This configuration allows `asm_ghidra.so` and `analysis_ghidra.so` to dynamically link against `core_ghidra.so` in the same directory at runtime.

**Sources:** [CMakeLists.txt:101-123]()

## Sleigh Specification Compilation

The build process compiles Sleigh processor specifications into binary `.sla` files that are installed alongside the plugins:

| File Type | Description | Location |
|-----------|-------------|----------|
| `*.slaspec` | Sleigh source specifications | `ghidra/Ghidra/Processors/*/data/languages/` |
| `*.cspec` | Compiler specification (calling conventions, etc.) | Same as `.slaspec` |
| `*.pspec` | Processor specification (endianness, address size, etc.) | Same as `.slaspec` |
| `*.ldef` | Language definition (maps processor to specs) | Same as `.slaspec` |
| `*.ldefs` | Language definitions manifest | Same as `.slaspec` |
| `*.opinion` | Binary format opinions | Same as `.slaspec` |
| `sleighc` | Sleigh compiler executable | Built in `ghidra/` |
| `*.sla` | Compiled Sleigh binary | Installed to `SLEIGHHOME_DEFAULT` |

The `SLEIGHHOME_DEFAULT` path is compiled into the plugins as a preprocessor definition and serves as the default value for the `ghidra.sleighhome` configuration variable.

**Sources:** [CMakeLists.txt:125-131]()

## Complete Build Process

The standard build and installation workflow follows these steps:

### 1. Initialize Git Submodule

```bash
git submodule init
git submodule update
```

This fetches the Ghidra decompiler components from the `ghidra/` submodule.

### 2. Create Build Directory

```bash
mkdir build
cd build
```

Out-of-source builds are recommended to keep the source tree clean.

### 3. Configure with CMake

**Basic configuration (core plugin only):**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local ..
```

**With Sleigh plugins (default):**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DBUILD_SLEIGH_PLUGIN=ON ..
```

**With Cutter plugin:**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DBUILD_CUTTER_PLUGIN=ON \
      -DCMAKE_PREFIX_PATH=/path/to/cutter/install ..
```

**Custom Rizin installation:**
```bash
cmake -DCMAKE_INSTALL_PREFIX=~/.local \
      -DCMAKE_PREFIX_PATH=/path/to/rizin/install ..
```

### 4. Build

```bash
make
```

Or with parallel builds:
```bash
make -j$(nproc)
```

### 5. Install

```bash
make install
```

This step is **required** for the plugin to work, as it installs the necessary Sleigh specification files alongside the plugin shared libraries.

**Sources:** [README.md:42-73]()

## Installation Directory Structure

After installation, files are placed in the following locations:

```mermaid
graph TD
    subgraph "CMAKE_INSTALL_PREFIX"
        IncludeDir["include/<br/>rz_ghidra.h"]
        LibDir["lib/pkgconfig/<br/>rz_ghidra.pc"]
    end
    
    subgraph "RIZIN_INSTALL_PLUGDIR"
        CorePlugin["core_ghidra.so"]
        AsmPlugin["asm_ghidra.so"]
        AnalysisPlugin["analysis_ghidra.so"]
    end
    
    subgraph "SLEIGHHOME_DEFAULT"
        SleighSpecs["Processors/<br/>x86/<br/>ARM/<br/>MIPS/<br/>..."]
        SlaFiles["*.sla<br/>*.ldef<br/>*.ldefs<br/>*.cspec<br/>*.pspec<br/>*.opinion"]
    end
    
    subgraph "CUTTER_INSTALL_PLUGDIR"
        CutterPlugin["rz_ghidra_cutter.so<br/>(if BUILD_CUTTER_PLUGIN=ON)"]
    end
    
    Install["make install"] --> IncludeDir
    Install --> LibDir
    Install --> CorePlugin
    Install --> AsmPlugin
    Install --> AnalysisPlugin
    Install --> SleighSpecs
    Install --> SlaFiles
    Install --> CutterPlugin
```

**Installation Directory Layout**

Typical installation paths (with `CMAKE_INSTALL_PREFIX=~/.local`):

| Component | Default Path |
|-----------|--------------|
| Plugins | `~/.local/lib/rizin/plugins/` (or `Rizin_PLUGINDIR`) |
| Sleigh Specs | Determined by Ghidra build (typically within plugin directory) |
| Public Header | `~/.local/include/rz_ghidra.h` |
| pkg-config | `~/.local/lib/pkgconfig/rz_ghidra.pc` |
| Cutter Plugin | User's home directory (Cutter-specific location) |

**Sources:** [CMakeLists.txt:137-143](), [README.md:60-73]()

## Platform-Specific Considerations

### C++ Standard Support

For CMake versions before 3.1, the build system explicitly adds `-std=c++11` for GNU compilers. Modern CMake versions use `CMAKE_CXX_STANDARD 11`.

**Sources:** [CMakeLists.txt:24-30]()

### RPATH Handling

- **macOS (Darwin):** Uses `@loader_path` to locate libraries relative to the plugin location
- **Linux/BSD:** Uses `$ORIGIN` for relative library paths

Both approaches enable the Sleigh plugins to find `core_ghidra.so` in the same directory without requiring `LD_LIBRARY_PATH` modifications.

**Sources:** [CMakeLists.txt:101-105]()

## Verification

After installation, verify the plugins are loaded by Rizin:

```bash
rizin -
[0x00000000]> Lc
# Should list core_ghidra
[0x00000000]> La
# Should list asm_ghidra (if BUILD_SLEIGH_PLUGIN=ON)
# Should list analysis_ghidra (if BUILD_SLEIGH_PLUGIN=ON)
```

Check the Sleigh home configuration:

```bash
[0x00000000]> e ghidra.sleighhome
# Should show the path to installed Sleigh specifications
```

Verify decompilation works:

```bash
[0x00000000]> pdg
# Should decompile the current function
```

**Sources:** [README.md:12-40]()

## Troubleshooting Common Build Issues

### Rizin Not Found

**Error:** `Could not find a package configuration file provided by "Rizin"`

**Solution:** Set `CMAKE_PREFIX_PATH` to the Rizin installation directory:
```bash
cmake -DCMAKE_PREFIX_PATH=/path/to/rizin/install ..
```

### Cutter Plugin Build Fails

**Error:** `Could not find a package configuration file provided by "Cutter"`

**Solution:** Ensure Cutter is installed and set `CMAKE_PREFIX_PATH`:
```bash
cmake -DBUILD_CUTTER_PLUGIN=ON \
      -DCMAKE_PREFIX_PATH=/path/to/cutter/install ..
```

### Submodule Not Initialized

**Error:** Missing Ghidra source files in `ghidra/` directory

**Solution:** Initialize and update the submodule:
```bash
git submodule init
git submodule update
```

### Plugin Not Loaded by Rizin

**Issue:** Plugins installed but not showing in `Lc` or `La`

**Solution:** Ensure `RIZIN_INSTALL_PLUGDIR` matches Rizin's plugin search path. Check with:
```bash
rizin -H RZ_LIBDIR
# Plugins should be in: <RZ_LIBDIR>/rizin/plugins/
```

### Sleigh Specifications Not Found

**Issue:** `ghidra.sleighhome` is empty or incorrect

**Solution:** Reinstall to ensure Sleigh files are placed correctly:
```bash
make install
```

The installation step is mandatory as it copies the compiled `.sla` files to the correct location.

**Sources:** [README.md:42-62](), [CMakeLists.txt:125-131]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This document describes the CMake configuration system for rz-ghidra, including available build options, dependency detection, plugin target definitions, and installation paths. For information about the actual build and installation process, see [Building and Installing](#7.2). For details on the Ghidra library build system, see [Build System and Parser Generation](#6.2).

## Overview

The root [CMakeLists.txt:1-144]() orchestrates the rz-ghidra build by:
- Defining configurable options via CMake `option()` directives
- Detecting required and optional dependencies (Rizin, Cutter)
- Configuring plugin targets (core_ghidra, asm_ghidra, analysis_ghidra)
- Setting installation paths for plugins and Sleigh specifications
- Propagating compile-time definitions to source code

**Sources:** [CMakeLists.txt:1-144]()

## CMake Build Options

The build system provides six boolean options that control which components are built. These options are defined using CMake's `option()` directive and can be set via command-line flags like `-DBUILD_CUTTER_PLUGIN=ON`.

### Option Reference

| Option | Default | Purpose | Dependencies |
|--------|---------|---------|--------------|
| `BUILD_CUTTER_PLUGIN` | `OFF` | Build the Cutter GUI plugin | Requires Cutter package |
| `BUILD_DECOMPILE_EXECUTABLE` | `OFF` | Build standalone `decompile` executable (Ghidra compatibility) | None |
| `BUILD_DECOMPILE_CLI_EXECUTABLE` | `OFF` | Build REPL decompiler (testing/development) | None |
| `BUILD_SLASPECS` | `ON` | Compile Sleigh specifications from `.slaspec` to `.sla` | None |
| `BUILD_SLEIGH_PLUGIN` | `ON` | Build `asm_ghidra` and `analysis_ghidra` plugins | None |
| `GENERATE_PARSERS` | `OFF` | Regenerate Bison/Flex parsers instead of using pregenerated | Requires Bison/Flex |

**Sources:** [CMakeLists.txt:12-17]()

### Option Impact Flow

```mermaid
graph TD
    BUILD_CUTTER_PLUGIN["BUILD_CUTTER_PLUGIN<br/>(default: OFF)"]
    BUILD_SLEIGH_PLUGIN["BUILD_SLEIGH_PLUGIN<br/>(default: ON)"]
    BUILD_SLASPECS["BUILD_SLASPECS<br/>(default: ON)"]
    BUILD_DECOMPILE_EXECUTABLE["BUILD_DECOMPILE_EXECUTABLE<br/>(default: OFF)"]
    BUILD_DECOMPILE_CLI_EXECUTABLE["BUILD_DECOMPILE_CLI_EXECUTABLE<br/>(default: OFF)"]
    GENERATE_PARSERS["GENERATE_PARSERS<br/>(default: OFF)"]
    
    FindCutter["find_package(Cutter REQUIRED)"]
    CutterSubdir["add_subdirectory(cutter-plugin)"]
    
    ASM_SOURCE["ASM_SOURCE variable<br/>asm_ghidra.cpp, SleighAsm.*"]
    ANALYSIS_SOURCE["ANALYSIS_SOURCE variable<br/>analysis_ghidra.cpp, SleighAnalysis*"]
    
    AsmTarget["asm_ghidra target<br/>(shared library)"]
    AnalysisTarget["analysis_ghidra target<br/>(shared library)"]
    
    CoreTarget["core_ghidra target<br/>(always built)"]
    CutterTarget["rz_ghidra_cutter target"]
    
    GhidraSubdir["add_subdirectory(ghidra)<br/>Ghidra libraries + sleighc"]
    
    SlaCompilation["Sleigh .slaspec → .sla<br/>compilation"]
    
    ParserRegen["Bison/Flex parser<br/>regeneration"]
    
    BUILD_CUTTER_PLUGIN -->|"ON"| FindCutter
    FindCutter --> CutterSubdir
    CutterSubdir --> CutterTarget
    
    BUILD_SLEIGH_PLUGIN -->|"ON"| ASM_SOURCE
    BUILD_SLEIGH_PLUGIN -->|"ON"| ANALYSIS_SOURCE
    ASM_SOURCE --> AsmTarget
    ANALYSIS_SOURCE --> AnalysisTarget
    
    BUILD_SLASPECS -->|"ON"| SlaCompilation
    
    GENERATE_PARSERS -->|"ON"| ParserRegen
    ParserRegen --> GhidraSubdir
    
    GhidraSubdir --> CoreTarget
    GhidraSubdir --> SlaCompilation
    
    CoreTarget --> AsmTarget
    CoreTarget --> AnalysisTarget
```

**Diagram: CMake Option Control Flow**

**Sources:** [CMakeLists.txt:12-22](), [CMakeLists.txt:65-81](), [CMakeLists.txt:96-98](), [CMakeLists.txt:107-123]()

## Dependency Detection

### Rizin Package (Required)

The build system requires Rizin to be installed and discoverable via CMake's package system. The `find_package(Rizin REQUIRED Core)` directive searches for Rizin and imports the `Rizin::Core` target.

```cmake
find_package(Rizin REQUIRED Core)
```

The Rizin package provides:
- `Rizin::Core` - CMake target for linking against Rizin core library
- `Rizin_PLUGINDIR` - Installation directory for Rizin plugins
- Header include directories
- Compiler flags required for Rizin integration

**Sources:** [CMakeLists.txt:8]()

### Cutter Package (Optional)

When `BUILD_CUTTER_PLUGIN=ON`, the build system requires the Cutter package:

```cmake
if (BUILD_CUTTER_PLUGIN)
    find_package(Cutter REQUIRED)
    set(CUTTER_INSTALL_PLUGDIR "${Cutter_USER_PLUGINDIR}" CACHE STRING "Directory to install Cutter plugin into")
endif()
```

The Cutter package provides:
- `Cutter` CMake target for linking
- `Cutter_USER_PLUGINDIR` - User plugin installation directory

**Sources:** [CMakeLists.txt:19-22]()

### Installation Directory Configuration

Two installation paths are configurable via CMake cache variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `RIZIN_INSTALL_PLUGDIR` | `${Rizin_PLUGINDIR}` | Rizin plugin installation directory |
| `CUTTER_INSTALL_PLUGDIR` | `${Cutter_USER_PLUGINDIR}` | Cutter plugin installation directory (if enabled) |

**Sources:** [CMakeLists.txt:10](), [CMakeLists.txt:21]()

## Plugin Target Definitions

### Core Ghidra Plugin

The `core_ghidra` shared library is always built and provides decompilation functionality. It is defined at [CMakeLists.txt:83-89]().

**Source Files:** Defined in `CORE_SOURCE` variable [CMakeLists.txt:38-63]()
- `src/core_ghidra.cpp` - Plugin entry point
- `src/RizinArchitecture.*` - Architecture bridge
- `src/RizinScope.*` - Symbol management
- `src/RizinTypeFactory.*` - Type conversion
- `src/CodeXMLParse.*` - Output parsing
- `src/ArchMap.*` - Architecture mapping
- Additional support files for comments, print formatting, pcode fixups

**Link Dependencies:**
- `ghidra_libdecomp` - Ghidra decompiler library
- `pugixml` - XML parsing library
- `Rizin::Core` - Rizin core library

**Target Properties:**
- `OUTPUT_NAME`: `core_ghidra`
- `PREFIX`: Empty string (no `lib` prefix)

**Sources:** [CMakeLists.txt:38-89]()

### Sleigh Plugins (Conditional)

When `BUILD_SLEIGH_PLUGIN=ON` (default), two additional plugins are built:

#### asm_ghidra Plugin

**Source Files:** Defined in `ASM_SOURCE` variable [CMakeLists.txt:66-71]()
- `src/asm_ghidra.cpp` - Assembly plugin entry point
- `src/SleighAsm.*` - Sleigh disassembler wrapper
- `src/SleighInstruction.*` - Instruction representation

**Link Dependencies:**
- `core_ghidra` - Core plugin (for shared functionality)

**Target Properties:**
- `OUTPUT_NAME`: `asm_ghidra`
- `PREFIX`: Empty string
- `BUILD_RPATH` / `INSTALL_RPATH`: `$ORIGIN` (Linux) or `@loader_path` (macOS)

**Sources:** [CMakeLists.txt:65-71](), [CMakeLists.txt:108-114]()

#### analysis_ghidra Plugin

**Source Files:** Defined in `ANALYSIS_SOURCE` variable [CMakeLists.txt:73-80]()
- `src/analysis_ghidra.cpp` - Analysis plugin entry point
- `src/SleighAsm.*` - Sleigh disassembler wrapper (shared with asm)
- `src/SleighInstruction.*` - Instruction representation (shared with asm)
- `src/SleighAnalysisValue.*` - Analysis value types

**Link Dependencies:**
- `core_ghidra` - Core plugin (for shared functionality)

**Target Properties:**
- `OUTPUT_NAME`: `analysis_ghidra`
- `PREFIX`: Empty string
- `BUILD_RPATH` / `INSTALL_RPATH`: `$ORIGIN` (Linux) or `@loader_path` (macOS)

**Sources:** [CMakeLists.txt:73-80](), [CMakeLists.txt:116-122]()

### Plugin Dependency Graph

```mermaid
graph TB
    RizinCore["Rizin::Core<br/>(External Dependency)"]
    GhidraLibdecomp["ghidra_libdecomp<br/>(Built in ghidra/)"]
    Pugixml["pugixml<br/>(Built in third-party/)"]
    
    CoreGhidra["core_ghidra.so<br/>(Shared Library)"]
    AsmGhidra["asm_ghidra.so<br/>(Shared Library)"]
    AnalysisGhidra["analysis_ghidra.so<br/>(Shared Library)"]
    
    CoreSources["CORE_SOURCE<br/>core_ghidra.cpp<br/>RizinArchitecture.*<br/>RizinScope.*<br/>etc."]
    AsmSources["ASM_SOURCE<br/>asm_ghidra.cpp<br/>SleighAsm.*<br/>SleighInstruction.*"]
    AnalysisSources["ANALYSIS_SOURCE<br/>analysis_ghidra.cpp<br/>SleighAsm.*<br/>SleighAnalysisValue.*"]
    
    CoreSources --> CoreGhidra
    AsmSources --> AsmGhidra
    AnalysisSources --> AnalysisGhidra
    
    GhidraLibdecomp --> CoreGhidra
    Pugixml --> CoreGhidra
    RizinCore --> CoreGhidra
    
    CoreGhidra --> AsmGhidra
    CoreGhidra --> AnalysisGhidra
    
    RizinPlugDir["RIZIN_INSTALL_PLUGDIR<br/>(Installation Directory)"]
    
    CoreGhidra -.installs to.-> RizinPlugDir
    AsmGhidra -.installs to.-> RizinPlugDir
    AnalysisGhidra -.installs to.-> RizinPlugDir
```

**Diagram: Plugin Target Dependencies and Installation**

**Sources:** [CMakeLists.txt:38-89](), [CMakeLists.txt:108-122](), [CMakeLists.txt:137-141]()

## Compile-Time Definitions

### SLEIGHHOME_DEFAULT

The `SLEIGHHOME_DEFAULT` variable specifies the default installation path for Sleigh specification files. If set, it is propagated to all plugin targets as a preprocessor definition via `target_compile_definitions()`.

```cmake
if(SLEIGHHOME_DEFAULT)
    target_compile_definitions(core_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
    if(BUILD_SLEIGH_PLUGIN)
        target_compile_definitions(asm_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
        target_compile_definitions(analysis_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
    endif()
endif()
```

This definition is used by the plugins to locate Sleigh specification files (`.sla`, `.cspec`, `.pspec`) at runtime. The actual variable is set by the `ghidra/` subdirectory based on the installation prefix.

**Sources:** [CMakeLists.txt:125-131]()

### C++ Standard Selection

The build system requires C++11 or later. For CMake versions prior to 3.1, it manually adds the `-std=c++11` flag for GNU compilers. For CMake 3.1+, it uses the standard `CMAKE_CXX_STANDARD` variable.

```cmake
if(CMAKE_VERSION VERSION_LESS "3.1")
    if (CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
        add_definitions(-std=c++11)
    endif()
else()
    set(CMAKE_CXX_STANDARD 11)
endif()
```

**Sources:** [CMakeLists.txt:24-30]()

### RPATH Configuration

The build system configures RPATH (runtime library search path) differently for macOS and Linux to enable plugins to find `core_ghidra.so` at runtime:

| Platform | RPATH Value | Purpose |
|----------|-------------|---------|
| Linux | `$ORIGIN` | Search in same directory as plugin |
| macOS | `@loader_path` | Search in same directory as plugin |

This configuration ensures that `asm_ghidra.so` and `analysis_ghidra.so` can dynamically link against `core_ghidra.so` without requiring it to be in a system library path.

**Sources:** [CMakeLists.txt:101-105](), [CMakeLists.txt:110-113](), [CMakeLists.txt:117-121]()

## Installation Configuration

### Plugin Installation

All plugin targets are installed to `RIZIN_INSTALL_PLUGDIR`:

```cmake
install(TARGETS core_ghidra DESTINATION "${RIZIN_INSTALL_PLUGDIR}")
if(BUILD_SLEIGH_PLUGIN)
    install(TARGETS asm_ghidra DESTINATION "${RIZIN_INSTALL_PLUGDIR}")
    install(TARGETS analysis_ghidra DESTINATION "${RIZIN_INSTALL_PLUGDIR}")
endif()
```

**Sources:** [CMakeLists.txt:137-141]()

### Header Installation

Public headers are installed to the include directory:

```cmake
set(PUBLIC_HEADERS src/rz_ghidra.h)
install(FILES ${PUBLIC_HEADERS} DESTINATION "${CMAKE_INSTALL_PREFIX}/include")
```

**Sources:** [CMakeLists.txt:35-36](), [CMakeLists.txt:142]()

### pkg-config File

A pkg-config file `rz_ghidra.pc` is generated from a template and installed to enable other projects to link against rz-ghidra:

```cmake
configure_file(
    ${PROJECT_SOURCE_DIR}/rz_ghidra.pc.in
    ${PROJECT_BINARY_DIR}/rz_ghidra.pc
    @ONLY)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/rz_ghidra.pc" DESTINATION "${CMAKE_INSTALL_LIBDIR}/pkgconfig")
```

**Sources:** [CMakeLists.txt:91-94](), [CMakeLists.txt:143]()

## Subdirectory Organization

The root CMakeLists.txt delegates specific build tasks to subdirectories:

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(Root)"]
    
    Ghidra["ghidra/CMakeLists.txt<br/>Ghidra library build"]
    ThirdParty["third-party/CMakeLists.txt<br/>Third-party dependencies"]
    CutterPlugin["cutter-plugin/CMakeLists.txt<br/>Cutter GUI plugin"]
    
    Root -->|"add_subdirectory(ghidra)"| Ghidra
    Root -->|"add_subdirectory(third-party)"| ThirdParty
    Root -->|"add_subdirectory(cutter-plugin)<br/>if BUILD_CUTTER_PLUGIN"| CutterPlugin
    
    GhidraBase["ghidra_base<br/>(Static Library)"]
    GhidraDecomp["ghidra_decompiler<br/>(Static Library)"]
    GhidraSleigh["ghidra_sleigh<br/>(Static Library)"]
    GhidraLibdecomp["ghidra_libdecomp<br/>(Static Library)"]
    Sleighc["sleighc<br/>(Executable)"]
    SlaFiles[".sla files<br/>(Compiled Specs)"]
    
    Ghidra --> GhidraBase
    Ghidra --> GhidraDecomp
    Ghidra --> GhidraSleigh
    Ghidra --> GhidraLibdecomp
    Ghidra --> Sleighc
    Sleighc --> SlaFiles
    
    Pugixml["pugixml<br/>(Static Library)"]
    ThirdParty --> Pugixml
    
    CutterPluginLib["rz_ghidra_cutter.so<br/>(Shared Library)"]
    CutterPlugin --> CutterPluginLib
```

**Diagram: Subdirectory Organization**

| Subdirectory | Purpose | Outputs |
|--------------|---------|---------|
| `ghidra/` | Build Ghidra C++ libraries and Sleigh compiler | `ghidra_base`, `ghidra_decompiler`, `ghidra_sleigh`, `ghidra_libdecomp`, `sleighc`, `.sla` files |
| `third-party/` | Build third-party dependencies | `pugixml` |
| `cutter-plugin/` | Build Cutter GUI plugin (optional) | `rz_ghidra_cutter.so` |

**Sources:** [CMakeLists.txt:32-33](), [CMakeLists.txt:96-98]()

## Summary

The CMake configuration system provides flexible build control through six boolean options, with sensible defaults that build the core and Sleigh plugins but not optional components. Dependency detection ensures Rizin is available and optionally finds Cutter. Three plugin targets (`core_ghidra`, `asm_ghidra`, `analysis_ghidra`) are configured with appropriate link dependencies, RPATH settings, and compile definitions. Installation targets place plugins in Rizin's plugin directory and provide pkg-config integration for downstream projects.

**Sources:** [CMakeLists.txt:1-144]()

---

# Page: Building and Installing

# Building and Installing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)

</details>



This document provides step-by-step instructions for building rz-ghidra from source and installing it into Rizin's plugin directory. It covers dependency resolution, CMake configuration, compilation, and installation of the core, asm, and analysis plugins. For detailed information about CMake configuration options and build system architecture, see [CMake Configuration](#7.1).

## Purpose and Scope

This page covers the complete build and installation workflow for rz-ghidra. Topics include:
- Cloning the repository and initializing submodules
- Configuring the build with CMake
- Compiling the plugins
- Installing plugins to Rizin's plugin directory
- Installing Sleigh specification files
- Building the optional Cutter GUI plugin
- Verifying the installation

For information about the build system structure and CMake options, see [CMake Configuration](#7.1). For information about the embedded Ghidra libraries, see [Library Architecture](#6.1) and [Build System and Parser Generation](#6.2).

---

## Prerequisites

Before building rz-ghidra, ensure the following dependencies are installed:

| Dependency | Purpose | Required |
|------------|---------|----------|
| Rizin | Core framework for plugin integration | Yes |
| CMake 3.0+ | Build system generator | Yes |
| C++11 compiler | GCC, Clang, or MSVC | Yes |
| pkg-config | Dependency detection | Yes (Linux/macOS) |
| Git | Repository cloning and submodule management | Yes |
| Cutter | GUI integration (if building Cutter plugin) | No |

**Sources:** [CMakeLists.txt:1-8](), [README.md:42-62]()

---

## Complete Build Flow

The following diagram shows the complete build and installation process, from source code to installed plugins:

```mermaid
flowchart TD
    Clone["Clone Repository<br/>git clone https://github.com/rizinorg/rz-ghidra"]
    InitSub["Initialize Submodules<br/>git submodule init<br/>git submodule update"]
    CreateBuild["Create Build Directory<br/>mkdir build && cd build"]
    
    CMakeConfig["CMake Configuration<br/>cmake -DCMAKE_INSTALL_PREFIX=path .."]
    FindRizin["Find Rizin Package<br/>find_package(Rizin REQUIRED Core)"]
    FindCutter["Find Cutter Package<br/>find_package(Cutter)<br/>(if BUILD_CUTTER_PLUGIN=ON)"]
    ConfigOptions["Apply Build Options<br/>BUILD_SLEIGH_PLUGIN<br/>BUILD_CUTTER_PLUGIN<br/>BUILD_SLASPECS"]
    
    BuildGhidra["Build ghidra/ Subdirectory<br/>Static libraries:<br/>ghidra_base, ghidra_decompiler<br/>ghidra_sleigh, ghidra_libdecomp"]
    BuildSleighC["Build sleighc Compiler<br/>(if BUILD_SLASPECS=ON)"]
    CompileSLA["Compile *.slaspec to *.sla<br/>(if BUILD_SLASPECS=ON)"]
    
    BuildCore["Build core_ghidra.so<br/>Links: ghidra_libdecomp,<br/>pugixml, Rizin::Core"]
    BuildAsm["Build asm_ghidra.so<br/>Links: core_ghidra<br/>(if BUILD_SLEIGH_PLUGIN=ON)"]
    BuildAnalysis["Build analysis_ghidra.so<br/>Links: core_ghidra<br/>(if BUILD_SLEIGH_PLUGIN=ON)"]
    BuildCutterPlug["Build rz_ghidra_cutter.so<br/>(if BUILD_CUTTER_PLUGIN=ON)"]
    
    Install["make install"]
    InstallPlugins["Install Plugins to<br/>RIZIN_INSTALL_PLUGDIR"]
    InstallSLA["Install *.sla files to<br/>SLEIGHHOME_DEFAULT"]
    InstallHeaders["Install Public Headers to<br/>CMAKE_INSTALL_PREFIX/include"]
    InstallPkgConfig["Install rz_ghidra.pc to<br/>CMAKE_INSTALL_LIBDIR/pkgconfig"]
    
    Verify["Verify Installation<br/>rizin -c 'pdg' binary"]
    
    Clone --> InitSub
    InitSub --> CreateBuild
    CreateBuild --> CMakeConfig
    
    CMakeConfig --> FindRizin
    CMakeConfig --> FindCutter
    CMakeConfig --> ConfigOptions
    
    FindRizin --> BuildGhidra
    ConfigOptions --> BuildGhidra
    ConfigOptions --> BuildSleighC
    
    BuildGhidra --> BuildCore
    BuildSleighC --> CompileSLA
    
    BuildCore --> BuildAsm
    BuildCore --> BuildAnalysis
    BuildCore --> BuildCutterPlug
    
    BuildAsm --> Install
    BuildAnalysis --> Install
    BuildCutterPlug --> Install
    
    Install --> InstallPlugins
    Install --> InstallSLA
    Install --> InstallHeaders
    Install --> InstallPkgConfig
    
    InstallPlugins --> Verify
    InstallSLA --> Verify
```

**Sources:** [CMakeLists.txt:1-144](), [README.md:42-73]()

---

## Step 1: Clone and Initialize Submodules

The rz-ghidra repository contains the Ghidra decompiler as a Git submodule under the `ghidra/` directory. This submodule must be initialized before building:

```bash
git clone https://github.com/rizinorg/rz-ghidra
cd rz-ghidra
git submodule init
git submodule update
```

The `git submodule update` command fetches the Ghidra C++ decompiler source code, which contains:
- Ghidra base library sources (`ghidra_base`)
- Decompiler engine sources (`ghidra_decompiler`)
- Sleigh processor specification sources (`ghidra_sleigh`)
- Sleigh specification files (`*.slaspec`, `*.cspec`, `*.pspec`)

**Sources:** [README.md:44-49]()

---

## Step 2: CMake Configuration

Create a build directory and run CMake to configure the build:

```bash
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=~/.local ..
```

### Key Configuration Variables

The following diagram shows how CMake resolves dependencies and configures the build:

```mermaid
flowchart TD
    CMakeStart["cmake invocation"]
    
    SetPkgConfig["set(PKG_CONFIG_USE_CMAKE_PREFIX_PATH True)"]
    AppendModules["list(APPEND CMAKE_MODULE_PATH)"]
    
    FindRizin["find_package(Rizin REQUIRED Core)"]
    RizinFound{{"Rizin Found?"}}
    RizinFail["CMake Error:<br/>Rizin not found"]
    
    SetPlugDir["set(RIZIN_INSTALL_PLUGDIR)"]
    
    CheckCutter{{"BUILD_CUTTER_PLUGIN?"}}
    FindCutter["find_package(Cutter REQUIRED)"]
    CutterFound{{"Cutter Found?"}}
    CutterFail["CMake Error:<br/>Cutter not found"]
    SetCutterDir["set(CUTTER_INSTALL_PLUGDIR)"]
    
    SetCXX["Set C++11 Standard"]
    
    AddGhidra["add_subdirectory(ghidra)"]
    AddThirdParty["add_subdirectory(third-party)"]
    
    DefineSources["Define CORE_SOURCE,<br/>ASM_SOURCE,<br/>ANALYSIS_SOURCE"]
    
    CreateTargets["Create Library Targets:<br/>core_ghidra,<br/>asm_ghidra,<br/>analysis_ghidra"]
    
    ConfigurePkgConfig["configure_file(rz_ghidra.pc.in)"]
    
    SetInstall["Set Installation Rules"]
    
    CMakeStart --> SetPkgConfig
    SetPkgConfig --> AppendModules
    AppendModules --> FindRizin
    
    FindRizin --> RizinFound
    RizinFound -->|No| RizinFail
    RizinFound -->|Yes| SetPlugDir
    
    SetPlugDir --> CheckCutter
    CheckCutter -->|ON| FindCutter
    FindCutter --> CutterFound
    CutterFound -->|No| CutterFail
    CutterFound -->|Yes| SetCutterDir
    SetCutterDir --> SetCXX
    CheckCutter -->|OFF| SetCXX
    
    SetCXX --> AddGhidra
    AddGhidra --> AddThirdParty
    AddThirdParty --> DefineSources
    DefineSources --> CreateTargets
    CreateTargets --> ConfigurePkgConfig
    ConfigurePkgConfig --> SetInstall
```

**Sources:** [CMakeLists.txt:1-32]()

### CMAKE_INSTALL_PREFIX

This variable specifies the base installation directory. The plugin libraries will be installed to `RIZIN_INSTALL_PLUGDIR`, which defaults to `${Rizin_PLUGINDIR}` detected from the Rizin installation:

```bash
# Install to user directory
cmake -DCMAKE_INSTALL_PREFIX=~/.local ..

# Install system-wide (requires sudo for make install)
cmake -DCMAKE_INSTALL_PREFIX=/usr ..
```

**Sources:** [CMakeLists.txt:10](), [README.md:55-62]()

### CMAKE_PREFIX_PATH

If Rizin is installed from source in a non-standard location, specify its installation prefix:

```bash
cmake -DCMAKE_PREFIX_PATH=/path/to/rizin/install -DCMAKE_INSTALL_PREFIX=~/.local ..
```

**Sources:** [README.md:62]()

---

## Step 3: Compilation

The following diagram shows the dependency relationships between build targets:

```mermaid
flowchart TD
    subgraph Ghidra["ghidra/ Submodule Targets"]
        GhidraBase["ghidra_base<br/>(static library)"]
        GhidraDecomp["ghidra_decompiler<br/>(static library)"]
        GhidraSleigh["ghidra_sleigh<br/>(static library)"]
        GhidraLibdecomp["ghidra_libdecomp<br/>(static library)"]
        SleighC["sleighc<br/>(executable)"]
        SLAFiles["*.sla files<br/>(compiled specs)"]
    end
    
    subgraph ThirdParty["third-party/ Targets"]
        PugiXML["pugixml<br/>(static library)"]
    end
    
    subgraph MainTargets["Main Plugin Targets"]
        CoreGhidra["core_ghidra.so<br/>(shared library)"]
        AsmGhidra["asm_ghidra.so<br/>(shared library)"]
        AnalysisGhidra["analysis_ghidra.so<br/>(shared library)"]
        CutterPlugin["rz_ghidra_cutter.so<br/>(shared library)<br/>(optional)"]
    end
    
    GhidraBase --> GhidraDecomp
    GhidraBase --> GhidraSleigh
    GhidraDecomp --> GhidraLibdecomp
    GhidraSleigh --> GhidraLibdecomp
    GhidraSleigh --> SleighC
    
    SleighC --> SLAFiles
    
    GhidraLibdecomp --> CoreGhidra
    PugiXML --> CoreGhidra
    
    CoreGhidra --> AsmGhidra
    CoreGhidra --> AnalysisGhidra
    CoreGhidra --> CutterPlugin
```

**Sources:** [CMakeLists.txt:32-123]()

Compile all targets with:

```bash
make
```

Or compile with multiple threads for faster builds:

```bash
make -j$(nproc)
```

### Build Output Structure

After compilation, the build directory contains:

```
build/
├── core_ghidra.so           # Core decompilation plugin
├── asm_ghidra.so            # Sleigh disassembly plugin (if BUILD_SLEIGH_PLUGIN=ON)
├── analysis_ghidra.so       # Sleigh analysis plugin (if BUILD_SLEIGH_PLUGIN=ON)
├── cutter-plugin/
│   └── rz_ghidra_cutter.so  # Cutter GUI plugin (if BUILD_CUTTER_PLUGIN=ON)
├── ghidra/
│   ├── libghidra_base.a
│   ├── libghidra_decompiler.a
│   ├── libghidra_sleigh.a
│   ├── libghidra_libdecomp.a
│   ├── sleighc                # Sleigh compiler executable
│   └── Ghidra/Processors/    # Compiled .sla files
└── rz_ghidra.pc              # pkg-config file
```

**Sources:** [CMakeLists.txt:83-123]()

---

## Step 4: Installation

Install the plugins and supporting files:

```bash
make install
```

### Installation Targets

The following diagram shows what gets installed where:

```mermaid
flowchart LR
    subgraph BuildDir["Build Directory"]
        CoreSO["core_ghidra.so"]
        AsmSO["asm_ghidra.so"]
        AnalysisSO["analysis_ghidra.so"]
        CutterSO["rz_ghidra_cutter.so"]
        SLAFiles["*.sla, *.lspec,<br/>*.cspec, *.pspec"]
        Headers["rz_ghidra.h"]
        PkgConfig["rz_ghidra.pc"]
    end
    
    subgraph InstallDirs["Installation Directories"]
        PlugDir["RIZIN_INSTALL_PLUGDIR<br/>(e.g., ~/.local/lib/rizin/plugins)"]
        CutterPlugDir["CUTTER_INSTALL_PLUGDIR<br/>(e.g., ~/.local/share/rizin/cutter/plugins/native)"]
        SleighHome["SLEIGHHOME_DEFAULT<br/>(e.g., ~/.local/lib/rizin/plugins)"]
        IncludeDir["CMAKE_INSTALL_PREFIX/include"]
        LibDir["CMAKE_INSTALL_LIBDIR/pkgconfig"]
    end
    
    CoreSO --> PlugDir
    AsmSO --> PlugDir
    AnalysisSO --> PlugDir
    CutterSO --> CutterPlugDir
    SLAFiles --> SleighHome
    Headers --> IncludeDir
    PkgConfig --> LibDir
```

**Sources:** [CMakeLists.txt:137-143]()

### Installed Files

The `make install` command installs the following files:

| File | Destination | Purpose |
|------|-------------|---------|
| `core_ghidra.so` | `${RIZIN_INSTALL_PLUGDIR}` | Core decompilation plugin |
| `asm_ghidra.so` | `${RIZIN_INSTALL_PLUGDIR}` | Sleigh disassembly plugin |
| `analysis_ghidra.so` | `${RIZIN_INSTALL_PLUGDIR}` | Sleigh analysis plugin |
| `rz_ghidra_cutter.so` | `${CUTTER_INSTALL_PLUGDIR}` | Cutter GUI plugin (optional) |
| `*.sla`, `*.lspec`, `*.cspec`, `*.pspec` | `${SLEIGHHOME_DEFAULT}` | Sleigh processor specifications |
| `rz_ghidra.h` | `${CMAKE_INSTALL_PREFIX}/include` | Public header file |
| `rz_ghidra.pc` | `${CMAKE_INSTALL_LIBDIR}/pkgconfig` | pkg-config metadata |

**Sources:** [CMakeLists.txt:137-143]()

### RIZIN_INSTALL_PLUGDIR

By default, plugins are installed to the directory detected from Rizin's installation. This can be overridden:

```bash
cmake -DRIZIN_INSTALL_PLUGDIR=/custom/plugin/path ..
```

The default value is set at [CMakeLists.txt:10]():
```cmake
set(RIZIN_INSTALL_PLUGDIR "${Rizin_PLUGINDIR}" CACHE STRING "Directory to install rizin plugins into")
```

**Sources:** [CMakeLists.txt:10]()

### SLEIGHHOME_DEFAULT

The Sleigh specification files are installed to a location that is compiled into the plugins as `RZ_GHIDRA_SLEIGHHOME_DEFAULT`. This path is used as the default value for the `ghidra.sleighhome` configuration variable. The path is set during the Ghidra submodule build and compiled into the plugins at [CMakeLists.txt:125-131]():

```cmake
if(SLEIGHHOME_DEFAULT)
    target_compile_definitions(core_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
    if(BUILD_SLEIGH_PLUGIN)
        target_compile_definitions(asm_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
        target_compile_definitions(analysis_ghidra PRIVATE "-DRZ_GHIDRA_SLEIGHHOME_DEFAULT=\"${SLEIGHHOME_DEFAULT}\"")
    endif()
endif()
```

**Sources:** [CMakeLists.txt:125-131](), [README.md:38-40]()

---

## Building the Cutter Plugin

To build the optional Cutter GUI plugin, Cutter must be installed from source. Specify the Cutter installation prefix and enable the Cutter plugin option:

```bash
mkdir build && cd build
cmake -DBUILD_CUTTER_PLUGIN=ON \
      -DCMAKE_PREFIX_PATH=/path/to/cutter/prefix \
      -DCMAKE_INSTALL_PREFIX=~/.local \
      ..
make
make install
```

The Cutter plugin is installed to `CUTTER_INSTALL_PLUGDIR`, which defaults to Cutter's user plugin directory. This can be overridden:

```bash
cmake -DBUILD_CUTTER_PLUGIN=ON \
      -DCUTTER_INSTALL_PLUGDIR=/custom/cutter/plugin/path \
      ..
```

**Sources:** [CMakeLists.txt:12](), [CMakeLists.txt:19-22](), [README.md:64-73]()

---

## Build Configuration Options

The following table summarizes all build options:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CUTTER_PLUGIN` | `OFF` | Build the Cutter GUI plugin |
| `BUILD_DECOMPILE_EXECUTABLE` | `OFF` | Build standalone "decompile" executable (Ghidra compatible) |
| `BUILD_DECOMPILE_CLI_EXECUTABLE` | `OFF` | Build REPL decompiler (not needed for Rizin) |
| `BUILD_SLASPECS` | `ON` | Compile Sleigh specifications from Ghidra |
| `BUILD_SLEIGH_PLUGIN` | `ON` | Build asm_ghidra and analysis_ghidra plugins |
| `GENERATE_PARSERS` | `OFF` | Re-generate parsers with Bison/Flex (requires Bison and Flex) |

**Sources:** [CMakeLists.txt:12-17]()

### Example: Minimal Build

To build only the core decompilation plugin without Sleigh support:

```bash
cmake -DBUILD_SLEIGH_PLUGIN=OFF -DBUILD_SLASPECS=OFF ..
make
make install
```

This builds only `core_ghidra.so` and skips the assembly and analysis plugins.

**Sources:** [CMakeLists.txt:16](), [CMakeLists.txt:65-81](), [CMakeLists.txt:107-123]()

---

## Platform-Specific Considerations

### Linux and macOS

On Linux and macOS, the plugins use `$ORIGIN` (Linux) or `@loader_path` (macOS) as the RPATH, allowing the `asm_ghidra.so` and `analysis_ghidra.so` plugins to find `core_ghidra.so` in the same directory:

```cmake
if (${CMAKE_SYSTEM_NAME} MATCHES "Darwin")
    string (REPLACE ";" " " LD_RPATH_STR "@loader_path")
else()
    string (REPLACE ";" " " LD_RPATH_STR "$ORIGIN")
endif()
```

The RPATH is configured at [CMakeLists.txt:101-105]() and applied to the ASM and analysis plugins at [CMakeLists.txt:112-113]() and [CMakeLists.txt:120-121]().

**Sources:** [CMakeLists.txt:101-123]()

### Windows

On Windows, the plugins are built as `.dll` files instead of `.so` files. The Visual Studio compiler automatically handles dependencies between the plugins.

---

## Verification

After installation, verify that Rizin can load the plugins:

```bash
rizin -c 'pdg' /bin/ls
```

This should display the decompiled output of the `main` function (or the entry point function).

To list loaded plugins:

```bash
rizin -c 'L' /bin/ls | grep ghidra
```

Expected output:
```
asm  ghidra    Sleigh disassembler (LGPL3)
core ghidra    Ghidra decompiler integration (LGPL3)
anal ghidra    Sleigh analysis plugin (LGPL3)
```

To verify Sleigh specifications are correctly installed:

```bash
rizin -c 'pdgs' /bin/ls
```

This lists all available Sleigh languages. If no languages are displayed, check that `ghidra.sleighhome` points to the correct directory:

```bash
rizin -c 'e ghidra.sleighhome' /bin/ls
```

**Sources:** [README.md:12-36]()

---

## Troubleshooting

### Plugin Not Found

If Rizin cannot find the plugins after installation:

1. Verify the installation directory matches Rizin's plugin path:
   ```bash
   rizin -H RIZIN_PLUGINDIR
   ```

2. If they don't match, reinstall with the correct `RIZIN_INSTALL_PLUGDIR`:
   ```bash
   cmake -DRIZIN_INSTALL_PLUGDIR=$(rizin -H RIZIN_PLUGINDIR) ..
   make install
   ```

### Sleigh Specifications Not Found

If decompilation works but disassembly fails, the Sleigh specifications may not be installed correctly. Check the `ghidra.sleighhome` configuration:

```bash
rizin -c 'e ghidra.sleighhome' /bin/ls
```

If the path is incorrect, set it manually:

```bash
rizin -c 'e ghidra.sleighhome=/path/to/sleigh/specs' /bin/ls
```

Or reinstall with the correct `CMAKE_INSTALL_PREFIX`.

### Missing Dependencies

If CMake fails to find Rizin or Cutter, ensure they are installed and their installation directories are in `CMAKE_PREFIX_PATH`:

```bash
cmake -DCMAKE_PREFIX_PATH="/path/to/rizin;/path/to/cutter" ..
```

**Sources:** [CMakeLists.txt:8](), [CMakeLists.txt:19-22](), [README.md:62]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/analysis_ghidra](test/db/extras/analysis_ghidra)
- [test/db/extras/asm_ghidra](test/db/extras/asm_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)

</details>



## Purpose and Scope

This document describes the comprehensive test infrastructure for rz-ghidra, which validates decompilation, disassembly, and analysis functionality across multiple architectures. The testing system ensures that changes do not break functionality through automated test execution in CI/CD pipelines.

For information about the CI/CD pipeline configuration and automation, see [Continuous Integration](#9.1). For information about the build system that compiles the code being tested, see [Build and Installation](#7).

---

## Test Framework Structure

The rz-ghidra test suite uses a structured text-based format where each test case is defined by several key sections. Tests are executed by Rizin's test runner, which compares actual output against expected output.

### Test Case Format

Each test case follows a consistent structure with the following components:

| Component | Purpose | Required |
|-----------|---------|----------|
| `NAME` | Unique identifier for the test case | Yes |
| `FILE` | Path to binary file in rizin-testbins | Yes |
| `ARGS` | Optional command-line arguments | No |
| `CMDS` | Rizin commands to execute | Yes |
| `EXPECT` | Expected output for comparison | Yes |
| `RUN` | Marker indicating end of test case | Yes |
| `BROKEN` | Flag indicating known broken test | No |

**Example Test Structure:**

```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

undefined4 main(void)
{
    int32_t var_88h;
    int32_t var_7ch;
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2, &var_7ch);
    sym.check((int32_t)&var_7ch);
    return 0;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

Sources: [test/db/extras/ghidra:1-24]()

### Test Execution Flow

```mermaid
graph TB
    TestFile["Test File<br/>(test/db/extras/ghidra)"]
    Parser["Test Parser"]
    LoadBin["Load Binary<br/>(rizin-testbins)"]
    ExecCmds["Execute CMDS<br/>Sequence"]
    CaptureOut["Capture Output"]
    Compare["Compare with<br/>EXPECT"]
    Result["Test Result<br/>(Pass/Fail)"]
    
    TestFile --> Parser
    Parser --> LoadBin
    LoadBin --> ExecCmds
    ExecCmds --> CaptureOut
    CaptureOut --> Compare
    Compare --> Result
    
    Parser -.parses.-> NAME["NAME field"]
    Parser -.parses.-> FILE["FILE field"]
    Parser -.parses.-> CMDS["CMDS block"]
    Parser -.parses.-> EXPECT["EXPECT block"]
    
    NAME -.identifies.-> Result
    FILE -.locates.-> LoadBin
    CMDS -.drives.-> ExecCmds
    EXPECT -.defines.-> Compare
```

**Test Execution Process:**

1. **Parsing**: Test runner parses test file sections (NAME, FILE, CMDS, EXPECT)
2. **Binary Loading**: Loads binary from `rizin-testbins` collection
3. **Command Execution**: Executes Rizin commands in CMDS block sequentially
4. **Output Capture**: Captures all output produced by commands
5. **Comparison**: Compares captured output with EXPECT block content
6. **Result Reporting**: Reports pass/fail status with differences if any

Sources: [test/db/extras/ghidra:1-52]()

### Test Binary Collection

Tests rely on the `rizin-testbins` repository, which contains binaries across multiple architectures and formats:

| Format | Architectures | Example Binaries |
|--------|---------------|------------------|
| ELF | x86, x86_64, ARM, MIPS, PowerPC, AARCH64 | crackme0x05, hello_world, syscall_mips |
| MZ | x86_16 | unzip.exe |
| Mach-O | x86_64, ARM64 | arg |
| PRG | 6502 | t01.prg |
| DOL | PowerPC BE 32 | sqrxz4-gc.dol |
| Z64 | MIPS BE 64 | demo.z64 |

Sources: [test/db/extras/ghidra:2,55,92,192,228](), [test/db/extras/asm_ghidra:2,38,94]()

---

## Decompilation Test Suite

The decompilation test suite contains 370+ test cases validating the `pdg` command family and associated decompilation functionality. These tests cover a wide range of architectures, features, and edge cases.

### Architecture Coverage

```mermaid
graph LR
    subgraph "Decompilation Tests"
        x86_32["x86_32<br/>32-bit Intel"]
        x86_64["x86_64<br/>64-bit Intel"]
        x86_16["x86_16<br/>Real Mode"]
        ARM["ARM_LE_32<br/>32-bit ARM"]
        ARM64["AARCH64<br/>64-bit ARM"]
        MIPS32["MIPS_BE_32<br/>MIPS Big-Endian"]
        MIPS64["MIPS_BE_64<br/>MIPS 64-bit"]
        PPC32["PowerPC_BE_32<br/>PowerPC 32-bit"]
        PPC64["PowerPC_LE_64<br/>PowerPC 64-bit"]
        M68K["68000_BE_32<br/>Motorola 68000"]
        Sparc["sparc_BE_32<br/>SPARC"]
        AVR["avr8_LE_16<br/>AVR 8-bit"]
        Proc6502["6502<br/>6502 Processor"]
        V850["v850<br/>Renesas V850"]
    end
    
    subgraph "Test Files"
        GhidraTests["test/db/extras/ghidra"]
    end
    
    GhidraTests --> x86_32
    GhidraTests --> x86_64
    GhidraTests --> x86_16
    GhidraTests --> ARM
    GhidraTests --> ARM64
    GhidraTests --> MIPS32
    GhidraTests --> MIPS64
    GhidraTests --> PPC32
    GhidraTests --> PPC64
    GhidraTests --> M68K
    GhidraTests --> Sparc
    GhidraTests --> AVR
    GhidraTests --> Proc6502
    GhidraTests --> V850
```

Sources: [test/db/extras/ghidra:1,54,91,191](), [test/db/extras/asm_ghidra:1,37,93,122,184,246,269,330,391,455,516,577,640]()

### Feature Coverage

The decompilation tests validate specific functionality areas:

#### Variable and Type Handling

| Feature | Test Name | Commands Used |
|---------|-----------|---------------|
| Global variables | `global variables` | `avga`, `pdg` |
| Global flags | `global flag` | `pdg`, `e ghidra.rawptr` |
| Raw pointers | `rawptr` | `e ghidra.rawptr=1/0`, `pdg` |
| Function variables | `function variable annotations` | `pdgj` (JSON output) |
| Typedef support | `typedef` | `to`, `afvs`, `pdg` |

Sources: [test/db/extras/ghidra:228-328,330-1037,1039-1126,1991-2192]()

#### Annotation System

Tests validate the `RzAnnotatedCode` annotation system, which provides rich metadata about decompiled code:

```mermaid
graph TB
    DecompOut["Decompiled Output"]
    Annotations["Annotations Array"]
    
    DecompOut --> CodeText["code field:<br/>Plain C text"]
    DecompOut --> Annotations
    
    Annotations --> OffsetAnnot["offset annotations:<br/>Maps code to addresses"]
    Annotations --> TypeAnnot["type annotations:<br/>function_name, local_variable,<br/>global_variable, etc."]
    Annotations --> SyntaxAnnot["syntax_highlight:<br/>keyword, datatype, comment,<br/>function_name, etc."]
    
    OffsetAnnot -.example.-> Offset1["start: 137, end: 141<br/>offset: 4198782"]
    TypeAnnot -.example.-> Type1["function_parameter<br/>name: argc"]
    SyntaxAnnot -.example.-> Syntax1["syntax_highlight: keyword"]
```

**JSON Annotation Test Example:**
```json
{
  "code": "undefined4 main(void)\n{ ... }",
  "annotations": [
    {
      "start": 137,
      "end": 141,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 146,
      "end": 150,
      "type": "function_parameter",
      "name": "argc"
    }
  ]
}
```

Sources: [test/db/extras/ghidra:330-1037,1039-1126,1128-1660]()

#### Output Format Tests

| Format | Command | Purpose |
|--------|---------|---------|
| Default C | `pdg` | Standard C output |
| JSON | `pdgj` | Structured output with annotations |
| XML | `pdgx` | Ghidra XML format |
| Debug XML | `pdgxx` | Detailed XML with internal state |
| Offset-annotated | `pdgo` | C code with address offsets |
| Comment commands | `pdgc` | Rizin commands as comments |

Sources: [test/db/extras/ghidra:18-23,44-51,83-88,182-187,1032-1036]()

#### Complex Scenario Tests

**aeropause Test Cases**: These tests validate comprehensive decompilation with multiple advanced features:

- **Struct member access**: `bright->morning->saved_argc`
- **Type conversion**: `RizinTypeFactory` handling custom types
- **Switch statements**: Multi-case switch with jump tables
- **Enum values**: `AMBASSADOR_PURE`, `AMBASSADOR_REASON`, etc.
- **String handling**: Pointer comparisons and string operations
- **Multiple calling conventions**: With and without base pointer

```mermaid
graph TB
    subgraph "aeropause32 Test"
        Input32["bins/dectest32<br/>32-bit x86 binary"]
        Types32["bins/types.h<br/>Type definitions"]
        Cmds32["Commands:<br/>aaa, to types.h,<br/>afvs (set vars),<br/>pdg"]
        Output32["Decompiled Output<br/>with custom types"]
    end
    
    subgraph "aeropause64 Test"
        Input64["bins/dectest64<br/>64-bit x86 binary"]
        Types64["bins/types.h<br/>Type definitions"]
        Cmds64["Commands:<br/>aaa, afvr (registers),<br/>to types.h, pdg"]
        Output64["Decompiled Output<br/>with overlap warnings"]
    end
    
    Input32 --> Cmds32
    Types32 --> Cmds32
    Cmds32 --> Output32
    
    Input64 --> Cmds64
    Types64 --> Cmds64
    Cmds64 --> Output64
    
    Output32 -.validates.-> Structs["Struct access:<br/>Bright, Morning, Window"]
    Output32 -.validates.-> Enums["Enum constants:<br/>AMBASSADOR_*"]
    Output32 -.validates.-> Switch["Switch tables:<br/>5 cases at 0x804a070"]
    
    Output64 -.validates.-> Warnings["Overlap warnings"]
    Output64 -.validates.-> RegParams["Register parameters"]
```

Sources: [test/db/extras/ghidra:1663-1814,1816-1900,1902-1988]()

---

## Disassembly Test Suite

The disassembly test suite validates Sleigh-based disassembly across 14 architectures through the `asm_ghidra` plugin. Tests verify instruction mnemonics, operand formatting, and multi-architecture support.

### Architecture-Specific Tests

```mermaid
graph TB
    subgraph "Disassembly Test Suite"
        direction TB
        TestFile["test/db/extras/asm_ghidra"]
        
        TestFile --> x86Tests["x86 Tests"]
        TestFile --> ARMTests["ARM Tests"]
        TestFile --> MIPSTests["MIPS Tests"]
        TestFile --> PPCTests["PowerPC Tests"]
        TestFile --> OtherTests["Other Architectures"]
        
        x86Tests --> x86_32T["x86_32:<br/>crackme0x05"]
        x86Tests --> x86_64T["x86_64:<br/>hello_world"]
        x86Tests --> x86_16T["x86_16:<br/>unzip.exe"]
        
        ARMTests --> ARM32T["ARM_LE_32:<br/>dwarf_load"]
        ARMTests --> ARM64T["AARCH64_LE_64:<br/>mtk-su"]
        
        MIPSTests --> MIPSBE32T["MIPS_BE_32:<br/>syscall_mips"]
        MIPSTests --> MIPSBE64T["MIPS_BE_64:<br/>demo.z64"]
        MIPSTests --> MIPSLE32T["MIPS_LE_32:<br/>jniO0-mips"]
        
        PPCTests --> PPCBE32T["PowerPC_BE_32:<br/>sqrxz4-gc.dol"]
        PPCTests --> PPCLE64T["PowerPC_LE_64:<br/>mosquito-ppc64le"]
        
        OtherTests --> SparcT["sparc_BE_32:<br/>elf-sparc-execstack"]
        OtherTests --> AVRT["avr8_LE_16:<br/>bugurtos-avr.elf"]
        OtherTests --> M68KT["68000_BE_32:<br/>busybox.m68k"]
    end
    
    x86_32T -.command.-> pdq1["pdq 24"]
    ARM32T -.command.-> pdq2["pdq 50"]
    MIPSBE64T -.command.-> pdq3["pdq 50"]
```

Sources: [test/db/extras/asm_ghidra:1-35,37-91,93-120,122-182,184-244,246-267,269-328,330-389,391-453,455-514,516-575,577-637,640-698]()

### Command-Line Tool Tests

Tests validate the `rz-asm` command-line interface for standalone disassembly:

**Standard Architecture Test:**
```bash
rz-asm -a ghidra -c x86:LE:32:default:gcc -d 89e1909090909090909090909090
# Expected output:
# MOV ecx,esp
# NOP
# NOP
# ...
```

**Short CPU Name Test:**
```bash
rz-asm -a ghidra -c v850 -b 32 -d 8100e009
# Expected output:
# zxb r1
# cmp r0, r1
```

Sources: [test/db/extras/asm_ghidra:700-720,722-756]()

### Configuration Tests

Tests validate architecture configuration through `asm.cpu` and `asm.bits` settings:

| Test | Configuration | Purpose |
|------|--------------|---------|
| `asm.cpu short` | `e asm.cpu=v850` | Short CPU name resolution |
| Architecture switching | `pdga` command | Verify correct Sleigh spec loaded |

Sources: [test/db/extras/asm_ghidra:722-745,747-756]()

---

## Analysis Test Suite

The analysis test suite validates instruction semantic analysis, ESIL generation, and instruction type classification through the `analysis_ghidra` plugin.

### Instruction Type Classification

```mermaid
graph LR
    subgraph "Instruction Type Tests"
        x86Inst["x86 Instructions"]
        ARM64Inst["AARCH64 Instructions"]
        V850Inst["V850 Instructions"]
    end
    
    subgraph "Instruction Types Validated"
        mov["mov: register moves"]
        load["load: memory reads"]
        store["store: memory writes"]
        cmp["cmp: comparisons"]
        acmp["acmp: arithmetic compare"]
        add["add/sub: arithmetic"]
        mul["mul/mod: multiplication"]
        shift["shr/shl/sar: shifts"]
        logic["or/and/xor: logic"]
        xchg["xchg: exchange"]
        call["icall: indirect calls"]
        push["rpush/upush/pop: stack ops"]
    end
    
    x86Inst --> mov
    x86Inst --> load
    x86Inst --> store
    x86Inst --> cmp
    x86Inst --> call
    x86Inst --> push
    
    ARM64Inst --> load
    ARM64Inst --> store
    
    V850Inst --> cmp
    V850Inst --> load
```

**Instruction Type Test Example:**
```
0x00000000 MOV ecx,esp
type: mov
----
0x00000000 MOV eax,[0x804a068]
type: load
----
0x00000000 MOV [0x804a068],eax
type: store
```

Sources: [test/db/extras/analysis_ghidra:1-175,177-197]()

### ESIL Generation Tests

Tests validate pcode-to-ESIL translation for semantic analysis:

**V850 CMP Instruction ESIL:**
```
address: 0x0
opcode: cmp r7, r6
type: cmp
esil: r7,NUM,r6,NUM,-,32,1,<<,1,SWAP,-,&,4294967287,psw,NUM,&,...
```

The ESIL (Evaluable Strings Intermediate Language) output enables Rizin's analysis framework to understand instruction semantics for:
- Emulation
- Symbolic execution
- Value tracking
- Control flow analysis

Sources: [test/db/extras/analysis_ghidra:199-232,234-266]()

### Architecture-Specific Analysis

| Architecture | Test Name | Validated Operations |
|--------------|-----------|---------------------|
| x86:LE:32:default:gcc | `x86:LE:32:default:gcc` | 23 instruction types |
| AARCH64:LE:64:v8A:gcc | `AARCH64:LE:64:v8A:gcc` | load/store operations |
| V850:LE:32:default | `v850cmp`, `v850load` | comparison, load operations |

Sources: [test/db/extras/analysis_ghidra:1-175,177-197,199-232,234-266]()

---

## CI/CD Integration

The test infrastructure integrates with continuous integration systems to automatically validate changes.

### Test Execution Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions"
        GHPush["Push/PR Event"]
        GHCheckout["Checkout Code<br/>+ Submodules"]
        GHBuild["Build System:<br/>CMake + Make"]
        GHTest["Run Test Suite:<br/>make test"]
        GHReport["Report Results"]
    end
    
    subgraph "Travis CI"
        TRPush["Push/PR Event"]
        TRMatrix["Build Matrix:<br/>x86_64, ARM64,<br/>S390X, PPC64"]
        TRBuild["Build System:<br/>CMake + Make"]
        TRTest["Run Test Suite:<br/>make test"]
        TRReport["Report Results"]
    end
    
    subgraph "Test Suites Executed"
        DecompTests["370+ Decompilation<br/>Tests"]
        AsmTests["Multi-Architecture<br/>Disassembly Tests"]
        AnalysisTests["Instruction Analysis<br/>Tests"]
    end
    
    GHPush --> GHCheckout
    GHCheckout --> GHBuild
    GHBuild --> GHTest
    GHTest --> DecompTests
    GHTest --> AsmTests
    GHTest --> AnalysisTests
    DecompTests --> GHReport
    AsmTests --> GHReport
    AnalysisTests --> GHReport
    
    TRPush --> TRMatrix
    TRMatrix --> TRBuild
    TRBuild --> TRTest
    TRTest --> DecompTests
    TRTest --> AsmTests
    TRTest --> AnalysisTests
    DecompTests --> TRReport
    AsmTests --> TRReport
    AnalysisTests --> TRReport
```

### Platform Coverage

| Platform | CI System | Architectures Tested |
|----------|-----------|---------------------|
| Linux (Docker) | GitHub Actions | x86_64 |
| Windows | GitHub Actions | x86_64 |
| Linux Multi-Arch | Travis CI | x86_64, ARM64, S390X, PPC64 |

**CI Test Validation Flow:**

1. **Trigger**: Push or pull request event
2. **Environment Setup**: Clone repository with submodules (ghidra/, rizin-testbins/)
3. **Build**: Compile plugins via CMake build system
4. **Test Execution**: Run test suite with Makefile-based runner
5. **Result Comparison**: Compare actual vs. expected output for each test
6. **Reporting**: Report pass/fail status and differences

Sources: References to Diagram 6 in system architecture overview

---

## Test Maintenance

### Adding New Tests

To add a new test case:

1. Create test entry in appropriate file (`test/db/extras/ghidra`, `test/db/extras/asm_ghidra`, or `test/db/extras/analysis_ghidra`)
2. Provide required fields: `NAME`, `FILE`, `CMDS`, `EXPECT`
3. Ensure binary exists in `rizin-testbins` repository
4. Run test locally to verify correctness
5. Mark as `BROKEN=1` if test exposes known issue

### Test File Organization

```mermaid
graph TB
    TestRoot["test/db/extras/"]
    
    TestRoot --> GhidraFile["ghidra<br/>(Decompilation Tests)"]
    TestRoot --> AsmFile["asm_ghidra<br/>(Disassembly Tests)"]
    TestRoot --> AnalysisFile["analysis_ghidra<br/>(Analysis Tests)"]
    
    GhidraFile --> GhidraArch["Tests grouped by:<br/>- Architecture<br/>- Feature<br/>- Scenario"]
    AsmFile --> AsmArch["Tests grouped by:<br/>- Architecture<br/>- Binary format"]
    AnalysisFile --> AnalysisArch["Tests grouped by:<br/>- Architecture<br/>- Instruction type"]
    
    GhidraArch -.example.-> GEx1["x86_32 basic"]
    GhidraArch -.example.-> GEx2["global variables"]
    GhidraArch -.example.-> GEx3["aeropause32"]
    
    AsmArch -.example.-> AEx1["x86_32"]
    AsmArch -.example.-> AEx2["MIPS_BE_64"]
    AsmArch -.example.-> AEx3["rz-asm tool"]
    
    AnalysisArch -.example.-> AnEx1["x86 types"]
    AnalysisArch -.example.-> AnEx2["v850cmp"]
    AnalysisArch -.example.-> AnEx3["AARCH64 load"]
```

Sources: [test/db/extras/ghidra:1](), [test/db/extras/asm_ghidra:1](), [test/db/extras/analysis_ghidra:1]()

---

## Summary

The rz-ghidra testing infrastructure provides comprehensive coverage through:

- **370+ decompilation tests** validating the `pdg` command family across multiple architectures and feature sets
- **Multi-architecture disassembly tests** covering 14 different processor architectures through Sleigh
- **Instruction analysis tests** validating semantic analysis and ESIL generation
- **Automated CI/CD execution** on GitHub Actions and Travis CI across multiple platforms
- **Structured test format** enabling easy test case creation and maintenance

This testing infrastructure ensures reliability and prevents regressions as the codebase evolves.

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/analysis_ghidra](test/db/extras/analysis_ghidra)
- [test/db/extras/asm_ghidra](test/db/extras/asm_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)

</details>



## Purpose and Scope

The Test Framework provides a comprehensive testing infrastructure for validating rz-ghidra's decompilation, disassembly, and analysis capabilities across multiple architectures and binary formats. This document describes the test file structure, execution model, and test organization. For information about the specific test cases covering decompilation, see [Decompilation Tests](#8.2). For details about assembly and analysis test cases, see [Assembly and Analysis Tests](#8.3). For continuous integration setup, see [Continuous Integration](#9.1).

Sources: [test/db/extras/ghidra:1-100](), [test/db/extras/asm_ghidra:1-100](), [test/db/extras/analysis_ghidra:1-100]()

## Test File Organization

Tests are organized into three main suites under the `test/db/extras/` directory, each targeting a specific rz-ghidra plugin:

| Test Suite | Location | Plugin Tested | Purpose |
|------------|----------|---------------|---------|
| Decompilation Tests | `test/db/extras/ghidra` | core_ghidra | Validates `pdg` command family and decompiler output |
| Disassembly Tests | `test/db/extras/asm_ghidra` | asm_ghidra | Validates Sleigh-based instruction disassembly |
| Analysis Tests | `test/db/extras/analysis_ghidra` | analysis_ghidra | Validates instruction analysis and ESIL generation |

```mermaid
graph TB
    TestDir["test/db/extras/"]
    
    TestDir --> GhidraTests["ghidra<br/>(Decompilation Tests)"]
    TestDir --> AsmTests["asm_ghidra<br/>(Disassembly Tests)"]
    TestDir --> AnalysisTests["analysis_ghidra<br/>(Analysis Tests)"]
    
    GhidraTests --> CorePlugin["Tests core_ghidra plugin<br/>pdg commands"]
    AsmTests --> AsmPlugin["Tests asm_ghidra plugin<br/>Sleigh disassembly"]
    AnalysisTests --> AnalysisPlugin["Tests analysis_ghidra plugin<br/>ESIL & instruction types"]
    
    CorePlugin --> RzTestBins["rizin-testbins/<br/>Binary Files"]
    AsmPlugin --> RzTestBins
    AnalysisPlugin --> RzTestBins
    
    RzTestBins --> ELF["ELF: x86, ARM, MIPS, etc."]
    RzTestBins --> MZ["MZ: DOS executables"]
    RzTestBins --> MachO["Mach-O: macOS binaries"]
    RzTestBins --> Other["DOL, Z64, PRG, etc."]
```

Sources: [test/db/extras/ghidra:1-10](), [test/db/extras/asm_ghidra:1-10](), [test/db/extras/analysis_ghidra:1-10]()

## Test Block Structure

Each test case is defined by a series of blocks terminated by the `RUN` marker. The test framework parses these blocks to execute commands and validate output.

```mermaid
flowchart TD
    TestFile["Test File<br/>(e.g., test/db/extras/ghidra)"]
    
    TestFile --> Block1["Test Block 1"]
    TestFile --> Block2["Test Block 2"]
    TestFile --> BlockN["Test Block N"]
    
    Block1 --> NAME1["NAME=x86_32"]
    Block1 --> FILE1["FILE=rizin-testbins/elf/crackme0x05"]
    Block1 --> ARGS1["ARGS=-F prg<br/>(Optional)"]
    Block1 --> CMDS1["CMDS=&lt;&lt;EOF<br/>pdgss<br/>s main<br/>af<br/>pdg<br/>EOF"]
    Block1 --> EXPECT1["EXPECT=&lt;&lt;EOF<br/>Expected output...<br/>EOF"]
    Block1 --> BROKEN1["BROKEN=1<br/>(Optional)"]
    Block1 --> RUN1["RUN"]
    
    RUN1 --> Execute["Test Runner Executes:<br/>1. Load FILE<br/>2. Apply ARGS<br/>3. Run CMDS<br/>4. Compare output to EXPECT"]
    
    Execute --> Pass["Pass ✓"]
    Execute --> Fail["Fail ✗"]
```

Sources: [test/db/extras/ghidra:1-52](), [test/db/extras/ghidra:191-225]()

### Block Keywords

| Keyword | Required | Description | Example |
|---------|----------|-------------|---------|
| `NAME` | Yes | Test identifier, typically architecture or feature name | `NAME=x86_32` |
| `FILE` | Yes | Path to binary file relative to rizin-testbins root | `FILE=rizin-testbins/elf/crackme0x05` |
| `ARGS` | No | Command-line arguments for Rizin | `ARGS=-F prg` |
| `CMDS` | Yes | Rizin commands to execute (heredoc format) | `CMDS=<<EOF ... EOF` |
| `EXPECT` | Yes | Expected output (heredoc format) | `EXPECT=<<EOF ... EOF` |
| `BROKEN` | No | Mark test as known failure | `BROKEN=1` |
| `RUN` | Yes | Execute the test | `RUN` |

Sources: [test/db/extras/ghidra:1-24](), [test/db/extras/ghidra:191-225](), [test/db/extras/ghidra:1991-2192]()

### Example Test Case

```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

undefined4 main(void)
{
    int32_t var_88h;
    int32_t var_7ch;
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2, &var_7ch);
    sym.check((int32_t)&var_7ch);
    return 0;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

Sources: [test/db/extras/ghidra:1-24]()

## Test Execution Flow

The test framework follows a standardized execution pattern for each test case:

```mermaid
flowchart TD
    Start["Test Runner Starts"]
    
    Start --> Parse["Parse Test Block<br/>Extract NAME, FILE,<br/>CMDS, EXPECT"]
    
    Parse --> CheckBroken{"BROKEN=1?"}
    CheckBroken -->|Yes| Skip["Skip Test<br/>Mark as Known Failure"]
    CheckBroken -->|No| LoadBin["Load Binary<br/>from FILE path"]
    
    LoadBin --> ApplyArgs{"ARGS<br/>present?"}
    ApplyArgs -->|Yes| UseArgs["Apply arguments<br/>to Rizin"]
    ApplyArgs -->|No| ExecCmds["Execute CMDS<br/>sequence"]
    UseArgs --> ExecCmds
    
    ExecCmds --> Cmd1["Command 1<br/>(e.g., pdgss)"]
    Cmd1 --> Cmd2["Command 2<br/>(e.g., s main)"]
    Cmd2 --> CmdN["Command N<br/>(e.g., pdg)"]
    
    CmdN --> Capture["Capture stdout<br/>output"]
    
    Capture --> Compare["Compare output<br/>to EXPECT block"]
    
    Compare --> Match{"Exact<br/>match?"}
    Match -->|Yes| PassTest["Test PASSED ✓"]
    Match -->|No| FailTest["Test FAILED ✗<br/>Show diff"]
    
    Skip --> NextTest["Next Test"]
    PassTest --> NextTest
    FailTest --> NextTest
```

Sources: [test/db/extras/ghidra:1-52](), [test/db/extras/asm_ghidra:1-35]()

## Command Sequences and Output Validation

Test cases use Rizin commands to configure the environment and trigger plugin functionality. The output is compared character-by-character against the expected result.

### Common Command Patterns

| Test Type | Typical Commands | Purpose |
|-----------|------------------|---------|
| Decompilation | `pdgss; s main; af; pdg` | Set Sleigh ID, seek to function, analyze, decompile |
| Disassembly | `pdga; s main; pdq 24` | Set Ghidra architecture, seek, disassemble N instructions |
| Analysis | `e asm.arch=ghidra; e asm.cpu=v850; wx <bytes>; ao 1` | Configure arch, write bytes, analyze operation |
| JSON Output | `s main; af; pdgj~{}` | Decompile to JSON, pretty-print |
| Annotations | `s main; af; pdgj~{}` | Validate annotation structure |

```mermaid
flowchart LR
    subgraph "Setup Commands"
        SetArch["e asm.arch=ghidra"]
        SetCPU["e asm.cpu=x86"]
        SetBits["e asm.bits=32"]
        WriteBytes["wx 89e1909090"]
    end
    
    subgraph "Analysis Commands"
        Seek["s main / s 0x1234"]
        Analyze["af / aaa"]
        GetArch["pdga"]
    end
    
    subgraph "Output Commands"
        Decompile["pdg / pdgj / pdgx"]
        Disasm["pdq N"]
        AnalyzeOp["ao 1"]
    end
    
    SetArch --> SetCPU
    SetCPU --> SetBits
    SetBits --> WriteBytes
    WriteBytes --> Seek
    Seek --> Analyze
    Analyze --> GetArch
    GetArch --> Decompile
    GetArch --> Disasm
    WriteBytes --> AnalyzeOp
```

Sources: [test/db/extras/ghidra:18-23](), [test/db/extras/asm_ghidra:30-34](), [test/db/extras/analysis_ghidra:76-174]()

## Decompilation Test Patterns

Decompilation tests validate the complete pipeline from binary analysis through C code generation. These tests cover multiple architectures and output formats.

### Architecture Coverage

Tests validate decompilation across diverse processor architectures:

```
NAME=x86_32          FILE=rizin-testbins/elf/crackme0x05
NAME=x86_64          FILE=rizin-testbins/elf/hello_world
NAME=x86_16          FILE=rizin-testbins/mz/unzip.exe
NAME=6502            FILE=rizin-testbins/prg/t01.prg
NAME=ARM_LE_32       FILE=rizin-testbins/elf/analysis/dwarf_load
NAME=MIPS_BE_64      FILE=rizin-testbins/z64/demo.z64
NAME=AARCH64_LE_64   FILE=rizin-testbins/elf/mtk-su
NAME=PowerPC_BE_32   FILE=rizin-testbins/dol/sqrxz4-gc.dol
```

Sources: [test/db/extras/ghidra:1-24](), [test/db/extras/ghidra:54-89](), [test/db/extras/ghidra:91-151](), [test/db/extras/ghidra:191-225]()

### Output Format Tests

Tests validate different `pdg` command variants and their output formats:

| Command | Test Case | Output Format |
|---------|-----------|---------------|
| `pdg` | Default C code | Plain text decompilation |
| `pdgj` | JSON with annotations | JSON structure with code and annotation arrays |
| `pdgx` | XML output | Ghidra-style XML representation |
| `pdgo` | Offset-annotated | C code with address offsets |
| `pdgss` | Show Sleigh ID | Display current Sleigh language specification |

Sources: [test/db/extras/ghidra:18-23](), [test/db/extras/ghidra:1032-1037](), [test/db/extras/ghidra:330-1037]()

### Feature-Specific Tests

Comprehensive tests validate specific decompilation features:

```
NAME=rawptr                     # Global pointer display modes
NAME=global flag                # Global variable flags
NAME=global variables           # Global variable annotations
NAME=function variable annotations  # Local variable metadata
NAME=global variable annotation     # Global variable metadata
NAME=constant variable annotation   # Constant highlighting
NAME=aeropause32               # Complex feature integration
NAME=typedef                   # Typedef handling
NAME=macos args                # macOS calling conventions
```

Sources: [test/db/extras/ghidra:228-280](), [test/db/extras/ghidra:330-1037](), [test/db/extras/ghidra:1663-2192]()

## Disassembly Test Patterns

Disassembly tests validate Sleigh-based instruction translation using the `asm_ghidra` plugin.

### Architecture-Specific Disassembly

```mermaid
graph TB
    AsmTests["asm_ghidra<br/>Test Suite"]
    
    AsmTests --> x86["x86_32<br/>crackme0x05"]
    AsmTests --> x64["x86_64<br/>hello_world"]
    AsmTests --> x16["x86_16<br/>unzip.exe"]
    AsmTests --> arm["ARM_LE_32<br/>dwarf_load"]
    AsmTests --> mips64["MIPS_BE_64<br/>demo.z64"]
    AsmTests --> mips32["MIPS_BE_32<br/>syscall_mips"]
    AsmTests --> ppc["PowerPC_BE_32<br/>sqrxz4-gc.dol"]
    AsmTests --> aarch64["AARCH64_LE_64<br/>mtk-su"]
    AsmTests --> mipsl["MIPS_LE_32<br/>jniO0-mips"]
    AsmTests --> ppc64["PowerPC_LE_64<br/>mosquito-ppc64le"]
    AsmTests --> sparc["sparc_BE_32<br/>elf-sparc-execstack"]
    AsmTests --> avr["avr8_LE_16<br/>bugurtos-avr.elf"]
    AsmTests --> m68k["68000_BE_32<br/>busybox.m68k"]
    
    x86 --> ValidateOutput["Validate:<br/>• Instruction mnemonics<br/>• Operand formatting<br/>• Address display"]
```

Sources: [test/db/extras/asm_ghidra:1-91](), [test/db/extras/asm_ghidra:122-244](), [test/db/extras/asm_ghidra:330-389]()

### Command-Line Tool Tests

Tests validate the `rz-asm` standalone tool with Ghidra architecture support:

```
NAME=rz-asm
CMDS=!rz-asm -a ghidra -c x86:LE:32:default:gcc -d 89e1909090...
EXPECT=MOV ecx,esp; NOP; NOP; ...
```

```
NAME=rz-asm short
CMDS=!rz-asm -a ghidra -c v850 -b 32 -d 8100e009
EXPECT=zxb r1; cmp r0, r1
```

Sources: [test/db/extras/asm_ghidra:700-720](), [test/db/extras/asm_ghidra:747-756]()

### Sleigh Language Configuration

Tests validate abbreviated Sleigh language specification using `asm.cpu`:

```
NAME=asm.cpu short
CMDS=e asm.arch=ghidra; e asm.cpu=v850; e asm.bits=32; pdgss; wx ...; pdq 10
EXPECT=V850:LE:32:default ...
```

Sources: [test/db/extras/asm_ghidra:722-745]()

## Analysis Test Patterns

Analysis tests validate instruction-level semantic analysis, including type classification and ESIL generation.

### Instruction Type Classification

Tests validate the `ao` (analyze operation) command's type detection:

```mermaid
flowchart TD
    TestSetup["Test Setup:<br/>e asm.arch=ghidra<br/>e asm.cpu=x86<br/>wx <bytes>"]
    
    TestSetup --> MOV["wx 89e1<br/>MOV ecx,esp"]
    TestSetup --> LOAD["wx a168a00408<br/>MOV eax,[addr]"]
    TestSetup --> STORE["wx a368a00408<br/>MOV [addr],eax"]
    TestSetup --> PUSH["wx 55<br/>PUSH ebp"]
    TestSetup --> POP["wx 5d<br/>POP ebp"]
    TestSetup --> CMP["wx 83f853<br/>CMP eax,0x53"]
    
    MOV --> AnalyzeOp["ao | grep type"]
    LOAD --> AnalyzeOp
    STORE --> AnalyzeOp
    PUSH --> AnalyzeOp
    POP --> AnalyzeOp
    CMP --> AnalyzeOp
    
    AnalyzeOp --> ValidateType["Validate:<br/>type: mov<br/>type: load<br/>type: store<br/>type: rpush<br/>type: pop<br/>type: cmp"]
```

Sources: [test/db/extras/analysis_ghidra:1-175]()

### Instruction Categories Tested

| Instruction Type | Test Instructions | Expected Classification |
|------------------|-------------------|-------------------------|
| Data Movement | `MOV ecx,esp` | `type: mov` |
| Memory Load | `MOV eax,[0x804a068]` | `type: load` |
| Memory Store | `MOV [0x804a068],eax` | `type: store` |
| Stack Operations | `PUSH ebp`, `POP ebp` | `type: rpush`, `type: pop` |
| Arithmetic | `ADD esp,0x10`, `SUB esp,0x1088` | `type: add`, `type: sub` |
| Comparison | `CMP eax,0x53`, `TEST eax,eax` | `type: cmp`, `type: acmp` |
| Logical | `OR`, `AND`, `XOR` | `type: or`, `type: and`, `type: xor` |
| Bit Shifts | `SHR`, `SHL`, `SAR` | `type: shr`, `type: shl`, `type: sar` |
| Multiplication/Division | `IMUL`, `DIV` | `type: mul`, `type: mod` |
| System Calls | `INT 0x80` | `type: icall` |
| Exchange | `XCHG` | `type: xchg` |

Sources: [test/db/extras/analysis_ghidra:76-174]()

### ESIL Generation Tests

Tests validate ESIL (Evaluable Strings Intermediate Language) generation for architectures like V850:

```
NAME=v850cmp
CMDS=e asm.arch=ghidra; e asm.cpu=v850; wx e731; ao 1
EXPECT=
  opcode: cmp r7, r6
  type: cmp
  esil: r7,NUM,r6,NUM,-,32,1,<<,1,SWAP,-,&,4294967287,psw,NUM,...
```

Sources: [test/db/extras/analysis_ghidra:199-232](), [test/db/extras/analysis_ghidra:234-266]()

### Architecture-Specific Analysis

Analysis tests cover multiple architectures beyond x86:

```
NAME=AARCH64:LE:64:v8A:gcc
CMDS=e asm.cpu=AARCH64:LE:64:v8A:gcc; wx 298947f9; ao | grep type
EXPECT=type: load
```

Sources: [test/db/extras/analysis_ghidra:177-197]()

## Test Binary Repository (rizin-testbins)

The `rizin-testbins` repository provides binary files for testing. Tests reference binaries using relative paths from the testbins root.

### Binary Format Coverage

| Format | Example Path | Architectures |
|--------|--------------|---------------|
| ELF | `rizin-testbins/elf/crackme0x05` | x86, ARM, MIPS, AARCH64, PowerPC, SPARC, AVR, m68k |
| MZ | `rizin-testbins/mz/unzip.exe` | x86_16 (DOS) |
| Mach-O | `rizin-testbins/mach0/arg` | x86_64 (macOS) |
| DOL | `rizin-testbins/dol/sqrxz4-gc.dol` | PowerPC (GameCube) |
| Z64 | `rizin-testbins/z64/demo.z64` | MIPS (N64) |
| PRG | `rizin-testbins/prg/t01.prg` | 6502 (Commodore) |

Sources: [test/db/extras/ghidra:2](), [test/db/extras/ghidra:55](), [test/db/extras/ghidra:92](), [test/db/extras/asm_ghidra:2](), [test/db/extras/asm_ghidra:38]()

## Annotation Testing

JSON output tests validate the annotation system that provides rich metadata for decompiled code.

### Annotation Structure

Tests verify that `pdgj` produces correct annotation arrays with multiple annotation types per code span:

```json
{
  "code": "undefined4 main(void) { ... }",
  "annotations": [
    {
      "start": 137,
      "end": 141,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 137,
      "end": 141,
      "type": "offset",
      "offset": 4198782
    },
    {
      "start": 137,
      "end": 141,
      "type": "syntax_highlight",
      "syntax_highlight": "function_name"
    }
  ]
}
```

Sources: [test/db/extras/ghidra:330-1037](), [test/db/extras/ghidra:1039-1126]()

### Annotation Types Tested

```mermaid
graph TB
    Annotations["Annotation Types"]
    
    Annotations --> Offset["offset<br/>Binary address mapping"]
    Annotations --> Type["type annotations<br/>function_name, function_parameter,<br/>local_variable, global_variable"]
    Annotations --> Syntax["syntax_highlight<br/>comment, keyword, datatype,<br/>constant_variable, etc."]
    
    Offset --> FuncName["Function name offset"]
    Offset --> VarRef["Variable reference offset"]
    Offset --> StmtOffset["Statement offset"]
    
    Type --> FuncParam["Function parameters"]
    Type --> LocalVar["Local variables"]
    Type --> GlobalVar["Global variables"]
    
    Syntax --> Comment["Comments"]
    Syntax --> Keyword["Keywords (if, return, etc.)"]
    Syntax --> DataType["Data types"]
    Syntax --> Constant["Constants"]
```

Sources: [test/db/extras/ghidra:330-1037](), [test/db/extras/ghidra:1128-1661]()

## Writing New Tests

To add a new test case, follow this template structure:

```
NAME=<descriptive_name>
FILE=<path_to_binary>
ARGS=<optional_args>
EXPECT=<<EOF
<expected_output>
EOF
CMDS=<<EOF
<rizin_commands>
EOF
RUN
```

### Best Practices

1. **Descriptive Names**: Use architecture or feature as the name (e.g., `NAME=x86_32`, `NAME=typedef`)
2. **Minimal Commands**: Use the minimum commands needed to test the feature
3. **Exact Output**: `EXPECT` blocks must match output character-for-character, including whitespace
4. **Stable Binaries**: Reference binaries from `rizin-testbins` for reproducibility
5. **Mark Known Failures**: Use `BROKEN=1` for tests that document known issues
6. **Test One Thing**: Each test should validate a single feature or architecture

Sources: [test/db/extras/ghidra:1-52](), [test/db/extras/ghidra:1991-2192]()

### Example: Adding a New Architecture Test

```
NAME=riscv_64_basic
FILE=rizin-testbins/elf/hello_riscv64
EXPECT=<<EOF
RISCV:LE:64:default:gcc

void main(void)
{
    sym.imp.printf("Hello RISC-V\n");
    return;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

This test:
1. Validates RISC-V 64-bit decompilation
2. Uses `pdgss` to show the Sleigh language ID
3. Analyzes the `main` function
4. Compares decompiled output

Sources: [test/db/extras/ghidra:1-24](), [test/db/extras/ghidra:54-89]()

---

# Page: Decompilation Tests

# Decompilation Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/ghidra](test/db/extras/ghidra)

</details>



This page documents the comprehensive decompilation test suite that validates the `pdg` command family and core_ghidra plugin functionality. These tests ensure that the Ghidra decompiler integration produces correct C-like pseudocode output across multiple architectures, binary formats, and language features.

For information about the test framework structure and execution mechanism, see [Test Framework](#8.1). For tests covering disassembly and analysis functionality, see [Assembly and Analysis Tests](#8.3). For details on the decompilation pipeline being tested, see [Decompilation Pipeline](#4.2) and [Output Formats and Annotations](#4.3).

## Test Suite Overview

The decompilation test suite consists of **370+ test cases** located in [test/db/extras/ghidra:1-3390](). Each test case validates specific aspects of decompilation functionality by:

1. Loading a binary from the `rizin-testbins` repository
2. Executing a sequence of Rizin commands (typically including `pdg` variations)
3. Comparing the actual decompiled output against expected C pseudocode

The tests cover multiple dimensions:

| Dimension | Coverage |
|-----------|----------|
| **Architectures** | x86 (16/32/64-bit), ARM, MIPS, PowerPC, 6502, RISC-V, and others |
| **Binary Formats** | ELF, Mach-O, PE/MZ, raw binaries (PRG) |
| **Output Formats** | Plain C, JSON, XML, Debug XML, offset-annotated, comment commands |
| **Language Features** | Functions, types, variables, strings, enums, structs, pointers, arrays |
| **Advanced Features** | JNI, Objective-C, recursive types, switch tables, relocations, calling conventions |

**Sources:** [test/db/extras/ghidra:1-3390]()

## Test Structure

### Basic Test Case Format

Each test follows the NAME/FILE/CMDS/EXPECT/RUN structure defined by the test framework:

```mermaid
flowchart TD
    NAME["NAME Block<br/>Test identifier"]
    FILE["FILE Block<br/>Binary path in rizin-testbins"]
    ARGS["ARGS Block (optional)<br/>Additional arguments"]
    CMDS["CMDS Block<br/>Rizin command sequence"]
    EXPECT["EXPECT Block<br/>Expected decompiled output"]
    RUN["RUN Directive<br/>Execute test"]
    
    NAME --> FILE
    FILE --> ARGS
    ARGS --> CMDS
    CMDS --> EXPECT
    EXPECT --> RUN
```

Example from [test/db/extras/ghidra:1-24]():

```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

undefined4 main(void)
{
    int32_t var_88h;
    int32_t var_7ch;
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2, &var_7ch);
    sym.check((int32_t)&var_7ch);
    return 0;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

**Sources:** [test/db/extras/ghidra:1-24]()

### Command Patterns

Common command sequences used in decompilation tests:

| Pattern | Purpose | Example Test |
|---------|---------|--------------|
| `pdgss` + `af` + `pdg` | Display Sleigh ID, analyze function, decompile | [test/db/extras/ghidra:18-23]() |
| `aaa` + `pdg` | Full automatic analysis, then decompile | [test/db/extras/ghidra:2209-2213]() |
| `pdgj~{}` | Decompile to JSON with annotations | [test/db/extras/ghidra:1032-1036]() |
| `pdgx` | Output raw Ghidra XML | [test/db/extras/ghidra:2659]() |
| `pdgo` | Decompile with instruction offsets | [test/db/extras/ghidra:2655]() |
| `pdg*` | Generate comment commands | [test/db/extras/ghidra:2657]() |

**Sources:** [test/db/extras/ghidra:1-3390]()

## Architecture Coverage

### Multi-Architecture Testing

The test suite validates decompilation across diverse processor architectures:

```mermaid
graph TB
    TestSuite["Decompilation Test Suite<br/>370+ tests"]
    
    subgraph "Intel/AMD x86"
        x86_16["x86:LE:16<br/>Real Mode<br/>Protected Mode"]
        x86_32["x86:LE:32<br/>default<br/>gcc compiler"]
        x86_64["x86:LE:64<br/>default<br/>compat32"]
    end
    
    subgraph "ARM Family"
        ARM32["ARM:LE:32<br/>v4-v8<br/>Cortex variants"]
        ARM64["AARCH64:LE:64<br/>v8A<br/>AppleSilicon"]
    end
    
    subgraph "Other Architectures"
        MIPS["MIPS:BE/LE<br/>32/64-bit"]
        PPC["PowerPC:BE/LE<br/>32/64-bit"]
        RISCV["RISCV:LE<br/>RV32/RV64"]
        Legacy["6502, 6809, 8051<br/>Z80, SuperH"]
    end
    
    TestSuite --> x86_16
    TestSuite --> x86_32
    TestSuite --> x86_64
    TestSuite --> ARM32
    TestSuite --> ARM64
    TestSuite --> MIPS
    TestSuite --> PPC
    TestSuite --> RISCV
    TestSuite --> Legacy
```

**Architecture-Specific Test Examples:**

- **x86_32:** [test/db/extras/ghidra:1-24]() - IOLI crackme with printf/scanf
- **x86_64:** [test/db/extras/ghidra:54-89]() - Hello world with malloc/strcpy
- **x86_16:** [test/db/extras/ghidra:91-151]() - MS-DOS unzip.exe with complex control flow
- **6502:** [test/db/extras/ghidra:191-225]() - PRG format with 8-bit operations
- **ARM64:** [test/db/extras/ghidra:3131-3158]() - JNI with function pointers

**Sources:** [test/db/extras/ghidra:1-225](), [test/db/extras/ghidra:3131-3158]()

## Feature Coverage

### Variable and Type Testing

Tests validate correct handling of variables across different scopes and storage classes:

```mermaid
flowchart LR
    VarTests["Variable Tests"]
    
    subgraph "Local Variables"
        StackVars["Stack Variables<br/>var_88h, var_7ch"]
        Registers["Register Variables<br/>iVar1, pMVar1"]
        Temporaries["Temporaries<br/>uVar1, uVar2"]
    end
    
    subgraph "Parameters"
        StackParams["Stack Parameters<br/>arg_4h, arg_6h"]
        RegParams["Register Parameters<br/>argc, argv"]
    end
    
    subgraph "Global Variables"
        RawPtr["Raw Pointers<br/>*(undefined4 *)0x804c034"]
        NamedGlobals["Named Globals<br/>global_var, global_array"]
    end
    
    VarTests --> StackVars
    VarTests --> Registers
    VarTests --> Temporaries
    VarTests --> StackParams
    VarTests --> RegParams
    VarTests --> RawPtr
    VarTests --> NamedGlobals
```

**Variable Test Examples:**

- **Local variables:** [test/db/extras/ghidra:1-24]() - `var_88h`, `var_7ch` in stack frame
- **Function parameters:** [test/db/extras/ghidra:330-337]() - `argc`, `argv` with type annotations
- **Global variables:** [test/db/extras/ghidra:282-328]() - Tests `ghidra.rawptr` config option
- **Raw pointers vs. named:** [test/db/extras/ghidra:228-252]() - Comparison of addressing modes

**Sources:** [test/db/extras/ghidra:1-328]()

### Type System Testing

The test suite validates complex type conversions through RizinTypeFactory:

| Type Category | Test Cases | Example Location |
|---------------|------------|------------------|
| **Primitive Types** | `int32_t`, `uint64_t`, `undefined4` | [test/db/extras/ghidra:1-24]() |
| **Pointers** | `char *`, `int32_t *`, function pointers | [test/db/extras/ghidra:254-280]() |
| **Arrays** | `char[25]`, `uint32_t[2]` | [test/db/extras/ghidra:282-328]() |
| **Structs** | Custom structs with nested fields | [test/db/extras/ghidra:1663-1735]() |
| **Enums** | Named enum constants | [test/db/extras/ghidra:1663-1735]() |
| **Typedefs** | Aliased types and pointer typedefs | [test/db/extras/ghidra:1991-2192]() |
| **Recursive Types** | Linked lists, tree structures | [test/db/extras/ghidra:3062-3089]() |

**Complex Type Test (Aeropause):**

[test/db/extras/ghidra:1663-1735]() demonstrates comprehensive type handling:

```c
void sym.Aeropause(Bright *bright, int32_t argc, char **argv)
{
    Morning *pMVar1;
    int32_t iVar2;
    
    pMVar1 = (Morning *)sym.imp.malloc(8);
    bright->morning = pMVar1;
    bright->morning->saved_argc = argc;
    bright->morning->saved_argv = argv;
    // ... struct field access, enum handling, switch statements
}
```

This test validates:
- Struct pointer types (`Bright *`, `Morning *`)
- Nested struct field access (`bright->morning->saved_argc`)
- Enum constants (`AMBASSADOR_PURE`, `AMBASSADOR_REASON`)
- Switch table recognition with enum cases
- Type propagation through complex expressions

**Sources:** [test/db/extras/ghidra:1663-1735](), [test/db/extras/ghidra:1991-2192](), [test/db/extras/ghidra:3062-3089]()

## Output Format Testing

### JSON Annotation Format

Tests validate the `pdgj` command which outputs decompiled code with rich annotations:

```mermaid
flowchart TD
    PDGJCommand["pdgj Command"]
    JSONOutput["JSON Output"]
    
    subgraph "JSON Structure"
        Code["code field<br/>Plain C text"]
        Annotations["annotations array"]
    end
    
    subgraph "Annotation Types"
        Offset["offset<br/>Maps text to addresses"]
        Type["type<br/>function_name, local_variable, etc."]
        Syntax["syntax_highlight<br/>datatype, keyword, comment"]
        FuncName["function_name<br/>with name and offset"]
        FuncParam["function_parameter<br/>with name"]
        LocalVar["local_variable<br/>with name"]
        GlobalVar["global_variable<br/>with offset"]
        ConstVar["constant_variable<br/>with offset"]
    end
    
    PDGJCommand --> JSONOutput
    JSONOutput --> Code
    JSONOutput --> Annotations
    Annotations --> Offset
    Annotations --> Type
    Annotations --> Syntax
    Type --> FuncName
    Type --> FuncParam
    Type --> LocalVar
    Type --> GlobalVar
    Type --> ConstVar
```

**JSON Annotation Test Example:**

[test/db/extras/ghidra:330-1037]() tests JSON output with detailed annotations:

```json
{
  "code": "\nundefined8 main(int argc, char **argv)\n{ ... }",
  "annotations": [
    {
      "start": 137,
      "end": 141,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 146,
      "end": 150,
      "type": "function_parameter",
      "name": "argc"
    }
  ]
}
```

**Sources:** [test/db/extras/ghidra:330-1037](), [test/db/extras/ghidra:1039-1126]()

### Offset-Annotated Output

The `pdgo` command adds instruction addresses to decompiled output:

**Test:** [test/db/extras/ghidra:2670-2704]()

```
    0x10000000000007aa    |void main(void)
                          |{
    0x10000000000007cf    |    iVar1 = sym.imp.strlen("Hello");
    0x10000000000007de    |    iVar2 = sym.imp.strlen(" r2-folks");
```

This format assists in correlating decompiled C code with assembly instructions.

**Sources:** [test/db/extras/ghidra:2670-2704]()

### XML and Debug Output

Tests validate raw Ghidra XML formats:

- **`pdgx`:** [test/db/extras/ghidra:2659]() - Compact XML output
- **`pdgd`:** [test/db/extras/ghidra:2892-2996]() - Debug XML with `<save_state>`, `<function>`, `<ast>` elements
- **Pcode disassembly:** [test/db/extras/ghidra:2892-2996]() - Shows intermediate pcode operations

**Sources:** [test/db/extras/ghidra:2659](), [test/db/extras/ghidra:2892-2996]()

### Comment Command Generation

The `pdg*` command generates Rizin comment commands for integration:

**Test:** [test/db/extras/ghidra:2657]()

```
CCu base64:bWFpbg== @ 0x8048540
CCu base64:c3ltLmltcC5zY2FuZigweDgwNDg2YjIsICZ2YXJfN2NoKQ== @ 0x8048585
```

These commands can be executed to add decompiled statements as comments at instruction offsets.

**Sources:** [test/db/extras/ghidra:2657](), [test/db/extras/ghidra:2998-3028]()

## Advanced Feature Testing

### String Handling

Tests validate different string encodings and literal types:

```mermaid
flowchart LR
    StringTests["String Tests"]
    
    ASCII["ASCII Strings<br/>'Hello this is a regular string'"]
    UTF16["UTF-16 Strings<br/>L'Henlo completely obsolete encoding'"]
    Wide["Wide Strings<br/>L'This is a wiiiide string'"]
    
    StringTests --> ASCII
    StringTests --> UTF16
    StringTests --> Wide
```

**Test:** [test/db/extras/ghidra:3091-3108]()

```c
undefined8 main(void)
{
    sym.imp.puts("Hello this is a regular string\n");
    sym.use_utf16(L"Henlo completely obsolete encoding\n");
    sym.imp.fputws(L"This is a wiiiiiiiiiiiide string\n", _reloc.stdout);
    return 0;
}
```

**Sources:** [test/db/extras/ghidra:3091-3108]()

### JNI Function Pointers

Tests validate decompilation of Java Native Interface code with callable types:

**Test:** [test/db/extras/ghidra:3130-3158]()

```c
jstring sym.Java_JNIFoo_nativeFoo(JNIEnv *env, jobject obj)
{
    pvVar2 = (*(*env)->NewStringUTF)(env, "foo: Test program of JNI.\\n");
    return pvVar2;
}
```

This demonstrates:
- Function pointer dereferencing: `(*(*env)->NewStringUTF)`
- Custom types loaded from header: `JNIEnv *`, `jobject`, `jstring`
- Callable typedef handling through RizinTypeFactory

**Sources:** [test/db/extras/ghidra:3130-3158]()

### Objective-C Method Calls

Tests validate Objective-C runtime structures and message sending:

**Test:** [test/db/extras/ghidra:3160-3253]()

```c
int64_t dbg.main(void)
{
    arg1 = fcn.100003d84(sym.class_Test);
    fcn.100003da8(arg1, "methodWithoutArgs");
    fcn.100003da8(arg1, "methodWithOneArg:", 0x7b);
    fcn.100003da8(arg1, "methodWithTwoArgs:secondArg:", 0x539, uVar1);
}
```

The test validates the `ghidra.ropropagate` configuration option for propagating read-only data:

- **With propagation:** Shows `sym.class_Test` and selector strings directly
- **Without propagation:** Shows raw addresses like `*(undefined8 *)0x100008110`

**Sources:** [test/db/extras/ghidra:3160-3253](), [test/db/extras/ghidra:3274-3301]()

### Relocation and Fixup Handling

Tests validate x86 relocation preprocessing and shared return fixups:

**Shared Return Test:** [test/db/extras/ghidra:3368-3390]()

```c
undefined8 sym.main(void)
{
    iVar1 = getNum();
    if (iVar1 < 3) {
        return 0;
    }
    uVar2 = calc(iVar1, 2);
    return uVar2;
}
```

This test validates `PcodeFixupPreprocessor` handling of shared return patterns in object files where multiple code paths merge at a single return instruction. The fixup ensures proper control flow representation in the decompiled output.

**Sources:** [test/db/extras/ghidra:3368-3390]()

### Calling Convention Testing

Tests validate function signature reconstruction and calling convention detection:

| Test | Calling Convention | Location |
|------|-------------------|----------|
| x86_16 Real Mode | Unknown (fastcall attempted) | [test/db/extras/ghidra:91-151]() |
| x86_32 Default | `__cdecl` with extrapop | [test/db/extras/ghidra:1-24]() |
| x86_64 System V | Register parameters (rdi, rsi, rdx) | [test/db/extras/ghidra:1816-1900]() |
| ARM64 AAPCS | Register parameters (x0, x1) | [test/db/extras/ghidra:3131-3158]() |
| No calling convention | Warning generated | [test/db/extras/ghidra:191-225]() |

**Sources:** [test/db/extras/ghidra:91-151](), [test/db/extras/ghidra:1816-1900]()

## Configuration Option Testing

### Test Coverage for Configuration Variables

```mermaid
graph TB
    ConfigTests["Configuration Option Tests"]
    
    RawPtr["ghidra.rawptr<br/>Raw vs. named global access"]
    RoProp["ghidra.ropropagate<br/>Read-only data propagation"]
    Indent["ghidra.indent<br/>Code indentation"]
    SleighHome["ghidra.sleighhome<br/>Processor spec location"]
    Lang["ghidra.lang<br/>Sleigh language ID"]
    
    ConfigTests --> RawPtr
    ConfigTests --> RoProp
    ConfigTests --> Indent
    ConfigTests --> SleighHome
    ConfigTests --> Lang
    
    RawPtrTest["Test: bins/dectest32<br/>*(undefined4 *)0x804c034<br/>vs<br/>uRam0804c034"]
    RoPropTest["Test: hello-macos-arm64<br/>sym.class_Test<br/>vs<br/>*(undefined8 *)0x100008110"]
    
    RawPtr -.validates.-> RawPtrTest
    RoProp -.validates.-> RoPropTest
```

**Configuration Tests:**

- **`ghidra.rawptr`:** [test/db/extras/ghidra:228-252]() - Controls global variable naming
- **`ghidra.ropropagate`:** [test/db/extras/ghidra:3160-3253]() - Propagates read-only constants
- **`pdgss`:** [test/db/extras/ghidra:18-23]() - Displays current Sleigh ID before decompilation

**Sources:** [test/db/extras/ghidra:228-252](), [test/db/extras/ghidra:3160-3253]()

## Special Cases and Edge Cases

### Warning Messages

Tests validate that appropriate warnings are generated for problematic situations:

| Warning | Meaning | Example Test |
|---------|---------|--------------|
| `[rz-ghidra] Detected overlap for variable var_24h` | Stack variable overlap detected | [test/db/extras/ghidra:54-89]() |
| `[rz-ghidra] Failed to get address for var argc` | Variable address resolution failed | [test/db/extras/ghidra:3172-3212]() |
| `[rz-ghidra] Matching calling convention fastcall of function fcn.00001c98 failed` | Calling convention mismatch | [test/db/extras/ghidra:91-151]() |
| `[rz-ghidra] Removing arg arg_14h because it doesn't fit into ProtoModel` | Parameter doesn't fit ABI | [test/db/extras/ghidra:1902-1988]() |
| `[rz-ghidra] Function fcn.0000080e has no calling convention set` | Missing calling convention | [test/db/extras/ghidra:191-225]() |
| `Variable defined which should be unmapped: var_10h` | Variable in unmapped memory region | [test/db/extras/ghidra:91-151]() |

**Sources:** [test/db/extras/ghidra:54-89](), [test/db/extras/ghidra:91-151](), [test/db/extras/ghidra:191-225]()

### Control Flow Edge Cases

Tests validate decompilation of complex control flow patterns:

**Switch Tables:** [test/db/extras/ghidra:1663-1735]()
```c
// switch table (5 cases) at 0x804a070
switch(bright->ambassador) {
case AMBASSADOR_PURE:
    sym.imp.printf("pure");
    break;
case AMBASSADOR_REASON:
    sym.imp.printf("reason");
    break;
case 0xbad1abe1:
    break;
}
```

**Nested Conditions:** [test/db/extras/ghidra:1663-1735]()
```c
if (iVar2 == 0) {
    bright->ambassador = AMBASSADOR_REASON;
} else {
    iVar2 = sym.imp.strcmp(...);
    if (iVar2 == 0) {
        bright->ambassador = AMBASSADOR_REVOLUTION;
    }
}
```

**Bad Instruction Handling:** [test/db/extras/ghidra:2216-2239]()
```c
// WARNING: Control flow encountered bad instruction data
// WARNING: Bad instruction - Truncating control flow here
halt_baddata();
```

**Sources:** [test/db/extras/ghidra:1663-1735](), [test/db/extras/ghidra:2216-2239]()

### Frame Pointer vs. Stack Pointer Functions

The test suite includes variants testing functions compiled with and without frame pointers:

- **`aeropause32`:** [test/db/extras/ghidra:1663-1735]() - With base pointer (EBP)
- **`aeropause32-sp`:** [test/db/extras/ghidra:1737-1814]() - Without base pointer (ESP only)
- **`aeropause64`:** [test/db/extras/ghidra:1816-1900]() - With base pointer (RBP)
- **`aeropause64-sp`:** [test/db/extras/ghidra:1902-1988]() - Without base pointer (RSP only)

These tests ensure correct variable location recovery regardless of stack frame organization.

**Sources:** [test/db/extras/ghidra:1663-1814](), [test/db/extras/ghidra:1816-1988]()

## Test Organization Patterns

### Test Naming Conventions

```mermaid
flowchart TD
    TestName["Test NAME"]
    
    ArchTests["Architecture Tests<br/>x86_32, x86_64, ARM64"]
    FeatureTests["Feature Tests<br/>rawptr, global flag, strings"]
    OutputTests["Output Format Tests<br/>pdgs, pdgsd, pdgo"]
    ComplexTests["Complex Integration Tests<br/>aeropause32, typedef, JNI"]
    EdgeTests["Edge Case Tests<br/>Nodup function, bad instruction"]
    
    TestName --> ArchTests
    TestName --> FeatureTests
    TestName --> OutputTests
    TestName --> ComplexTests
    TestName --> EdgeTests
```

**Naming Patterns:**

- **Architecture identifier:** `x86_32`, `x86_64`, `ARM64`, `6502`
- **Feature under test:** `rawptr`, `global variables`, `strings`, `typedef`
- **Output format:** `code printing`, `comment-function_name-offset`, `pdgs`
- **Complex scenarios:** `aeropause32`, `Nodup function`, `recursive type`
- **Suffix variants:** `-sp` for stack-pointer only versions

**Sources:** [test/db/extras/ghidra:1-3390]()

### Test Binary Locations

Common test binaries and their usage:

| Binary Path | Tests Using It | Purpose |
|-------------|----------------|---------|
| `rizin-testbins/elf/crackme0x05` | x86_32 basic tests | Simple function with printf/scanf |
| `rizin-testbins/elf/hello_world` | x86_64 basic tests | String operations, malloc/free |
| `rizin-testbins/mz/unzip.exe` | x86_16 tests | Real Mode MS-DOS code |
| `bins/dectest32` | Complex type tests | Custom structs, enums, switch tables |
| `bins/dectest64` | 64-bit type tests | Same as dectest32 but x86_64 |
| `bins/rec` | Recursive type tests | Linked list structures |
| `bins/strings` | String encoding tests | ASCII, UTF-16, wide strings |
| `rizin-testbins/elf/jni/jniO0-arm64` | JNI tests | Function pointers, ARM64 ABI |

**Sources:** [test/db/extras/ghidra:1-3390]()

## Integration with Decompilation Pipeline

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "Test Runner"
    participant Rizin as "Rizin Core"
    participant CoreGhidra as "core_ghidra Plugin"
    participant RizinArch as "RizinArchitecture"
    participant Ghidra as "Ghidra Decompiler"
    participant XML as "CodeXMLParse"
    
    Test->>Rizin: Load FILE binary
    Test->>Rizin: Execute CMDS sequence
    Rizin->>CoreGhidra: pdg command
    CoreGhidra->>RizinArch: Create architecture
    RizinArch->>Ghidra: Decompile function
    Ghidra->>RizinArch: Return XML/C code
    RizinArch->>XML: Parse annotations (if JSON)
    XML->>CoreGhidra: RzAnnotatedCode
    CoreGhidra->>Rizin: Formatted output
    Rizin->>Test: Actual output
    Test->>Test: Compare with EXPECT
```

The tests validate the complete decompilation pipeline as documented in [Decompilation Pipeline](#4.2), including:

1. **RizinArchitecture initialization** - Sleigh configuration, type system setup
2. **RizinScope symbol querying** - Functions, variables, flags from Rizin analysis
3. **PcodeFixupPreprocessor** (x86 only) - Relocation and shared return handling
4. **Ghidra action pipeline** - Core decompilation to high-level C
5. **CodeXMLParse** - XML parsing for annotation generation
6. **Output formatting** - Different formats (plain, JSON, XML, offset-annotated)

**Sources:** [test/db/extras/ghidra:1-3390]()

### Type System Validation

Tests indirectly validate RizinTypeFactory functionality:

```mermaid
graph TD
    TypeTests["Type Tests"]
    
    subgraph "Type Loading Commands"
        TO["to bins/types.h<br/>Load external types"]
        AFVS["afvs/afvr<br/>Set variable types"]
        AVGA["avga<br/>Set global variable type"]
    end
    
    subgraph "Type Conversion Validation"
        Primitive["Primitive types<br/>int32_t, uint64_t"]
        Pointer["Pointer types<br/>char *, Bright *"]
        Struct["Struct types<br/>Morning, Bright"]
        Enum["Enum types<br/>AMBASSADOR_*"]
        Typedef["Typedef aliases<br/>BrightPtr"]
        Recursive["Recursive types<br/>LL->next"]
    end
    
    TypeTests --> TO
    TypeTests --> AFVS
    TypeTests --> AVGA
    
    TO --> Struct
    TO --> Enum
    TO --> Typedef
    AFVS --> Primitive
    AFVS --> Pointer
    AVGA --> Primitive
    
    Recursive --> Struct
```

**Type System Test Locations:**

- **External type loading:** [test/db/extras/ghidra:1727-1733]() - `to bins/types.h`
- **Variable type setting:** [test/db/extras/ghidra:1729-1732]() - `afvs` commands
- **Global variable types:** [test/db/extras/ghidra:310-327]() - `avga` commands
- **Recursive types:** [test/db/extras/ghidra:3065-3070]() - `afvt` for linked lists

**Sources:** [test/db/extras/ghidra:1727-1733](), [test/db/extras/ghidra:3065-3070]()

## Test Maintenance and Extension

### Adding New Test Cases

To add a new decompilation test to [test/db/extras/ghidra]():

1. **Choose a descriptive NAME** - Reflects architecture, feature, or scenario
2. **Select or create test binary** - From `rizin-testbins` or `bins/` directory
3. **Write CMDS sequence** - Typically includes function analysis (`af`) and decompilation (`pdg`)
4. **Generate expected output** - Run commands manually, verify correctness
5. **Add EXPECT block** - Exact expected output including warnings
6. **Add RUN directive** - Triggers test execution

### Broken Tests

Tests marked with `BROKEN=1` are known failures awaiting fixes:

**Example:** [test/db/extras/ghidra:1991-2192]() - Typedef handling test
```
NAME=typedef
BROKEN=1
FILE=bins/dectest32
```

These tests document expected behavior that is not yet fully implemented.

**Sources:** [test/db/extras/ghidra:1991-2192]()

### Test Categories for Extension

Potential areas for additional test coverage:

- **More architectures:** SPARC, Xtensa, Hexagon DSP
- **Binary formats:** COFF, a.out, raw firmware images
- **Language features:** C++ name mangling, exception handling
- **Optimization levels:** -O0, -O2, -O3, -Os comparisons
- **Debug information:** DWARF integration with type reconstruction
- **Cross-compilation:** Testing unusual ABI combinations

**Sources:** [test/db/extras/ghidra:1-3390]()

---

# Page: Assembly and Analysis Tests

# Assembly and Analysis Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/analysis_ghidra](test/db/extras/analysis_ghidra)
- [test/db/extras/asm_ghidra](test/db/extras/asm_ghidra)

</details>



This document describes the assembly (disassembly) and analysis test suites for the rz-ghidra plugin. These tests validate Sleigh-based disassembly across 14+ architectures and verify instruction-level semantic analysis including instruction type classification and ESIL (Evaluable Strings Intermediate Language) generation. For information about the test framework structure and execution mechanism, see [Test Framework](#8.1). For information about decompilation testing, see [Decompilation Tests](#8.2).

## Test Organization

The assembly and analysis test suites are organized in two separate test files that follow Rizin's test framework structure:

- **`test/db/extras/asm_ghidra`**: Disassembly tests validating Sleigh instruction decoding across multiple architectures and binary formats
- **`test/db/extras/analysis_ghidra`**: Analysis tests validating instruction type classification, ESIL generation, and semantic analysis

Both test files use the standard Rizin test format with `NAME`, `FILE`, `CMDS`, `EXPECT`, and `RUN` blocks.

**Sources:** [test/db/extras/asm_ghidra](), [test/db/extras/analysis_ghidra]()

## Assembly Test Structure

Assembly tests validate that the `asm_ghidra` plugin correctly disassembles instructions for various processor architectures using Ghidra's Sleigh specifications. Each test case targets a specific architecture and binary format combination.

```mermaid
graph TB
    subgraph "Test Definition"
        NAME["NAME field<br/>Architecture identifier"]
        FILE["FILE field<br/>Binary in rizin-testbins"]
        CMDS["CMDS block<br/>pdga (set arch)<br/>pdq N (disassemble)"]
        EXPECT["EXPECT block<br/>Expected disassembly output"]
    end
    
    subgraph "Test Execution"
        LoadBin["Load binary from<br/>rizin-testbins"]
        RunPdga["Run pdga command<br/>Detects and sets<br/>ghidra architecture"]
        RunPdq["Run pdq command<br/>Disassemble N instructions<br/>using asm_ghidra"]
        CompareOut["Compare actual output<br/>with EXPECT block"]
    end
    
    subgraph "asm_ghidra Plugin"
        SleighAsm["SleighAsm class"]
        ArchDetect["Architecture detection<br/>via ArchMap"]
        LoadSla["Load .sla specification"]
        Disasm["Disassemble instruction<br/>via Sleigh engine"]
    end
    
    NAME --> LoadBin
    FILE --> LoadBin
    LoadBin --> RunPdga
    RunPdga --> ArchDetect
    ArchDetect --> LoadSla
    CMDS --> RunPdq
    RunPdq --> SleighAsm
    SleighAsm --> Disasm
    Disasm --> CompareOut
    EXPECT --> CompareOut
```

**Test Command Patterns:**
- **`pdga`**: Automatically detects binary architecture and configures `asm_ghidra` plugin
- **`pdq N`**: Disassembles N instructions at current seek position using Ghidra/Sleigh
- **`s <symbol>`**: Seeks to a specific symbol before disassembly

**Sources:** [test/db/extras/asm_ghidra:1-34]()

### Example Assembly Test Case

The x86_32 test case demonstrates the typical assembly test structure:

```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
EXPECT=<<EOF
0x08048540   sym.main:
0x08048540 PUSH ebp
0x08048541 MOV ebp,esp
0x08048543 SUB esp,0x88
...
EOF
CMDS=<<EOF
pdga
s main
pdq 24
EOF
RUN
```

This test:
1. Loads an x86 32-bit ELF binary
2. Runs `pdga` to auto-detect and configure the x86:LE:32 Sleigh architecture
3. Seeks to the `main` function
4. Disassembles 24 instructions
5. Validates the output matches the expected Sleigh disassembly syntax

**Sources:** [test/db/extras/asm_ghidra:1-35]()

## Supported Architecture Coverage

The assembly test suite validates disassembly across diverse processor architectures, endianness configurations, and bit widths.

```mermaid
graph LR
    subgraph "Architecture Categories"
        x86["x86 Family<br/>x86_16, x86_32, x86_64"]
        ARM["ARM Family<br/>ARM_LE_32, AARCH64_LE_64"]
        MIPS["MIPS Family<br/>MIPS_BE_32, MIPS_BE_64<br/>MIPS_LE_32"]
        PPC["PowerPC Family<br/>PowerPC_BE_32<br/>PowerPC_LE_64"]
        Other["Other Architectures<br/>SPARC_BE_32<br/>AVR8_LE_16<br/>M68000_BE_32<br/>V850_LE_32"]
    end
    
    subgraph "Binary Formats"
        ELF["ELF binaries<br/>Linux executables"]
        MZ["MZ/DOS binaries<br/>MS-DOS executables"]
        Z64["N64 ROM images<br/>Nintendo 64 cartridges"]
        DOL["DOL binaries<br/>GameCube executables"]
        Macho["Mach-O binaries"]
    end
    
    x86 --> ELF
    x86 --> MZ
    ARM --> ELF
    MIPS --> ELF
    MIPS --> Z64
    PPC --> ELF
    PPC --> DOL
    Other --> ELF
```

### Architecture Test Matrix

| Architecture | Endianness | Bits | Test Name | Binary Format | Test Binary |
|--------------|------------|------|-----------|---------------|-------------|
| x86 | Little | 16 | x86_16 | MZ | unzip.exe |
| x86 | Little | 32 | x86_32 | ELF | crackme0x05 |
| x86 | Little | 64 | x86_64 | ELF | hello_world |
| ARM | Little | 32 | ARM_LE_32 | ELF | dwarf_load |
| AARCH64 | Little | 64 | AARCH64_LE_64 | ELF | mtk-su |
| MIPS | Big | 32 | MIPS_BE_32 | ELF | syscall_mips |
| MIPS | Big | 64 | MIPS_BE_64 | Z64 | demo.z64 |
| MIPS | Little | 32 | MIPS_LE_32 | ELF | jniO0-mips |
| PowerPC | Big | 32 | PowerPC_BE_32 | DOL | sqrxz4-gc.dol |
| PowerPC | Little | 64 | PowerPC_LE_64 | ELF | mosquito-ppc64le |
| SPARC | Big | 32 | sparc_BE_32 | ELF | elf-sparc-execstack |
| AVR8 | Little | 16 | avr8_LE_16 | ELF | bugurtos-avr.elf |
| M68000 | Big | 32 | 68000_BE_32 | ELF | busybox.m68k |
| V850 | Little | 32 | v850cmp | synthetic | N/A |

**Sources:** [test/db/extras/asm_ghidra:1-698]()

## Command-Line Tool Testing

The test suite also validates the `rz-asm` command-line tool for standalone disassembly without loading a full binary.

### Direct Disassembly Tests

The `rz-asm` tool test demonstrates disassembly of raw bytes:

```
NAME=rz-asm
FILE==
CMDS=<<EOF
!rz-asm -a ghidra -c x86:LE:32:default:gcc -d 89e1909090909090909090909090
EOF
EXPECT=<<EOF
MOV ecx,esp
NOP
NOP
...
EOF
```

**Command Options:**
- **`-a ghidra`**: Use the ghidra disassembly plugin
- **`-c <sleigh_id>`**: Specify the Sleigh architecture/compiler ID
- **`-d <bytes>`**: Disassemble the provided hexadecimal bytes
- **`-b <bits>`**: Specify bit width (when using short architecture names)

### Short Architecture Names

The `asm.cpu` configuration allows using abbreviated architecture names instead of full Sleigh IDs:

```
NAME=asm.cpu short
CMDS=<<EOF
e asm.arch=ghidra
e asm.cpu=v850
e asm.bits=32
pdgss
wx 8100e009ba154007...
pdq 10
EOF
```

The `pdgss` command prints the resolved full Sleigh ID (e.g., `V850:LE:32:default`).

**Sources:** [test/db/extras/asm_ghidra:700-756]()

## Analysis Test Structure

Analysis tests validate the `analysis_ghidra` plugin's instruction semantic analysis, including instruction type classification and ESIL intermediate representation generation.

```mermaid
graph TB
    subgraph "Analysis Test Flow"
        TestDef["Test Definition<br/>NAME, FILE, CMDS, EXPECT"]
        SetArch["Set Architecture<br/>e asm.arch=ghidra<br/>e asm.cpu=...<br/>e asm.bits=..."]
        WriteBytes["Write instruction bytes<br/>wx <hexbytes>"]
        RunPdq["Disassemble instruction<br/>pdq 1"]
        RunAo["Analyze instruction<br/>ao or ao 1"]
    end
    
    subgraph "analysis_ghidra Plugin"
        AnalysisPlugin["RzAnalysisPlugin"]
        SleighAnalysis["Sleigh analysis engine"]
        InsnClassify["Instruction type<br/>classification"]
        EsilGen["ESIL generation<br/>from pcode"]
        RegProfile["Register profile<br/>generation"]
    end
    
    subgraph "Validated Properties"
        Type["type: mov, load, store<br/>add, cmp, etc."]
        Esil["esil: intermediate repr<br/>stack-based operations"]
        Family["family: cpu, fpu, etc."]
        Size["size: instruction length"]
        Mask["mask: instruction mask"]
    end
    
    TestDef --> SetArch
    SetArch --> WriteBytes
    WriteBytes --> RunPdq
    RunPdq --> RunAo
    
    RunAo --> AnalysisPlugin
    AnalysisPlugin --> SleighAnalysis
    SleighAnalysis --> InsnClassify
    SleighAnalysis --> EsilGen
    
    InsnClassify --> Type
    EsilGen --> Esil
    InsnClassify --> Family
    SleighAnalysis --> Size
    SleighAnalysis --> Mask
```

**Analysis Commands:**
- **`ao`**: Analyze instruction at current offset, display full details
- **`ao 1`**: Analyze one instruction (same as `ao` for single instruction)
- **`ao | grep type`**: Filter output to show only instruction type
- **`pdq N`**: Disassemble to verify instruction before analysis

**Sources:** [test/db/extras/analysis_ghidra:1-175]()

### Example Analysis Test Case

The x86 analysis test comprehensively validates instruction type classification:

```
NAME=x86:LE:32:default:gcc
FILE=malloc://2048
CMDS=<<EOF
e asm.arch=x86
e asm.bits=32
pdga
wx 89e1
pdq 1
ao | grep type
echo ----
wx a168a00408
pdq 1
ao | grep type
...
EOF
EXPECT=<<EOF
ghidra
x86:LE:32:default:
32
0x00000000 MOV ecx,esp
type: mov
----
0x00000000 MOV eax,[0x804a068]
type: load
----
...
EOF
```

This test validates multiple instruction classes by:
1. Setting up a synthetic memory region (`malloc://2048`)
2. Configuring x86 32-bit architecture
3. Writing specific instruction bytes with `wx`
4. Disassembling to verify the instruction
5. Running `ao` to analyze and extract the instruction type

**Sources:** [test/db/extras/analysis_ghidra:1-175]()

## Instruction Type Classification

The `analysis_ghidra` plugin classifies instructions into semantic types used by Rizin for program analysis and emulation.

### Core Instruction Types

```mermaid
graph TD
    subgraph "Memory Operations"
        mov["mov<br/>Register-to-register move"]
        load["load<br/>Load from memory"]
        store["store<br/>Store to memory"]
        xchg["xchg<br/>Exchange/swap values"]
    end
    
    subgraph "Stack Operations"
        rpush["rpush<br/>Push register"]
        upush["upush<br/>Push immediate/unknown"]
        pop["pop<br/>Pop from stack"]
    end
    
    subgraph "Arithmetic"
        add["add<br/>Addition"]
        sub["sub<br/>Subtraction"]
        mul["mul<br/>Multiplication"]
        mod["mod/div<br/>Division/modulo"]
    end
    
    subgraph "Logical/Shift"
        and_op["and<br/>Bitwise AND"]
        or_op["or<br/>Bitwise OR"]
        xor_op["xor<br/>Bitwise XOR"]
        shl["shl<br/>Shift left"]
        shr["shr<br/>Logical shift right"]
        sar["sar<br/>Arithmetic shift right"]
    end
    
    subgraph "Comparison/Control"
        cmp["cmp<br/>Compare"]
        acmp["acmp<br/>Arithmetic compare (TEST)"]
        icall["icall<br/>Indirect call/interrupt"]
    end
```

### Type Classification Examples

The test suite validates type classification for common instruction patterns:

| Instruction | Hex Bytes | Classified Type | Description |
|-------------|-----------|-----------------|-------------|
| `MOV ecx,esp` | `89e1` | `mov` | Register-to-register transfer |
| `MOV eax,[0x804a068]` | `a168a00408` | `load` | Load from absolute address |
| `MOV [0x804a068],eax` | `a368a00408` | `store` | Store to absolute address |
| `MOV dword ptr [ebp + -0x10],eax` | `8945f0` | `store` | Store to stack frame |
| `MOV eax,dword ptr [ebp + 0x10]` | `8b4510` | `load` | Load from stack frame |
| `INT 0x80` | `cd80` | `icall` | System call interrupt |
| `PUSH ebp` | `55` | `rpush` | Push register |
| `PUSH 0x0` | `6a00` | `upush` | Push immediate |
| `POP ebp` | `5d` | `pop` | Pop to register |
| `CMP eax,0x53` | `83f853` | `cmp` | Integer comparison |
| `TEST eax,eax` | `85c0` | `acmp` | Arithmetic comparison |
| `XCHG dword ptr [ebx],eax` | `8703` | `xchg` | Memory exchange |

**Sources:** [test/db/extras/analysis_ghidra:1-175]()

## ESIL Generation Testing

ESIL (Evaluable Strings Intermediate Language) is Rizin's stack-based intermediate representation. The `analysis_ghidra` plugin generates ESIL by translating Ghidra's pcode operations.

### ESIL Test Structure

ESIL validation tests check that instructions are correctly translated to Rizin's intermediate representation:

```
NAME=v850cmp
EXPECT=<<EOF
address: 0x0
opcode: cmp r7, r6
disasm: cmp r7, r6
type: cmp
esil: r7,NUM,r6,NUM,-,32,1,<<,1,SWAP,-,&,4294967287,psw,NUM,&,...
family: cpu
EOF
CMDS=<<EOF
e asm.arch=ghidra
e asm.cpu=v850
wx e731
ao 1
EOF
```

The test validates:
1. **Correct ESIL string generation** from pcode
2. **Flag updates** (status register modifications)
3. **Stack-based operations** (push, pop, arithmetic)
4. **Semantic equivalence** to actual hardware behavior

**Sources:** [test/db/extras/analysis_ghidra:199-232]()

### ESIL Operation Mapping

```mermaid
graph LR
    subgraph "Pcode Operations"
        PcodeLoad["CPUI_LOAD<br/>Memory read"]
        PcodeStore["CPUI_STORE<br/>Memory write"]
        PcodeAdd["CPUI_INT_ADD<br/>Integer addition"]
        PcodeSub["CPUI_INT_SUB<br/>Subtraction"]
        PcodeCmp["CPUI_INT_LESS<br/>Comparison"]
        PcodeBranch["CPUI_BRANCH<br/>Jump/branch"]
    end
    
    subgraph "ESIL Translation"
        EsilRead["addr,[size]<br/>Read from address"]
        EsilWrite["value,addr,=[size]<br/>Write to address"]
        EsilAdd["op1,op2,+<br/>Stack addition"]
        EsilSub["op1,op2,-<br/>Stack subtraction"]
        EsilCmp["op1,op2,<,flag,=<br/>Compare and set flag"]
        EsilJump["addr,GOTO<br/>Unconditional jump"]
    end
    
    PcodeLoad --> EsilRead
    PcodeStore --> EsilWrite
    PcodeAdd --> EsilAdd
    PcodeSub --> EsilSub
    PcodeCmp --> EsilCmp
    PcodeBranch --> EsilJump
```

**ESIL Components in Generated Code:**
- **Register operands**: Direct register names (e.g., `r7`, `r6`, `psw`)
- **Numeric constants**: Immediate values and masks
- **Stack operations**: `,` pushes, operations pop and push results
- **Memory access**: `[size]` for loads, `=[size]` for stores
- **Arithmetic**: `+`, `-`, `*`, `/`, `%`, `<<`, `>>`, `&`, `|`, `^`
- **Comparison**: `<`, `>`, `==`, `!=`
- **Control flow**: `GOTO`, `?{`, `}`

**Sources:** [test/db/extras/analysis_ghidra:199-232]()

### Multi-Architecture ESIL Tests

The test suite includes ESIL generation tests for multiple architectures:

**V850 Load Instruction:**
```
NAME=v850load
wx 3d5f0500
ao 1
EXPECT:
  type: load
  esil: 4,r29,NUM,+,32,1,<<,1,SWAP,-,&,1,PICK,[4],r11,=,CLEAR
```

This V850 `ld.w 0x4[r29], r11` instruction:
1. Pushes offset `4` and register `r29`
2. Adds them: `4,r29,NUM,+`
3. Reads 4 bytes from computed address: `[4]`
4. Stores result in `r11`: `r11,=`

**AARCH64 Load/Store:**
```
NAME=AARCH64:LE:64:v8A:gcc
wx 298947f9 @ 0x0      # ldr x9, [x9, #0xf10]
wx 690200f9 @ 0x200    # str x9, [x19]
EXPECT:
  0x0: type: load
  0x200: type: store
```

**Sources:** [test/db/extras/analysis_ghidra:177-266]()

## Architecture-Specific Test Details

### x86 Family Tests

The x86 test suite covers 16-bit, 32-bit, and 64-bit modes with various instruction encodings:

**16-bit Mode (MZ executable):**
```
NAME=x86_16
FILE=rizin-testbins/mz/unzip.exe
Instructions tested:
  - Segment register operations: MOV ax,es / PUSH cs / POP ds
  - 16-bit arithmetic: ADD ax,0x10
  - String operations: MOVSB.REP es:di,si
  - Far return: RETF
```

**32-bit Mode (ELF executable):**
```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
Instructions tested:
  - Stack frame setup: PUSH ebp / MOV ebp,esp / SUB esp,0x88
  - Stack alignment: AND esp,0xfffffff0
  - Function calls: CALL sym.imp.printf
  - Addressing modes: LEA eax,[ebp + -0x78]
```

**64-bit Mode (ELF executable):**
```
NAME=x86_64
FILE=rizin-testbins/elf/hello_world
Instructions tested:
  - 64-bit registers: MOV rax,... / PUSH rbp / MOV rbp,rsp
  - RIP-relative addressing: LEA rax,[str.Hello]
  - Sign extension: CDQE
  - Conditional jumps: JZ 0x844
```

**Sources:** [test/db/extras/asm_ghidra:1-91](), [test/db/extras/asm_ghidra:93-120](), [test/db/extras/asm_ghidra:37-91]()

### ARM Family Tests

ARM tests cover 32-bit ARM and 64-bit AARCH64 instruction sets:

**32-bit ARM:**
```
NAME=ARM_LE_32
FILE=rizin-testbins/elf/analysis/dwarf_load
Instructions tested:
  - Barrel shifter: mov r3,r3, asr #0x12
  - Conditional execution: beq 0xdb14
  - Multiple load/store: stmdb sp!,{r4,r11,r12,lr,pc}
  - Pseudo-instructions: cpy r12,sp (alias for MOV)
```

**64-bit AARCH64:**
```
NAME=AARCH64_LE_64
FILE=rizin-testbins/elf/mtk-su
Instructions tested:
  - ADRP/ADD PC-relative: adrp x8, 0x1e000 / add x8, x8, #0x6b0
  - SIMD: fmov d0, x8 / mov v0.D[0x1], x9
  - Conditional branches: cbz x0, 0x16b8 / tbnz w0, #0x1f, 0x1788
  - Structured load/store: stp x29, x30, [sp, #0x20]
```

**Sources:** [test/db/extras/asm_ghidra:122-182](), [test/db/extras/asm_ghidra:330-389]()

### MIPS Family Tests

MIPS tests cover big-endian and little-endian variants in 32-bit and 64-bit modes:

**Big-Endian 32-bit:**
```
NAME=MIPS_BE_32
FILE=rizin-testbins/elf/syscall_mips
Instructions tested:
  - Pseudo-instructions: li v0, 0xfa4 / or a0, zero, zero
  - Load upper immediate: lui a1, 0x41
  - System calls: syscall
  - Branch delay slots: (nop in delay slot)
```

**Big-Endian 64-bit (N64 ROM):**
```
NAME=MIPS_BE_64
FILE=rizin-testbins/z64/demo.z64
Instructions tested:
  - 64-bit immediates: lui sp, 0x803f / ori sp, sp, 0xfff0
  - Comparison: sltu at, t0, t1
  - Jump and link: jal 0x800032f0
  - Coprocessor 0: mfc0 a1, compare / mtc0 a0, compare
```

**Little-Endian 32-bit:**
```
NAME=MIPS_LE_32
FILE=rizin-testbins/elf/jni/jniO0-mips
Instructions tested:
  - GP register setup: lui gp, 0x2 / addiu gp, gp, -0x7450 / addu gp, gp, t9
  - Function calls: jalr t9
  - Conditional branches: beq a0, zero, 0x480 / bne v0, zero, 0x510
```

**Sources:** [test/db/extras/asm_ghidra:246-267](), [test/db/extras/asm_ghidra:184-244](), [test/db/extras/asm_ghidra:391-453]()

### PowerPC Tests

PowerPC tests validate both big-endian 32-bit (GameCube) and little-endian 64-bit (modern Linux) variants:

**Big-Endian 32-bit (DOL format):**
```
NAME=PowerPC_BE_32
FILE=rizin-testbins/dol/sqrxz4-gc.dol
Instructions tested:
  - Branches: b 0x80003120 / bl 0x8001223c
  - Load immediate shifted: lis r3,0x0 / ori r3,r3,0x0
  - Comparison: cmplwi r3,0x0
  - Rotate/mask: rlwnm. r1,r27,r14,0x9,0x13
```

**Little-Endian 64-bit:**
```
NAME=PowerPC_LE_64
FILE=rizin-testbins/elf/mosquito-ppc64le
Instructions tested:
  - TOC setup: lis r2,0x1002 / subi r2,r2,0x3ff0
  - 64-bit operations: rldicr r1,r1,0x0,0x3b
  - Link register: mtspr lr,r0 / mfspr r0,lr
  - Conditional branches: blelr cr7 / beqlr cr7
```

**Sources:** [test/db/extras/asm_ghidra:269-328](), [test/db/extras/asm_ghidra:455-514]()

### Other Architecture Tests

**SPARC Big-Endian 32-bit:**
```
NAME=sparc_BE_32
FILE=rizin-testbins/elf/analysis/elf-sparc-execstack
Instructions tested:
  - Register windows: save sp,-0x60,sp / return
  - Load upper: sethi %hi(0x12400),o0
  - Delay slots: call sym.imp.__libc_start_main / nop
  - Branch prediction: bpne,pn %icc,0x11898
```

**AVR8 Little-Endian 16-bit:**
```
NAME=avr8_LE_16
FILE=rizin-testbins/elf/analysis/bugurtos-avr.elf
Instructions tested:
  - I/O operations: in ylo,spl / in yhi,sph
  - Relative call: rcall .
  - Z register indirect: st z, r1 / std z+0x1, r25
  - Load immediate: ldi zlo,0x4f / ldi zhi,0x0
```

**M68000 Big-Endian 32-bit:**
```
NAME=68000_BE_32
FILE=rizin-testbins/elf/analysis/busybox.m68k
Instructions tested:
  - Address calculations: suba.l a6,a6 / movea.l sp,a0
  - Effective addresses: pea (sp) / pea (-0x7fffe5d0).l
  - Stack frame: link.w a6,0x0 / unlk a6
  - Arithmetic: subi.l #-0x7fea4ee7,d0 / asr.l #0x2,d0
```

**Sources:** [test/db/extras/asm_ghidra:516-575](), [test/db/extras/asm_ghidra:577-637](), [test/db/extras/asm_ghidra:639-698]()

## Test Execution and Validation

The assembly and analysis tests execute as part of the overall rz-ghidra test suite:

```mermaid
graph TD
    subgraph "CI/CD Execution"
        GitHubCI["GitHub Actions<br/>Linux, Windows"]
        TravisCI["Travis CI<br/>Multi-arch Linux"]
    end
    
    subgraph "Test Runner"
        MakeTest["make test or<br/>meson test"]
        ParseTests["Parse test files<br/>NAME, FILE, CMDS, EXPECT"]
        LoadBinary["Load test binary<br/>from rizin-testbins"]
        ExecCmds["Execute CMDS<br/>in Rizin instance"]
        CaptureOut["Capture stdout"]
        Compare["Compare with<br/>EXPECT block"]
    end
    
    subgraph "Test Results"
        Pass["PASS<br/>Output matches"]
        Fail["FAIL<br/>Output differs"]
        Report["Test report<br/>Pass/fail counts"]
    end
    
    GitHubCI --> MakeTest
    TravisCI --> MakeTest
    MakeTest --> ParseTests
    ParseTests --> LoadBinary
    LoadBinary --> ExecCmds
    ExecCmds --> CaptureOut
    CaptureOut --> Compare
    Compare --> Pass
    Compare --> Fail
    Pass --> Report
    Fail --> Report
```

**Test Validation Process:**
1. Test runner parses test file structure (NAME, FILE, CMDS, EXPECT blocks)
2. For each test case:
   - Load specified binary from `rizin-testbins` repository
   - Execute command sequence in `CMDS` block
   - Capture all output produced by commands
   - Compare captured output with `EXPECT` block (exact string match)
3. Report pass/fail status for each test
4. Aggregate results across all test cases

**Sources:** [test/db/extras/asm_ghidra](), [test/db/extras/analysis_ghidra]()

## Integration with Continuous Integration

Both assembly and analysis tests run automatically on every commit through CI/CD pipelines to ensure cross-platform and cross-architecture correctness. See [Continuous Integration](#9.1) for details on the CI/CD setup.

**Validation Coverage:**
- **14+ processor architectures** across different endianness and bit widths
- **Multiple binary formats**: ELF, MZ, Mach-O, DOL, Z64
- **Instruction semantics**: Type classification, ESIL generation
- **Edge cases**: Invalid instructions, delay slots, conditional execution
- **Platform compatibility**: Linux, Windows, macOS builds

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.travis.yml](.travis.yml)

</details>



## Purpose and Scope

This document explains the continuous integration and development infrastructure for rz-ghidra. It covers the automated build, test, and deployment workflows that ensure code quality across multiple platforms and architectures. The CI/CD system validates every pull request and commit to the `dev` and `stable` branches, running comprehensive builds and tests on Linux, Windows, and various CPU architectures.

For information about the test suite structure and test cases themselves, see [Testing Infrastructure](#8). For build system configuration and compilation options, see [Build and Installation](#7).

---

## CI/CD System Overview

The rz-ghidra project uses two complementary continuous integration platforms to provide comprehensive platform and architecture coverage:

| CI Platform | Primary Use | Architectures Covered | Operating Systems |
|-------------|-------------|----------------------|-------------------|
| **GitHub Actions** | Main CI, Docker builds, Windows | x86_64 | Linux (Docker), Windows |
| **Travis CI** | Multi-architecture validation | x86_64, ARM64, S390X, PPC64LE | Linux (Ubuntu Jammy) |

Both CI systems perform:
- Full source checkout with submodule initialization
- Rizin dependency installation and build
- rz-ghidra compilation with various configurations
- Test suite execution

**CI/CD Workflow**

```mermaid
flowchart TB
    Trigger["Push or Pull Request<br/>(dev/stable branches)"]
    
    subgraph "GitHub Actions Workflow"
        GH_Matrix["Build Matrix:<br/>- Bullseye/default<br/>- Arch/GENERATE_PARSERS"]
        GH_Docker["Docker Build<br/>Dockerfile.bullseye<br/>Dockerfile.arch"]
        GH_Script["scripts/ci-script<br/>(with matrix args)"]
        GH_Test["Run Test Suite"]
    end
    
    subgraph "Travis CI Workflow"
        TR_Matrix["Architecture Matrix:<br/>x86_64, ARM64,<br/>S390X, PPC64LE"]
        TR_Rizin["Build Rizin<br/>from source (Meson)"]
        TR_Build["CMake Build<br/>BUILD_SLEIGH_PLUGIN=ON"]
        TR_Test["Run Test Suite"]
    end
    
    subgraph "Windows Build (GitHub)"
        WIN_Setup["Setup MSVC<br/>Install Meson/Ninja"]
        WIN_Rizin["Build Rizin"]
        WIN_RzGhidra["Build rz-ghidra<br/>CMake + Ninja"]
        WIN_Install["Install Artifacts"]
    end
    
    Trigger --> GH_Matrix
    Trigger --> TR_Matrix
    Trigger --> WIN_Setup
    
    GH_Matrix --> GH_Docker
    GH_Docker --> GH_Script
    GH_Script --> GH_Test
    
    TR_Matrix --> TR_Rizin
    TR_Rizin --> TR_Build
    TR_Build --> TR_Test
    
    WIN_Setup --> WIN_Rizin
    WIN_Rizin --> WIN_RzGhidra
    WIN_RzGhidra --> WIN_Install
    
    GH_Test --> Success["CI Success"]
    TR_Test --> Success
    WIN_Install --> Success
    
    Success --> Report["Status Report<br/>to GitHub"]
```

**Sources:** [.github/workflows/ci.yml:1-87](), [.travis.yml:1-64]()

---

## GitHub Actions Workflow

The GitHub Actions configuration in [.github/workflows/ci.yml]() defines the primary CI workflow, executing on every push and pull request to the `dev` and `stable` branches.

### Workflow Configuration

**Environment Variables:**

```yaml
ARTIFACT_NAME: rz-ghidra-git
RIZIN_INSTALL_PREFIX: ${{ github.workspace }}/rizin-prefix
CUTTER_INSTALL_PATH: ${{ github.workspace }}/cutter
RIZIN_PLUGIN_PATH: /rizin/lib/plugins
CUTTER_PLUGIN_PATH: /cutter/plugins/native
```

These variables establish consistent paths across all jobs for dependency installation and plugin deployment [.github/workflows/ci.yml:10-14]().

### Build Matrix Strategy

The workflow uses a matrix strategy to test multiple configurations:

| Configuration | Docker Image | CMake Arguments | Purpose |
|---------------|--------------|-----------------|---------|
| **Bullseye/default** | `bullseye` | (none) | Standard Debian build with default options |
| **Arch/GENERATE_PARSERS** | `arch` | `-DGENERATE_PARSERS=ON`<br/>`-DBUILD_DECOMPILE_EXECUTABLE=ON`<br/>`-DBUILD_DECOMPILE_CLI_EXECUTABLE=ON` | Validates parser generation and builds optional executables |

**Sources:** [.github/workflows/ci.yml:18-27]()

### Docker-Based Linux Builds

The Linux builds execute inside Docker containers to ensure reproducible build environments. Each job performs:

1. **Repository checkout with submodules** [.github/workflows/ci.yml:31-35]()
2. **Docker image build** using architecture-specific Dockerfiles [.github/workflows/ci.yml:36-37]()
3. **Build and test execution** via the `scripts/ci-script` wrapper [.github/workflows/ci.yml:38-39]()

**Docker Build Process:**

```mermaid
flowchart LR
    Checkout["git checkout<br/>git submodule init/update"]
    BuildImg["docker build<br/>-f Dockerfile.$matrix.image"]
    RunBuild["docker run<br/>/build mounted"]
    CIScript["scripts/ci-script<br/>$matrix.args"]
    Tests["make test"]
    
    Checkout --> BuildImg
    BuildImg --> RunBuild
    RunBuild --> CIScript
    CIScript --> Tests
```

**Sources:** [.github/workflows/ci.yml:30-39]()

### Windows Build Configuration

The Windows build job differs significantly from Linux, as it doesn't use Docker. Instead, it:

1. **Sets up the MSVC toolchain** using `ilammy/msvc-dev-cmd@v1` with x64 architecture [.github/workflows/ci.yml:48-50]()
2. **Installs Python dependencies** (pip, meson, ninja, PyYAML) [.github/workflows/ci.yml:51-54]()
3. **Builds Rizin from source** using Meson and Ninja [.github/workflows/ci.yml:55-71]()
4. **Builds rz-ghidra** using CMake and Ninja with specific configurations [.github/workflows/ci.yml:72-86]()

**Windows Build Configuration:**

```cmake
cmake .. -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$RIZIN_INSTALL_PREFIX;..." \
  -DCMAKE_INSTALL_PREFIX=$ARTIFACT_PATH \
  -DBUILD_CUTTER_PLUGIN=OFF \
  -DBUILD_SLEIGH_PLUGIN=OFF \
  -DRIZIN_INSTALL_PLUGDIR=$RIZIN_PLUGIN_PATH
```

Note that both the Cutter plugin and Sleigh plugin are disabled on Windows [.github/workflows/ci.yml:83]().

**Sources:** [.github/workflows/ci.yml:40-86]()

---

## Travis CI Configuration

Travis CI provides multi-architecture Linux testing on platforms not easily available in GitHub Actions. The configuration in [.travis.yml]() focuses on validating rz-ghidra across diverse CPU architectures.

### Architecture Matrix

The build matrix includes four architectures:

| Architecture | Travis Arch | Distribution | Purpose |
|--------------|-------------|--------------|---------|
| **X86_64** | (default) | Ubuntu Jammy | Standard Intel/AMD 64-bit |
| **S390X** | `s390x` | Ubuntu Jammy | IBM System z (mainframe) |
| **PPC64** | `ppc64le` | Ubuntu Jammy | PowerPC 64-bit Little Endian |
| **ARM64** | `arm64` | Ubuntu Jammy | ARM 64-bit (AArch64) |

**Sources:** [.travis.yml:10-25]()

### Travis Build Pipeline

**Dependency Installation:**

Travis installs system packages via APT and Python packages via pip:

```yaml
addons:
  apt:
    packages:
      - python3-pip
      - python3-setuptools
      - ninja-build
      - qtbase5-dev
      - libgl1-mesa-dev
```

**Sources:** [.travis.yml:27-34]()

**Build Steps:**

```mermaid
flowchart TD
    InstallMeson["pip3 install meson"]
    CloneRizin["git clone rizin"]
    BuildRizin["meson setup build<br/>ninja<br/>ninja install"]
    CMakeConfig["cmake<br/>-DBUILD_SLEIGH_PLUGIN=ON<br/>-DBUILD_CUTTER_PLUGIN=OFF"]
    Make["make -j4<br/>make install"]
    SetupEnv["export LD_LIBRARY_PATH<br/>export PATH<br/>export RZ_LIBR_PLUGINS"]
    RunTests["cd test<br/>make"]
    
    InstallMeson --> CloneRizin
    CloneRizin --> BuildRizin
    BuildRizin --> CMakeConfig
    CMakeConfig --> Make
    Make --> SetupEnv
    SetupEnv --> RunTests
```

**Sources:** [.travis.yml:39-63]()

### Key Configuration Differences

Travis CI builds differ from GitHub Actions in several ways:

| Aspect | Travis CI | GitHub Actions |
|--------|-----------|----------------|
| Sleigh Plugin | `BUILD_SLEIGH_PLUGIN=ON` | (varies by matrix) |
| Cutter Plugin | `BUILD_CUTTER_PLUGIN=OFF` | `OFF` on Windows, varies on Linux |
| Rizin Source | Clones from GitHub | Depends on Docker image |
| Build Tool | Make (Unix Makefiles) | Ninja (all platforms) |
| Primary Focus | Multi-architecture validation | Docker reproducibility + Windows |

**Sources:** [.travis.yml:48-58](), [.github/workflows/ci.yml:83]()

---

## Docker Build Environments

While the Dockerfiles themselves aren't included in the provided files, the CI configuration references them and provides insight into their structure.

### Docker Image Types

The GitHub Actions workflow references two Docker images:

**Dockerfile.bullseye:**
- Based on Debian Bullseye (stable)
- Used for default build configuration testing
- Likely includes pre-installed Rizin and build dependencies

**Dockerfile.arch:**
- Based on Arch Linux (rolling release)
- Used for testing parser generation and optional executables
- Validates compatibility with bleeding-edge toolchains

**Sources:** [.github/workflows/ci.yml:22-27]()

### Docker Execution Pattern

The Docker execution follows a consistent pattern:

```bash
cd scripts && docker build -t rz-ghidra . -f Dockerfile.${{ matrix.image }}
docker run --rm -v "`pwd`:/build" -t rz-ghidra /bin/bash -c "cd /build && scripts/ci-script ${{ matrix.args }}"
```

This approach:
1. Builds the Docker image in the `scripts/` directory
2. Mounts the current working directory (repository root) to `/build` inside the container
3. Executes `scripts/ci-script` with matrix-specific arguments
4. Automatically removes the container after execution (`--rm`)

**Sources:** [.github/workflows/ci.yml:36-39]()

### CI Script Abstraction

The `scripts/ci-script` wrapper abstracts the build and test process, accepting CMake arguments as parameters. This allows the same Docker images to test different build configurations through command-line arguments:

```bash
scripts/ci-script                              # Default configuration
scripts/ci-script -DGENERATE_PARSERS=ON ...    # Parser generation configuration
```

**Sources:** [.github/workflows/ci.yml:39]()

---

## CI/CD Coverage Matrix

The combined GitHub Actions and Travis CI infrastructure provides comprehensive coverage:

**Platform and Architecture Coverage:**

```mermaid
graph TB
    subgraph "Operating Systems"
        Linux["Linux"]
        Windows["Windows"]
    end
    
    subgraph "Linux Distributions"
        Bullseye["Debian Bullseye"]
        Arch["Arch Linux"]
        Jammy["Ubuntu Jammy"]
    end
    
    subgraph "CPU Architectures"
        X86["x86_64"]
        ARM["ARM64/AArch64"]
        S390["S390X"]
        PPC["PPC64LE"]
    end
    
    subgraph "Build Configurations"
        Default["Default Build"]
        Parser["GENERATE_PARSERS=ON"]
        Executables["BUILD_*_EXECUTABLE=ON"]
        SleighPlugin["BUILD_SLEIGH_PLUGIN=ON"]
    end
    
    subgraph "CI Systems"
        GHA["GitHub Actions"]
        Travis["Travis CI"]
    end
    
    GHA --> Linux
    GHA --> Windows
    Travis --> Linux
    
    Linux --> Bullseye
    Linux --> Arch
    Linux --> Jammy
    
    Windows --> X86
    Bullseye --> X86
    Arch --> X86
    Jammy --> X86
    Jammy --> ARM
    Jammy --> S390
    Jammy --> PPC
    
    GHA --> Default
    GHA --> Parser
    GHA --> Executables
    Travis --> SleighPlugin
```

**Build Configuration Matrix:**

| Platform | OS/Dist | Arch | Sleigh Plugin | Cutter Plugin | Parser Gen | Executables |
|----------|---------|------|---------------|---------------|------------|-------------|
| GitHub Actions | Debian Bullseye | x86_64 | (default) | (default) | No | No |
| GitHub Actions | Arch Linux | x86_64 | (default) | (default) | **Yes** | **Yes** |
| GitHub Actions | Windows | x86_64 | **Off** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | x86_64 | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | ARM64 | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | S390X | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | PPC64LE | **On** | **Off** | No | No |

**Sources:** [.github/workflows/ci.yml:18-87](), [.travis.yml:10-64]()

---

## Dependency Management in CI

Both CI systems must build or install Rizin before building rz-ghidra. The approaches differ:

### GitHub Actions: Docker Pre-Built

The Docker images likely contain pre-built Rizin installations, making builds faster. The Windows job explicitly builds Rizin from source during CI [.github/workflows/ci.yml:55-71]().

### Travis CI: Build from Source

Travis CI always clones and builds Rizin from source:

```yaml
install:
  - pip3 install meson
  - git clone --depth 1 https://github.com/rizinorg/rizin
  - cd rizin && mkdir build && cd build
  - meson --prefix="$INSTALL_PREFIX" ..
  - ninja
  - ninja install
```

This ensures Travis tests against the latest Rizin development version, catching integration issues early.

**Sources:** [.travis.yml:39-46]()

### Runtime Library Configuration

Travis CI explicitly configures runtime library paths after installation:

```bash
export LD_LIBRARY_PATH="$INSTALL_PREFIX/lib:$INSTALL_PREFIX/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"
export PATH="$INSTALL_PREFIX/bin:$PATH"
export RZ_LIBR_PLUGINS="$INSTALL_PREFIX/share/rizin/plugins"
```

This ensures the test suite finds both Rizin libraries and installed plugins [.travis.yml:59-61]().

**Sources:** [.travis.yml:59-61]()

---

## Test Execution Integration

Both CI systems integrate with the test suite documented in [Testing Infrastructure](#8). The test execution patterns differ slightly:

**GitHub Actions:**
- Tests run inside `scripts/ci-script` (implementation not shown in provided files)
- Executed within Docker containers with mounted source directory

**Travis CI:**
- Tests run via `make` in the `test/` directory [.travis.yml:62-63]()
- Direct execution on the Travis CI runner (no containerization)

The test suite itself contains:
- 370+ decompilation tests ([Decompilation Tests](#8.2))
- Multi-architecture disassembly and analysis tests ([Assembly and Analysis Tests](#8.3))

**Sources:** [.travis.yml:62-63](), [.github/workflows/ci.yml:39]()

---

## Branch Strategy

Both CI systems are configured to run only on specific branches:

- **`dev`**: Development branch for active work
- **`stable`**: Stable release branch

This selective execution prevents unnecessary CI runs on feature branches while ensuring all code merged to main branches is validated.

**Sources:** [.github/workflows/ci.yml:3-7](), [.travis.yml:3-6]()

---

## CI/CD Best Practices Implemented

The rz-ghidra CI/CD infrastructure demonstrates several best practices:

1. **Multi-platform validation**: Covers Linux, Windows, x86_64, ARM64, S390X, and PPC64LE
2. **Matrix testing**: Tests multiple build configurations (default, parser generation, executables)
3. **Reproducible builds**: Docker-based builds ensure consistent environments
4. **Dependency isolation**: Each job uses isolated installation prefixes
5. **Comprehensive testing**: Runs full test suite on every platform
6. **Fast feedback**: Uses `fail-fast: false` to see all failures, not just the first [.github/workflows/ci.yml:19]()
7. **Submodule management**: Properly initializes Git submodules before build [.github/workflows/ci.yml:32-35]()
8. **Artifact naming**: Consistent artifact naming scheme (`rz-ghidra-git`) [.github/workflows/ci.yml:10]()

**Sources:** [.github/workflows/ci.yml:1-87](), [.travis.yml:1-64]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.travis.yml](.travis.yml)

</details>



## Purpose and Scope

This document describes the continuous integration (CI) infrastructure for rz-ghidra, including GitHub Actions and Travis CI configurations. It covers automated build processes, testing workflows, platform support matrices, and the Docker-based build environments used for validation. For information about the test framework and test cases themselves, see [Test Framework](#8.1). For Docker build environment details, see [Docker Build Environment](#9.2).

## CI System Overview

The rz-ghidra project uses two complementary CI systems to ensure comprehensive platform coverage:

- **GitHub Actions**: Provides Docker-based Linux builds (Debian Bullseye, Arch Linux) and native Windows builds with MSVC
- **Travis CI**: Provides multi-architecture Linux builds (x86_64, ARM64, S390X, PPC64) for broad hardware compatibility

Both systems build against the latest Rizin from source and execute the test suite to validate functionality across platforms.

### CI Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to dev/stable<br/>branches"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions"
        GAWorkflow["ci.yml Workflow"]
        
        subgraph "Linux Jobs (Docker)"
            Bullseye["Debian Bullseye<br/>Default Build"]
            Arch["Arch Linux<br/>GENERATE_PARSERS=ON<br/>Optional Executables"]
        end
        
        subgraph "Windows Job"
            WinMSVC["Windows + MSVC<br/>Native Build"]
        end
    end
    
    subgraph "Travis CI"
        TravisConfig[".travis.yml Configuration"]
        
        subgraph "Architecture Matrix"
            X86["X86_64<br/>Ubuntu Jammy"]
            ARM["ARM64<br/>Ubuntu Jammy"]
            S390["S390X<br/>Ubuntu Jammy"]
            PPC["PPC64LE<br/>Ubuntu Jammy"]
        end
    end
    
    subgraph "Build Process"
        CloneRizin["Clone Rizin"]
        BuildRizin["Build Rizin<br/>meson + ninja"]
        BuildPlugin["Build rz-ghidra<br/>cmake"]
        RunTests["Run Test Suite"]
    end
    
    subgraph "Artifacts"
        LinuxPlugins["Linux Plugin Libraries<br/>core_ghidra.so<br/>asm_ghidra.so<br/>analysis_ghidra.so"]
        WinPlugins["Windows Plugin DLLs"]
    end
    
    Push --> GAWorkflow
    PR --> GAWorkflow
    Push --> TravisConfig
    PR --> TravisConfig
    
    GAWorkflow --> Bullseye
    GAWorkflow --> Arch
    GAWorkflow --> WinMSVC
    
    TravisConfig --> X86
    TravisConfig --> ARM
    TravisConfig --> S390
    TravisConfig --> PPC
    
    Bullseye --> CloneRizin
    Arch --> CloneRizin
    WinMSVC --> CloneRizin
    X86 --> CloneRizin
    ARM --> CloneRizin
    S390 --> CloneRizin
    PPC --> CloneRizin
    
    CloneRizin --> BuildRizin
    BuildRizin --> BuildPlugin
    BuildPlugin --> RunTests
    
    BuildPlugin --> LinuxPlugins
    BuildPlugin --> WinPlugins
    
    RunTests -.validates.-> LinuxPlugins
    RunTests -.validates.-> WinPlugins
```

**Sources:** [.github/workflows/ci.yml:1-87](), [.travis.yml:1-64]()

## GitHub Actions Workflow

The GitHub Actions workflow is defined in `.github/workflows/ci.yml` and provides Docker-based Linux builds plus native Windows builds.

### Trigger Configuration

The workflow triggers on:
- Push events to `dev` and `stable` branches [.github/workflows/ci.yml:2-6]()
- All pull requests [.github/workflows/ci.yml:7]()

### Environment Variables

Global environment variables configure installation paths and artifact naming [.github/workflows/ci.yml:9-14]():

| Variable | Value | Purpose |
|----------|-------|---------|
| `ARTIFACT_NAME` | `rz-ghidra-git` | Name for build artifacts |
| `RIZIN_INSTALL_PREFIX` | `${{ github.workspace }}/rizin-prefix` | Rizin installation directory |
| `CUTTER_INSTALL_PATH` | `${{ github.workspace }}/cutter` | Cutter installation directory |
| `RIZIN_PLUGIN_PATH` | `/rizin/lib/plugins` | Plugin installation path (Docker) |
| `CUTTER_PLUGIN_PATH` | `/cutter/plugins/native` | Cutter plugin path (Docker) |

### Linux Build Matrix

The Linux build job uses a matrix strategy to test multiple distributions with different configurations [.github/workflows/ci.yml:18-27]():

```mermaid
graph LR
    subgraph "Build Matrix"
        Matrix["strategy:<br/>fail-fast: false"]
        
        Bullseye["Debian Bullseye<br/>Docker Image: bullseye<br/>Args: (default)"]
        Arch["Arch Linux<br/>Docker Image: arch<br/>Args: -DGENERATE_PARSERS=ON<br/>-DBUILD_DECOMPILE_EXECUTABLE=ON<br/>-DBUILD_DECOMPILE_CLI_EXECUTABLE=ON"]
    end
    
    Matrix --> Bullseye
    Matrix --> Arch
    
    Bullseye --> DockerBuild["docker build -f Dockerfile.bullseye"]
    Arch --> DockerBuild2["docker build -f Dockerfile.arch"]
    
    DockerBuild --> Execute["docker run scripts/ci-script"]
    DockerBuild2 --> Execute2["docker run scripts/ci-script -DGENERATE_PARSERS=ON ..."]
```

**Sources:** [.github/workflows/ci.yml:18-39]()

#### Build Steps

The Linux build job executes the following steps [.github/workflows/ci.yml:30-39]():

1. **Checkout Repository**: Uses `actions/checkout@v3` to clone the repository
2. **Initialize Submodules**: Initializes and updates git submodules (Ghidra components)
   ```bash
   git submodule init
   git submodule update
   ```
3. **Build Docker Image**: Builds Docker image from `scripts/Dockerfile.${{ matrix.image }}`
   ```bash
   cd scripts && docker build -t rz-ghidra . -f Dockerfile.${{ matrix.image }}
   ```
4. **Build and Test**: Runs `scripts/ci-script` inside Docker container with matrix-specific arguments
   ```bash
   docker run --rm -v "`pwd`:/build" -t rz-ghidra /bin/bash -c "cd /build && scripts/ci-script ${{ matrix.args }}"
   ```

### Windows Build Configuration

The Windows job builds natively using MSVC toolchain [.github/workflows/ci.yml:40-86]():

```mermaid
graph TD
    WinStart["Windows Build Job<br/>runs-on: windows-latest"]
    
    Checkout["actions/checkout@v3<br/>submodules: recursive"]
    SetupPython["actions/setup-python@v4"]
    SetupMSVC["ilammy/msvc-dev-cmd@v1<br/>arch: x64"]
    
    InstallDeps["Install Dependencies<br/>pip install meson ninja PyYAML"]
    
    CloneRizin["Clone Rizin Repository<br/>github.com/rizinorg/rizin"]
    ExtractVersion["Extract Rizin Version<br/>python sys/version.py"]
    
    BuildRizin["Build Rizin<br/>meson --buildtype=release<br/>ninja -C build<br/>ninja -C build install"]
    
    BuildGhidra["Build rz-ghidra<br/>cmake .. -G Ninja<br/>-DCMAKE_BUILD_TYPE=Release<br/>-DBUILD_CUTTER_PLUGIN=OFF<br/>-DBUILD_SLEIGH_PLUGIN=OFF<br/>cmake --build . --config Release"]
    
    WinStart --> Checkout
    Checkout --> SetupPython
    SetupPython --> SetupMSVC
    SetupMSVC --> InstallDeps
    InstallDeps --> CloneRizin
    CloneRizin --> ExtractVersion
    ExtractVersion --> BuildRizin
    BuildRizin --> BuildGhidra
```

**Sources:** [.github/workflows/ci.yml:40-86]()

#### Windows Build Steps

1. **Setup Environment** [.github/workflows/ci.yml:43-54]():
   - Checkout with recursive submodules
   - Setup Python environment
   - Initialize MSVC development environment for x64
   - Install meson, ninja, and PyYAML via pip

2. **Build Rizin** [.github/workflows/ci.yml:55-71]():
   - Clone rizin repository
   - Extract version information
   - Build with meson using release configuration
   - Install to `RIZIN_INSTALL_PREFIX`

3. **Build rz-ghidra** [.github/workflows/ci.yml:72-85]():
   - Configure CMake with Ninja generator
   - Set build type to Release
   - Disable optional plugins: `BUILD_CUTTER_PLUGIN=OFF`, `BUILD_SLEIGH_PLUGIN=OFF`
   - Set custom plugin directory: `RIZIN_INSTALL_PLUGDIR=/rizin/lib/plugins`
   - Build and install to artifact path

### Key GitHub Actions Configuration Differences

| Configuration | Bullseye | Arch | Windows |
|--------------|----------|------|---------|
| Build System | CMake (Docker) | CMake (Docker) | CMake (Native) |
| Parser Generation | OFF (default) | ON (`GENERATE_PARSERS=ON`) | OFF (default) |
| Decompile Executable | OFF (default) | ON (`BUILD_DECOMPILE_EXECUTABLE=ON`) | Not specified |
| Decompile CLI Executable | OFF (default) | ON (`BUILD_DECOMPILE_CLI_EXECUTABLE=ON`) | Not specified |
| Cutter Plugin | Not specified | Not specified | OFF (explicit) |
| Sleigh Plugin | Not specified | Not specified | OFF (explicit) |

**Sources:** [.github/workflows/ci.yml:22-27](), [.github/workflows/ci.yml:83]()

## Travis CI Configuration

Travis CI provides multi-architecture Linux builds to ensure compatibility across diverse hardware platforms.

### Architecture Build Matrix

Travis CI tests on four architectures using Ubuntu Jammy (22.04) [.travis.yml:8-25]():

```mermaid
graph TB
    subgraph "Travis CI Matrix"
        Travis["Travis CI<br/>Language: cpp<br/>fast_finish: true"]
        
        X86["X86_64 Build<br/>os: linux<br/>dist: jammy<br/>arch: (default)"]
        S390["S390X Build<br/>os: linux<br/>dist: jammy<br/>arch: s390x"]
        PPC["PPC64LE Build<br/>os: linux<br/>dist: jammy<br/>arch: ppc64le"]
        ARM["ARM64 Build<br/>os: linux<br/>dist: jammy<br/>arch: arm64"]
    end
    
    Travis --> X86
    Travis --> S390
    Travis --> PPC
    Travis --> ARM
    
    subgraph "Build Process"
        Install["Install Phase<br/>Build Rizin from source"]
        Script["Script Phase<br/>Build rz-ghidra + Run Tests"]
    end
    
    X86 --> Install
    S390 --> Install
    PPC --> Install
    ARM --> Install
    
    Install --> Script
```

**Sources:** [.travis.yml:8-25]()

### Dependencies and Environment

System packages are installed via apt [.travis.yml:27-34]():
- `python3-pip`
- `python3-setuptools`
- `ninja-build`
- `qtbase5-dev`
- `libgl1-mesa-dev`

Environment variable [.travis.yml:36-37]():
- `INSTALL_PREFIX=$TRAVIS_BUILD_DIR/rizin-prefix`

### Build Pipeline

```mermaid
graph TD
    subgraph "Install Phase"
        PipMeson["pip3 install meson"]
        CloneRizin["git clone --depth 1<br/>github.com/rizinorg/rizin"]
        MkdirBuild["mkdir build && cd build"]
        MesonCfg["meson --prefix=$INSTALL_PREFIX .."]
        NinjaBuild["ninja"]
        NinjaInstall["ninja install"]
    end
    
    subgraph "Script Phase"
        MkdirBuild2["mkdir build && cd build"]
        CMakeCfg["cmake -DCMAKE_BUILD_TYPE=Release<br/>-DCMAKE_PREFIX_PATH=$INSTALL_PREFIX<br/>-DBUILD_CUTTER_PLUGIN=OFF<br/>-DBUILD_SLEIGH_PLUGIN=ON"]
        Make["make -j4"]
        MakeInstall["make install"]
        SetupEnv["export LD_LIBRARY_PATH<br/>export PATH<br/>export RZ_LIBR_PLUGINS"]
        RunTests["cd ../test && make"]
    end
    
    PipMeson --> CloneRizin
    CloneRizin --> MkdirBuild
    MkdirBuild --> MesonCfg
    MesonCfg --> NinjaBuild
    NinjaBuild --> NinjaInstall
    
    NinjaInstall --> MkdirBuild2
    MkdirBuild2 --> CMakeCfg
    CMakeCfg --> Make
    Make --> MakeInstall
    MakeInstall --> SetupEnv
    SetupEnv --> RunTests
```

**Sources:** [.travis.yml:39-64]()

#### Install Phase

The install phase builds Rizin from source [.travis.yml:39-46]():

1. Install meson build system via pip3
2. Clone rizin repository (shallow clone with `--depth 1`)
3. Create build directory
4. Configure with meson: `meson --prefix="$INSTALL_PREFIX" ..`
5. Build with ninja
6. Install to `$INSTALL_PREFIX`

#### Script Phase

The script phase builds rz-ghidra and runs tests [.travis.yml:48-64]():

1. **CMake Configuration** [.travis.yml:49-56]():
   ```bash
   cmake \
     -DCMAKE_BUILD_TYPE=Release \
     -DCMAKE_PREFIX_PATH="$TRAVIS_BUILD_DIR/rizin-prefix" \
     -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX" \
     -DBUILD_CUTTER_PLUGIN=OFF \
     -DBUILD_SLEIGH_PLUGIN=ON \
     ..
   ```

2. **Build and Install** [.travis.yml:57-58]():
   ```bash
   make -j4
   make install
   ```

3. **Environment Setup** [.travis.yml:59-61]():
   ```bash
   export LD_LIBRARY_PATH="$INSTALL_PREFIX/lib:$INSTALL_PREFIX/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"
   export PATH="$INSTALL_PREFIX/bin:$PATH"
   export RZ_LIBR_PLUGINS="$INSTALL_PREFIX/share/rizin/plugins"
   ```

4. **Test Execution** [.travis.yml:62-63]():
   ```bash
   cd ../test
   make
   ```

### Travis CI Configuration Details

| Configuration Option | Value | Rationale |
|---------------------|-------|-----------|
| `BUILD_CUTTER_PLUGIN` | `OFF` | Cutter not needed for headless CI |
| `BUILD_SLEIGH_PLUGIN` | `ON` | Tests Sleigh assembly/analysis plugins |
| Fast Finish | `true` | Fails early on first error |
| Rizin Clone Depth | `1` | Shallow clone for faster builds |
| Parallel Jobs | `4` | `make -j4` for faster compilation |

**Sources:** [.travis.yml:9](), [.travis.yml:41](), [.travis.yml:54-55](), [.travis.yml:57]()

## Platform Coverage Comparison

The two CI systems provide complementary coverage:

### Coverage Matrix

| Platform | GitHub Actions | Travis CI |
|----------|---------------|-----------|
| **Linux x86_64** | ✓ (Debian Bullseye, Arch) | ✓ (Ubuntu Jammy) |
| **Linux ARM64** | ✗ | ✓ (Ubuntu Jammy) |
| **Linux S390X** | ✗ | ✓ (Ubuntu Jammy) |
| **Linux PPC64LE** | ✗ | ✓ (Ubuntu Jammy) |
| **Windows MSVC** | ✓ (Native) | ✗ |

### Build Configuration Differences

| Feature | GitHub Actions | Travis CI |
|---------|---------------|-----------|
| **Parser Generation** | Tested on Arch (`GENERATE_PARSERS=ON`) | Not tested (default OFF) |
| **Sleigh Plugins** | Disabled on Windows, default elsewhere | Explicitly enabled |
| **Test Execution** | Via `scripts/ci-script` in Docker | Via `make` in test/ directory |
| **Rizin Build** | From source (cloned per build) | From source (cloned per build) |
| **Build Tool** | CMake + Ninja (Windows), CMake in Docker (Linux) | CMake + make |

**Sources:** [.github/workflows/ci.yml:27](), [.github/workflows/ci.yml:83](), [.travis.yml:54-55]()

## Branch Protection

Both CI systems target specific branches for automated validation [.github/workflows/ci.yml:4-6](), [.travis.yml:3-6]():

- **`dev`**: Development branch for active development
- **`stable`**: Stable release branch for production-ready code

This ensures that changes to protected branches are validated across all supported platforms before merge.

## Build Artifacts and Installation

### Linux Plugin Output

Linux builds produce shared libraries installed to the Rizin plugin directory:
- `core_ghidra.so`: Core decompilation plugin
- `asm_ghidra.so`: Sleigh disassembly plugin (when `BUILD_SLEIGH_PLUGIN=ON`)
- `analysis_ghidra.so`: Sleigh analysis plugin (when `BUILD_SLEIGH_PLUGIN=ON`)

### Windows Plugin Output

Windows builds produce DLL files:
- `core_ghidra.dll`: Core decompilation plugin

The Sleigh plugins are explicitly disabled on Windows builds [.github/workflows/ci.yml:83]().

### Installation Paths

| Environment | Plugin Path | Configuration |
|-------------|------------|---------------|
| GitHub Actions (Docker) | `/rizin/lib/plugins` | `RIZIN_PLUGIN_PATH` env var |
| GitHub Actions (Windows) | `/rizin/lib/plugins` | `RIZIN_INSTALL_PLUGDIR` CMake option |
| Travis CI | `$INSTALL_PREFIX/share/rizin/plugins` | `RZ_LIBR_PLUGINS` env var |

**Sources:** [.github/workflows/ci.yml:13-14](), [.github/workflows/ci.yml:83](), [.travis.yml:61]()

---

# Page: Docker Build Environment

# Docker Build Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Dockerfile.arch](scripts/Dockerfile.arch)
- [scripts/ci-script](scripts/ci-script)

</details>



## Purpose and Scope

This document describes the Docker-based build environments used for rz-ghidra development and continuous integration. Docker containers provide consistent, reproducible build environments across different host platforms, ensuring that all dependencies (Rizin, Cutter, Ghidra libraries) are properly configured. These environments are used both in CI/CD pipelines (see [Continuous Integration](#9.1)) and for local development.

The Docker setup handles the complete build chain from base OS packages through Rizin and Cutter installation to final rz-ghidra plugin compilation and testing.

---

## Docker Image Configuration

### Available Dockerfiles

The repository currently provides one Docker image configuration:

| Dockerfile | Base Image | Purpose | Qt Version | Cutter Support |
|------------|------------|---------|------------|----------------|
| `scripts/Dockerfile.arch` | `archlinux:latest` | Full build environment with Rizin and Cutter | Qt 6 | Yes |

The Arch Linux image serves as the primary development and CI environment due to its rolling-release model, which provides up-to-date dependencies and tooling.

**Sources:** [scripts/Dockerfile.arch:1-23]()

---

## Docker Image Architecture

The following diagram shows the layered structure of the Arch Linux Docker image and the software installed at each stage:

```mermaid
graph TB
    Base["archlinux:latest<br/>Base Image"]
    
    Packages["System Packages<br/>pacman -Syu"]
    BuildTools["Build Tools Layer<br/>git, gcc, make, cmake<br/>pkg-config, flex, bison<br/>meson, ninja"]
    QtDeps["Qt 6 Dependencies<br/>qt6-base, qt6-5compat<br/>qt6-svg, qt6-tools"]
    
    RizinClone["Clone Rizin<br/>git clone --depth 1<br/>rizinorg/rizin"]
    RizinBuild["Build Rizin<br/>meson build --prefix=/usr<br/>ninja -C build<br/>ninja -C build install"]
    
    CutterClone["Clone Cutter<br/>git clone --recurse-submodules<br/>rizinorg/cutter"]
    CutterBuild["Build Cutter<br/>cmake -Bbuild -GNinja<br/>CUTTER_USE_BUNDLED_RIZIN=OFF<br/>ninja -C build install"]
    
    Ready["Ready for rz-ghidra Build"]
    
    Base --> Packages
    Packages --> BuildTools
    BuildTools --> QtDeps
    
    QtDeps --> RizinClone
    RizinClone --> RizinBuild
    
    RizinBuild --> CutterClone
    CutterClone --> CutterBuild
    
    CutterBuild --> Ready
```

**Build Stage Details:**

### Stage 1: System Package Installation

[scripts/Dockerfile.arch:4-5]() installs the base system packages and updates the package database:

- **System update:** `pacman -Syu` ensures all packages are current
- **Build essentials:** `git`, `gcc`, `make`, `cmake`, `pkg-config`
- **Parser generators:** `flex`, `bison` (required for Ghidra library compilation)
- **Build systems:** `meson`, `ninja` (Rizin's build system)
- **Qt 6 framework:** `qt6-base`, `qt6-5compat`, `qt6-svg`, `qt6-tools` (Cutter dependencies)

### Stage 2: Rizin Installation

[scripts/Dockerfile.arch:7-12]() builds and installs Rizin from the latest main branch:

- Clones with `--depth 1` for faster checkout
- Uses Meson build system with `/usr` prefix
- Installs system-wide to make it available for Cutter and rz-ghidra builds

### Stage 3: Cutter Installation

[scripts/Dockerfile.arch:14-19]() builds and installs Cutter with Qt 6 support:

- Clones with `--recurse-submodules` for vendored dependencies
- Uses CMake with `CUTTER_USE_BUNDLED_RIZIN=OFF` to link against the system Rizin installation
- Installs to `/usr` prefix, making it available for the optional rz-ghidra Cutter plugin

**Sources:** [scripts/Dockerfile.arch:1-23]()

---

## Build Process Inside Docker

The following diagram shows how the CI script executes inside the Docker container to build and test rz-ghidra:

```mermaid
flowchart TD
    Start["Docker Container Started<br/>ci-script invoked"]
    
    CMakeConfig["CMake Configuration<br/>cmake -Bbuild -GNinja"]
    CutterPlugin["BUILD_CUTTER_PLUGIN=ON"]
    SleighPlugin["BUILD_SLEIGH_PLUGIN=ON"]
    InstallPrefix["CMAKE_INSTALL_PREFIX=$HOME/.local"]
    
    Build["Ninja Build<br/>ninja -C build"]
    
    GhidraLibs["Build Ghidra Libraries<br/>ghidra_base, ghidra_decompiler<br/>ghidra_sleigh, ghidra_libdecomp"]
    CompileSleigh["Compile Sleigh Specs<br/>sleighc *.slaspec -> *.sla"]
    BuildPlugins["Build rz-ghidra Plugins<br/>core_ghidra.so<br/>asm_ghidra.so<br/>analysis_ghidra.so<br/>rz_ghidra_cutter.so"]
    
    Install["Install Plugins<br/>ninja -C build install"]
    InstallDest["Install to ~/.local/lib/rizin/plugins/"]
    
    Test["Run Test Suite<br/>cd test && make"]
    TestDecomp["Decompilation Tests<br/>db/extras/ghidra"]
    TestAsm["Disassembly Tests<br/>db/extras/asm_ghidra"]
    TestAnalysis["Analysis Tests<br/>db/extras/analysis_ghidra"]
    
    Done["Build and Test Complete"]
    
    Start --> CMakeConfig
    CMakeConfig --> CutterPlugin
    CMakeConfig --> SleighPlugin
    CMakeConfig --> InstallPrefix
    
    CutterPlugin --> Build
    SleighPlugin --> Build
    InstallPrefix --> Build
    
    Build --> GhidraLibs
    Build --> CompileSleigh
    Build --> BuildPlugins
    
    GhidraLibs --> Install
    CompileSleigh --> Install
    BuildPlugins --> Install
    
    Install --> InstallDest
    InstallDest --> Test
    
    Test --> TestDecomp
    Test --> TestAsm
    Test --> TestAnalysis
    
    TestDecomp --> Done
    TestAsm --> Done
    TestAnalysis --> Done
```

### CI Script Configuration

The [scripts/ci-script:1-16]() orchestrates the build inside the Docker container:

**CMake Configuration ([scripts/ci-script:6-10]()):**
- **`BUILD_CUTTER_PLUGIN=ON`:** Enables compilation of the optional Cutter GUI plugin (`rz_ghidra_cutter.so`)
- **`BUILD_SLEIGH_PLUGIN=ON`:** Enables compilation of Sleigh-based disassembly and analysis plugins
- **`CMAKE_INSTALL_PREFIX=$HOME/.local`:** Installs to user directory for CI environments without root access
- **`-GNinja`:** Uses Ninja build system for fast parallel compilation

**Build and Installation ([scripts/ci-script:11-12]()):**
- `ninja -C build` compiles all components (Ghidra libraries, Sleigh specs, plugins)
- `ninja -C build install` installs plugins to `$HOME/.local/lib/rizin/plugins/`

**Test Execution ([scripts/ci-script:14-15]()):**
- Changes to `test/` directory and runs `make`
- Executes comprehensive test suites (see [Testing Infrastructure](#8))

**Sources:** [scripts/ci-script:1-16]()

---

## Usage Patterns

### In Continuous Integration

The Docker image is used in GitHub Actions and Travis CI workflows to provide consistent build environments across platforms:

```mermaid
graph LR
    GHA["GitHub Actions Workflow"]
    Docker["docker run<br/>archlinux image"]
    Mount["Mount rz-ghidra source<br/>as /workspace"]
    Script["Execute ci-script<br/>inside container"]
    Results["Build artifacts<br/>Test results"]
    
    GHA --> Docker
    Docker --> Mount
    Mount --> Script
    Script --> Results
```

**Typical CI usage:**
1. GitHub Actions workflow pulls or builds the Docker image
2. Source repository is mounted into the container
3. `ci-script` executes with appropriate CMake flags
4. Test results are collected and reported

**Sources:** [scripts/ci-script:1-16]()

### For Local Development

Developers can use the Docker image to ensure their build environment matches CI:

**Building the image:**
```bash
cd scripts
docker build -t rz-ghidra-arch -f Dockerfile.arch .
```

**Running an interactive build:**
```bash
docker run -it -v $(pwd):/workspace -w /workspace rz-ghidra-arch bash
# Inside container:
./scripts/ci-script
```

**One-shot build and test:**
```bash
docker run --rm -v $(pwd):/workspace -w /workspace rz-ghidra-arch ./scripts/ci-script
```

This ensures:
- Identical dependency versions as CI
- Consistent compiler and toolchain versions
- Reproducible build failures for debugging

**Sources:** [scripts/Dockerfile.arch:1-23](), [scripts/ci-script:1-16]()

---

## Dependency Management

The Docker image handles several critical dependency requirements:

| Dependency Category | Packages | Required For |
|---------------------|----------|--------------|
| Compiler toolchain | `gcc`, `make`, `cmake` | Compiling C++ code |
| Parser generators | `flex`, `bison` | Ghidra library parsers (see [Build System and Parser Generation](#6.2)) |
| Build systems | `meson`, `ninja` | Rizin and rz-ghidra builds |
| Qt 6 framework | `qt6-base`, `qt6-5compat`, `qt6-svg`, `qt6-tools` | Cutter GUI and Cutter plugin |
| Version control | `git` | Cloning repositories with submodules |
| Package config | `pkg-config` | Finding library dependencies |

The installation order is significant:
1. **Base build tools** must be installed first
2. **Rizin** must be built before Cutter (Cutter links against Rizin libraries)
3. **Cutter** must be installed before building the rz-ghidra Cutter plugin

**Sources:** [scripts/Dockerfile.arch:4-19]()

---

## Build Optimization

The Docker configuration includes several optimizations for CI/CD performance:

**Shallow clones:** [scripts/Dockerfile.arch:8]() and [scripts/Dockerfile.arch:15]() use `--depth 1` to reduce clone size and time:
- Rizin repository: `git clone --depth 1`
- Cutter repository: `git clone --recurse-submodules --depth 1`

**Parallel compilation:** Both Meson and CMake use Ninja as the backend, which automatically parallelizes compilation based on available CPU cores.

**Minimal installations:** Only essential Qt 6 components are installed (`qt6-base`, `qt6-5compat`, `qt6-svg`, `qt6-tools`), avoiding unnecessary packages like QtWebEngine or QtMultimedia.

**Layer caching:** Docker layer caching means that package installation, Rizin build, and Cutter build layers only rebuild when their respective commands change, significantly speeding up iterative builds.

**Sources:** [scripts/Dockerfile.arch:1-23]()

---

## Extension Points

The Docker environment can be extended for specific development needs:

**Adding additional architectures:** New Dockerfiles can be created based on other distributions (Debian, Ubuntu, Fedora) for testing platform-specific issues.

**Custom CMake flags:** The `ci-script` accepts additional arguments ([scripts/ci-script:10]()), allowing customization:
```bash
./scripts/ci-script -DCMAKE_BUILD_TYPE=Debug -DBUILD_CUTTER_PLUGIN=OFF
```

**Development tools:** Interactive sessions can install additional debugging tools (gdb, valgrind, heaptrack) on top of the base image for profiling and debugging.

**Sources:** [scripts/ci-script:6-10]()