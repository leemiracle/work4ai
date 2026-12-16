<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 1 Overview · fetched 2026-11-16 -->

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

