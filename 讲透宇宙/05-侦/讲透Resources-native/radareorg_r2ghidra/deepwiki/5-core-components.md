<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 5 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This section provides technical documentation of the major C++ components that implement r2ghidra's core functionality. These components form the bridge between radare2's plugin system and Ghidra's native decompiler engine, handling architecture abstraction, symbol translation, type system conversion, and code generation.

For command-level usage and user-facing features, see [User Guide](#3). For high-level system architecture and design patterns, see [Architecture and Design](#4). For detailed documentation of individual components, see subsections [5.1](#5.1) through [5.6](#5.6).

---

## Component Overview

The core of r2ghidra consists of six major component categories that work together to enable decompilation:

**Component Architecture Diagram**

```mermaid
graph TB
    subgraph "Plugin Registration Layer"
        CorePluginC["core_ghidra_plugin.c<br/>RCorePlugin"]
        AnalPluginC["anal_ghidra_plugin.c<br/>RAnalPlugin"]
    end
    
    subgraph "Command & Analysis Dispatchers"
        CoreGhidra["core_ghidra.cpp<br/>r2ghidra_core_cmd()<br/>DecompileCmd()"]
        AnalGhidra["anal_ghidra.cpp<br/>sleigh_op()<br/>anal_type()"]
    end
    
    subgraph "Architecture & Translation Bridge"
        R2Arch["R2Architecture<br/>SleighArchitecture"]
        SleighAsm["SleighAsm<br/>Sleigh translator"]
        ArchMap["ArchMap<br/>SleighIdFromCore()"]
    end
    
    subgraph "Data Translation Components"
        R2Scope["R2Scope<br/>Symbol database"]
        R2TypeFactory["R2TypeFactory<br/>Type system"]
        R2LoadImage["R2LoadImage<br/>Binary loader"]
        R2PrintC["R2PrintC<br/>Code formatter"]
        R2CommentDB["R2CommentDatabase<br/>Comment storage"]
    end
    
    subgraph "Ghidra Native Libraries"
        LibDecomp["libdecomp_static.a<br/>Decompiler engine"]
        SlghStatic["slgh_static.a<br/>Sleigh processor"]
    end
    
    CorePluginC --> CoreGhidra
    AnalPluginC --> AnalGhidra
    
    CoreGhidra --> R2Arch
    AnalGhidra --> SleighAsm
    
    R2Arch --> R2Scope
    R2Arch --> R2TypeFactory
    R2Arch --> R2LoadImage
    R2Arch --> R2PrintC
    R2Arch --> R2CommentDB
    R2Arch --> ArchMap
    
    SleighAsm --> ArchMap
    
    R2Arch --> LibDecomp
    SleighAsm --> SlghStatic
```

Sources: [src/core_ghidra.cpp:1-780](), [src/anal_ghidra.cpp:1-100](), [src/R2Architecture.cpp:1-184](), [src/SleighAsm.cpp:1-100]()

| Component | Primary File | Purpose |
|-----------|--------------|---------|
| **Core Plugin** | `core_ghidra.cpp` | Command dispatcher, decompilation orchestration, output formatting |
| **Analysis Plugin** | `anal_ghidra.cpp` | Instruction analysis, P-code generation, ESIL translation, register profiles |
| **R2Architecture** | `R2Architecture.cpp` | Bridges radare2 and Ghidra architecture models, manages decompiler context |
| **R2Scope** | `R2Scope.cpp` | Translates radare2 symbol database to Ghidra scope/symbol system |
| **R2TypeFactory** | `R2TypeFactory.cpp` | Converts radare2 SDB types to Ghidra Datatype objects |
| **ArchMap** | `ArchMap.cpp` | Maps radare2 architecture identifiers to Sleigh processor IDs |

---

## Plugin Registration and Lifecycle

The plugin system provides the entry points that integrate r2ghidra into radare2's core and analysis frameworks.

**Plugin Lifecycle Flow**

```mermaid
sequenceDiagram
    participant R2Core as radare2 Core
    participant Init as r2ghidra_core_init()
    participant CoreCmd as r2ghidra_core_cmd()
    participant AnalReg as RAnalPlugin
    participant Decompile as Decompile()
    participant Arch as R2Architecture
    
    R2Core->>Init: Plugin load
    Init->>Init: startDecompilerLibrary()
    Init->>AnalReg: r_arch_plugin_add()
    Init->>Init: ConfigVar registration
    Init->>Init: SetInitialSleighHome()
    Init-->>R2Core: Initialization complete
    
    R2Core->>CoreCmd: pdg command
    CoreCmd->>CoreCmd: DecompilerLock acquire
    CoreCmd->>Decompile: Decompile(core, addr, mode)
    Decompile->>Arch: R2Architecture(core, sleigh_id)
    Arch->>Arch: init(DocumentStorage)
    Decompile->>Arch: arch.allacts.perform(*func)
    Arch-->>Decompile: Decompiled function
    Decompile-->>CoreCmd: RCodeMeta
    CoreCmd-->>R2Core: Formatted output
```

Sources: [src/core_ghidra.cpp:724-765](), [src/core_ghidra.cpp:687-704]()

### Key Functions

**`r2ghidra_core_init()`** [src/core_ghidra.cpp:724-765]()
- Entry point called when plugin loads
- Calls `startDecompilerLibrary()` to initialize Ghidra libraries
- Registers `r_arch_plugin_ghidra` with radare2's analysis engine
- Creates configuration variables (`ConfigVar` instances) for all r2ghidra settings
- Sets initial `SLEIGHHOME` path by calling `SetInitialSleighHome()`

**`r2ghidra_core_cmd()`** [src/core_ghidra.cpp:687-704]()
- Command dispatcher for all `pdg*` commands
- Routes input to `_cmd()` which handles timeout logic
- Calls `runcmd()` to process specific command variants
- Acquires `DecompilerLock` (recursive mutex) to ensure thread safety

**`r2ghidra_core_fini()`** [src/core_ghidra.cpp:768-779]()
- Cleanup function called when plugin unloads
- Calls `shutdownDecompilerLibrary()` to free Ghidra resources

Sources: [src/core_ghidra.cpp:687-779]()

---

## Configuration System

r2ghidra uses a centralized configuration system implemented via the `ConfigVar` class.

**Configuration Variable Architecture**

```mermaid
graph LR
    subgraph "ConfigVar System"
        CVClass["ConfigVar class<br/>name, defval, desc, callback"]
        CVStatic["Static instances<br/>cfg_var_sleighhome<br/>cfg_var_sleighid<br/>cfg_var_verbose<br/>etc."]
        VarsAll["ConfigVar::vars_all<br/>std::vector"]
    end
    
    subgraph "radare2 RConfig"
        RConfig["RConfig *cfg"]
        RConfigNode["RConfigNode instances"]
    end
    
    CVStatic --> VarsAll
    CVClass --> CVStatic
    
    VarsAll --> RConfig
    RConfig --> RConfigNode
    
    RConfigNode -.callback.-> CVClass
```

Sources: [src/core_ghidra.cpp:34-80]()

### Configuration Variables

The `ConfigVar` class [src/core_ghidra.cpp:34-56]() wraps radare2's `RConfig` system:

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `r2ghidra.sleighhome` | string | "" | Path to Sleigh processor definitions (SLEIGHHOME) |
| `r2ghidra.lang` | string | "" | Override auto-detected Sleigh ID (e.g., "x86:LE:32:default") |
| `r2ghidra.vars` | bool | false | Honor r2 variable analysis (may cause instability) |
| `r2ghidra.cmt.cpp` | bool | true | Use C++ style comments (`//`) vs C style (`/* */`) |
| `r2ghidra.cmt.indent` | int | 4 | Comment indentation spaces |
| `r2ghidra.indent` | int | 4 | Code indentation increment |
| `r2ghidra.linelen` | int | 120 | Maximum line length |
| `r2ghidra.maximplref` | int | 2 | Max implicit references before creating explicit variable |
| `r2ghidra.rawptr` | bool | true | Show unknown globals as raw addresses |
| `r2ghidra.verbose` | bool | false | Show verbose warnings during decompilation |
| `r2ghidra.casts` | bool | false | Display explicit type casts |
| `r2ghidra.fixups` | bool | false | Apply P-code fixup preprocessing |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.timeout` | int | 0 | Decompilation timeout in milliseconds (Unix only) |

**Special Configuration: SleighHomeConfig**

The `r2ghidra.sleighhome` variable has a callback function `SleighHomeConfig()` [src/core_ghidra.cpp:706-715]() that:
1. Acquires the decompiler mutex
2. Calls `SleighArchitecture::shutdown()` to clear cached state
3. Resets `SleighArchitecture::specpaths` to empty
4. Scans the new directory for Sleigh specifications via `scanForSleighDirectories()`

Sources: [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:706-715]()

---

## Decompilation Orchestration

The core decompilation process is coordinated by functions in `core_ghidra.cpp`.

**Decompilation Call Flow**

```mermaid
graph TB
    Cmd["DecompileCmd()<br/>mode selection"]
    Lock["DecompilerLock<br/>mutex acquisition"]
    Decompile["Decompile()<br/>main logic"]
    
    ArchInit["R2Architecture arch(core)<br/>create architecture"]
    DocStore["DocumentStorage store<br/>create document storage"]
    ArchInitCall["arch.init(store)<br/>initialize decompiler"]
    GetFunc["arch.symboltab->getGlobalScope()<br/>->findFunction(addr)"]
    
    SetPrint["arch.print->setOutputStream()<br/>configure output"]
    SetLang["arch.setPrintLanguage()<br/>r2-c-language"]
    ApplyConfig["ApplyPrintCConfig()<br/>apply r2ghidra.* settings"]
    
    Action["arch.allacts.getCurrent()"]
    Fixups["PcodeFixupPreprocessor<br/>if cfg_var_fixups"]
    Reset["action->reset(*func)"]
    Perform["action->perform(*func)<br/>run decompiler"]
    
    FormatXML["mode == XML:<br/>XmlEncode"]
    FormatCode["mode == DEFAULT:<br/>ParseCodeXML()"]
    FormatJSON["mode == JSON:<br/>r_codemeta_print_json()"]
    
    Cmd --> Lock
    Lock --> Decompile
    Decompile --> ArchInit
    ArchInit --> DocStore
    DocStore --> ArchInitCall
    ArchInitCall --> GetFunc
    GetFunc --> SetPrint
    SetPrint --> SetLang
    SetLang --> ApplyConfig
    ApplyConfig --> Action
    Action --> Fixups
    Fixups --> Reset
    Reset --> Perform
    Perform --> FormatXML
    Perform --> FormatCode
    Perform --> FormatJSON
```

Sources: [src/core_ghidra.cpp:162-261](), [src/core_ghidra.cpp:283-401]()

### Key Decompilation Functions

**`Decompile(RCore *core, ut64 addr, DecompileMode mode, ...)`** [src/core_ghidra.cpp:162-261]()

This is the central decompilation function. Its workflow:

1. **Function Resolution** [src/core_ghidra.cpp:163-166]()
   - Calls `r_anal_get_fcn_in()` to get `RAnalFunction` at address
   - Throws `LowlevelError` if no function exists

2. **Architecture Setup** [src/core_ghidra.cpp:167-172]()
   - Creates `R2Architecture` instance with `cfg_var_sleighid`
   - Creates `DocumentStorage` for XML spec files
   - Sets configuration: `max_implied_ref`, `readonlypropagate`, `rawptr`
   - Calls `arch.init(store)` to initialize decompiler

3. **Function Lookup** [src/core_ghidra.cpp:174-184]()
   - Gets `Address` object for function in default code space
   - Queries `arch.symboltab->getGlobalScope()->findFunction(faddr)`
   - Configures output stream and print language ("r2-c-language")
   - Applies `PrintC` configuration via `ApplyPrintCConfig()`

4. **P-code Fixups** [src/core_ghidra.cpp:188-190]()
   - If `cfg_var_fixups` enabled, calls `PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs()`

5. **Decompilation Execution** [src/core_ghidra.cpp:192-204]()
   - Gets current action via `arch.allacts.getCurrent()`
   - Calls `arch.getCore()->sleepBegin()` to handle console interrupts
   - Resets and performs action: `action->reset(*func)`, `action->perform(*func)`
   - Calls `arch.getCore()->sleepEnd()` after completion
   - Wrapped in try-catch for `LowlevelError` exceptions

6. **Output Formatting** [src/core_ghidra.cpp:213-260]()
   - Enables markup for XML/JSON/OFFSET/DISASM modes
   - XML mode: wraps in `<result><function>...</function><code>...</code></result>`
   - Non-XML modes: calls `arch.print->docFunction(func)` then `ParseCodeXML()` to create `RCodeMeta`

**`DecompileCmd(RCore *core, DecompileMode mode)`** [src/core_ghidra.cpp:283-401]()

Wrapper that calls `Decompile()` and formats output:
- `DEFAULT`: calls `r_codemeta_print(code, nullptr)`
- `OFFSET`: calls `r_codemeta_print(code, offsets)` with line offset mapping
- `DISASM`: calls `r_codemeta_print_disasm(code, offsets, anal)` for side-by-side view
- `STATEMENTS`: calls `r_codemeta_print_comment_cmds(code)` for r2 command output
- `JSON`: calls `r_codemeta_print_json(code)`
- `XML`/`DEBUG_XML`: outputs raw XML string

Sources: [src/core_ghidra.cpp:162-401]()

---

## Thread Safety

r2ghidra implements thread safety using a global recursive mutex.

**Thread Synchronization**

```mermaid
graph TB
    GlobalMutex["static std::recursive_mutex<br/>decompiler_mutex"]
    
    LockClass["DecompilerLock class<br/>RAII wrapper"]
    
    Init["r2ghidra_core_init()"]
    Fini["r2ghidra_core_fini()"]
    Cmd["DecompileCmd()"]
    List["ListSleighLangs()"]
    Print["PrintAutoSleighLang()"]
    Config["SleighHomeConfig()"]
    
    GlobalMutex --> LockClass
    
    LockClass --> Cmd
    LockClass --> List
    LockClass --> Print
    
    Init -.lock_guard.-> GlobalMutex
    Fini -.lock_guard.-> GlobalMutex
    Config -.lock_guard.-> GlobalMutex
```

Sources: [src/core_ghidra.cpp:82-105]()

**`DecompilerLock` Class** [src/core_ghidra.cpp:84-105]()

RAII-style mutex lock that:
- Attempts `decompiler_mutex.try_lock()` on construction
- If lock is held, calls `r_cons_sleep_begin()` to notify radare2 console
- Blocks on `decompiler_mutex.lock()` until available
- Calls `r_cons_sleep_end()` after acquiring lock
- Automatically releases mutex in destructor

This prevents concurrent decompilation operations that could corrupt Ghidra's internal state.

Sources: [src/core_ghidra.cpp:82-105]()

---

## Analysis Plugin Architecture

The analysis plugin in `anal_ghidra.cpp` provides instruction-level analysis using Sleigh.

**Analysis Plugin Call Flow**

```mermaid
graph TB
    Plugin["r_arch_plugin_ghidra<br/>RArchPlugin"]
    
    Info["archinfo()<br/>query min/max op sizes"]
    
    SanalInit["slid_arch()<br/>initialize SleighAsm"]
    GetSleighId["slid()<br/>map r2 arch to Sleigh ID"]
    InitSleigh["sanal->init()<br/>load Sleigh specs"]
    
    Op["sleigh_op()<br/>analyze instruction"]
    Disasm["sanal->disassemble()<br/>get mnemonic"]
    GenPcode["sanal->genOpcode()<br/>generate P-code"]
    AnalType["anal_type()<br/>classify operation"]
    
    TypeFuncs["anal_type_MOV()<br/>anal_type_LOAD()<br/>anal_type_STORE()<br/>anal_type_XCMP()<br/>etc."]
    
    Plugin --> Info
    Plugin --> Op
    
    Info --> SanalInit
    Op --> SanalInit
    
    SanalInit --> GetSleighId
    GetSleighId --> InitSleigh
    
    Op --> Disasm
    Op --> GenPcode
    Op --> AnalType
    
    AnalType --> TypeFuncs
```

Sources: [src/anal_ghidra.cpp:1-100](), [src/anal_ghidra.cpp:788-872]()

### Global State

**`static SleighAsm *sanal`** [src/anal_ghidra.cpp:28]()
- Global pointer to `SleighAsm` instance
- Initialized lazily in `slid_arch()` function
- Shared across all analysis operations
- Contains Sleigh translator, register mappings, and configuration

### Key Analysis Functions

**`archinfo(RArchSession *as, ut32 query)`** [src/anal_ghidra.cpp:77-104]()
- Returns architecture information (min/max opcode size, alignment)
- Initializes `sanal` if needed via `slid_arch()`
- Queries: `R_ARCH_INFO_MAXOP_SIZE`, `R_ARCH_INFO_MINOP_SIZE`, `R_ARCH_INFO_CODE_ALIGN`

**`slid_arch(RAnal *anal)`** [src/anal_ghidra.cpp:50-73]()
- Gets CPU, bits, and endianness from `RAnalConfig`
- Calls `slid()` to map radare2 arch string to Sleigh ID
- Creates `SleighAsm` instance if not initialized
- Calls `sanal->init(cpu, bits, be, io, cfg)` to load Sleigh specifications

**`anal_type(RAnal *anal, RAnalOp *anal_op, PcodeSlg &pcode_slg, AssemblySlg &assem)`** [src/anal_ghidra.cpp:788-872]()

Classifies instruction type by analyzing P-code operations:
1. Parses assembly operands to build register set
2. Creates map of unique variable definitions (`midvar_op`)
3. Calls classification functions in priority order:
   - `anal_type_XCHG()` - register exchange
   - `anal_type_SINGLE()` - cast, new, abs
   - `anal_type_XSWI()` - software interrupt
   - `anal_type_XCMP()` - compare operations
   - `anal_type_NOR()` - bitwise NOR
   - `anal_type_XPUSH()` - push (upush/rpush)
   - `anal_type_POP()` - pop from stack
   - `anal_type_STORE()` - memory store
   - `anal_type_LOAD()` - memory load
   - `anal_type_XXX()` - arithmetic/logic (add, sub, mul, div, and, or, xor, shl, shr)
   - `anal_type_NOT()` - bitwise NOT
   - `anal_type_MOV()` - move/copy

Each classification function examines the P-code sequence to identify patterns and set `anal_op->type` accordingly.

Sources: [src/anal_ghidra.cpp:50-104](), [src/anal_ghidra.cpp:788-872]()

---

## R2Architecture Bridge

The `R2Architecture` class extends Ghidra's `SleighArchitecture` to integrate with radare2.

**R2Architecture Component Integration**

```mermaid
graph TB
    R2Arch["R2Architecture<br/>extends SleighArchitecture"]
    
    CoreMutex["RCoreMutex coreMutex<br/>thread-safe RCore access"]
    R2TF["R2TypeFactory *r2TypeFactory_<br/>type conversion"]
    Registers["std::map&lt;string, VarnodeData&gt;<br/>register cache"]
    Warnings["std::vector&lt;string&gt; warnings<br/>warning accumulator"]
    
    Build["Override build methods"]
    BuildTrans["buildTranslator()"]
    BuildLoader["buildLoader()"]
    BuildDB["buildDatabase()"]
    BuildTypes["buildTypegrp()"]
    BuildCore["buildCoreTypes()"]
    BuildComment["buildCommentDB()"]
    PostSpec["postSpecFile()"]
    BuildAction["buildAction()"]
    
    R2Arch --> CoreMutex
    R2Arch --> R2TF
    R2Arch --> Registers
    R2Arch --> Warnings
    
    R2Arch --> Build
    Build --> BuildTrans
    Build --> BuildLoader
    Build --> BuildDB
    Build --> BuildTypes
    Build --> BuildCore
    Build --> BuildComment
    Build --> PostSpec
    Build --> BuildAction
```

Sources: [src/R2Architecture.h:1-56](), [src/R2Architecture.cpp:1-184]()

### Constructor

**`R2Architecture(RCore *core, const std::string &sleigh_id)`** [src/R2Architecture.cpp:40-47]()

Calls base `SleighArchitecture` constructor with:
- Filename from `FilenameFromCore(core)` (binary path from `core->bin->file`)
- Sleigh ID from parameter or auto-detected via `SleighIdFromCore(core)`
- Output stream `&std::cout`
- Stores `core` in `RCoreMutex` wrapper

Also calls:
- `collectSpecFiles(std::cerr)` to gather Sleigh specification files
- `getLanguageDescriptions()` to load available language definitions

### Override Methods

**`buildTranslator(DocumentStorage &store)`** [src/R2Architecture.cpp:89-93]()
- Calls base `SleighArchitecture::buildTranslator(store)`
- Calls `loadRegisters(ret)` to cache register mappings
- Returns `Translate*` instance

**`buildLoader(DocumentStorage &store)`** [src/R2Architecture.cpp:124-128]()
- Locks core via `RCoreLock`
- Creates `R2LoadImage` instance: `loader = new R2LoadImage(getCore(), this)`

**`buildDatabase(DocumentStorage &store)`** [src/R2Architecture.cpp:130-135]()
- Creates `Database` instance with `this` architecture
- Creates `R2Scope` as global scope: `new R2Scope(this)`
- Attaches scope to symbol table via `symboltab->attachScope(globalscope, nullptr)`

**`buildTypegrp(DocumentStorage &store)`** [src/R2Architecture.cpp:176-179]()
- Creates `R2TypeFactory` instance: `r2TypeFactory_ = new R2TypeFactory(this)`
- Assigns to `types` member

**`buildCoreTypes(DocumentStorage &store)`** [src/R2Architecture.cpp:136-174]()
- Defines core types: `void`, `bool`, integer types (`uint8_t`-`uint64_t`, `int8_t`-`int64_t`)
- Defines floating types: `float`, `double`, `float10`, `float16`
- Defines character types: `char`, `wchar`, `char16_t`, `char32_t`
- Calls `types->cacheCoreTypes()` after registration

**`buildCommentDB(DocumentStorage &store)`** [src/R2Architecture.cpp:181-183]()
- Creates `R2CommentDatabase` instance: `commentdb = new R2CommentDatabase(this)`

**`postSpecFile()`** [src/R2Architecture.cpp:99-111]()
- Called after specification files are loaded
- Locks core and iterates through `core->anal->fcns`
- Configures noreturn functions by setting `infd->getFuncProto().setNoReturn(true)`

**`buildAction(DocumentStorage &store)`** [src/R2Architecture.cpp:113-122]()
- Parses extra decompilation rules via `parseExtraRules(store)`
- Creates universal action set via `allacts.universalAction(this)`
- Resets to defaults via `allacts.resetDefaults()`
- If `rawptr` mode enabled:
  - Clones "decompile" group to "decompile-deuglified"
  - Removes "fixateglobals" action (which creates `uRam0x12345` style variables)
  - Sets current action to "decompile-deuglified"

Sources: [src/R2Architecture.cpp:89-183]()

### Helper Methods

**`protoModelFromR2CC(const char *cc)`** [src/R2Architecture.cpp:49-59]()
- Maps radare2 calling convention name to Ghidra `ProtoModel`
- Uses `cc_map` constant: `{"cdecl" → "__cdecl", "fastcall" → "__fastcall", ...}`
- Returns `nullptr` if mapping not found

**`registerAddressFromR2Reg(const char *regname)`** [src/R2Architecture.cpp:77-87]()
- Converts radare2 register name to Ghidra `Address`
- Loads register cache if needed via `loadRegisters(translate)`
- Looks up in `registers` map (case-insensitive)
- Returns invalid `Address()` if not found

**`loadRegisters(const Translate *translate)`** [src/R2Architecture.cpp:61-75]()
- Clears `registers` map
- Calls `translate->getAllRegisters(regs)` to get all register definitions
- Populates `registers` with both original case and lowercase keys

Sources: [src/R2Architecture.cpp:49-87]()

---

## SleighAsm Translation Engine

The `SleighAsm` class wraps Ghidra's Sleigh processor translator for use by the analysis plugin.

**SleighAsm Component Structure**

```mermaid
graph TB
    SA["SleighAsm"]
    
    Members["Member Variables"]
    Loader["AsmLoadImage loader<br/>memory access"]
    Trans["Sleigh trans<br/>instruction translator"]
    Context["ContextInternal context<br/>processor context"]
    DocStore["DocumentStorage docstorage<br/>XML storage"]
    Description["vector&lt;LanguageDescription&gt;<br/>available languages"]
    
    Config["Configuration"]
    SleighID["string sleigh_id<br/>current language"]
    RegMap["unordered_map&lt;string, string&gt;<br/>reg_mapping"]
    SPName["string sp_name<br/>stack pointer"]
    PCName["string pc_name<br/>program counter"]
    ArgNames["vector&lt;string&gt; arg_names<br/>input registers"]
    RetNames["vector&lt;string&gt; ret_names<br/>return registers"]
    
    Methods["Core Methods"]
    Init["init()<br/>initialize for architecture"]
    InitInner["initInner()<br/>setup translator"]
    Disasm["disassemble()<br/>get mnemonic"]
    GenOp["genOpcode()<br/>generate P-code"]
    GetRegs["getRegs()<br/>get register profile"]
    
    SA --> Members
    Members --> Loader
    Members --> Trans
    Members --> Context
    Members --> DocStore
    Members --> Description
    
    SA --> Config
    Config --> SleighID
    Config --> RegMap
    Config --> SPName
    Config --> PCName
    Config --> ArgNames
    Config --> RetNames
    
    SA --> Methods
    Methods --> Init
    Methods --> InitInner
    Methods --> Disasm
    Methods --> GenOp
    Methods --> GetRegs
```

Sources: [src/SleighAsm.cpp:1-653]()

### Initialization

**`init(const char *cpu, int bits, bool bigendian, RIO *io, RConfig *cfg)`** [src/SleighAsm.cpp:11-29]()

Main initialization method:
1. If `description` empty (first time), calls:
   - `scanSleigh(getSleighHome(cfg))` to find Sleigh spec directory
   - `collectSpecfiles()` to load all `.ldefs` files
2. Calls `SleighIdFromSleighAsmConfig()` to determine Sleigh ID from parameters
3. If Sleigh ID changed or first initialization:
   - Calls `initInner(io, new_sleigh_id)` to setup translator

**`initInner(RIO *io, std::string sleigh_id)`** [src/SleighAsm.cpp:31-58]()

Internal initialization:
1. Creates `AsmLoadImage` wrapper around `RIO`
2. Creates `DocumentStorage` for XML documents
3. Calls `resolveArch(sleigh_id)` to find language index in `description` vector
4. Calls `buildSpecfile(docstorage)` to load processor, compiler, and `.sla` files
5. Creates `ContextInternal` and initializes `Sleigh` translator via `trans.initialize(docstorage)`
6. Parses processor config via `parseProcConfig(docstorage)` (gets `pc_name`)
7. Parses compiler config via `parseCompConfig(docstorage)` (gets `sp_name`, `arg_names`, `ret_names`)
8. Sets `alignment`, queries `minopsz`/`maxopsz` via `ai()` function
9. Clears translator cache and calls `initRegMapping()` to build register name map

Sources: [src/SleighAsm.cpp:11-58]()

### Core Operations

**`disassemble(RAnalOp *op, unsigned long long offset)`** [src/SleighAsm.cpp:469-500]()

Disassembles instruction:
1. Creates `AssemblySlg` emit object
2. Creates `Address` for offset in default code space
3. Calls `trans.printAssembly(assem, addr)` to generate mnemonic + body
4. Converts to lowercase and stores in `op->mnemonic`
5. Returns instruction length
6. Catches `BadDataError` and `UnimplError`, sets `op->mnemonic = "invalid"`, returns `alignment`

**`genOpcode(PcodeSlg &pcode_slg, Address &addr)`** [src/SleighAsm.cpp:502-514]()

Generates P-code for instruction:
1. Calls `trans.oneInstruction(pcode_slg, addr)` to translate instruction
2. Returns instruction length on success
3. Catches `BadDataError` and `UnimplError`, returns -1

**`getRegs(void)`** [src/SleighAsm.cpp:535-557]()

Returns register profile:
1. Calls `trans.getAllRegisters(reglist)` to get all register definitions
2. Calculates offsets accounting for register grouping
3. Returns `vector<R2Reg>` with name, size, and offset for each register

**`initRegMapping(void)`** [src/SleighAsm.cpp:516-533]()

Builds register name mapping:
1. Gets all registers via `trans.getAllRegisters(reglist)`
2. Converts each register name to lowercase
3. Handles name collisions by appending "_dup"
4. Populates `reg_mapping` map (original name → lowercase/unique name)

Sources: [src/SleighAsm.cpp:469-557]()

### Sleigh Home Discovery

**`getSleighHome(RConfig *cfg)`** [src/SleighAsm.cpp:409-467]()

Determines SLEIGHHOME path in priority order:
1. User-set `r2ghidra.sleighhome` config variable
2. `SLEIGHHOME` environment variable
3. XDG data directory: `~/.local/share/radare2/plugins/r2ghidra_sleigh`
4. System installation: `/usr/lib/radare2/<version>/r2ghidra_sleigh`
5. Compile-time default: `R2GHIDRA_SLEIGHHOME_DEFAULT`
6. Throws `LowlevelError("Missing r2ghidra_sleigh")` if not found

Calls `r_config_set(cfg, "r2ghidra.sleighhome", path)` when found.

Sources: [src/SleighAsm.cpp:409-467]()

---

## Summary

The core components form a cohesive system that bridges radare2 and Ghidra:

- **Plugin Layer**: `core_ghidra_plugin.c` and `anal_ghidra_plugin.c` register with radare2
- **Command Dispatcher**: `core_ghidra.cpp` orchestrates decompilation via `pdg*` commands
- **Analysis Engine**: `anal_ghidra.cpp` analyzes instructions via Sleigh P-code
- **Architecture Bridge**: `R2Architecture` adapts Ghidra's decompiler to radare2's context
- **Translation Layer**: `SleighAsm` wraps Sleigh for disassembly and P-code generation
- **Data Bridges**: `R2Scope`, `R2TypeFactory`, `R2LoadImage`, `R2PrintC`, `R2CommentDatabase` translate between r2 and Ghidra representations

Each component is documented in detail in subsections [5.1](#5.1) through [5.6](#5.6).

Sources: [src/core_ghidra.cpp:1-780](), [src/anal_ghidra.cpp:1-872](), [src/R2Architecture.cpp:1-184](), [src/R2Architecture.h:1-56](), [src/SleighAsm.cpp:1-653]()

---

