<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 5 ps2xRecomp: Static Recompilation System · fetched 2026-11-16 -->

# ps2xRecomp: Static Recompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRecomp/include/ps2recomp/ps2_recompiler.h](ps2xRecomp/include/ps2recomp/ps2_recompiler.h)
- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)

</details>



## Purpose and Scope

The ps2xRecomp subsystem transforms PlayStation 2 ELF executables into C++ source code that can be compiled to native machine code. The system reads PS2 MIPS R5900 binary instructions and generates functionally equivalent C++ statements using runtime macros and helper functions.

This document covers the `PS2Recompiler` orchestrator class, instruction decoding workflow, function discovery mechanisms, code generation pipeline, and output file structure. Child pages cover specific subsystems:
- [PS2Recompiler Orchestrator](#5.1) - Main coordination class
- [R5900 Instruction Decoding](#5.2) - MIPS instruction decoding
- [Code Generation Pipeline](#5.3) - C++ code generation
- [Function Discovery and Classification](#5.4) - Entry point discovery and function categorization
- [Data Structures and Types](#5.5) - Core data structures

## System Overview

The ps2xRecomp system implements a multi-stage recompilation pipeline coordinated by the `PS2Recompiler` class. The pipeline processes PS2 ELF binaries through parsing, configuration loading, instruction decoding, function discovery, and C++ code generation phases.

### Component Architecture

```mermaid
graph TB
    subgraph "PS2Recompiler Class"
        Recompiler["PS2Recompiler"]
        Recompiler --> ConfigMgr["m_configManager<br/>ConfigManager"]
        Recompiler --> ElfParser["m_elfParser<br/>ElfParser*"]
        Recompiler --> Decoder["m_decoder<br/>R5900Decoder*"]
        Recompiler --> CodeGen["m_codeGenerator<br/>CodeGenerator*"]
    end
    
    subgraph "Input Data"
        Config["config.toml"]
        ElfFile["PS2 ELF Binary"]
        GhidraMap["Ghidra Map<br/>(optional)"]
    end
    
    subgraph "Internal State"
        Functions["m_functions<br/>vector<Function>"]
        Symbols["m_symbols<br/>vector<Symbol>"]
        Sections["m_sections<br/>vector<Section>"]
        Decoded["m_decodedFunctions<br/>map<addr, vector<Instruction>>"]
        Skip["m_skipFunctions<br/>m_skipFunctionStarts"]
        Stubs["m_stubFunctions<br/>m_stubFunctionStarts"]
        Renames["m_functionRenames<br/>map<addr, string>"]
    end
    
    subgraph "Output Files"
        HeaderFile["ps2_recompiled_functions.h"]
        ImplFile["ps2_recompiled_functions.cpp"]
        StubHeader["ps2_recompiled_stubs.h"]
        RegFile["register_functions.cpp"]
    end
    
    Config --> ConfigMgr
    ElfFile --> ElfParser
    GhidraMap --> ElfParser
    
    ElfParser --> Functions
    ElfParser --> Symbols
    ElfParser --> Sections
    
    Functions --> Decoder
    Decoder --> Decoded
    
    Decoded --> CodeGen
    Symbols --> CodeGen
    Functions --> CodeGen
    Renames --> CodeGen
    
    CodeGen --> HeaderFile
    CodeGen --> ImplFile
    CodeGen --> StubHeader
    CodeGen --> RegFile
```

The `PS2Recompiler` class orchestrates the entire pipeline, maintaining internal state maps for function categorization, decoded instructions, and name sanitization.

Sources: [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:24-74](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850]()

## Core Components

### PS2Recompiler Class Structure

The `PS2Recompiler` class coordinates the complete recompilation workflow through three public methods:

```mermaid
graph TB
    Init["initialize()"]
    Recomp["recompile()"]
    GenOut["generateOutput()"]
    
    Init --> LoadConfig["Load config.toml"]
    Init --> ParseELF["Parse ELF structure"]
    Init --> CreateDecoder["Create R5900Decoder"]
    Init --> CreateCodeGen["Create CodeGenerator"]
    Init --> ExtractBootstrap["Extract bootstrap info<br/>(entry, bss, gp)"]
    
    Recomp --> ProcessFuncs["Process each function"]
    ProcessFuncs --> CheckStub["isStubFunction()"]
    ProcessFuncs --> CheckSkip["shouldSkipFunction()"]
    ProcessFuncs --> DecodeFn["decodeFunction()"]
    Recomp --> DiscoverEntries["discoverAdditionalEntryPoints()"]
    
    GenOut --> RenameMap["Build m_functionRenames"]
    GenOut --> GenStubs["Generate stub wrappers"]
    GenOut --> GenHeader["generateFunctionHeader()"]
    GenOut --> GenImpls["Generate implementations"]
    GenOut --> GenRegister["Generate register_functions.cpp"]
    GenOut --> GenStubHeader["generateStubHeader()"]
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-850](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Internal State Maps

The recompiler maintains several internal state maps for tracking function categorization and metadata:

| Data Structure | Type | Purpose |
|---|---|---|
| `m_functions` | `std::vector<Function>` | All extracted functions with metadata |
| `m_symbols` | `std::vector<Symbol>` | Symbol table entries |
| `m_sections` | `std::vector<Section>` | ELF section information |
| `m_decodedFunctions` | `std::unordered_map<uint32_t, std::vector<Instruction>>` | Decoded instruction sequences keyed by start address |
| `m_skipFunctions` | `std::unordered_map<std::string, bool>` | Functions to wrap with TODO_NAMED |
| `m_skipFunctionStarts` | `std::unordered_set<uint32_t>` | Skip functions identified by address |
| `m_stubFunctions` | `std::unordered_set<std::string>` | Stub functions by name |
| `m_stubFunctionStarts` | `std::unordered_set<uint32_t>` | Stub functions by address |
| `m_stubHandlerBindingsByStart` | `std::unordered_map<uint32_t, std::string>` | Maps function addresses to handler names |
| `m_generatedStubs` | `std::map<uint32_t, std::string>` | Generated stub/skip wrapper code |
| `m_functionRenames` | `std::unordered_map<uint32_t, std::string>` | Sanitized C++ function names |
| `m_bootstrapInfo` | `CodeGenerator::BootstrapInfo` | Entry point, BSS range, and GP register |

Sources: [ps2xRecomp/include/ps2recomp/ps2_recompiler.h:44-63]()

### Function Selection and Categorization

Functions are selected for processing based on TOML configuration using the `FunctionSelector` syntax, which supports both name-based and address-based selection:

```mermaid
graph LR
    Input["Config Entry"]
    Parse["parseFunctionSelector()"]
    Selector["FunctionSelector struct"]
    
    Input --> Parse
    Parse --> Selector
    
    Selector --> Name["name: string"]
    Selector --> Start["start: optional<uint32_t>"]
    
    Name --> Example1["'functionName'"]
    Start --> Example2["'0x100000'"]
    Name -.-> Example3["'functionName@0x100000'"]
    Start -.-> Example3
```

The selector format supports three patterns:
- **Name only**: `"functionName"` - matches by symbol name
- **Address only**: `"0x100000"` - matches by start address (hex or decimal)
- **Name and address**: `"functionName@0x100000"` - matches by both

This selector is parsed by `parseFunctionSelector()` and used to populate `m_skipFunctions`, `m_stubFunctions`, and their corresponding address-based maps.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:194-236](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:699-735]()

### Function Classification Workflow

During `recompile()`, each function is classified into one of three categories:

```mermaid
graph TB
    Function["Function"]
    
    Function --> CheckStub{"isStubFunction()"}
    CheckStub -->|Yes| MarkStub["function.isStub = true"]
    CheckStub -->|No| CheckSkip{"shouldSkipFunction()"}
    
    CheckSkip -->|Yes| MarkSkip["function.isSkipped = true"]
    CheckSkip -->|No| Decode["decodeFunction()"]
    
    Decode -->|Success| MarkRecomp["function.isRecompiled = true"]
    Decode -->|Failure| MarkSkipFail["function.isSkipped = true"]
    
    MarkStub --> StubWrapper["Generate stub dispatch wrapper"]
    MarkSkip --> TodoWrapper["Generate TODO_NAMED wrapper"]
    MarkRecomp --> FullRecomp["Full C++ translation"]
```

Classification logic:
- **Stub functions**: Dispatch to runtime handlers in `ps2_syscalls::` or `ps2_stubs::` namespace
- **Skip functions**: Wrapped with `ps2_stubs::TODO_NAMED()` for unimplemented functionality
- **Recompiled functions**: Full instruction-by-instruction C++ translation

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:862-895](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1347-1369](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

## Recompilation Pipeline

### Initialization Sequence

The `initialize()` method establishes the complete processing context:

```mermaid
sequenceDiagram
    participant Main
    participant PR as "PS2Recompiler"
    participant CM as "m_configManager"
    participant EP as "m_elfParser"
    participant Maps as "Internal Maps"
    participant Decoder as "m_decoder"
    participant CodeGen as "m_codeGenerator"
    
    Main->>PR: initialize()
    PR->>CM: loadConfig()
    CM-->>PR: m_config (RecompilerConfig)
    
    PR->>Maps: Populate skip/stub maps
    Note over PR,Maps: Parse function selectors<br/>Build m_skipFunctions, m_stubFunctions<br/>Build m_stubHandlerBindingsByStart
    
    PR->>EP: parse()
    EP-->>PR: Success/Failure
    PR->>EP: loadGhidraFunctionMap() [optional]
    PR->>EP: extractFunctions()
    EP-->>PR: m_functions
    PR->>EP: extractSymbols()
    EP-->>PR: m_symbols
    PR->>EP: getSections()
    EP-->>PR: m_sections
    PR->>EP: getRelocations()
    EP-->>PR: m_relocations
    
    PR->>PR: Extract bootstrap info
    Note over PR: Find entry point, BSS range, _gp symbol
    
    PR->>Decoder: Create R5900Decoder
    PR->>CodeGen: Create CodeGenerator
    PR->>CodeGen: setRelocationCallNames()
    PR->>CodeGen: setBootstrapInfo()
    
    PR-->>Main: true (success)
```

The initialization process builds several critical mappings:
- **Skip/stub function maps**: Populated from `m_config.skipFunctions` and `m_config.stubImplementations` arrays
- **Stub handler bindings**: Maps function addresses to specific handler names for dispatch resolution
- **Relocation call names**: Maps instruction addresses to symbol names for call resolution
- **Bootstrap info**: Extracts entry point, BSS memory range, and global pointer register value

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-850]()

### Function Decoding Process

The `decodeFunction()` method processes each 4-byte instruction in the function's address range, applying patches and MMIO annotations:

```mermaid
graph TB
    Start["decodeFunction(Function&)"]
    Start --> Loop["For address in [start, end)"]
    
    Loop --> ValidCheck["m_elfParser->isValidAddress()"]
    ValidCheck -->|Invalid| Truncate["Truncate and return"]
    ValidCheck -->|Valid| Read["readWord(address)"]
    
    Read --> CheckPatch{"m_config.patches<br/>contains address?"}
    CheckPatch -->|Yes| ClassifyPatch["classifyPatchedInstruction()"]
    ClassifyPatch --> ShouldApply{"shouldApplyConfiguredPatch()?"}
    ShouldApply -->|Yes| ApplyPatch["Use patched value"]
    ShouldApply -->|No| UseOriginal["Use original"]
    CheckPatch -->|No| UseOriginal
    
    ApplyPatch --> Decode["m_decoder->decodeInstruction()"]
    UseOriginal --> Decode
    
    Decode --> CheckMmio{"m_config.mmioByInstructionAddress<br/>contains address?"}
    CheckMmio -->|Yes| SetMmio["inst.isMmio = true<br/>inst.mmioAddress = ..."]
    CheckMmio -->|No| Store["instructions.push_back(inst)"]
    SetMmio --> Store
    
    Store --> Loop
    
    Loop --> Done["m_decodedFunctions[start] = instructions"]
    Done --> Return["return true"]
```

Patch classification determines whether to apply a configured patch based on instruction type:
- **Syscall patches**: Controlled by `config.patchSyscalls`
- **COP0 patches**: Controlled by `config.patchCop0`
- **Cache patches**: Controlled by `config.patchCache`
- **Generic patches**: Always applied

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1265-1345](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:80-119]()

## Function Discovery System

### Additional Entry Point Discovery

The recompiler performs multi-pass entry point discovery to identify jump table targets and mid-function entry points that are not captured by ELF symbol tables:

```mermaid
graph TB
    Start["discoverAdditionalEntryPoints()"]
    Start --> Impl["discoverAdditionalEntryPointsImpl()"]
    
    Impl --> BuildExisting["Build existingStarts set"]
    Impl --> WhileLoop["while (true)"]
    
    WhileLoop --> ScanFuncs["Scan all recompiled functions"]
    ScanFuncs --> CheckJumps["Find J/JAL instructions"]
    CheckJumps --> DecodeTarget["decodeAbsoluteJumpTarget()"]
    
    DecodeTarget --> Validate{"Valid executable address?<br/>Not in existingStarts?"}
    Validate -->|No| NextInst["Next instruction"]
    Validate -->|Yes| FindContainer["findContainingFunction()"]
    
    FindContainer --> InSameFunc{"target in same function?"}
    InSameFunc -->|Yes| SkipInternal["Skip (internal branch)"]
    InSameFunc -->|No| CreateEntry["Create entry_0xXXXX function"]
    
    CreateEntry --> SliceOrDecode{"Contained in<br/>existing function?"}
    SliceOrDecode -->|Yes| Slice["Slice instructions from container"]
    SliceOrDecode -->|No| DecodeNew["decodeFunction(entry)"]
    
    Slice --> AddToNew["Add to newEntries"]
    DecodeNew --> AddToNew
    
    NextInst --> CheckMore{"More instructions?"}
    CheckMore -->|Yes| ScanFuncs
    CheckMore -->|No| CheckNewEntries{"newEntries empty?"}
    
    CheckNewEntries -->|Yes| Break["break"]
    CheckNewEntries -->|No| MergeEntries["Merge into m_functions<br/>Update existingStarts"]
    
    MergeEntries --> WhileLoop
    
    Break --> Reslice["resliceEntryFunctionsImpl()"]
    Reslice --> Return["Return stats"]
```

Discovery algorithm details:
- **Static jump target extraction**: Analyzes `J` and `JAL` instructions to find compile-time target addresses
- **Containment checking**: Determines if targets lie within existing function boundaries
- **Internal vs external targets**: Internal branches are handled as labels; external targets become new functions
- **Multi-pass discovery**: Iterates until no new entry points are found
- **Instruction slicing**: Entry points within existing functions share decoded instructions

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1241-1263]()

### Function Reslicing

After discovery, entry functions are resliced to ensure proper boundary alignment:

```mermaid
graph TB
    Start["resliceEntryFunctionsImpl()"]
    Start --> BuildBounds["Build boundaryStarts from all functions"]
    
    BuildBounds --> ForEach["For each entry_* function"]
    ForEach --> FindContainer["findContainingFunction()"]
    
    FindContainer --> DetermineEnd["Determine sliceEndAddress"]
    DetermineEnd --> SetEnd["min(containingEnd, nextBoundaryStart)"]
    
    SetEnd --> FindSource{"Has containing function?"}
    FindSource -->|Yes| GetContaining["Use containing function's instructions"]
    FindSource -->|No| GetOwn["Use own decoded instructions"]
    
    GetContaining --> SliceRange["Slice from start to sliceEndAddress"]
    GetOwn --> SliceRange
    
    SliceRange --> UpdateDecoded["m_decodedFunctions[start] = sliced"]
    UpdateDecoded --> UpdateEnd["function.end = sliceEndAddress"]
    
    UpdateEnd --> CountChange{"Changed?"}
    CountChange -->|Yes| IncrCount["++reslicedCount"]
    CountChange -->|No| NextFunc["Next function"]
    IncrCount --> NextFunc
    
    NextFunc --> ForEach
    
    ForEach --> Return["Return reslicedCount"]
```

Reslicing ensures that:
- Entry functions have correct end boundaries
- No instruction overlap between adjacent functions
- Decoded instruction sequences are properly segmented

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:520-678]()

## Stub and Skip Function Generation

### Stub Dispatch Wrapper Generation

Stub functions dispatch to runtime handler implementations in the `ps2_syscalls::` or `ps2_stubs::` namespaces:

```mermaid
graph TB
    GenStub["Generate stub wrapper for function"]
    GenStub --> SavePC["Save entry PC: __entryPc = ctx->pc"]
    
    SavePC --> ResolveHandler["Resolve handler name"]
    ResolveHandler --> CheckBinding{"m_stubHandlerBindingsByStart<br/>has binding?"}
    CheckBinding -->|Yes| UseBinding["Use configured binding"]
    CheckBinding -->|No| UseFuncName["Use function.name"]
    
    UseBinding --> ResolveSyscall["ps2_runtime_calls::resolveSyscallName()"]
    UseFuncName --> ResolveSyscall
    
    ResolveSyscall --> CheckSyscall{"Found syscall?"}
    CheckSyscall -->|Yes| CallSyscall["ps2_syscalls::handlerName(...)"]
    CheckSyscall -->|No| ResolveStub["ps2_runtime_calls::resolveStubName()"]
    
    ResolveStub --> CheckStubName{"Found stub?"}
    CheckStubName -->|Yes| CallStub["ps2_stubs::handlerName(...)"]
    CheckStubName -->|No| CallTODO["ps2_stubs::TODO_NAMED(dispatchName, ...)"]
    
    CallSyscall --> CheckPCChanged{"ctx->pc == __entryPc?"}
    CallStub --> CheckPCChanged
    CallTODO --> CheckPCChanged
    
    CheckPCChanged -->|Yes| SetReturn["ctx->pc = getRegU32(ctx, 31)"]
    CheckPCChanged -->|No| KeepPC["Handler modified PC, keep it"]
    
    SetReturn --> StoreCode["m_generatedStubs[start] = wrapper"]
    KeepPC --> StoreCode
```

The generated wrapper structure:
```cpp
void func_name_0xADDRESS(uint8_t* rdram, R5900Context* ctx, PS2Runtime *runtime) {
    const uint32_t __entryPc = ctx->pc;
    ps2_syscalls::HandlerName(rdram, ctx, runtime); // or ps2_stubs::, or TODO_NAMED
    if (ctx->pc == __entryPc) {
        ctx->pc = getRegU32(ctx, 31);  // Return to caller
    }
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

### Skip Function TODO Wrapper Generation

Skip functions are wrapped with `TODO_NAMED` to indicate unimplemented functionality:

```mermaid
graph TB
    SkipFunc["function.isSkipped = true"]
    SkipFunc --> GenWrapper["Generate TODO wrapper"]
    
    GenWrapper --> SavePC["Save __entryPc"]
    GenWrapper --> CallTODO["ps2_stubs::TODO_NAMED(function.name, ...)"]
    CallTODO --> CheckPC["Check if PC unchanged"]
    CheckPC --> SetReturn["Set return PC if unchanged"]
    
    SetReturn --> Store["Store in m_generatedStubs"]
```

The TODO wrapper logs the unimplemented function name at runtime and allows the system to continue execution with a default return behavior.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:991-993]()

## Output Generation

### File Generation Workflow

The `generateOutput()` method generates all output files:

```mermaid
graph TB
    Start["generateOutput()"]
    Start --> BuildRenames["Build m_functionRenames map"]
    BuildRenames --> SanitizeNames["Sanitize function names<br/>sanitizeFunctionName()"]
    
    SanitizeNames --> CheckBootstrap{"m_bootstrapInfo.valid?"}
    CheckBootstrap -->|Yes| SetEntryName["Set bootstrapInfo.entryName"]
    CheckBootstrap -->|No| GenStubCode["Generate stub/skip wrappers"]
    SetEntryName --> GenStubCode
    
    GenStubCode --> PopulateStubs["Populate m_generatedStubs map"]
    
    PopulateStubs --> GenHeader["generateFunctionHeader()"]
    GenHeader --> OutputHeader["ps2_recompiled_functions.h"]
    
    GenHeader --> CheckMode{"config.singleFileOutput?"}
    CheckMode -->|Yes| CombinedFile["Generate combined file"]
    CheckMode -->|No| IndividualFiles["Generate individual files"]
    
    CombinedFile --> WriteCombined["ps2_recompiled_functions.cpp"]
    IndividualFiles --> WriteIndividual["func_name_0xADDR.cpp"]
    
    WriteCombined --> GenReg["m_codeGenerator->generateFunctionRegistration()"]
    WriteIndividual --> GenReg
    
    GenReg --> WriteReg["register_functions.cpp"]
    WriteReg --> GenStubHdr["generateStubHeader()"]
    GenStubHdr --> WriteStubHdr["ps2_recompiled_stubs.h"]
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Function Name Sanitization

Function names from ELF symbols must be sanitized to valid C++ identifiers:

```mermaid
graph TB
    Input["Function name"]
    Input --> SanitizeBody["sanitizeIdentifierBody()"]
    
    SanitizeBody --> ReplaceChars["Replace non-alnum chars with '_'"]
    ReplaceChars --> CheckFirst["Ensure first char is alpha or '_'"]
    
    CheckFirst --> CheckMain{"name == 'main'?"}
    CheckMain -->|Yes| UsePS2Main["Return 'ps2_main'"]
    CheckMain -->|No| CheckKeyword{"In kKeywords set?"}
    
    CheckKeyword -->|Yes| PrefixPS2["Return 'ps2_' + name"]
    CheckKeyword -->|No| CheckReserved["isReservedCxxIdentifier()?"]
    
    CheckReserved -->|Yes| PrefixPS2
    CheckReserved -->|No| AddressSuffix["Append '_0x' + hex(start)"]
    
    PrefixPS2 --> AddressSuffix
    UsePS2Main --> AddressSuffix
    
    AddressSuffix --> Store["m_functionRenames[start] = name"]
```

Sanitization rules:
- Replace invalid characters with underscores
- Prefix with underscore if starting with digit
- Rename `main` to `ps2_main` to avoid conflict
- Prefix C++ keywords with `ps2_`
- Prefix reserved identifiers (`__*`, `_[A-Z]*`) with `ps2_`
- Append `_0x{address}` suffix for uniqueness

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:30-73](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1431-1450](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:920-950]()

### Generated File Structure

The recompilation produces multiple output files:

| File | Purpose | Generated By | Content |
|---|---|---|---|
| `ps2_recompiled_functions.h` | Function declarations | `generateFunctionHeader()` | Forward declarations for all functions with signature `void func(uint8_t* rdram, R5900Context* ctx, PS2Runtime *runtime)` |
| `ps2_recompiled_functions.cpp` | Combined implementation | `generateOutput()` (single-file mode) | All recompiled functions and stubs in one file |
| `func_name_0xADDR.cpp` | Individual implementations | `generateOutput()` (multi-file mode) | One function per file |
| `ps2_recompiled_stubs.h` | Stub declarations | `generateStubHeader()` | Forward declarations for stub and skip wrapper functions |
| `register_functions.cpp` | Function registration | `m_codeGenerator->generateFunctionRegistration()` | Calls to `registerAllFunctions()` to populate runtime dispatch table |

Single-file vs multi-file mode is controlled by `config.singleFileOutput`:
- **Single-file mode**: All functions written to `ps2_recompiled_functions.cpp`, faster compilation
- **Multi-file mode**: Each function in separate `.cpp` file, better incremental builds

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1037-1131](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1201-1238](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1150-1199]()

## Configuration System

### TOML Configuration Processing

The recompiler accepts TOML configuration files that control various aspects of the recompilation process:

```mermaid
graph LR
    A["TOML Config"] --> B[ConfigManager]
    B --> C[RecompilerConfig]
    C --> D["skipFunctions"]
    C --> E["patches"]
    C --> F["inputPath"]
    C --> G["outputPath"]
    C --> H["singleFileOutput"]
```

Configuration options directly influence the recompilation behavior, allowing selective function processing and instruction patching.

Sources: [ps2xRecomp/src/ps2_recompiler.cpp:14-28](), [ps2xRecomp/src/ps2_recompiler.cpp:240-245]()

### Function Filtering and Patching

The system supports runtime function filtering and instruction-level patching:

```mermaid
graph TB
    A["Function Processing"] --> B["shouldSkipFunction()"]
    B -->|Check| C["m_skipFunctions map"]
    C -->|Found| D["Skip Function"]
    C -->|Not Found| E["Process Function"]
    
    E --> F["Read Instruction"]
    F --> G["Check patches map"]
    G -->|Patch Found| H["Apply Patch"]
    G -->|No Patch| I["Use Original"]
    H --> J["Decode Modified"]
    I --> J
```

This flexibility allows for targeted modification of specific functions or instructions without modifying the source ELF file.

Sources: [ps2xRecomp/src/ps2_recompiler.cpp:264-267](), [ps2xRecomp/src/ps2_recompiler.cpp:240-245]()

---

