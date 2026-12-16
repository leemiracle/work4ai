<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 4 Architecture and Design · fetched 2026-11-16 -->

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of r2ghidra's architecture, design principles, and component organization. It explains how r2ghidra bridges radare2's analysis framework with Ghidra's native decompiler through a sophisticated translation layer.

For implementation details of specific components, see:
- System Architecture details: [System Architecture](#4.1)
- Decompilation workflow: [Decompilation Pipeline](#4.2)
- radare2 integration mechanics: [Plugin Integration](#4.3)
- Processor specification system: [Sleigh Processor Support](#4.4)
- Individual component documentation: [Core Components](#5)

## Three-Tier Architecture

r2ghidra implements a three-tier architecture that separates concerns between radare2's plugin interfaces, translation logic, and Ghidra's native components.

### Architectural Layers

```mermaid
graph TB
    subgraph "Tier 1: radare2 Plugin Interface"
        CorePlugin["core_ghidra_plugin.c<br/>RCorePlugin registration"]
        AnalPlugin["anal_ghidra_plugin.c<br/>RAnalPlugin registration"]
    end
    
    subgraph "Tier 2: Bridge and Translation Layer"
        CoreImpl["core_ghidra.cpp<br/>Command dispatcher<br/>DecompileCmd()"]
        AnalImpl["anal_ghidra.cpp<br/>Instruction analyzer<br/>sleigh_op()"]
        
        R2Arch["R2Architecture<br/>Architecture context<br/>SleighArchitecture subclass"]
        R2Scope["R2Scope<br/>Symbol database translator<br/>Scope subclass"]
        R2TypeFactory["R2TypeFactory<br/>Type system bridge<br/>TypeFactory subclass"]
        R2LoadImage["R2LoadImage<br/>Binary data provider<br/>LoadImage subclass"]
        R2PrintC["R2PrintC<br/>C code formatter<br/>PrintC subclass"]
        R2CommentDB["R2CommentDatabase<br/>Comment storage<br/>CommentDatabase subclass"]
        ArchMap["ArchMap<br/>Architecture mapping<br/>SleighIdFromCore()"]
        SleighAsm["SleighAsm<br/>Sleigh engine wrapper<br/>disassemble()"]
    end
    
    subgraph "Tier 3: Ghidra Native Components"
        LibDecomp["libdecomp_static.a<br/>Funcdata, Action"]
        SlghLib["slgh_static.a<br/>SleighArchitecture<br/>Translate"]
        SleighSpecs["Sleigh Specifications<br/>*.sla, *.pspec<br/>*.cspec, *.ldefs"]
    end
    
    CorePlugin --> CoreImpl
    AnalPlugin --> AnalImpl
    
    CoreImpl --> R2Arch
    CoreImpl --> R2PrintC
    AnalImpl --> SleighAsm
    
    R2Arch --> R2Scope
    R2Arch --> R2TypeFactory
    R2Arch --> R2LoadImage
    R2Arch --> R2CommentDB
    R2Arch --> ArchMap
    
    R2Arch --> LibDecomp
    SleighAsm --> SlghLib
    SlghLib --> SleighSpecs
```

**Tier 1 - radare2 Plugin Interface**: Thin C wrappers that register with radare2's plugin system. These files contain only registration boilerplate and immediately delegate to C++ implementations.

**Tier 2 - Bridge and Translation**: C++ components that translate between radare2 and Ghidra concepts. Each bridge class inherits from a corresponding Ghidra base class and overrides methods to query radare2's internal databases.

**Tier 3 - Ghidra Native**: Pre-compiled Ghidra libraries and processor specifications. r2ghidra uses only Ghidra's C++ decompiler engine, not the full Java application.

**Sources:** [src/core_ghidra_plugin.c](), [src/anal_ghidra_plugin.c](), [src/core_ghidra.cpp:1-27](), [src/R2Architecture.cpp:1-18](), [meson.build:10-24]()

## Core Design Principles

### Architecture Adapter Pattern

`R2Architecture` serves as the central adapter that inherits from Ghidra's `SleighArchitecture` and overrides factory methods to inject r2-specific implementations:

```mermaid
graph LR
    SleighArchitecture["SleighArchitecture<br/>(Ghidra base class)"]
    R2Architecture["R2Architecture<br/>buildLoader()<br/>buildDatabase()<br/>buildTypegrp()<br/>buildCommentDB()"]
    
    R2LoadImage["R2LoadImage"]
    R2Scope["R2Scope"]
    R2TypeFactory["R2TypeFactory"]
    R2CommentDB["R2CommentDatabase"]
    
    SleighArchitecture --> R2Architecture
    R2Architecture --> R2LoadImage
    R2Architecture --> R2Scope
    R2Architecture --> R2TypeFactory
    R2Architecture --> R2CommentDB
```

[R2Architecture.cpp:89-183]() implements the factory pattern by overriding:
- `buildTranslator()` - Loads Sleigh processor specifications
- `buildLoader()` - Creates `R2LoadImage` for binary data access
- `buildDatabase()` - Creates `R2Scope` for symbol management
- `buildTypegrp()` - Creates `R2TypeFactory` for type resolution
- `buildCommentDB()` - Creates `R2CommentDatabase` for comment storage
- `buildCoreTypes()` - Registers fundamental types
- `postSpecFile()` - Configures noreturn functions

**Sources:** [src/R2Architecture.h:16-53](), [src/R2Architecture.cpp:40-47](), [src/R2Architecture.cpp:89-183]()

### Lazy Initialization with DocumentStorage

Ghidra's decompiler uses `DocumentStorage` for XML configuration parsing. r2ghidra creates an empty `DocumentStorage` and relies on Ghidra's default behavior combined with programmatic configuration:

```cpp
// From core_ghidra.cpp:167-172
R2Architecture arch(core, cfg_var_sleighhome.GetString(core->config));
DocumentStorage store = DocumentStorage();
arch.max_implied_ref = cfg_var_maximplref.GetInt(core->config);
arch.readonlypropagate = cfg_var_roprop.GetBool(core->config);
arch.setRawPtr(cfg_var_rawptr.GetBool(core->config));
arch.init(store);
```

The `init()` method triggers the factory pattern, calling each `build*()` method in sequence to construct the architecture's components.

**Sources:** [src/core_ghidra.cpp:162-172]()

### Thread Safety with Recursive Mutex

A global `std::recursive_mutex decompiler_mutex` protects all decompiler operations because Ghidra's decompiler is not thread-safe. `DecompilerLock` is an RAII guard that handles radare2's sleep mode during lock contention:

```cpp
// From core_ghidra.cpp:84-105
class DecompilerLock {
private:
    RCore *_core;
public:
    DecompilerLock(RCore *core) : _core(core) {
        if (!decompiler_mutex.try_lock()) {
            void *bed = r_cons_sleep_begin();
            decompiler_mutex.lock();
            r_cons_sleep_end(bed);
        }
    }
    ~DecompilerLock() {
        decompiler_mutex.unlock();
    }
};
```

**Sources:** [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:264](), [src/core_ghidra.cpp:540]()

## Component Organization

### Command Processing Flow

```mermaid
graph TD
    User["User: 'pdg' command"]
    r2_core["radare2 core<br/>command routing"]
    
    core_plugin["core_ghidra_plugin.c<br/>r2ghidra_core_cmd()"]
    core_impl["core_ghidra.cpp<br/>_cmd() / runcmd()"]
    
    decompile_cmd["DecompileCmd()<br/>Mode: DEFAULT/JSON/XML/<br/>OFFSET/DISASM"]
    decompile_func["Decompile()<br/>Orchestrates decompilation"]
    
    arch_create["R2Architecture()<br/>Create architecture context"]
    func_query["r_anal_get_fcn_in()<br/>Query function at address"]
    
    arch_init["arch.init(store)<br/>Initialize all components"]
    action_perform["action->perform(*func)<br/>Run decompilation"]
    
    print_output["arch.print->docFunction()<br/>Generate output"]
    parse_xml["ParseCodeXML()<br/>Parse to RCodeMeta"]
    format_output["Format output:<br/>text/JSON/XML/disasm"]
    
    User --> r2_core
    r2_core --> core_plugin
    core_plugin --> core_impl
    core_impl --> decompile_cmd
    decompile_cmd --> decompile_func
    
    decompile_func --> arch_create
    decompile_func --> func_query
    decompile_func --> arch_init
    decompile_func --> action_perform
    decompile_func --> print_output
    decompile_func --> parse_xml
    decompile_func --> format_output
```

The command flow demonstrates separation of concerns:
1. **Plugin Registration** ([core_ghidra_plugin.c]()): Minimal C wrapper for r2's plugin API
2. **Command Dispatch** ([core_ghidra.cpp:583-627]()): Route subcommands (`pdg`, `pdgj`, `pdgx`, etc.)
3. **Execution Control** ([core_ghidra.cpp:629-684]()): Handle timeout/fork logic
4. **Decompilation Orchestration** ([core_ghidra.cpp:283-401]()): Create context, run analysis, format output
5. **Core Decompilation** ([core_ghidra.cpp:162-261]()): Interface with Ghidra engine

**Sources:** [src/core_ghidra.cpp:583-684](), [src/core_ghidra.cpp:162-261]()

### Analysis Plugin Architecture

```mermaid
graph TB
    r2_anal["radare2 RAnalPlugin<br/>instruction analysis"]
    
    anal_plugin["anal_ghidra_plugin.c<br/>r_anal_plugin_ghidra"]
    anal_impl["anal_ghidra.cpp<br/>Implementation"]
    
    sleigh_op["sleigh_op()<br/>Analyze single instruction"]
    esil_gen["sleigh_esil()<br/>Generate ESIL"]
    reg_prof["r2ghidra_regs()<br/>Register profile"]
    arch_info["archinfo()<br/>Architecture queries"]
    
    sleigh_asm["SleighAsm class<br/>Sleigh engine wrapper"]
    sleigh_instr["SleighInstruction<br/>Decoded instruction"]
    sleigh_val["SleighAnalValue<br/>Analysis values"]
    
    r2_anal --> anal_plugin
    anal_plugin --> anal_impl
    
    anal_impl --> sleigh_op
    anal_impl --> esil_gen
    anal_impl --> reg_prof
    anal_impl --> arch_info
    
    sleigh_op --> sleigh_asm
    sleigh_asm --> sleigh_instr
    sleigh_instr --> sleigh_val
```

The analysis plugin provides instruction-level services to radare2:
- **sleigh_op()**: Decodes instructions using Sleigh and populates `RAnalOp` structures
- **sleigh_esil()**: Generates ESIL (Evaluable Strings Intermediate Language) from P-code
- **r2ghidra_regs()**: Provides register profiles to radare2
- **archinfo()**: Reports architecture capabilities (endianness, alignment, etc.)

**Sources:** [src/anal_ghidra.cpp](), [src/SleighAsm.h](), [src/SleighInstruction.h](), [src/SleighAnalValue.h]()

## Translation Mappings

### Concept Translation Table

r2ghidra translates between radare2 and Ghidra's distinct conceptual models:

| Concept | radare2 | Ghidra | Bridge Component |
|---------|---------|--------|------------------|
| Architecture | `asm.arch`, `asm.cpu`, `asm.bits` | Sleigh Language ID | `ArchMap::SleighIdFromCore()` |
| Binary Data | `RBin`, `RIO` | `LoadImage` | `R2LoadImage` |
| Symbols | `RAnal`, `RFlag` | `Scope`, `Symbol` | `R2Scope` |
| Types | SDB type database | `Datatype` | `R2TypeFactory` |
| Functions | `RAnalFunction` | `Funcdata` | `R2Scope::queryFunction()` |
| Variables | `RAnalVar` | `Symbol` (in local scope) | `R2Scope::addSymbol()` |
| Comments | `RAnal` metadata | `CommentDatabase` | `R2CommentDatabase` |
| Registers | Register profile | `VarnodeData` | `R2Architecture::registers` |
| Calling Conv. | `cc` (e.g., "cdecl") | `ProtoModel` (e.g., "__cdecl") | `R2Architecture::protoModelFromR2CC()` |

**Sources:** [src/ArchMap.cpp](), [src/R2Architecture.cpp:19-31](), [src/R2Architecture.cpp:49-59](), [src/R2Architecture.cpp:77-87]()

### Architecture Identification

The architecture mapping system translates radare2's configuration to Ghidra Sleigh IDs:

```mermaid
graph LR
    r2cfg["radare2 config:<br/>asm.arch='x86'<br/>asm.bits=64<br/>cfg.bigendian=false"]
    
    archmap["ArchMap.cpp<br/>SleighIdFromCore()"]
    
    sleighid["Sleigh ID:<br/>'x86:LE:64:default'"]
    
    sleigharch["SleighArchitecture<br/>Load processor spec"]
    
    r2cfg --> archmap
    archmap --> sleighid
    sleighid --> sleigharch
```

[ArchMap.cpp]() implements a registry that combines:
- Architecture name (`asm.arch`)
- CPU variant (`asm.cpu`)
- Bit width (`asm.bits`)
- Endianness (`cfg.bigendian`)
- Binary class (`rclass` for PE/ELF specifics)

into a Sleigh language identifier like `x86:LE:64:default` or `ARM:LE:32:v8A`.

**Sources:** [src/ArchMap.cpp](), [src/ArchMap.h]()

### Register Mapping

`R2Architecture` maintains a bidirectional register mapping:

```cpp
// From R2Architecture.cpp:61-75
void R2Architecture::loadRegisters(const Translate *translate) {
    registers = {};
    if (!translate) {
        return;
    }
    std::map<VarnodeData, std::string> regs;
    translate->getAllRegisters(regs);
    for (const auto &reg : regs) {
        registers[reg.second] = reg.first;
        auto lower = tolower(reg.second);
        if (registers.find(lower) == registers.end()) {
            registers[lower] = reg.first;
        }
    }
}
```

This allows conversion from radare2 register names (case-insensitive) to Ghidra's `VarnodeData` addresses. The mapping is populated from Sleigh's register specifications.

**Sources:** [src/R2Architecture.cpp:61-87]()

## Configuration System

### Configuration Variables

r2ghidra uses a unified configuration system through `ConfigVar` objects that register with radare2's `RConfig`:

```mermaid
graph TB
    ConfigVar["ConfigVar class<br/>Name, default, description"]
    
    vars["Configuration variables:<br/>r2ghidra.sleighhome<br/>r2ghidra.lang<br/>r2ghidra.vars<br/>r2ghidra.indent<br/>r2ghidra.casts<br/>..."]
    
    r2config["RConfig<br/>radare2's config system"]
    
    apply["ApplyPrintCConfig()<br/>Configure PrintC"]
    decompile["Decompile()<br/>Read settings"]
    
    ConfigVar --> vars
    vars --> r2config
    r2config --> apply
    r2config --> decompile
```

All configuration variables follow the `r2ghidra.*` namespace convention. The `ConfigVar` class ([core_ghidra.cpp:34-55]()) provides type-safe accessors:
- `GetInt()` - Integer values
- `GetBool()` - Boolean flags  
- `GetString()` - String values

Key configuration variables include:
- `r2ghidra.sleighhome` - Path to Sleigh specifications
- `r2ghidra.lang` - Override Sleigh language ID
- `r2ghidra.vars` - Honor r2's variable analysis
- `r2ghidra.indent` - Code indentation width
- `r2ghidra.casts` - Show/hide type casts
- `r2ghidra.fixups` - Enable P-code fixups
- `r2ghidra.roprop` - Read-only constant propagation level
- `r2ghidra.timeout` - Decompilation timeout (Unix only)

**Sources:** [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:142-160]()

## Memory and Lifecycle Management

### Ghidra Library Initialization

r2ghidra manages Ghidra's global state through `startDecompilerLibrary()` and `shutdownDecompilerLibrary()`:

```mermaid
graph LR
    init["r2ghidra_core_init()<br/>Plugin initialization"]
    
    start["startDecompilerLibrary()<br/>Initialize Ghidra globals"]
    
    config["Configure r2ghidra.*<br/>variables"]
    
    sleigh["SetInitialSleighHome()<br/>Find Sleigh directory"]
    
    fini["r2ghidra_core_fini()<br/>Plugin cleanup"]
    
    shutdown["shutdownDecompilerLibrary()<br/>Clean up Ghidra"]
    
    init --> start
    init --> config
    init --> sleigh
    fini --> shutdown
```

The initialization sequence ([core_ghidra.cpp:724-739]()) ensures Ghidra's library is properly set up before any decompilation occurs. The shutdown sequence ([core_ghidra.cpp:768-772]()) performs cleanup when the plugin is unloaded.

**Sources:** [src/core_ghidra.cpp:724-779]()

### RCoreMutex Pattern

`RCoreMutex` ([src/RCoreMutex.h](), [src/RCoreMutex.cpp]()) provides RAII-style locking for radare2 core access:

```cpp
// Usage pattern throughout r2ghidra
RCoreLock core(getCore());
// radare2 API calls safe within this scope
// Automatically unlocks when core goes out of scope
```

This prevents race conditions when accessing radare2's internal data structures from multiple decompilation threads.

**Sources:** [src/RCoreMutex.h](), [src/RCoreMutex.cpp](), [src/R2Architecture.h:9](), [src/R2Architecture.h:18]()

## Build System Integration

The build system must link against three major dependency groups:

```mermaid
graph TB
    r2ghidra["r2ghidra plugin<br/>core_r2ghidra.so"]
    
    sources["r2ghidra sources:<br/>R2Architecture.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>core_ghidra.cpp<br/>anal_ghidra.cpp<br/>..."]
    
    r2deps["radare2 dependencies:<br/>r_core, r_anal, r_asm<br/>r_util, r_config, etc."]
    
    ghidradeps["Ghidra dependencies:<br/>libdecomp_static.a<br/>slgh_static.a"]
    
    extdeps["External dependencies:<br/>pugixml<br/>zlib"]
    
    sources --> r2ghidra
    r2deps --> r2ghidra
    ghidradeps --> r2ghidra
    extdeps --> r2ghidra
```

[meson.build:10-120]() defines the build configuration:
- **r2ghidra_sources**: Core bridge implementation files
- **r2ghidra_core_sources**: Plugin entry points and command handlers
- **r_core dependency**: radare2's main library (via pkg-config)
- **libdecomp_static**: Ghidra's decompiler library
- **slgh_static**: Ghidra's Sleigh engine
- **pugixml**: XML parsing for code output
- **zlib**: Compression for Sleigh specifications

**Sources:** [meson.build:10-120](), [configure.acr:1-27]()

---

