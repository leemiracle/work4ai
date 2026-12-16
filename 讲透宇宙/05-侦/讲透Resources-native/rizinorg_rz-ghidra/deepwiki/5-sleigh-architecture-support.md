<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 5 Sleigh Architecture Support · fetched 2026-11-16 -->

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

