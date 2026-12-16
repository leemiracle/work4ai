<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 4 ps2xAnalyzer: ELF Analysis and Configuration · fetched 2026-11-16 -->

# ps2xAnalyzer: ELF Analysis and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)

</details>



## Purpose and Scope

The ps2xAnalyzer component performs automated static analysis of PS2 ELF binaries to extract metadata, identify code patterns, and generate an initial configuration file for the recompiler. This analysis phase helps bridge the gap between raw machine code and a structured recompilation strategy by detecting library functions, control flow patterns, jump tables, and other PS2-specific constructs.

This page covers the analyzer's architecture, analysis algorithms, and configuration generation. For the actual recompilation process that consumes this configuration, see [ps2xRecomp: Static Recompilation System](#5). For the configuration file format details, see [Configuration File Format](#4.2). For the detailed analysis process, see [ELF Analysis Process](#4.1).

## Analyzer Architecture

The `ElfAnalyzer` class coordinates multiple analysis passes over a PS2 ELF binary, accumulating metadata that informs recompilation decisions.

```mermaid
graph TB
    subgraph "Input Layer"
        ELF["PS2 ELF Binary"]
        GhidraCSV["Ghidra Function Map<br/>(Optional CSV)"]
    end
    
    subgraph "ElfAnalyzer Class"
        Parser["ElfParser<br/>m_elfParser"]
        Decoder["R5900Decoder<br/>m_decoder"]
        
        Analyzer["ElfAnalyzer<br/>Main Coordinator"]
        
        Analyzer --> Parser
        Analyzer --> Decoder
    end
    
    subgraph "Analysis Passes"
        Entry["analyzeEntryPoint()"]
        DataUse["analyzeDataUsage()"]
        Patches["identifyPotentialPatches()"]
        CFG["analyzeControlFlow()"]
        JumpTbl["detectJumpTables()"]
        LibFunc["analyzeLibraryFunctions()"]
        Perf["analyzePerformanceCriticalPaths()"]
        Recur["identifyRecursiveFunctions()"]
        RegUse["analyzeRegisterUsage()"]
        Sig["analyzeFunctionSignatures()"]
        OptPatch["optimizePatches()"]
    end
    
    subgraph "Internal State"
        Functions["m_functions<br/>Function List"]
        Symbols["m_symbols<br/>Symbol Table"]
        Sections["m_sections<br/>Section Info"]
        Relocs["m_relocations<br/>Relocation Table"]
        
        LibSet["m_libFunctions<br/>Stub Candidates"]
        SkipSet["m_skipFunctions<br/>Skip Candidates"]
        PatchMap["m_patches<br/>Instruction Patches"]
        JumpTables["m_jumpTables<br/>Jump Table Info"]
        MMIO["m_mmioByInstructionAddress<br/>MMIO Access Map"]
    end
    
    subgraph "Output"
        TOML["config.toml<br/>Recompiler Configuration"]
    end
    
    ELF --> Parser
    GhidraCSV -.-> Analyzer
    Parser --> Functions
    Parser --> Symbols
    Parser --> Sections
    Parser --> Relocs
    
    Decoder --> Entry
    Decoder --> DataUse
    Decoder --> Patches
    Decoder --> CFG
    Decoder --> JumpTbl
    Decoder --> Perf
    Decoder --> Recur
    Decoder --> RegUse
    Decoder --> Sig
    
    Entry --> LibSet
    Entry --> SkipSet
    LibFunc --> LibSet
    LibFunc --> SkipSet
    DataUse --> MMIO
    Patches --> PatchMap
    JumpTbl --> JumpTables
    OptPatch --> PatchMap
    OptPatch --> SkipSet
    
    LibSet --> TOML
    SkipSet --> TOML
    PatchMap --> TOML
    JumpTables --> TOML
    MMIO --> TOML
    
    Analyzer -.->|"analyze()"| Entry
    Entry --> DataUse
    DataUse --> Patches
    Patches --> CFG
    CFG --> JumpTbl
    JumpTbl --> Perf
    Perf --> Recur
    Recur --> RegUse
    RegUse --> Sig
    Sig --> LibFunc
    LibFunc --> OptPatch
    
    Analyzer -.->|"generateToml()"| TOML
```

**Analyzer Component Structure and Data Flow**

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:30-91]()

## Core Analysis Pipeline

The `analyze()` method orchestrates a sequence of specialized analysis passes, each building on the results of previous passes.

```mermaid
sequenceDiagram
    participant Client
    participant Analyzer as ElfAnalyzer
    participant Parser as ElfParser
    participant Decoder as R5900Decoder
    participant State as Internal State
    
    Client->>Analyzer: analyze()
    Analyzer->>Parser: parse()
    Parser-->>Analyzer: success/failure
    
    Analyzer->>Parser: extractFunctions()
    Parser-->>State: m_functions
    
    Analyzer->>Parser: extractSymbols()
    Parser-->>State: m_symbols
    
    Analyzer->>Parser: getSections()
    Parser-->>State: m_sections
    
    Analyzer->>Parser: getRelocations()
    Parser-->>State: m_relocations
    
    Note over Analyzer: Begin Analysis Passes
    
    Analyzer->>Analyzer: analyzeEntryPoint()
    Note over Analyzer: Identifies entry function<br/>Forces recompilation<br/>Detects system calls
    
    Analyzer->>Analyzer: analyzeDataUsage()
    Note over Analyzer: Tracks global data<br/>Detects MMIO access<br/>Identifies array patterns
    
    Analyzer->>Analyzer: identifyPotentialPatches()
    Note over Analyzer: Finds self-modifying code<br/>Records patch candidates
    
    Analyzer->>Analyzer: analyzeControlFlow()
    Note over Analyzer: Builds CFGs<br/>Maps function calls
    
    Analyzer->>Analyzer: detectJumpTables()
    Note over Analyzer: Switch statement detection<br/>Records table entries
    
    Analyzer->>Analyzer: analyzePerformanceCriticalPaths()
    Note over Analyzer: Identifies tight loops<br/>Flags SIMD usage
    
    Analyzer->>Analyzer: identifyRecursiveFunctions()
    Note over Analyzer: SCC detection<br/>Mutual recursion
    
    Analyzer->>Analyzer: analyzeRegisterUsage()
    Note over Analyzer: Calling convention<br/>Stack frame detection
    
    Analyzer->>Analyzer: analyzeFunctionSignatures()
    Note over Analyzer: Parameter counting<br/>Return value detection
    
    Analyzer->>Analyzer: analyzeLibraryFunctions()
    Note over Analyzer: Classify stubs vs skips<br/>Known library patterns
    
    Analyzer->>Analyzer: optimizePatches()
    Note over Analyzer: Consolidate patches<br/>Suggest skip candidates
    
    loop For Each Function
        Analyzer->>Analyzer: categorizeFunction()
        alt Library Function
            Analyzer-->>State: m_libFunctions.insert()
        else System Function
            Analyzer-->>State: m_skipFunctions.insert()
        else Regular Function
            Analyzer->>Decoder: decodeFunction()
            Decoder-->>State: func.instructions
        end
    end
    
    Analyzer-->>Client: analysis complete
```

**Analysis Pass Execution Sequence**

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91]()

## Key Data Structures

The analyzer maintains several internal maps and sets that accumulate classification decisions across analysis passes.

| Data Structure | Type | Purpose | Populated By |
|---|---|---|---|
| `m_functions` | `std::vector<Function>` | All extracted functions | ElfParser |
| `m_symbols` | `std::vector<Symbol>` | Symbol table entries | ElfParser |
| `m_sections` | `std::vector<Section>` | ELF section metadata | ElfParser |
| `m_relocations` | `std::vector<Relocation>` | Relocation entries | ElfParser |
| `m_libFunctions` | `std::unordered_set<std::string>` | Functions to stub | `analyzeLibraryFunctions()`, `categorizeFunction()` |
| `m_skipFunctions` | `std::unordered_set<std::string>` | Functions to skip | `analyzeLibraryFunctions()`, `optimizePatches()` |
| `m_patches` | `std::map<uint32_t, uint32_t>` | Address → replacement instruction | `identifyPotentialPatches()` |
| `m_patchReasons` | `std::map<uint32_t, std::string>` | Address → reason string | `identifyPotentialPatches()` |
| `m_jumpTables` | `std::vector<JumpTable>` | Detected jump tables | `detectJumpTables()` |
| `m_mmioByInstructionAddress` | `std::map<uint32_t, uint32_t>` | Instruction addr → MMIO addr | `analyzeDataUsage()` |
| `m_functionCFGs` | `std::map<uint32_t, CFG>` | Function start → control flow graph | `analyzeControlFlow()` |
| `m_functionCalls` | `std::map<uint32_t, std::vector<FunctionCall>>` | Caller → callees | `analyzeControlFlow()` |
| `m_functionDataUsage` | `std::map<std::string, std::set<std::string>>` | Function → data symbols | `analyzeDataUsage()` |
| `m_commonDataAccess` | `std::map<uint32_t, std::string>` | Address → data name | `analyzeDataUsage()` |
| `m_forceRecompileStarts` | `std::unordered_set<uint32_t>` | Functions to force recompile | `analyzeEntryPoint()` |
| `m_knownLibNames` | `std::unordered_set<std::string>` | Known library function names | `initializeLibraryFunctions()` |

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1-1900]()

## Entry Point Analysis

The `analyzeEntryPoint()` method locates the program's main entry function and analyzes its early behavior to identify system initialization functions.

```mermaid
flowchart TD
    Start["analyzeEntryPoint()"] --> GetEntry["getEntryPoint()<br/>from ELF header"]
    GetEntry --> FindFunc["findEntryFunctionIndexForHeuristics()"]
    
    FindFunc -->|Found| MarkRecomp["m_forceRecompileStarts.insert()"]
    FindFunc -->|Not Found| TryFallback["findFallbackEntryFunctionIndexForHeuristics()<br/>Try 0x100000 or 0x80100000"]
    
    TryFallback -->|Found| MarkRecomp
    TryFallback -->|Not Found| Done["End"]
    
    MarkRecomp --> RemoveSkip["m_skipFunctions.erase()<br/>Entry function name"]
    RemoveSkip --> DecodeEntry["decodeFunction()<br/>Entry instructions"]
    
    DecodeEntry --> LoopInst["For each instruction"]
    
    LoopInst --> CheckJAL{"Opcode == JAL?"}
    CheckJAL -->|Yes| DecodeTarget["decodeAbsoluteJumpTarget()"]
    CheckJAL -->|No| LoopInst
    
    DecodeTarget --> FindTarget["Find function at target"]
    FindTarget -->|Found| CheckSystem{"isSystemFunction()?<br/>hasReliableSymbolName()?"}
    
    CheckSystem -->|Yes| AddSkip["m_skipFunctions.insert()<br/>System function name"]
    CheckSystem -->|No| LoopInst
    
    AddSkip --> LoopInst
    LoopInst --> Done
```

**Entry Point Analysis Logic Flow**

The analyzer prioritizes the ELF header entry point but falls back to common PS2 load addresses (0x100000 or 0x80100000) if the header value is unmapped. Early JAL instructions from the entry point are examined to detect system initialization calls.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:387-443](), [ps2xAnalyzer/src/elf_analyzer.cpp:353-385]()

## Library Function Classification

The `analyzeLibraryFunctions()` and `categorizeFunction()` methods classify functions into three categories: **library stubs**, **system skips**, and **regular recompilable code**.

### Classification Algorithm

```mermaid
flowchart TD
    Start["For each Symbol/Function"] --> HasName{"hasReliableSymbolName()?"}
    
    HasName -->|No| Next["Skip classification"]
    HasName -->|Yes| CheckLib{"isLibraryFunction()?"}
    
    CheckLib -->|Yes| AddLib["m_libFunctions.insert()"]
    CheckLib -->|No| CheckSys{"isSystemFunction()?"}
    
    CheckSys -->|Yes| AddSkip["m_skipFunctions.insert()"]
    CheckSys -->|No| Next
    
    AddLib --> Next
    AddSkip --> Next
    Next --> Done["Continue to next"]
    
    subgraph "isLibraryFunction() Checks"
        LibChecks["• Known C stdlib name<br/>• hasPs2ApiPrefix()<br/>• Pattern matching:<br/>  - 'sce.*'<br/>  - 'sif.*'<br/>  - 'lib.*'"]
    end
    
    subgraph "isSystemFunction() Checks"
        SysChecks["• System prefixes:<br/>  - '__'<br/>  - '_start'<br/>  - 'kernel'<br/>• Hardware related:<br/>  - 'dma.*'<br/>  - 'gs.*'<br/>  - 'vu.*'<br/>  - 'cop.*'"]
    end
    
    CheckLib -.-> LibChecks
    CheckSys -.-> SysChecks
```

**Function Classification Decision Tree**

### Known Library Functions

The analyzer includes a comprehensive list of standard C library functions that are automatically classified as stubs:

- **I/O**: `printf`, `sprintf`, `fprintf`, `scanf`, `puts`, `fopen`, `fread`, `fwrite`, etc.
- **Memory**: `malloc`, `free`, `calloc`, `realloc`, `memcpy`, `memset`, `memmove`, etc.
- **String**: `strcpy`, `strcat`, `strcmp`, `strlen`, `strstr`, `strchr`, `strtok`, etc.
- **Math**: `sqrt`, `pow`, `sin`, `cos`, `tan`, `floor`, `ceil`, `abs`, etc.
- **Time**: `time`, `clock`, `gettimeofday`, `nanosleep`, etc.
- **Process**: `exit`, `abort`, `system`, `fork`, `waitpid`, etc.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:302-351](), [ps2xAnalyzer/src/elf_analyzer.cpp:445-483]()

## Jump Table Detection

The `detectJumpTables()` method identifies switch statement implementations through pattern matching on instruction sequences.

### Detection Pattern

Jump tables on PS2 typically follow this pattern:
1. `SLTIU` - bounds check: `if (index < numEntries)`
2. `BNE/BEQ` - conditional branch to default case
3. `LUI` + `ADDIU/ORI` - load table base address
4. `LW/LD` - index into table: `target = table[index]`
5. `JR` - indirect jump to target

```mermaid
flowchart TD
    Start["For each function"] --> ScanInst["Scan decoded instructions"]
    
    ScanInst --> FindSLTIU{"Find SLTIU<br/>instruction"}
    FindSLTIU -->|Not Found| Next["Next function"]
    FindSLTIU -->|Found| CheckBranch{"Next is BNE/BEQ?"}
    
    CheckBranch -->|No| ScanInst
    CheckBranch -->|Yes| ScanLoad["Scan next 10 instructions<br/>for LW/LD + JR pair"]
    
    ScanLoad --> FindPair{"Found LW/LD + JR<br/>with matching register?"}
    FindPair -->|No| ScanInst
    FindPair -->|Yes| ExtractEntries["numEntries = SLTIU.immediate"]
    
    ExtractEntries --> FindBase["Backtrack to find<br/>LUI + ADDIU/ORI<br/>for base address"]
    
    FindBase -->|Found| TryBuild["tryBuildTable()<br/>Read table entries<br/>Validate code targets"]
    FindBase -->|Not Found| ScanInst
    
    TryBuild --> Validate{"Valid table?<br/>• >= 2 entries<br/>• >= 2 code targets<br/>• 50%+ valid ratio"}
    
    Validate -->|Yes| AddTable["m_jumpTables.push_back()"]
    Validate -->|No| ScanInst
    
    AddTable --> ScanInst
    ScanInst --> Done["End"]
```

**Jump Table Detection Algorithm**

The algorithm validates detected tables by reading entries from memory and checking whether they point to valid code sections. It supports both 4-byte (LW) and 8-byte (LD) table strides.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1135-1169](), [ps2xAnalyzer/src/elf_analyzer.cpp:884-1133]()

## MMIO and Data Access Detection

The `analyzeDataUsage()` method tracks memory accesses to identify MMIO operations and global data usage patterns.

### MMIO Address Ranges

| Range | Purpose |
|---|---|
| `0x10000000 - 0x14000000` | I/O registers (GS, VIF, DMA, etc.) |
| `0x70000000 - 0x70004000` | Scratchpad RAM |

### Detection Strategy

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> ScanMem["Scan memory instructions<br/>LW, SW, LB, SB, LH, SH, LQ, SQ"]
    
    ScanMem --> CheckGP{"Base register == $gp?"}
    CheckGP -->|Yes| CalcGP["targetAddr = gpValue + offset"]
    CheckGP -->|No| CheckLUI["Look for LUI pattern"]
    
    CalcGP --> FindSym["Find symbol at targetAddr"]
    FindSym --> RecordUsage["m_functionDataUsage[func][symbol]"]
    
    CheckLUI --> BackTrack["Backtrack up to 5 instructions<br/>Find LUI for base register"]
    BackTrack -->|Found| CalcLUI["targetAddr = (LUI.imm << 16) + offset"]
    BackTrack -->|Not Found| ScanMem
    
    CalcLUI --> CheckMMIO{"targetAddr in<br/>MMIO range?"}
    CheckMMIO -->|Yes| RecordMMIO["m_mmioByInstructionAddress[inst] = targetAddr"]
    CheckMMIO -->|No| CheckSection{"targetAddr in<br/>data section?"}
    
    RecordMMIO --> ScanMem
    CheckSection -->|Yes| RecordUsage
    CheckSection -->|No| ScanMem
    
    RecordUsage --> ScanMem
    ScanMem --> CommonData["Aggregate accesses<br/>Identify common data<br/>(>3 functions)"]
    
    CommonData --> Done["End"]
```

**Data Access Pattern Detection**

The analyzer specifically detects direct memory addressing patterns (LUI + ADDIU/ORI combinations) and MMIO accesses, which require special handling during recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:485-679]()

## Patch Identification

The `identifyPotentialPatches()` method detects code patterns that require patching, primarily self-modifying code sequences.

### Self-Modifying Code Detection

The analyzer looks for the pattern:
1. `SW` - store word to code address
2. `J/JAL` - jump/call instruction immediately after

This pattern indicates potential runtime code modification, which cannot be preserved in static recompilation.

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> ScanPair["Scan instruction pairs"]
    
    ScanPair --> CheckSW{"Current == SW?"}
    CheckSW -->|No| ScanPair
    CheckSW -->|Yes| CheckNext{"Next == J or JAL?"}
    
    CheckNext -->|No| ScanPair
    CheckNext -->|Yes| ResolveAddr["tryResolveBasePlusOffset()<br/>Calculate store target"]
    
    ResolveAddr -->|Failed| ScanPair
    ResolveAddr -->|Success| CheckCode{"isCodeAddress()?<br/>Target in .text?"}
    
    CheckCode -->|No| ScanPair
    CheckCode -->|Yes| CheckJump{"Jump target also<br/>in code section?"}
    
    CheckJump -->|No| ScanPair
    CheckJump -->|Yes| RecordPatch["m_patches[storeAddr] = 0x00000000<br/>m_patchReasons[...] = 'Self-modifying code'"]
    
    RecordPatch --> ScanPair
    ScanPair --> Done["End"]
```

**Self-Modifying Code Detection Logic**

Detected patches are recorded as NOPs (0x00000000) in the configuration, preventing the self-modification behavior which is incompatible with static recompilation.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:681-699](), [ps2xAnalyzer/src/elf_analyzer.cpp:701-743]()

## Configuration Generation

The `generateToml()` method produces a TOML configuration file containing all analysis results and policy settings.

### TOML Structure

```toml
[general]
input = "path/to/game.elf"
ghidra_output = ""
output = "output/"
single_file_output = false
patch_syscalls = false
patch_cop0 = true
patch_cache = true

stubs = [
  "functionName",
  "anotherFunction@0x00123456",  # Address-qualified selector
]

skip = [
  "systemFunction",
]

[mmio]
"0x00100234" = "0x10008000"  # Instruction addr -> MMIO addr

[[jump_tables.table]]
address = "0x00200000"
entries = [
  { index = 0, target = "0x00200100" },
  { index = 1, target = "0x00200200" },
]

[patches]
instructions = [
  { address = "0x00100004", value = "0x00000000" },  # NOP patch
]

[performance]
critical = [
  "renderFunction",  # Uses SIMD instructions
  "physicsLoop",     # Contains heavy loops
]
```

### Address-Qualified Function Selectors

When multiple functions share the same name, the analyzer generates address-qualified selectors using the format `name@0xADDRESS`:

```cpp
auto makeSelector = [&](const std::string &name, uint32_t start) -> std::string
{
    if (functionNameCounts[name] <= 1) {
        return name;  // Unique name, no qualification needed
    }
    
    // Multiple functions with same name
    std::stringstream selector;
    selector << name << "@0x"
             << std::hex << std::uppercase << std::setw(8) << std::setfill('0')
             << start;
    return selector.str();
};
```

This ensures unambiguous function identification in stripped or duplicate-symbol ELFs.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:93-300](), [ps2xAnalyzer/src/elf_analyzer.cpp:151-164]()

## Performance Analysis

The `analyzePerformanceCriticalPaths()` method identifies functions that may require optimization attention.

### Critical Path Indicators

| Indicator | Detection Method | Significance |
|---|---|---|
| Tight loops | Backward branch with < 20 instructions | High iteration count likely |
| MMI instructions | PS2 SIMD operations | Vector processing |
| VU0 macro mode | COP2 instructions | Vector unit usage |
| Recursive calls | SCC detection in call graph | Stack-intensive |
| Heavy register usage | > 16 registers read/written | Complex computation |

```mermaid
flowchart TD
    Start["analyzePerformanceCriticalPaths()"] --> ScanFunc["For each function"]
    
    ScanFunc --> DecodeF["decodeFunction()"]
    DecodeF --> ScanInst["Scan instructions"]
    
    ScanInst --> CheckBranch{"Is branch<br/>instruction?"}
    CheckBranch -->|No| ScanInst
    CheckBranch -->|Yes| CalcTarget["targetAddr = addr + 4 + (offset << 2)"]
    
    CalcTarget --> CheckBack{"targetAddr < inst.address?<br/>(Backward branch)"}
    CheckBack -->|No| ScanInst
    CheckBack -->|Yes| CalcSize["loopSize = (addr - target) / 4 + 1"]
    
    CalcSize --> CheckTight{"loopSize < 20?"}
    CheckTight -->|No| ScanInst
    CheckTight -->|Yes| ReportLoop["Report tight loop"]
    
    ReportLoop --> CheckMMI["Scan loop body<br/>for MMI/VU instructions"]
    CheckMMI -->|Found| ReportSIMD["Flag SIMD usage"]
    CheckMMI -->|Not Found| ScanInst
    
    ReportSIMD --> ScanInst
    ScanInst --> Done["End"]
```

**Performance-Critical Path Detection**

Functions flagged as performance-critical are included in the `[performance]` section of the generated TOML for manual review.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1171-1225]()

## Recursive Function Detection

The `identifyRecursiveFunctions()` method uses Tarjan's strongly connected components (SCC) algorithm to detect both direct and mutual recursion.

### SCC Algorithm

```mermaid
flowchart TD
    Start["Build call graph<br/>(eligible functions only)"] --> TarjanInit["Initialize index/lowlink maps"]
    
    TarjanInit --> ForEach["For each unvisited node"]
    ForEach --> Strongconnect["strongconnect(node)"]
    
    Strongconnect --> SetIndex["index[v] = currentIndex<br/>lowlink[v] = currentIndex"]
    SetIndex --> PushStack["Push v onto stack<br/>Mark v as onStack"]
    
    PushStack --> ForSuccessor["For each successor w"]
    ForSuccessor --> CheckVisited{"w visited?"}
    
    CheckVisited -->|No| RecurseW["strongconnect(w)"]
    RecurseW --> UpdateLow1["lowlink[v] = min(lowlink[v], lowlink[w])"]
    UpdateLow1 --> ForSuccessor
    
    CheckVisited -->|Yes| CheckStack{"w on stack?"}
    CheckStack -->|Yes| UpdateLow2["lowlink[v] = min(lowlink[v], index[w])"]
    CheckStack -->|No| ForSuccessor
    
    UpdateLow2 --> ForSuccessor
    ForSuccessor --> CheckRoot{"lowlink[v] == index[v]?<br/>(Root of SCC)"}
    
    CheckRoot -->|No| Return["Return"]
    CheckRoot -->|Yes| PopSCC["Pop stack until v<br/>Collect SCC members"]
    
    PopSCC --> AddSCC["Add SCC to results"]
    AddSCC --> Return
    
    Return --> ForEach
    ForEach --> AnalyzeSccs["Analyze SCCs:<br/>size > 1 = mutual recursion<br/>self-edge = direct recursion"]
    
    AnalyzeSccs --> Done["Report recursive functions"]
```

**Tarjan's SCC Algorithm for Recursion Detection**

SCCs with more than one node indicate mutual recursion cycles. Single-node SCCs with a self-edge indicate direct recursion.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1333-1397](), [ps2xAnalyzer/src/elf_analyzer.cpp:1227-1331]()

## Function Signature Analysis

The `analyzeFunctionSignatures()` method infers function signatures by examining register usage patterns and calling conventions.

### Register Convention Detection

| Register | MIPS ABI Role | Detection Strategy |
|---|---|---|
| `$a0-$a3` (r4-r7) | Arguments | Check for reads in function body |
| `$v0-$v1` (r2-r3) | Return values | Check for writes before return |
| `$sp` (r29) | Stack pointer | Detect frame allocation/deallocation |
| `$fp` (r30) | Frame pointer | Check for save/restore |
| `$ra` (r31) | Return address | Check for save/restore |
| `$gp` (r28) | Global pointer | Check for data access base |

```mermaid
flowchart TD
    Start["For each function"] --> DecodeF["decodeFunction()"]
    DecodeF --> InitSets["Initialize:<br/>regsRead = {}<br/>regsWritten = {}"]
    
    InitSets --> ScanInst["Scan instructions"]
    ScanInst --> TrackRegs["Track register usage:<br/>• rs, rt reads<br/>• rd writes<br/>• Special cases (JAL writes $ra)"]
    
    TrackRegs --> CheckProlog["Check function prologue<br/>(first 10 instructions)"]
    CheckProlog --> DetectStack{"ADDIU $sp, $sp, -X?"}
    DetectStack -->|Yes| MarkStack["hasStackOps = true"]
    
    MarkStack --> CheckFP{"SW $fp, X($sp)?"}
    CheckFP -->|Yes| MarkFP["savesFP = true"]
    
    MarkFP --> CheckRA{"SW $ra, X($sp)?"}
    CheckRA -->|Yes| MarkRA["savesRA = true"]
    
    MarkRA --> CountParams["paramCount = max(arg reg index)<br/>a0-a3 usage"]
    
    CountParams --> CheckFPU["Scan for COP1 instructions"]
    CheckFPU -->|Found| MarkFPU["usesFloatingPoint = true"]
    
    MarkFPU --> Check64["Scan for 64-bit ops<br/>LD, SD, DSLL, etc."]
    Check64 -->|Found| Mark64["usesDoublewords = true"]
    
    Mark64 --> CheckReturn["Check for v0/v1 writes"]
    CheckReturn -->|Found| MarkRet["returnsSomething = true"]
    
    MarkRet --> Report["Report signature:<br/>• Parameter count<br/>• FP usage<br/>• 64-bit usage<br/>• Return value"]
    
    Report --> Done["End"]
```

**Function Signature Inference Pipeline**

The analyzer attempts to infer high-level function signatures from low-level register usage, helping developers understand function interfaces.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1498-1578]()

## Patch Optimization

The `optimizePatches()` method consolidates and rationalizes detected patches, potentially converting heavily-patched functions to skip candidates.

### Optimization Strategy

```mermaid
flowchart TD
    Start["optimizePatches()"] --> Group["Group patches by function<br/>functionPatches map"]
    
    Group --> ForFunc["For each function with patches"]
    ForFunc --> CountPatch{"patchCount > 3?"}
    
    CountPatch -->|No| CheckSeq["Check for sequential patches"]
    CountPatch -->|Yes| Evaluate["shouldSkipForPatchDensityForHeuristics()"]
    
    Evaluate --> CheckDensity{"High patch density?"}
    CheckDensity -->|Yes| Convert["Add to m_skipFunctions<br/>Remove all patches"]
    CheckDensity -->|No| CheckSeq
    
    Convert --> ForFunc
    
    CheckSeq --> SortAddr["Sort patch addresses"]
    SortAddr --> ScanSeq["Scan for sequential addresses<br/>(addr[i] + 4 == addr[i+1])"]
    
    ScanSeq --> CheckNop{"Both patches are NOPs?"}
    CheckNop -->|Yes| FlagCombine["Flag for potential<br/>combined recompilation"]
    CheckNop -->|No| ScanSeq
    
    FlagCombine --> ScanSeq
    ScanSeq --> Done["End"]
```

**Patch Consolidation and Optimization Logic**

Functions with excessive patches (> 3) may be better served by skipping entirely rather than attempting patched recompilation, especially for library functions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1580-1659]()

## Integration Points

### Input Requirements

- PS2 ELF binary (any section layout)
- Optional: Ghidra-exported function map CSV for enhanced symbol recovery

### Output Artifacts

- `config.toml` - Complete recompiler configuration
- Console output - Detailed analysis report with statistics

### Usage Pattern

```bash
# Basic analysis
./ps2_analyzer game.elf config.toml

# With Ghidra integration (improved symbol recovery)
./ps2_analyzer game.elf config.toml ghidra_symbols.csv
```

After generation, the TOML configuration can be manually edited to:
- Adjust stub/skip classifications
- Add missing library function bindings
- Fine-tune patch policies
- Add address-qualified bindings for stripped functions

Sources: [README.md:64-78](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-40]()

## Heuristic Tuning

The analyzer uses various thresholds and heuristics that can affect classification accuracy:

| Heuristic | Default | Purpose | Location |
|---|---|---|---|
| Jump table min entries | 2 | Minimum valid table size | [ps2xAnalyzer/src/elf_analyzer.cpp:1010-1022]() |
| Jump table max entries | 1000 | Maximum reasonable table size | [ps2xAnalyzer/src/elf_analyzer.cpp:1063-1066]() |
| Jump table valid ratio | 50% | Minimum code target ratio | [ps2xAnalyzer/src/elf_analyzer.cpp:1014-1016]() |
| Tight loop threshold | 20 instructions | Performance-critical loop size | [ps2xAnalyzer/src/elf_analyzer.cpp:1196]() |
| Common data threshold | 3 functions | Shared data access count | [ps2xAnalyzer/src/elf_analyzer.cpp:627]() |
| Patch density skip | > 3 patches | Heavy patch function skip | [ps2xAnalyzer/src/elf_analyzer.cpp:1610-1622]() |
| LUI backtrack limit | 5-8 instructions | Address resolution search window | [ps2xAnalyzer/src/elf_analyzer.cpp:567](), [ps2xAnalyzer/src/elf_analyzer.cpp:770]() |
| Prologue scan depth | 10 instructions | Stack frame detection window | [ps2xAnalyzer/src/elf_analyzer.cpp:1452]() |

These values represent conservative defaults suitable for most PS2 games. Manual TOML editing allows override of analyzer decisions.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:1-1900]()

---

