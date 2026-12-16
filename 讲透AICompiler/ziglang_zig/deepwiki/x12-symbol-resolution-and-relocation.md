<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Symbol Resolution and Relocation · fetched 2026-11-17 -->

# Symbol Resolution and Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compilation.zig](src/Compilation.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)

</details>



## Purpose and Scope

This page documents how the Zig linker resolves symbols across multiple input files and performs relocations to fix up addresses in the final binary. Symbol resolution matches symbol references (function calls, global variable accesses) with their definitions, while relocation patches code and data with final addresses. This process occurs after object files are parsed and before the final binary is written.

For information about the structure of object file formats (ELF, Mach-O, COFF, WebAssembly), see [Object File Formats](#2.7.1). For debug information handling during linking, see [Debug Information](#2.7.3).

## Overview

The linking process involves two interconnected phases that transform object files into an executable or library:

```mermaid
graph TD
    Input["Input Object Files"]
    Parse["Parse Objects<br/>(Object.parse)"]
    SymRes["Symbol Resolution<br/>(resolveSymbols)"]
    Relocs["Scan Relocations<br/>(scanRelocs)"]
    Synth["Create Synthetic Sections<br/>(GOT, PLT, Import Tables)"]
    Apply["Apply Relocations<br/>(resolveRelocs)"]
    Output["Final Binary"]
    
    Input --> Parse
    Parse --> SymRes
    SymRes --> Relocs
    Relocs --> Synth
    Synth --> Apply
    Apply --> Output
    
    SymRes -.references.-> SymbolResolver
    Relocs -.populates.-> "got<br/>plt<br/>stubs"
    Apply -.uses.-> "Atom.relocs"
```

**Symbol Resolution Phase Overview**

Sources: [src/link/Elf.zig:499](), [src/link/MachO.zig:499]()

The linker processes symbols in stages:

1. **Collection**: All symbols from all input files are gathered
2. **Resolution**: For each symbol name, determine which definition wins
3. **Classification**: Mark symbols as local, global, weak, or undefined
4. **Validation**: Report errors for unresolved undefined symbols

```mermaid
graph LR
    subgraph "Symbol Sources"
        ObjSym["Object Symbols<br/>(Object.symbols)"]
        ZigSym["Zig Module Symbols<br/>(ZigObject.symbols)"]
        LibSym["Library Symbols<br/>(Dylib.symbols)"]
    end
    
    subgraph "Resolution"
        Resolver["SymbolResolver<br/>(resolver)"]
        Ranking["Symbol Ranking<br/>(strong > weak > common)"]
    end
    
    subgraph "Output Tables"
        Globals["Global Symbols<br/>(globals)"]
        Exports["Exports<br/>(export_symbol_names)"]
        Imports["Imports<br/>(function_imports)"]
    end
    
    ObjSym --> Resolver
    ZigSym --> Resolver
    LibSym --> Resolver
    Resolver --> Ranking
    Ranking --> Globals
    Ranking --> Exports
    Ranking --> Imports
```

**Relocation Processing Overview**

Sources: [src/link/Elf.zig:525-528](), [src/link/MachO.zig:555-558]()

## Symbol Resolution

### SymbolResolver Architecture

Each linker backend maintains a `SymbolResolver` instance that tracks symbol definitions and resolves conflicts.

```mermaid
graph TD
    subgraph "ELF Linker (Elf.zig)"
        ElfResolver["resolver: SymbolResolver"]
        ElfSymbols["symbols: Symbol"]
        ElfGlobals["globals: SymbolResolver.Index"]
    end
    
    subgraph "Mach-O Linker (MachO.zig)"
        MachOResolver["resolver: SymbolResolver"]
        MachOSymbols["symbols: Symbol"]
        MachOGlobals["globals: SymbolResolver.Index"]
    end
    
    subgraph "COFF Linker (Coff.zig)"
        CoffGlobals["globals: GlobalName → Symbol.Index"]
        CoffSymbols["symbol_table: Symbol"]
    end
    
    subgraph "Wasm Linker (Wasm.zig)"
        WasmFuncImports["function_imports: String → FunctionImportId"]
        WasmDataImports["data_imports: String → DataImportId"]
    end
    
    ElfResolver --> ElfGlobals
    ElfGlobals --> ElfSymbols
    
    MachOResolver --> MachOGlobals
    MachOGlobals --> MachOSymbols
```

Sources: [src/link/Elf.zig:89](), [src/link/MachO.zig:28](), [src/link/Coff.zig:16](), [src/link/Wasm.zig:232-245]()

### Symbol Types and Binding

Symbols are categorized by their binding strength and visibility:

| Binding Type | ELF Constant | Description | Priority |
|--------------|--------------|-------------|----------|
| Strong Global | `STB_GLOBAL` | Regular global symbol | Highest |
| Weak Global | `STB_WEAK` | Can be overridden by strong | Medium |
| Local | `STB_LOCAL` | File-local symbol | N/A (not resolved) |
| Common | Special case | Uninitialized data (C) | Lowest |

```mermaid
graph TD
    Symbol["Symbol Definition"]
    
    Symbol --> Strong["Strong Symbol<br/>(STB_GLOBAL)"]
    Symbol --> Weak["Weak Symbol<br/>(STB_WEAK)"]
    Symbol --> Local["Local Symbol<br/>(STB_LOCAL)"]
    Symbol --> Common["Common Symbol<br/>(SHN_COMMON)"]
    
    Strong --> Wins1["Wins over weak<br/>and common"]
    Weak --> Wins2["Wins over common<br/>Loses to strong"]
    Local --> NoConflict["No conflict<br/>(file-local)"]
    Common --> Converted["Converted to<br/>BSS allocation"]
    
    Multiple["Multiple strong<br/>definitions"] --> Error["Link Error:<br/>duplicate symbol"]
```

Sources: [src/link/Elf/Symbol.zig:1-26](), [src/link/MachO/Symbol.zig:1-15]()

### Symbol Resolution Algorithm

The resolution process follows this sequence for ELF:

```mermaid
graph TD
    Start["parseInputFiles()"]
    
    Start --> ParseObjs["Parse Object Files<br/>(Object.parse)"]
    ParseObjs --> InitSyms["Initialize Symbols<br/>(Object.initSymbols)"]
    
    InitSyms --> ResolveLoop["For each symbol name"]
    
    ResolveLoop --> CheckDef["Check all definitions"]
    CheckDef --> StrongDef{"Has strong<br/>definition?"}
    
    StrongDef -->|Yes| UseStrong["Use strong definition<br/>Mark as global"]
    StrongDef -->|No| WeakDef{"Has weak<br/>definition?"}
    
    WeakDef -->|Yes| UseWeak["Use weak definition"]
    WeakDef -->|No| CommonDef{"Has common<br/>symbol?"}
    
    CommonDef -->|Yes| ConvertCommon["convertTentativeDefsAndResolveSpecialSymbols()"]
    CommonDef -->|No| Undefined["Mark as undefined"]
    
    UseStrong --> UpdateResolver["Update SymbolResolver"]
    UseWeak --> UpdateResolver
    ConvertCommon --> UpdateResolver
    Undefined --> UpdateResolver
    
    UpdateResolver --> CheckMore{"More symbols?"}
    CheckMore -->|Yes| ResolveLoop
    CheckMore -->|No| SpecialSyms["Resolve special symbols<br/>(_start, _end, etc.)"]
    
    SpecialSyms --> Validate["checkDuplicates()"]
    Validate --> Done["Symbol resolution complete"]
```

Sources: [src/link/Elf.zig:480-514]()

### Handling Undefined Symbols

After symbol resolution, the linker validates that all references are satisfied:

**ELF Strategy**:
- Undefined symbols in executables → link error
- Undefined symbols in shared libraries → allowed if `--allow-shlib-undefined`
- Dynamic lookup enabled → create import entries

**Mach-O Strategy**:
- `undefined_treatment`: `.@"error"` or `.dynamic_lookup`
- With `-undefined dynamic_lookup`: create imports for undefined symbols
- Otherwise: report undefined symbol errors

**COFF Strategy**:
- Undefined symbols must resolve to imports from DLLs
- Import libraries (`.lib` files) provide symbol definitions

**WebAssembly Strategy**:
- `import_symbols` flag determines behavior
- Undefined functions become imports from host environment
- `function_imports` and `data_imports` track unresolved symbols

Sources: [src/link/Elf.zig:270](), [src/link/MachO.zig:117](), [src/link/Wasm.zig:65-68]()

## Relocation Processing

### Relocation Structure

Relocations are fixup records that tell the linker how to patch code and data with final addresses.

```mermaid
graph LR
    subgraph "ELF Relocation (Elf64_Rela)"
        ElfOffset["r_offset<br/>(patch location)"]
        ElfType["r_info<br/>(type + symbol)"]
        ElfAddend["r_addend<br/>(constant offset)"]
    end
    
    subgraph "Mach-O Relocation"
        MachOAddr["r_address<br/>(section offset)"]
        MachOType["r_type<br/>(reloc type)"]
        MachOSym["r_symbolnum<br/>(symbol index)"]
        MachOPcrel["r_pcrel<br/>(PC-relative?)"]
    end
    
    subgraph "COFF Relocation"
        CoffAddr["VirtualAddress<br/>(section offset)"]
        CoffSym["SymbolTableIndex"]
        CoffType["Type<br/>(IMAGE_REL_*)"]
    end
    
    subgraph "Wasm Relocation"
        WasmType["type<br/>(R_WASM_*)"]
        WasmOffset["offset<br/>(code offset)"]
        WasmIndex["index<br/>(symbol index)"]
        WasmAddend["addend"]
    end
```

Sources: [src/link/Elf/Object.zig:17](), [src/link/MachO/Relocation.zig:1-10](), [src/link/Coff.zig:29](), [src/link/Wasm.zig:108-109]()

### Relocation Scanning and Processing

The linker scans relocations to determine what synthetic sections (GOT, PLT, stubs) are needed:

```mermaid
graph TD
    ScanStart["scanRelocs()"]
    
    ScanStart --> ForEachAtom["For each Atom<br/>(code/data section)"]
    ForEachAtom --> GetRelocs["Get relocations<br/>(Atom.relocs)"]
    
    GetRelocs --> ForEachReloc["For each relocation"]
    
    ForEachReloc --> CheckType{"Relocation type?"}
    
    CheckType -->|PC-relative call| NeedPLT["May need PLT entry<br/>(external function)"]
    CheckType -->|GOT load| NeedGOT["Need GOT entry<br/>(global data/function)"]
    CheckType -->|Absolute| DirectPatch["Direct patch<br/>(no GOT/PLT)"]
    CheckType -->|TLS| NeedTLSGOT["Need TLS GOT entry"]
    
    NeedPLT --> AddPLT["Add to plt.symbols"]
    NeedGOT --> AddGOT["Add to got.symbols"]
    NeedTLSGOT --> AddTLSGOT["Add to got.tlsGotSymbols"]
    
    DirectPatch --> NextReloc["Next relocation"]
    AddPLT --> NextReloc
    AddGOT --> NextReloc
    AddTLSGOT --> NextReloc
    
    NextReloc --> MoreRelocs{"More relocations?"}
    MoreRelocs -->|Yes| ForEachReloc
    MoreRelocs -->|No| NextAtom{"More atoms?"}
    
    NextAtom -->|Yes| ForEachAtom
    NextAtom -->|No| AllocSynth["Allocate synthetic sections<br/>(initSyntheticSections)"]
```

Sources: [src/link/Elf.zig:525-528](), [src/link/MachO.zig:525-528]()

### Applying Relocations

After addresses are assigned, relocations are applied to patch the code and data:

```mermaid
graph TD
    Apply["Apply Relocations"]
    
    Apply --> ReadCode["Read code at<br/>relocation offset"]
    ReadCode --> GetSymbol["Get target symbol<br/>from relocation"]
    GetSymbol --> CalcValue["Calculate value"]
    
    CalcValue --> TypeSwitch{"Relocation type"}
    
    TypeSwitch -->|"Absolute (R_*_64)"| Absolute["value = S + A"]
    TypeSwitch -->|"PC-relative (R_*_PC32)"| PCRel["value = S + A - P"]
    TypeSwitch -->|"GOT-relative (R_*_GOTPCREL)"| GOTRel["value = G + A - P"]
    TypeSwitch -->|"PLT-relative (R_*_PLT32)"| PLTRel["value = L + A - P"]
    
    Absolute --> Patch["Write value to location"]
    PCRel --> Patch
    GOTRel --> Patch
    PLTRel --> Patch
    
    Patch --> NextReloc{"More relocations?"}
    NextReloc -->|Yes| ReadCode
    NextReloc -->|No| Done["All relocations applied"]
    
    style CalcValue fill:#f9f9f9
```

**Relocation Formula Key**:
- `S`: Symbol value (final address)
- `A`: Addend (constant offset)
- `P`: Place (location being patched)
- `G`: GOT entry offset
- `L`: PLT entry offset

Sources: [src/link/Elf/Atom.zig:126-245](), [src/link/MachO/Atom.zig:95-207]()

## Format-Specific Mechanisms

### ELF: GOT and PLT

ELF uses the Global Offset Table (GOT) and Procedure Linkage Table (PLT) for position-independent code and dynamic linking.

```mermaid
graph TD
    subgraph "ELF Synthetic Sections"
        GOT["GotSection<br/>(got)"]
        PLT["PltSection<br/>(plt)"]
        PLTGOT["GotPltSection<br/>(got_plt)"]
        RELA["rela_dyn<br/>(dynamic relocations)"]
        RELAPLT["rela_plt<br/>(PLT relocations)"]
    end
    
    subgraph "Symbol Categories"
        LocalFunc["Local Function<br/>(no PLT/GOT)"]
        ExternFunc["External Function<br/>(needs PLT)"]
        GlobalData["Global Data<br/>(needs GOT)"]
        TLS["TLS Variable<br/>(needs TLS GOT)"]
    end
    
    LocalFunc --> DirectCall["Direct call"]
    ExternFunc --> PLT
    PLT --> PLTGOT
    PLTGOT --> RELAPLT
    
    GlobalData --> GOT
    GOT --> RELA
    
    TLS --> TLSGOT["TLS GOT entries"]
    TLSGOT --> GOT
```

**GOT Structure** (from `GotSection`):
- Holds addresses of global symbols
- First 3 entries reserved for dynamic linker
- Remaining entries: one per symbol needing GOT access
- Populated by dynamic relocations at load time

**PLT Structure** (from `PltSection`):
- Trampolines for calling external functions
- Each entry: jump through GOT + lazy binding stub
- PLT[0]: special entry for dynamic linker
- PLT[n]: per-function entry

**Common ELF Relocation Types** (x86_64):

| Type | Name | Formula | Usage |
|------|------|---------|-------|
| 1 | `R_X86_64_64` | S + A | 64-bit absolute |
| 2 | `R_X86_64_PC32` | S + A - P | 32-bit PC-relative |
| 9 | `R_X86_64_GOTPCREL` | G + GOT + A - P | GOT entry PC-relative |
| 4 | `R_X86_64_PLT32` | L + A - P | PLT entry PC-relative |
| 16 | `R_X86_64_DTPMOD64` | Module ID | TLS module |
| 17 | `R_X86_64_DTPOFF64` | S + A | TLS offset |

Sources: [src/link/Elf.zig:66-84](), [src/link/Elf/synthetic_sections.zig:1-200]()

### Mach-O: Stubs and Lazy Binding

Mach-O uses a different mechanism with stubs, GOT, and lazy symbol pointers for dynamic linking.

```mermaid
graph TD
    subgraph "Mach-O Synthetic Sections"
        GOT["GotSection<br/>(got)"]
        Stubs["StubsSection<br/>(stubs)"]
        StubsHelper["StubsHelperSection<br/>(stubs_helper)"]
        LaPtr["LaSymbolPtrSection<br/>(la_symbol_ptr)"]
        ObjCStubs["ObjcStubsSection<br/>(objc_stubs)"]
    end
    
    subgraph "Call Flow"
        Call["Function call"]
        StubEntry["Stub trampoline"]
        LazyPtr["Lazy symbol pointer"]
        HelperStub["Stub helper code"]
        Dyld["dyld (dynamic linker)"]
        RealFunc["Real function"]
    end
    
    Call --> StubEntry
    StubEntry --> LazyPtr
    LazyPtr -->|First call| HelperStub
    HelperStub --> Dyld
    Dyld --> RealFunc
    LazyPtr -->|Subsequent calls| RealFunc
    
    Stubs --> StubEntry
    LaPtr --> LazyPtr
    StubsHelper --> HelperStub
```

**Stub Structure** (ARM64 example):
```
// From StubsSection
stub_entry:
    adrp x16, lazy_symbol_ptr@PAGE
    ldr x16, [x16, lazy_symbol_ptr@PAGEOFF]
    br x16
```

**Lazy Binding Flow**:
1. First call: stub → lazy pointer (initially points to helper)
2. Helper calls `dyld_stub_binder` with binding info
3. dyld resolves symbol, updates lazy pointer
4. Subsequent calls: stub → lazy pointer → resolved function

**Mach-O Relocation Types** (ARM64):

| Type | Name | Usage |
|------|------|-------|
| 0 | `ARM64_RELOC_UNSIGNED` | Absolute address |
| 1 | `ARM64_RELOC_SUBTRACTOR` | Subtraction (A - B) |
| 2 | `ARM64_RELOC_BRANCH26` | 26-bit PC-relative branch |
| 3 | `ARM64_RELOC_PAGE21` | ADRP instruction (page) |
| 4 | `ARM64_RELOC_PAGEOFF12` | ADD/LDR instruction (offset) |
| 5 | `ARM64_RELOC_GOT_LOAD_PAGE21` | GOT page load |
| 6 | `ARM64_RELOC_GOT_LOAD_PAGEOFF12` | GOT offset load |

Sources: [src/link/MachO.zig:64-73](), [src/link/MachO/Relocation.zig:1-50](), [src/link/MachO/synthetic_sections.zig:1-100]()

### COFF: Import Address Table

COFF/PE uses import tables for dynamic linking, fundamentally different from ELF/Mach-O.

```mermaid
graph TD
    subgraph "COFF Import Mechanism"
        ImportDir["ImportTable<br/>(import_directory_table)"]
        ILT["Import Lookup Table<br/>(import_lookup_table)"]
        IAT["Import Address Table<br/>(import_address_table)"]
        HintName["Hint/Name Table<br/>(import_hint_name_table)"]
    end
    
    subgraph "Per-DLL Structure"
        DLL1["kernel32.dll"]
        DLL2["ntdll.dll"]
        DLL3["user32.dll"]
    end
    
    subgraph "Symbol Resolution"
        Call["Function call"]
        IATEntry["IAT[index]"]
        Loader["Windows Loader"]
        DLLFunc["DLL Function"]
    end
    
    ImportDir --> DLL1
    ImportDir --> DLL2
    ImportDir --> DLL3
    
    DLL1 --> ILT
    ILT --> HintName
    IAT --> IATEntry
    
    Call --> IATEntry
    IATEntry -->|Load time| Loader
    Loader --> DLLFunc
    IATEntry -->|Runtime| DLLFunc
```

**Import Directory Table Entry** (per DLL):
- `ImportLookupTableRVA`: Pointer to ILT
- `Name`: DLL name string
- `ImportAddressTableRVA`: Pointer to IAT

**Import Address Table (IAT)**:
- One entry per imported symbol
- Filled by Windows loader at load time
- Direct call through IAT: `call [IAT_entry]`

**COFF Relocation Types** (x86_64):

| Type | Name | Formula | Usage |
|------|------|---------|-------|
| 0x01 | `IMAGE_REL_AMD64_ADDR64` | VA of target | 64-bit address |
| 0x02 | `IMAGE_REL_AMD64_ADDR32` | 32-bit VA | 32-bit address |
| 0x04 | `IMAGE_REL_AMD64_REL32` | 32-bit relative | PC-relative call |
| 0x05 | `IMAGE_REL_AMD64_REL32_1` | Relative with offset | Call with adjustment |

Sources: [src/link/Coff.zig:4-273](), [src/link/Coff/ImportTable.zig:1-50]()

### WebAssembly: Function and Data Relocations

WebAssembly has a unique relocation model based on function indices and table elements.

```mermaid
graph TD
    subgraph "Wasm Symbol Types"
        FuncImport["Function Imports<br/>(function_imports)"]
        FuncDef["Function Definitions<br/>(functions)"]
        DataImport["Data Imports<br/>(data_imports)"]
        DataDef["Data Segments<br/>(data_segments)"]
        GlobalImport["Global Imports<br/>(global_imports)"]
        GlobalDef["Globals<br/>(globals)"]
    end
    
    subgraph "Relocation Types"
        FuncIndex["R_WASM_FUNCTION_INDEX_LEB"]
        TableIndex["R_WASM_TABLE_INDEX_SLEB"]
        TypeIndex["R_WASM_TYPE_INDEX_LEB"]
        GlobalIndex["R_WASM_GLOBAL_INDEX_LEB"]
        MemoryAddr["R_WASM_MEMORY_ADDR_*"]
    end
    
    subgraph "Resolution"
        CallIndirect["call_indirect<br/>(function table)"]
        GlobalGet["global.get<br/>(imported global)"]
        MemLoad["i32.load<br/>(data address)"]
    end
    
    FuncImport --> FuncIndex
    FuncDef --> FuncIndex
    FuncIndex --> CallIndirect
    
    GlobalImport --> GlobalIndex
    GlobalDef --> GlobalIndex
    GlobalIndex --> GlobalGet
    
    DataImport --> MemoryAddr
    DataDef --> MemoryAddr
    MemoryAddr --> MemLoad
```

**WebAssembly Relocation Types**:

| Type | Name | Encodes | Usage |
|------|------|---------|-------|
| 0 | `R_WASM_FUNCTION_INDEX_LEB` | Function index (LEB128) | Direct call |
| 1 | `R_WASM_TABLE_INDEX_SLEB` | Table index (SLEB128) | Indirect call setup |
| 2 | `R_WASM_TABLE_INDEX_I32` | Table index (i32) | Indirect call |
| 3 | `R_WASM_MEMORY_ADDR_LEB` | Memory address (LEB128) | Data access |
| 5 | `R_WASM_GLOBAL_INDEX_LEB` | Global index (LEB128) | Global access |
| 6 | `R_WASM_FUNCTION_OFFSET_I32` | Function offset (i32) | Code metadata |
| 7 | `R_WASM_SECTION_OFFSET_I32` | Section offset (i32) | Section references |

**Wasm Relocation Processing**:
- Relocations encoded as LEB128 (variable-length integers)
- Function indices resolved to either imports or definitions
- Table indices used for indirect calls (function pointers)
- Memory addresses computed relative to data segment base

Sources: [src/link/Wasm.zig:108-150](), [src/link/Wasm/Flush.zig:1-200]()

## Dynamic Relocations

For dynamically linked binaries, some relocations cannot be resolved at link time and must be deferred to load time.

```mermaid
graph TD
    LinkTime["Link Time"]
    LoadTime["Load Time"]
    
    LinkTime --> GenReloc["Generate Dynamic Relocations"]
    
    GenReloc --> ElfRelaDyn["ELF: .rela.dyn section"]
    GenReloc --> MachORebase["Mach-O: Rebase opcodes"]
    GenReloc --> MachOBind["Mach-O: Bind opcodes"]
    
    ElfRelaDyn --> ElfTypes["R_*_GLOB_DAT<br/>R_*_RELATIVE<br/>R_*_JUMP_SLOT"]
    MachORebase --> RebaseOps["REBASE_OPCODE_*<br/>(fix pointers to own image)"]
    MachOBind --> BindOps["BIND_OPCODE_*<br/>(resolve imports)"]
    
    LoadTime --> Dyld["Dynamic Linker<br/>(ld.so, dyld, ntdll)"]
    
    ElfTypes --> Dyld
    RebaseOps --> Dyld
    BindOps --> Dyld
    
    Dyld --> ApplyDynamic["Apply dynamic relocations<br/>at runtime"]
```

**ELF Dynamic Relocation Types**:

| Type | Name | When Applied | Action |
|------|------|--------------|--------|
| `R_*_GLOB_DAT` | Global data | Load time | Copy symbol address to GOT |
| `R_*_JUMP_SLOT` | Function PLT | Lazy binding | Resolve function address |
| `R_*_RELATIVE` | Image-relative | Load time | Add load address to value |
| `R_*_COPY` | Copy relocation | Load time | Copy data from shared lib |

**Mach-O Rebase vs Bind**:
- **Rebase**: Fix pointers within the binary (ASLR adjustment)
- **Bind**: Resolve pointers to external symbols
- Encoded as bytecode streams (compact representation)

Sources: [src/link/Elf.zig:68](), [src/link/Elf.zig:84](), [src/link/MachO.zig:70-73](), [src/link/MachO/synthetic_sections.zig:200-400]()

## Special Cases

### Thread-Local Storage (TLS)

TLS variables require special relocation handling:

```mermaid
graph LR
    subgraph "ELF TLS Model"
        GeneralDynamic["General Dynamic<br/>(most flexible)"]
        LocalDynamic["Local Dynamic<br/>(multiple accesses)"]
        InitialExec["Initial Exec<br/>(faster, limited slots)"]
        LocalExec["Local Exec<br/>(fastest, executable only)"]
    end
    
    subgraph "Access Pattern"
        TLSGOT["TLS GOT entries"]
        TPOffset["TP offset calculation"]
        TLSBlock["TLS block address"]
    end
    
    GeneralDynamic --> TLSGOT
    LocalDynamic --> TLSGOT
    InitialExec --> TLSGOT
    LocalExec --> TPOffset
    
    TLSGOT --> TPOffset
    TPOffset --> TLSBlock
```

**ELF TLS Relocations**:
- `R_*_DTPMOD64`: TLS module ID
- `R_*_DTPOFF64`: Offset within TLS block
- `R_*_TPOFF64`: Offset from thread pointer
- `R_*_GOTTPOFF`: GOT entry for TP-relative offset

**Mach-O TLS**:
- Uses `__thread_vars` section for TLS variable descriptors
- TLS relocations: `ARM64_RELOC_TLVP_LOAD_*`

Sources: [src/link/Elf.zig:1](), [src/link/MachO/ZigObject.zig:39]()

### Weak Symbols and Symbol Overriding

Weak symbols allow multiple definitions where one can override another:

**Resolution Priority**:
1. Strong definition in main executable
2. Strong definition in first encountered shared library
3. Weak definition
4. Common symbol (converted to BSS)

**Use Cases**:
- Optional dependency functions (weak references)
- Replaceable implementations (weak definitions)
- C++ template instantiations across translation units

Sources: [src/link/Elf/Object.zig:65-93](), [src/link/MachO/Object.zig:72-104]()

### Position-Independent Code (PIC)

PIC requires all addresses to be computed relative to the program counter or through GOT:

**PIC Relocation Strategy**:
- No absolute addresses embedded in code
- Use PC-relative addressing where possible
- Use GOT for global data access
- Use PLT for external function calls

**Non-PIC vs PIC Code** (x86_64 example):
```
Non-PIC:
    mov rax, [global_var]     # R_X86_64_64 (absolute)
    
PIC:
    mov rax, [rip+offset]     # R_X86_64_PC32 (PC-relative)
    or
    mov rax, [rip+got_entry]  # R_X86_64_GOTPCREL (GOT-relative)
    mov rax, [rax]
```

Sources: [src/link/Elf.zig:1-100](), [src/link/MachO.zig:1-100]()

---

