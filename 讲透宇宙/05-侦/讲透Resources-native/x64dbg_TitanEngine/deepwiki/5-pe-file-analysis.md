<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 5 PE File Analysis · fetched 2026-11-16 -->

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDK/C/TitanEngine.h](SDK/C/TitanEngine.h)
- [TitanEngine/Global.OEPFinder.cpp](TitanEngine/Global.OEPFinder.cpp)
- [TitanEngine/TitanEngine.Debugger.Context.cpp](TitanEngine/TitanEngine.Debugger.Context.cpp)
- [TitanEngine/TitanEngine.Dumper.cpp](TitanEngine/TitanEngine.Dumper.cpp)
- [TitanEngine/TitanEngine.Process.cpp](TitanEngine/TitanEngine.Process.cpp)
- [TitanEngine/TitanEngine.Tracer.cpp](TitanEngine/TitanEngine.Tracer.cpp)
- [TitanEngine/stdafx.h](TitanEngine/stdafx.h)

</details>



TitanEngine provides comprehensive PE (Portable Executable) file analysis capabilities for reverse engineering and debugging Windows executables. This system handles PE file parsing, process memory dumping, code tracing, and Original Entry Point (OEP) detection for packed executables. The PE file analysis functions integrate closely with the debugging system to provide runtime analysis of loaded processes and their memory layouts.

For detailed PE structure manipulation, see [PE File Structure and Parsing](#5.1). For memory dumping operations, see [Process and Memory Dumping](#5.2). For import table handling, see [Import Table Reconstruction](#5.3). For static file operations, see [Static File Operations](#5.4).

## Core PE Data Structures

TitanEngine defines platform-specific PE structures that abstract the differences between 32-bit and 64-bit executables:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `PE32Struct` | 32-bit PE metadata | `ImageBase`, `OriginalEntryPoint`, `ImportTableAddress` |
| `PE64Struct` | 64-bit PE metadata | Same fields with 64-bit `ImageBase` |
| `PEStruct` | Platform-agnostic typedef | Resolves to appropriate struct at compile time |
| `FILE_STATUS_INFO` | PE validation results | `OveralEvaluation`, `FileIs64Bit`, `MissingDependencies` |
| `FILE_FIX_INFO` | PE repair information | `StrippedRelocation`, `StrippedExports`, `StrippedIAT` |

The system uses enumerated constants for accessing PE data fields consistently across different functions:

```mermaid
graph TB
    subgraph "PE Data Access Constants"
        A["UE_PE_OFFSET"] --> B["PE header offset"]
        C["UE_IMAGEBASE"] --> D["Base address"]
        E["UE_OEP"] --> F["Original Entry Point"]
        G["UE_IMPORTTABLEADDRESS"] --> H["Import table RVA"]
        I["UE_SECTIONNAME"] --> J["Section name"]
        K["UE_SECTIONVIRTUALOFFSET"] --> L["Section RVA"]
    end
    
    subgraph "Access Functions"
        M["GetPE32Data"] --> A
        M --> C
        M --> E
        N["GetPE32DataFromMappedFile"] --> G
        N --> I
        N --> K
    end
```

Sources: [TitanEngine/stdafx.h:750-814](), [SDK/C/TitanEngine.h:329-393]()

## PE File Dumping Pipeline

The dumping system reconstructs valid PE files from process memory, handling section alignment and header reconstruction:

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["Process Memory"]
        B["Module Base"]
        C["Memory Regions"]
    end
    
    subgraph "Validation"
        D["EngineValidateHeader"]
        E["DOS/PE Header Check"]
        F["Section Header Validation"]
    end
    
    subgraph "Reconstruction"
        G["Section Alignment Fix"]
        H["File Alignment Adjustment"]  
        I["Entry Point Update"]
        J["ImageBase Correction"]
    end
    
    subgraph "Output"
        K["Reconstructed PE File"]
        L["Memory Dump"]
        M["Module Dump"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    J --> L
    J --> M
```

The core dumping functions handle both 32-bit and 64-bit processes:

- `DumpProcess`/`DumpProcessW` - Dumps entire process image with proper PE reconstruction
- `DumpModule`/`DumpModuleW` - Dumps specific loaded modules  
- `DumpMemory`/`DumpMemoryW` - Raw memory dumps without PE reconstruction
- `DumpRegions`/`DumpRegionsW` - Dumps all accessible memory regions

Sources: [TitanEngine/TitanEngine.Dumper.cpp:7-550]()

## Original Entry Point Detection

TitanEngine implements sophisticated OEP detection for analyzing packed executables through the `GenericOEPTracerData` system:

```mermaid
graph TB
    subgraph "OEP Detection Components"
        A["GenericOEPTracerData"] --> B["Section Monitoring"]
        A --> C["Memory Breakpoints"]
        A --> D["Hash Comparison"]
        A --> E["Access Tracking"]
    end
    
    subgraph "Detection Process"
        F["GenericOEPTraceInit"] --> G["Read Original Sections"]
        G --> H["Set Memory BPX"]
        H --> I["Monitor API Calls"]
        I --> J["GenericOEPTraceHit"]
        J --> K["Compare Hashes"]
        K --> L["Detect Unpacking"]
    end
    
    subgraph "Callback System"
        M["InitCallBack"] --> N["Initialization"]
        O["EPCallBack"] --> P["OEP Found"]
    end
    
    A --> F
    L --> O
```

The OEP detection tracks section modifications by comparing runtime memory against original file contents using hash verification. Key components include:

- `TracerSectionData` - Stores original section data and access flags
- `GenericOEPVirtualProtectHit` - Monitors memory protection changes
- `GenericOEPTraceHited` - Analyzes memory access patterns for unpacking detection

Sources: [TitanEngine/Global.OEPFinder.cpp:10-296](), [TitanEngine/stdafx.h:924-951]()

## Code Tracing and Analysis

The tracing system provides instruction-level analysis for API detection and redirection analysis:

```mermaid
graph LR
    subgraph "Tracing Functions"
        A["TracerLevel1"] --> B["API Detection"]
        C["HashTracerLevel1"] --> D["Instruction Hashing"]
        E["TracerDetectRedirection"] --> F["Packer Detection"]
    end
    
    subgraph "Analysis Engine"
        G["EngineGlobalTracerHandler1"] --> H["Instruction Analysis"]
        H --> I["Jump Detection"]
        H --> J["Call Analysis"]  
        H --> K["Redirection Patterns"]
    end
    
    subgraph "Detection Patterns"
        L["Long JMP (0xE9)"]
        M["Near JMP (0xFF25)"]
        N["PUSH/RET (0x68/0xC3)"]
        O["Various Packers"]
    end
    
    A --> G
    C --> G
    E --> G
    I --> L
    I --> M
    J --> N
    K --> O
```

The tracing engine recognizes multiple instruction patterns and packer signatures:

- **Jump Analysis** - Detects direct and indirect jumps to APIs
- **Instruction Filtering** - Skips garbage instructions (NOPs, redundant MOVs)
- **Packer Detection** - Identifies known redirection patterns from various packers
- **Hash Comparison** - Compares instruction sequences against known API patterns

Sources: [TitanEngine/TitanEngine.Tracer.cpp:11-1157]()

## Integration Architecture

The PE analysis system integrates with TitanEngine's core debugging and process manipulation capabilities:

```mermaid
graph TB
    subgraph "PE Analysis Core"
        A["PE32Struct/PE64Struct"]
        B["DumpProcess Functions"]
        C["TracerLevel1"]
        D["GenericOEPTracer"]
    end
    
    subgraph "Debugging System"
        E["DebugLoop"] 
        F["Breakpoint System"]
        G["Context Management"]
        H["Memory Operations"]
    end
    
    subgraph "Process Control"
        I["Process Attachment"]
        J["Memory Reading"]
        K["Module Enumeration"]
        L["Handle Management"]
    end
    
    subgraph "External Dependencies"
        M["diStorm3 Disassembler"]
        N["Scylla Import Reconstruction"]
        O["LZMA Decompression"]
    end
    
    B --> H
    B --> J
    C --> M
    C --> K
    D --> F
    D --> G
    A --> L
```

Key integration points include:

- **Memory Operations** - Uses `MemoryReadSafe`/`MemoryWriteSafe` for safe process memory access
- **Context Management** - Leverages `TITAN_ENGINE_CONTEXT_t` for register manipulation during tracing
- **Breakpoint System** - Integrates with hardware and memory breakpoints for OEP detection
- **Disassembly** - Uses diStorm3 through `StaticLengthDisassemble` for instruction analysis

Sources: [TitanEngine/stdafx.h:750-814](), [TitanEngine/TitanEngine.Dumper.cpp:7-550](), [TitanEngine/TitanEngine.Tracer.cpp:11-1157](), [TitanEngine/Global.OEPFinder.cpp:10-296]()

---

