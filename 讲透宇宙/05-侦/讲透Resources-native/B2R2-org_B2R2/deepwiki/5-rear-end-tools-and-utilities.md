<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 5 Rear-End: Tools and Utilities · fetched 2026-11-16 -->

# Rear-End: Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj](src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj)
- [src/RearEnd/BinDump/BinCodeDumper.fs](src/RearEnd/BinDump/BinCodeDumper.fs)
- [src/RearEnd/BinDump/DumpMode.fs](src/RearEnd/BinDump/DumpMode.fs)
- [src/RearEnd/BinDump/IBinDumper.fs](src/RearEnd/BinDump/IBinDumper.fs)
- [src/RearEnd/BinDump/Program.fs](src/RearEnd/BinDump/Program.fs)
- [src/RearEnd/FileViewer/DisplayItem.fs](src/RearEnd/FileViewer/DisplayItem.fs)
- [src/RearEnd/FileViewer/ELFViewer.fs](src/RearEnd/FileViewer/ELFViewer.fs)
- [src/RearEnd/FileViewer/Helper.fs](src/RearEnd/FileViewer/Helper.fs)
- [src/RearEnd/FileViewer/MachViewer.fs](src/RearEnd/FileViewer/MachViewer.fs)
- [src/RearEnd/FileViewer/PEViewer.fs](src/RearEnd/FileViewer/PEViewer.fs)
- [src/RearEnd/FileViewer/Program.fs](src/RearEnd/FileViewer/Program.fs)
- [src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj](src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj)
- [src/RearEnd/Transformer/DbscanAction.fs](src/RearEnd/Transformer/DbscanAction.fs)
- [src/RearEnd/Transformer/DetectAction.fs](src/RearEnd/Transformer/DetectAction.fs)
- [src/RearEnd/Transformer/DisasmAction.fs](src/RearEnd/Transformer/DisasmAction.fs)
- [src/RearEnd/Transformer/IAction.fs](src/RearEnd/Transformer/IAction.fs)
- [src/RearEnd/Transformer/JaccardAction.fs](src/RearEnd/Transformer/JaccardAction.fs)
- [src/RearEnd/Transformer/ListAction.fs](src/RearEnd/Transformer/ListAction.fs)
- [src/RearEnd/Transformer/LoadAction.fs](src/RearEnd/Transformer/LoadAction.fs)
- [src/RearEnd/Transformer/PrintAction.fs](src/RearEnd/Transformer/PrintAction.fs)
- [src/RearEnd/Transformer/Program.fs](src/RearEnd/Transformer/Program.fs)
- [src/RearEnd/Transformer/SliceAction.fs](src/RearEnd/Transformer/SliceAction.fs)
- [src/RearEnd/Transformer/Types.fs](src/RearEnd/Transformer/Types.fs)
- [src/RearEnd/Transformer/Utils.fs](src/RearEnd/Transformer/Utils.fs)
- [src/RearEnd/Transformer/WinnowingAction.fs](src/RearEnd/Transformer/WinnowingAction.fs)
- [src/RearEnd/Transformer/WriteAction.fs](src/RearEnd/Transformer/WriteAction.fs)
- [src/RearEnd/Utils/ColoredString.fs](src/RearEnd/Utils/ColoredString.fs)

</details>



The Rear-End layer provides user-facing command-line tools for binary inspection, disassembly, transformation, and interactive development. These tools expose B2R2's front-end and middle-end capabilities through practical interfaces for reverse engineering workflows.

**Scope:** This page covers the command-line tools built on B2R2's analysis infrastructure. For information about the front-end binary parsing and lifting, see [Front-End: Binary Parsing and Lifting](#3). For analysis components like CFG recovery and dataflow analysis, see [Middle-End: Analysis Components](#4).

---

## Tool Architecture Overview

```mermaid
graph TB
    subgraph "FileViewer Tool"
        FVProg["Program.fs<br/>Main entry & orchestration"]
        FVDisp["DisplayItem.fs<br/>Display mode types"]
        ELFView["ELFViewer.fs<br/>ELF format display"]
        PEView["PEViewer.fs<br/>PE format display"]
        MachView["MachViewer.fs<br/>Mach-O format display"]
        FVHelper["Helper.fs<br/>Formatting utilities"]
        
        FVProg --> FVDisp
        FVProg --> ELFView
        FVProg --> PEView
        FVProg --> MachView
        ELFView --> FVHelper
        PEView --> FVHelper
        MachView --> FVHelper
    end
    
    subgraph "BinDump Tool"
        BDProg["Program.fs<br/>Main entry & file handling"]
        BDDumper["BinCodeDumper.fs<br/>Core dumping logic"]
        BDMode["DumpMode.fs<br/>Disassembly | LowUIR"]
        BDInterface["IBinDumper.fs<br/>Dumper interface"]
        
        BDProg --> BDDumper
        BDDumper --> BDMode
        BDDumper -.implements.-> BDInterface
    end
    
    subgraph "Transformer Tool"
        TFProg["Program.fs<br/>Action pipeline executor"]
        TFTypes["Types.fs<br/>Binary, Fingerprint, CFG"]
        IAction["IAction.fs<br/>Action interface"]
        LoadAct["LoadAction.fs"]
        SliceAct["SliceAction.fs"]
        DisasmAct["DisasmAction.fs"]
        WinnowAct["WinnowingAction.fs"]
        JaccardAct["JaccardAction.fs"]
        DetectAct["DetectAction.fs"]
        DbscanAct["DbscanAction.fs"]
        PrintAct["PrintAction.fs"]
        
        TFProg --> IAction
        LoadAct -.implements.-> IAction
        SliceAct -.implements.-> IAction
        DisasmAct -.implements.-> IAction
        WinnowAct -.implements.-> IAction
        JaccardAct -.implements.-> IAction
        DetectAct -.implements.-> IAction
        DbscanAct -.implements.-> IAction
        PrintAct -.implements.-> IAction
        
        TFProg --> TFTypes
    end
    
    subgraph "Shared Infrastructure"
        BinHandle["BinHandle<br/>Unified binary interface"]
        Terminal["Terminal/ColoredString<br/>Output formatting"]
    end
    
    FVProg --> BinHandle
    BDProg --> BinHandle
    LoadAct --> BinHandle
    
    FVProg --> Terminal
    BDProg --> Terminal
    PrintAct --> Terminal
```

**Sources:** [src/RearEnd/FileViewer/Program.fs](), [src/RearEnd/BinDump/Program.fs](), [src/RearEnd/Transformer/Program.fs]()

---

## FileViewer Tool

The FileViewer tool (`fileview`) provides format-specific inspection of binary files, displaying structured information about headers, sections, symbols, relocations, and other metadata.

### Architecture and Dispatch System

```mermaid
graph TB
    CLI["Command Line<br/>fileview <options> <files>"]
    Main["Program.dumpFile<br/>FileViewerOpts → unit"]
    
    Dispatch["dumpSpecific<br/>Pattern matching on IBinFile"]
    
    ELFModule["ELFViewer module"]
    PEModule["PEViewer module"]
    MachModule["MachViewer module"]
    
    subgraph "Display Functions"
        DumpBasic["dumpBasic<br/>Format, ISA, Entry"]
        DumpSecurity["dumpSecurity<br/>Stripped, NX, PIE"]
        DumpFileHdr["dumpFileHeader<br/>Format-specific header"]
        DumpSecHdrs["dumpSectionHeaders<br/>Section list"]
        DumpSymbols["dumpSymbols<br/>Static & dynamic symbols"]
        DumpRelocs["dumpRelocs<br/>Relocation entries"]
        DumpFuncs["dumpFunctions<br/>Function addresses"]
    end
    
    subgraph "Format-Specific Implementations"
        ELFFileHdr["ELFViewer.dumpFileHeader"]
        ELFSecHdrs["ELFViewer.dumpSectionHeaders"]
        ELFSymbols["ELFViewer.dumpSymbols"]
        
        PEFileHdr["PEViewer.dumpFileHeader"]
        PESecHdrs["PEViewer.dumpSectionHeaders"]
        PESymbols["PEViewer.dumpSymbols"]
        
        MachFileHdr["MachViewer.dumpFileHeader"]
        MachSecHdrs["MachViewer.dumpSectionHeaders"]
        MachSymbols["MachViewer.dumpSymbols"]
    end
    
    CLI --> Main
    Main --> DumpBasic
    Main --> DumpSecurity
    Main --> DumpFileHdr
    Main --> DumpSecHdrs
    Main --> DumpSymbols
    Main --> DumpRelocs
    Main --> DumpFuncs
    
    DumpFileHdr --> Dispatch
    DumpSecHdrs --> Dispatch
    DumpSymbols --> Dispatch
    
    Dispatch --> ELFModule
    Dispatch --> PEModule
    Dispatch --> MachModule
    
    ELFModule --> ELFFileHdr
    ELFModule --> ELFSecHdrs
    ELFModule --> ELFSymbols
    
    PEModule --> PEFileHdr
    PEModule --> PESecHdrs
    PEModule --> PESymbols
    
    MachModule --> MachFileHdr
    MachModule --> MachSecHdrs
    MachModule --> MachSymbols
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:60-157](), [src/RearEnd/FileViewer/ELFViewer.fs](), [src/RearEnd/FileViewer/PEViewer.fs](), [src/RearEnd/FileViewer/MachViewer.fs]()

### Display Item Types

The tool defines display modes through discriminated unions:

| Display Item | Description | Format Support |
|--------------|-------------|----------------|
| `DisplayAll` | Show all available information | All |
| `DisplayFileHeader` | Binary file header details | All |
| `DisplaySectionHeaders` | Section/segment information | All |
| `DisplaySectionDetails` | Detailed section analysis | All |
| `DisplaySymbols` | Symbol tables (static/dynamic) | All |
| `DisplayRelocations` | Relocation entries | All |
| `DisplayFunctions` | Detected function addresses | All |
| `DisplayExceptionTable` | Exception handling information | ELF |
| `DisplayELFSpecific` | ELF-specific data (PHdr, PLT, .eh_frame) | ELF only |
| `DisplayPESpecific` | PE-specific data (Imports, Exports, CLR) | PE only |
| `DisplayMachSpecific` | Mach-specific data (Load commands, Fat headers) | Mach-O only |

**Sources:** [src/RearEnd/FileViewer/DisplayItem.fs:27-73]()

### Format-Specific Viewers

#### ELF Viewer

The ELF viewer handles Linux/Unix binary formats with comprehensive support for ELF structures:

**Key Functions:**
- `dumpFileHeader`: Displays ELF header (magic, class, data, machine type, entry point) [src/RearEnd/FileViewer/ELFViewer.fs:48-69]()
- `dumpSectionHeaders`: Shows section table with addresses, types, and flags [src/RearEnd/FileViewer/ELFViewer.fs:75-141]()
- `dumpSymbols`: Lists static and dynamic symbols with version information [src/RearEnd/FileViewer/ELFViewer.fs:244-245]()
- `dumpRelocs`: Displays relocation entries with symbol names [src/RearEnd/FileViewer/ELFViewer.fs:247-266]()
- `dumpDynamicSection`: Shows dynamic array entries (DT_NEEDED, DT_SONAME, etc.) [src/RearEnd/FileViewer/ELFViewer.fs:303-324]()
- `dumpSegments`: Program headers with permissions and memory layout [src/RearEnd/FileViewer/ELFViewer.fs:326-382]()
- `dumpLinkageTable`: PLT/GOT entries for dynamic linking [src/RearEnd/FileViewer/ELFViewer.fs:384-438]()
- `dumpEHFrame`: Exception handling frame information [src/RearEnd/FileViewer/ELFViewer.fs:452-480]()

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs]()

#### PE Viewer

The PE viewer handles Windows Portable Executable formats:

**Key Functions:**
- `dumpFileHeader`: COFF header with machine type and characteristics [src/RearEnd/FileViewer/PEViewer.fs:50-66]()
- `dumpSectionHeaders`: Section headers with virtual addresses and characteristics [src/RearEnd/FileViewer/PEViewer.fs:86-156]()
- `dumpSymbols`: Static symbols, imported symbols, exported symbols, and forwards [src/RearEnd/FileViewer/PEViewer.fs:236-237]()
- `dumpImports`: Import table with DLL dependencies and function names [src/RearEnd/FileViewer/PEViewer.fs:268-285]()
- `dumpExports`: Export table with exported functions and forwarded names [src/RearEnd/FileViewer/PEViewer.fs:287-307]()
- `dumpOptionalHeader`: PE optional header with image base, directories, and DLL characteristics [src/RearEnd/FileViewer/PEViewer.fs:327-463]()
- `dumpCLRHeader`: .NET CLR metadata for managed executables [src/RearEnd/FileViewer/PEViewer.fs:479-528]()

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs]()

#### Mach-O Viewer

The Mach-O viewer handles macOS/iOS binary formats:

**Key Functions:**
- `dumpFileHeader`: Mach header with CPU type, file type, and flags [src/RearEnd/FileViewer/MachViewer.fs:49-63]()
- `dumpSectionHeaders`: Sections with segment names, addresses, and attributes [src/RearEnd/FileViewer/MachViewer.fs:79-147]()
- `dumpSymbols`: Symbol table with static/dynamic symbols and library versions [src/RearEnd/FileViewer/MachViewer.fs:264-265]()
- `dumpLoadCommands`: All load commands with detailed segment, dylib, and symtab information [src/RearEnd/FileViewer/MachViewer.fs:421-440]()
- `dumpUniversalHeader`: Fat binary architecture information [src/RearEnd/FileViewer/MachViewer.fs:297-312]()
- `dumpSharedLibs`: Dynamically linked library dependencies with version numbers [src/RearEnd/FileViewer/MachViewer.fs:442-454]()

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs]()

### Output Formatting

FileViewer uses the `Terminal` API with table configuration for structured output:

```mermaid
graph LR
    Data["File Metadata"]
    TableConfig["TableConfig<br/>Columns, Alignment, Indentation"]
    Terminal["Terminal.Out<br/><== operator"]
    ColoredString["ColoredString<br/>Color-coded output"]
    Console["Console Output"]
    
    Data --> TableConfig
    TableConfig --> Terminal
    Terminal --> ColoredString
    ColoredString --> Console
```

**Column Alignment:** `LeftAligned`, `RightAligned` with specified widths  
**Helper Functions:** `columnWidthOfAddr`, `normalizeEmpty`, `toNBytes`, `toLibString`  
**Color Coding:** Green for addresses/brackets, Yellow for filenames, Red for values

**Sources:** [src/RearEnd/FileViewer/Helper.fs](), [src/RearEnd/Utils/ColoredString.fs]()

---

## BinDump Tool

The BinDump tool (`bindump`) disassembles binaries and outputs either machine disassembly or lifted LowUIR statements. It supports section-specific dumping, symbol resolution, and ARM mode switching.

### Core Architecture

```mermaid
graph TB
    CLI["Command Line<br/>bindump <options> <files>"]
    Program["Program.dumpFile<br/>BinDumpOpts → unit"]
    
    subgraph "Dumper Selection"
        GetConfig["getTableConfig<br/>ISA → TableConfig"]
        MakeCodeDumper["makeCodeDumper<br/>Creates BinCodeDumper"]
        MakeTableDumper["makeTableDumper<br/>For PLT/linkage tables"]
    end
    
    subgraph "BinCodeDumper Class"
        Constructor["BinCodeDumper<br/>(hdl, cfg, isTable, showSymbol, showColor, dumpMode)"]
        DumpMethod["Dump: BinFilePointer → unit"]
        BinDumpRecursive["binDump (recursive)<br/>Iterates through instructions"]
        ModeSwitch["modeSwitch<br/>ARM/Thumb switching"]
    end
    
    subgraph "Dump Modes"
        DisasmMode["Disassembly<br/>DisasmSyntax"]
        LowUIRMode["LowUIR<br/>optimizer function"]
    end
    
    subgraph "Printers"
        RegularDisPrinter["regularDisPrinter<br/>Plain disassembly"]
        ColorDisPrinter["colorDisPrinter<br/>Colored disassembly"]
        RegularIRPrinter["regularIRPrinter<br/>LowUIR statements"]
    end
    
    CLI --> Program
    Program --> GetConfig
    Program --> MakeCodeDumper
    Program --> MakeTableDumper
    
    MakeCodeDumper --> Constructor
    Constructor --> DumpMethod
    DumpMethod --> BinDumpRecursive
    
    BinDumpRecursive --> ModeSwitch
    BinDumpRecursive --> DisasmMode
    BinDumpRecursive --> LowUIRMode
    
    DisasmMode --> RegularDisPrinter
    DisasmMode --> ColorDisPrinter
    LowUIRMode --> RegularIRPrinter
```

**Sources:** [src/RearEnd/BinDump/Program.fs](), [src/RearEnd/BinDump/BinCodeDumper.fs]()

### BinCodeDumper Implementation

The `BinCodeDumper` class implements the `IBinDumper` interface and handles the core dumping logic:

**Constructor Parameters:**
- `hdl: BinHandle` - Binary handle for reading bytes
- `cfg: TableConfig` - Output table configuration
- `isTable: bool` - True for linkage table dumping
- `showSymbol: bool` - Display symbol names
- `showColor: bool` - Colored output
- `dumpMode: DumpMode` - Disassembly or LowUIR mode

**Key Members:**
- `liftingUnit: LiftingUnit` - Parses and lifts instructions [src/RearEnd/BinDump/BinCodeDumper.fs:95]()
- `symbols: Dictionary<Addr, string>` - Function/PLT symbol names [src/RearEnd/BinDump/BinCodeDumper.fs:142-144]()
- `archmodes: Dictionary<Addr, ARMLinkerSymbol>` - ARM/Thumb mode markers [src/RearEnd/BinDump/BinCodeDumper.fs:115-125]()
- `modeSwitch: IModeSwitchable` - ARM mode switching interface [src/RearEnd/BinDump/BinCodeDumper.fs:129-134]()

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:36-191]()

### Dump Modes

```mermaid
graph LR
    DumpMode["DumpMode"]
    
    DisasmMode["Disassembly<br/>DisasmSyntax"]
    LowUIRMode["LowUIR<br/>optimizer: Stmt[] → Stmt[]"]
    
    DumpMode --> DisasmMode
    DumpMode --> LowUIRMode
    
    DisasmMode --> Intel["Intel syntax"]
    DisasmMode --> ATT["AT&T syntax"]
    DisasmMode --> MASM["MASM syntax"]
    
    LowUIRMode --> NoOpt["Identity function<br/>(no optimization)"]
    LowUIRMode --> LocalOpt["LocalOptimizer.Optimize<br/>(with optimization)"]
```

**Disassembly Mode:** Outputs human-readable assembly with configurable syntax (Intel, AT&T, MASM). Can show colored output with mnemonic highlighting (green), variables (blue), and values (red).

**LowUIR Mode:** Outputs lifted intermediate representation statements. Supports optional local optimization via `LocalOptimizer.Optimize`.

**Sources:** [src/RearEnd/BinDump/DumpMode.fs](), [src/RearEnd/BinDump/Program.fs:59-61]()

### Section-Specific Dumping

BinDump can dump specific sections or the entire binary:

```mermaid
graph TB
    FileType{"Binary Format?"}
    
    FileType -->|Raw| DumpRaw["dumpRawBinary<br/>Entire file as code"]
    FileType -->|ELF/PE/Mach| DumpRegular["dumpRegularFile<br/>Section-by-section"]
    
    DumpRegular --> CheckSec{"Section specified?"}
    
    CheckSec -->|Yes| DumpOne["dumpOneSectionOfName<br/>Single section"]
    CheckSec -->|No| DumpAll["Iterate all sections"]
    
    DumpAll --> ELFSections["ELF: dumpELFSection<br/>per section header"]
    DumpAll --> PESections["PE: dumpPESection<br/>per section header"]
    DumpAll --> MachSections["MachSection: dumpMachSection<br/>per section"]
    
    ELFSections --> CheckPLT{"Is PLT?"}
    ELFSections --> CheckCode{"Has code?"}
    
    CheckPLT -->|Yes| TableDumper["Use table dumper"]
    CheckCode -->|Yes| CodeDumper["Use code dumper"]
    CheckCode -->|No| DataDumper["Use hex dumper"]
```

**ELF Sections:** Identifies PLT sections via `IsPLT`, code sections via `HasCode` [src/RearEnd/BinDump/Program.fs:119-127]()  
**PE Sections:** Identifies code sections via `HasCode` [src/RearEnd/BinDump/Program.fs:129-134]()  
**Mach-O Sections:** Identifies PLT and code sections similarly [src/RearEnd/BinDump/Program.fs:136-142]()

**Sources:** [src/RearEnd/BinDump/Program.fs:105-180]()

### ARM Mode Switching

For ARM32 binaries, BinDump handles ARM/Thumb mode switching:

1. **Mode Dictionary Construction:** Scans ELF static symbols for `ARMLinkerSymbol` markers [src/RearEnd/BinDump/BinCodeDumper.fs:115-125]()
2. **Mode Switch Interface:** Obtains `IModeSwitchable` from parser if ARM32 [src/RearEnd/BinDump/BinCodeDumper.fs:129-134]()
3. **Mode Updates:** Updates `modeSwitch.IsThumb` when encountering marked addresses [src/RearEnd/BinDump/BinCodeDumper.fs:136-140]()
4. **Instruction Parsing:** Parser automatically switches instruction sets based on mode

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:115-140](), [src/RearEnd/BinDump/IBinDumper.fs:31-37]()

---

## Transformer Tool

The Transformer tool implements an **action pipeline architecture** where composable actions transform collections of objects. Users can chain multiple actions together, enabling complex binary analysis workflows.

### Action Pipeline Architecture

```mermaid
graph TB
    CLI["Command Line<br/>transformer [actions]"]
    
    subgraph "Action Discovery"
        LoadUserDLL["loadUserDLL<br/>Load custom actions from DLL"]
        RetrieveActionMap["retrieveActionMap<br/>Built-in + custom actions"]
    end
    
    subgraph "Command Parsing"
        SplitSeparators["splitBySpecialSeparators<br/>Handle -- and ,"]
        ParseActionCommands["parseActionCommands<br/>Group by --"]
        BreakByComma["breakCommandByComma<br/>Parallel actions"]
    end
    
    subgraph "Pipeline Execution"
        InitialCollection["Initial ObjCollection<br/>Values = [| () |]"]
        FoldActions["Fold over action groups"]
        RunCommand["runCommand<br/>actionMap → input → actionID → output"]
        AutoPrint["autoPrint<br/>Print results if non-empty"]
    end
    
    CLI --> LoadUserDLL
    LoadUserDLL --> RetrieveActionMap
    
    CLI --> SplitSeparators
    SplitSeparators --> ParseActionCommands
    ParseActionCommands --> BreakByComma
    
    BreakByComma --> InitialCollection
    InitialCollection --> FoldActions
    FoldActions --> RunCommand
    RunCommand --> RunCommand
    FoldActions --> AutoPrint
```

**Command Syntax:**
- `--` separates sequential action chains
- `,` enables parallel execution within a group
- Arguments follow action names

**Example:** `load file.bin -- disasm -- winnowing 4 4 -- detect /path/to/search`

**Sources:** [src/RearEnd/Transformer/Program.fs:32-172]()

### IAction Interface

All transformer actions implement the `IAction` interface:

```fsharp
type IAction =
  abstract member ActionID: string
  abstract member Signature: string
  abstract member Description: string
  abstract member Transform: string list * ObjCollection -> ObjCollection
```

**ActionID:** Unique identifier (e.g., "load", "slice", "disasm")  
**Signature:** Type signature showing input/output types  
**Description:** User-facing documentation  
**Transform:** Core transformation function taking arguments and input collection, returning output collection

**Sources:** [src/RearEnd/Transformer/IAction.fs:27-39]()

### Core Data Types

```mermaid
graph TB
    subgraph "Transformer Types"
        Binary["Binary<br/>Lazy<BinHandle> * annotation"]
        Instruction["Instruction<br/>ValidInstruction | BadInstruction"]
        Fingerprint["Fingerprint<br/>Patterns, NGramSize, WindowSize"]
        CFG["CFG<br/>CFG(addr, LowUIRCFG) | NoCFG(err)"]
        ObjCollection["ObjCollection<br/>Values: obj array"]
        ClusterResult["ClusterResult<br/>Clusters: string array array"]
    end
    
    Binary -->|disasm| Instruction
    Binary -->|winnowing| Fingerprint
    Fingerprint -->|dbscan| ClusterResult
    Binary -->|cfg| CFG
```

**Binary:** Wraps `BinHandle` lazily with annotation string for tracking provenance [src/RearEnd/Transformer/Types.fs:35-77]()  
**Instruction:** Tagged union of valid instructions with bytes or bad instructions [src/RearEnd/Transformer/Types.fs:80-91]()  
**Fingerprint:** Hash-position pairs for binary similarity detection [src/RearEnd/Transformer/Types.fs:94-106]()  
**CFG:** Control flow graph or error message [src/RearEnd/Transformer/Types.fs:109-113]()  
**ObjCollection:** Generic container for passing objects between actions [src/RearEnd/Transformer/Types.fs:116]()

**Sources:** [src/RearEnd/Transformer/Types.fs]()

### Available Actions

#### Load Action

Loads binaries from file paths, directories, or hexstrings.

**Signature:** `unit * <str> * [isa] : string -> Binary`  
**Arguments:**
- `<str>`: File path, directory path, or hexstring
- `[isa]`: Optional ISA specification (default: Intel)
- `raw`: Optional flag to skip format detection

**Behavior:**
- File path → Single `Binary` object
- Directory path → Array of `Binary` objects (one per file)
- Hexstring → `Binary` from raw bytes

**Sources:** [src/RearEnd/Transformer/LoadAction.fs]()

#### Slice Action

Extracts byte ranges or sections from binaries.

**Signature:** `Binary * [optional arg(s)] -> Binary`  
**Arguments:**
- `<a1> <a2>`: Address range from a1 to a2
- `<a1> +<n>`: Address range from a1 to a1+n-1
- `<sec_name>`: Extract named section

**Implementation:** Uses `BinHandle.File.Slice` to extract byte arrays, creates new `BinHandle` with extracted bytes [src/RearEnd/Transformer/SliceAction.fs:32-64]()

**Sources:** [src/RearEnd/Transformer/SliceAction.fs]()

#### Disasm Action

Linearly disassembles binaries into instruction sequences.

**Signature:** `Binary -> Instruction array`  
**Output:** Array of `ValidInstruction` (with bytes) or `BadInstruction` (invalid bytes)

**Process:**
1. Create `LiftingUnit` from `BinHandle`
2. Parse instructions sequentially via `TryParseInstruction`
3. On success: Emit `ValidInstruction` with bytes and advance by instruction length
4. On failure: Emit `BadInstruction` with single byte and advance by 1

**Sources:** [src/RearEnd/Transformer/DisasmAction.fs]()

#### Winnowing Action

Generates fingerprints for binary similarity detection using the winnowing algorithm.

**Signature:** `Binary * [n] * [wsz] -> Fingerprint`  
**Arguments:**
- `[n]`: N-gram size (default: 4)
- `[wsz]`: Window size (default: 4)

**Algorithm:**
1. Build n-grams using `buildNgram` with XXH32 hashing [src/RearEnd/Transformer/Utils.fs:51-56]()
2. Slide window of size `wsz` over n-grams
3. Select minimum hash in each window position
4. Emit only when minimum changes position (deduplication)

**Output:** List of (hash, byte-position) tuples

**Sources:** [src/RearEnd/Transformer/WinnowingAction.fs](), [src/RearEnd/Transformer/Utils.fs:51-56]()

#### Jaccard Action

Computes Jaccard index between two fingerprints.

**Signature:** `Fingerprint collection -> int`  
**Formula:** `|A ∩ B| / |A ∪ B|`

**Implementation:** Converts fingerprint patterns to sets, computes intersection and union sizes [src/RearEnd/Transformer/JaccardAction.fs:29-35]()

**Sources:** [src/RearEnd/Transformer/JaccardAction.fs]()

#### Detect Action

Searches for fingerprint matches in files or directories.

**Signature:** `Fingerprint * <path> -> OutString`  
**Behavior:**
- File path → Single match score
- Directory path → Array of (path, score) pairs sorted by score

**Algorithm:**
1. Build n-gram set from target file
2. Count matches with fingerprint patterns
3. Compute match rate: `matches / total_patterns`

**Sources:** [src/RearEnd/Transformer/DetectAction.fs]()

#### Dbscan Action

Clusters fingerprints using DBSCAN algorithm.

**Signature:** `Fingerprint collection * [eps] * [minPts] -> Cluster array`  
**Arguments:**
- `[eps]`: Distance threshold (default: 0.2)
- `[minPts]`: Minimum cluster size (default: 3)

**Distance Metric:** Overlap coefficient: `|A ∩ B| / min(|A|, |B|)`  
**Output:** Array of clusters (each cluster is an array of fingerprint annotations)

**Algorithm:**
1. Build distance cache matrix (pairwise overlap coefficients)
2. Find neighbors within epsilon distance
3. Expand clusters from core points (points with ≥minPts neighbors)
4. Mark noise points (non-core, non-reachable)

**Sources:** [src/RearEnd/Transformer/DbscanAction.fs]()

#### Print Action

Displays results with appropriate formatting.

**Signature:** `'a -> unit`  
**Handles:**
- `ObjCollection`: Iterates and prints each value
- `ClusterResult`: Prints clusters with indices
- Arrays: Recursively prints elements
- `OutString`: Prints colored strings via `Terminal.Out`
- Default: Calls `ToString()`

**Sources:** [src/RearEnd/Transformer/PrintAction.fs]()

### Action Chaining Examples

**Example 1: Disassemble and print**
```
transformer load /bin/ls -- disasm -- print
```

**Example 2: Generate fingerprint**
```
transformer load malware.bin -- winnowing 5 3 -- print
```

**Example 3: Similarity detection**
```
transformer load sample.bin -- winnowing -- detect /malware/samples/
```

**Example 4: Binary clustering**
```
transformer load /samples/*.bin -- winnowing 4 4 -- dbscan 0.15 5 -- print
```

**Example 5: Parallel processing with comma**
```
transformer load a.bin , load b.bin -- winnowing -- jaccard
```

**Sources:** [src/RearEnd/Transformer/Program.fs:92-171]()

---

## Shared Utilities

All rear-end tools share common utility components:

### Terminal Output System

The `Terminal` class provides formatted table output with color support:

**Table Configuration:**
- `TableConfig`: Column widths, alignment (Left/Right), indentation, gap
- `<==` operator: Append row to table
- `<=/` operator: Append row and flush table

**Usage Pattern:**
```fsharp
Terminal.Out
<== TableConfig.DefaultTwoColumn
<== [ "Label:"; "Value" ]
<=/ [ "Next:"; "Value2" ]
```

**Sources:** [src/RearEnd/Utils/Terminal.fs]()

### ColoredString

`ColoredString` represents text with color segments for console output:

**Colors:** `NoColor`, `Green`, `Yellow`, `Blue`, `Red`, `Cyan`, `Magenta`  
**Methods:**
- `Add(color, str)`: Append colored segment
- `PadLeft(width)`: Left-pad with spaces
- `PadRight(width)`: Right-pad with spaces
- `Render(fn)`: Apply function to each segment

**Sources:** [src/RearEnd/Utils/ColoredString.fs]()

### Helper Functions

**FileViewer Helpers:**
- `normalizeEmpty`: Converts empty strings to "(n/a)" [src/RearEnd/FileViewer/Helper.fs:30-31]()
- `columnWidthOfAddr`: Computes address column width from word size [src/RearEnd/FileViewer/Helper.fs:36-37]()
- `toNBytes`: Formats byte counts [src/RearEnd/FileViewer/Helper.fs:33-34]()

**Transformer Helpers:**
- `makeByteArraySummary`: Summarizes byte arrays (first 14 bytes + "...") [src/RearEnd/Transformer/Utils.fs:48-49]()
- `buildNgram`: Constructs n-gram hash array with XXH32 [src/RearEnd/Transformer/Utils.fs:51-56]()

**Sources:** [src/RearEnd/FileViewer/Helper.fs](), [src/RearEnd/Transformer/Utils.fs]()

---

## Project Structure

### FileViewer

**Project:** `B2R2.RearEnd.FileViewer.fsproj`  
**Main Files:**
- `Program.fs`: Entry point and orchestration
- `DisplayItem.fs`: Display mode types
- `ELFViewer.fs`: ELF format viewer
- `PEViewer.fs`: PE format viewer
- `MachViewer.fs`: Mach-O format viewer
- `Helper.fs`: Formatting utilities

**Dependencies:** `B2R2.FrontEnd.BinFile`, `B2R2.FrontEnd.API`, `B2R2.RearEnd.Utils`

### BinDump

**Project:** `B2R2.RearEnd.BinDump.fsproj`  
**Main Files:**
- `Program.fs`: Entry point and file handling
- `BinCodeDumper.fs`: Core dumping implementation
- `DumpMode.fs`: Dump mode types
- `IBinDumper.fs`: Dumper interface
- `BinDumpOpts.fs`: Command-line options

**Dependencies:** `B2R2.FrontEnd.API`, `B2R2.RearEnd.Utils`

**Sources:** [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj]()

### Transformer

**Project:** `B2R2.RearEnd.Transformer.fsproj`  
**Main Files:**
- `Program.fs`: Action pipeline executor
- `Types.fs`: Data types (Binary, Fingerprint, etc.)
- `IAction.fs`: Action interface
- `Utils.fs`: Helper functions
- Individual action files (LoadAction, SliceAction, etc.)

**Dependencies:** `B2R2.FrontEnd.BinFile`, `B2R2.FrontEnd.API`, `B2R2.MiddleEnd.API`, `B2R2.MiddleEnd.LLVM`, `B2R2.RearEnd.Utils`, `System.IO.Hashing`

**Sources:** [src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj]()

---

## Integration with Front-End and Middle-End

```mermaid
graph TB
    subgraph "Rear-End Tools"
        FileViewer["FileViewer"]
        BinDump["BinDump"]
        Transformer["Transformer"]
    end
    
    subgraph "Front-End"
        BinHandle["BinHandle<br/>Binary access"]
        LiftingUnit["LiftingUnit<br/>Parse & lift"]
        BinFile["IBinFile<br/>ELF, PE, Mach-O"]
    end
    
    subgraph "Middle-End"
        CFGRecovery["CFG Recovery"]
        DataFlow["DataFlow Analysis"]
    end
    
    FileViewer --> BinHandle
    FileViewer --> BinFile
    
    BinDump --> BinHandle
    BinDump --> LiftingUnit
    BinDump --> BinFile
    
    Transformer --> BinHandle
    Transformer --> LiftingUnit
    Transformer --> BinFile
    Transformer -.optional.-> CFGRecovery
    
    BinHandle --> BinFile
    BinHandle --> LiftingUnit
```

**FileViewer** uses `BinHandle` to access binary files and calls format-specific APIs on `IBinFile` implementations (ELFBinFile, PEBinFile, MachBinFile).

**BinDump** uses `BinHandle` to create `LiftingUnit` for instruction parsing and lifting. It leverages file format information for section identification.

**Transformer** actions can use any part of B2R2's infrastructure. The `LoadAction` creates `BinHandle` objects, `DisasmAction` uses `LiftingUnit`, and advanced actions can invoke middle-end analysis components.

**Sources:** [src/RearEnd/FileViewer/Program.fs:225-231](), [src/RearEnd/BinDump/Program.fs:182-188](), [src/RearEnd/Transformer/LoadAction.fs]()

---

