<!-- source: DeepWiki mcp.deepwiki.com · repo tobefuturer/restore-symbol · page 3 Core Symbol Restoration Engine · fetched 2026-11-16 -->

# Core Symbol Restoration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/restore-symbol.m](source/restore-symbol.m)

</details>



## Purpose and Scope

The Core Symbol Restoration Engine is the central processing module that performs Mach-O binary modification to inject restored symbols into stripped iOS binaries. This module implements the core `restore_symbol` function that orchestrates symbol collection, binary parsing, and direct manipulation of Mach-O load commands and segments.

For information about symbol collection and processing, see [Symbol Processing System](#4). For details about the command-line interface that invokes this engine, see [Command Line Usage](#2.2).

## Core Processing Pipeline

The engine follows a structured pipeline that processes input binaries through symbol collection, binary analysis, and Mach-O modification phases:

### Symbol Restoration Flow

```mermaid
flowchart TD
    Input["restore_symbol function<br/>source/restore-symbol.m:36"]
    
    Input --> Validate["Input validation<br/>File existence checks"]
    Validate --> LoadBinary["CDFile fileWithContentsOfFile<br/>Load Mach-O binary"]
    LoadBinary --> CheckArch["Architecture validation<br/>Fat file rejection"]
    
    CheckArch --> CreateCollector["RSSymbolCollector initialization<br/>source/restore-symbol.m:79"]
    
    CreateCollector --> OCDetect{"OC method detection<br/>oc_detect_enable flag"}
    OCDetect -->|enabled| ScanOC["RSScanMethodVisitor scan<br/>source/restore-symbol.m:103"]
    OCDetect -->|disabled| JSONParse
    ScanOC --> JSONParse
    
    JSONParse["Parse JSON symbols<br/>RSSymbol symbolsWithJson<br/>source/restore-symbol.m:120"]
    
    JSONParse --> GenerateTables["Generate binary tables<br/>generateAppendStringTable<br/>source/restore-symbol.m:133"]
    
    GenerateTables --> ModifyHeaders["Modify Mach-O headers<br/>LC_SYMTAB, LC_DYSYMTAB"]
    ModifyHeaders --> ModifySegments["Modify __LINKEDIT segment<br/>source/restore-symbol.m:208"]
    ModifySegments --> ReplaceRestrict{"Replace __RESTRICT?<br/>replace_restrict flag"}
    
    ReplaceRestrict -->|yes| RenameRestrict["Rename __RESTRICT segment<br/>source/restore-symbol.m:162"]
    ReplaceRestrict -->|no| InsertData
    RenameRestrict --> InsertData
    
    InsertData["Insert symbol and string data<br/>replaceBytesInRange<br/>source/restore-symbol.m:227-229"]
    InsertData --> WriteOutput["Write modified binary<br/>source/restore-symbol.m:232"]
```

Sources: [source/restore-symbol.m:36-244]()

### Mach-O Binary Modification Process

The engine directly manipulates Mach-O binary structures through precise byte-level operations:

```mermaid
graph TB
    subgraph "Input Binary Analysis"
        CDFile["CDFile<br/>Binary parser"]
        CDMachOFile["CDMachOFile<br/>Mach-O representation"]
        Is32Bit["Architecture detection<br/>uses64BitABI check"]
    end
    
    subgraph "Load Command Modifications"
        LC_SYMTAB["LC_SYMTAB command<br/>symtab_command struct<br/>nsyms, stroff, strsize"]
        LC_DYSYMTAB["LC_DYSYMTAB command<br/>dysymtab_command struct<br/>indirectsymoff adjustment"]
        LC_SEGMENT["__LINKEDIT segment<br/>segment_command struct<br/>filesize, vmsize expansion"]
    end
    
    subgraph "Data Insertion Points"
        StringTable["String table insertion<br/>origin_string_table_offset<br/>+ origin_string_table_size"]
        SymbolTable["Symbol table insertion<br/>origin_symbol_table_offset<br/>+ nsyms * NListSize"]
        Padding["Code signature padding<br/>16-byte alignment<br/>vm_addr_round"]
    end
    
    subgraph "Binary Output"
        OutData["NSMutableData outData<br/>Modified binary buffer"]
        WriteFile["writeToFile output<br/>chmod 0755 permissions"]
    end
    
    CDFile --> CDMachOFile
    CDMachOFile --> Is32Bit
    CDMachOFile --> LC_SYMTAB
    CDMachOFile --> LC_DYSYMTAB
    CDMachOFile --> LC_SEGMENT
    
    LC_SYMTAB --> StringTable
    LC_SYMTAB --> SymbolTable
    StringTable --> Padding
    SymbolTable --> OutData
    Padding --> OutData
    OutData --> WriteFile
```

Sources: [source/restore-symbol.m:75-76](), [source/restore-symbol.m:143-147](), [source/restore-symbol.m:191-221](), [source/restore-symbol.m:227-236]()

## Symbol Integration Workflow

The engine integrates symbols from multiple sources and generates Mach-O compatible binary structures:

### Symbol Collection and Binary Generation

| Phase | Function | File Location | Purpose |
|-------|----------|---------------|---------|
| Collection Setup | `RSSymbolCollector *collector = [RSSymbolCollector new]` | [source/restore-symbol.m:79]() | Initialize symbol aggregation |
| OC Method Scanning | `RSScanMethodVisitor *visitor = [[RSScanMethodVisitor alloc] initWithSymbolCollector:collector]` | [source/restore-symbol.m:103]() | Extract Objective-C runtime symbols |
| JSON Symbol Parsing | `NSArray *jsonSymbols = [RSSymbol symbolsWithJson:jsonData]` | [source/restore-symbol.m:120]() | Load external symbol definitions |
| Binary Table Generation | `[collector generateAppendStringTable:&string_table_append_data appendSymbolTable:&symbol_table_append_data]` | [source/restore-symbol.m:133]() | Create Mach-O symbol/string tables |

### Architecture-Specific Binary Manipulation

```mermaid
graph LR
    subgraph "Architecture Detection"
        Uses64Bit["machOFile.uses64BitABI<br/>source/restore-symbol.m:76"]
        Is32Bit["const bool Is32Bit<br/>Architecture flag"]
    end
    
    subgraph "Structure Size Calculations"
        IntSize["IntSize macro<br/>uint32_t vs uint64_t"]
        NListSize["NListSize macro<br/>nlist vs nlist_64"]
        SegmentCommand["segment_command vs<br/>segment_command_64"]
    end
    
    subgraph "Binary Modifications"
        SegmentMod32["32-bit segment modification<br/>struct segment_command"]
        SegmentMod64["64-bit segment modification<br/>struct segment_command_64"]
        VMRound["vm_addr_round macro<br/>Page alignment"]
    end
    
    Uses64Bit --> Is32Bit
    Is32Bit --> IntSize
    Is32Bit --> NListSize
    Is32Bit --> SegmentCommand
    
    IntSize --> SegmentMod32
    IntSize --> SegmentMod64
    NListSize --> SegmentMod32
    NListSize --> SegmentMod64
    
    SegmentMod32 --> VMRound
    SegmentMod64 --> VMRound
```

Sources: [source/restore-symbol.m:26-27](), [source/restore-symbol.m:30](), [source/restore-symbol.m:209-220]()

## Technical Implementation Details

### Load Command Offset Calculations

The engine performs precise calculations to maintain binary integrity while inserting new symbol data:

```mermaid
flowchart TD
    subgraph "Size Calculations"
        SymbolCount["increase_symbol_num<br/>collector.symbols.count"]
        StringSize["increase_size_string_tab<br/>string_table_append_data.length"]
        SymbolSize["increase_size_symtab<br/>symbol_table_append_data.length"]
        TotalSize["increase_size_all_without_padding<br/>symtab + string sizes"]
    end
    
    subgraph "Offset Adjustments"
        SymtabUpdate["LC_SYMTAB updates<br/>nsyms += increase_symbol_num<br/>stroff += increase_size_symtab"]
        DysymtabUpdate["LC_DYSYMTAB updates<br/>indirectsymoff += increase_size_symtab"]
        LinkeditUpdate["__LINKEDIT segment<br/>filesize += total_increase<br/>vmsize = vm_addr_round(filesize)"]
    end
    
    subgraph "Code Signature Handling"
        FindCodesign["Locate LC_CODE_SIGNATURE<br/>16-byte alignment requirement"]
        CalculatePadding["string_table_padding<br/>vm_addr_round alignment"]
        UpdateCodesign["dataoff = final_offset<br/>Preserve signature validity"]
    end
    
    SymbolCount --> SymtabUpdate
    StringSize --> SymtabUpdate
    SymbolSize --> SymtabUpdate
    TotalSize --> LinkeditUpdate
    
    SymbolSize --> DysymtabUpdate
    TotalSize --> FindCodesign
    FindCodesign --> CalculatePadding
    CalculatePadding --> UpdateCodesign
```

Sources: [source/restore-symbol.m:136-140](), [source/restore-symbol.m:191-203](), [source/restore-symbol.m:171-188]()

### Optional __RESTRICT Segment Handling

The engine can optionally rename the `__RESTRICT` segment to bypass iOS code signing restrictions:

| Operation | Code Location | Technical Details |
|-----------|---------------|-------------------|
| Segment Lookup | [source/restore-symbol.m:150]() | `[machOFile segmentWithName:@"__RESTRICT"]` |
| Command Pointer | [source/restore-symbol.m:152]() | `(struct segment_command *)((char *)outData.mutableBytes + restrict_seg.commandOffset)` |
| Section Pointer | [source/restore-symbol.m:157]() | `(struct section *)((char *)outData.mutableBytes + restrict_seg.commandOffset + cmd_size)` |
| Name Modification | [source/restore-symbol.m:162-163]() | `strncpy(restrict_seg_cmd->segname, "__restrict", 16)` |

The rename operation changes `__RESTRICT` to `__restrict` (lowercase) to potentially bypass iOS restrictions on certain segment names during app installation and execution.

Sources: [source/restore-symbol.m:149-168]()

---

