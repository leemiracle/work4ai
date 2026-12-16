<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 2 Memory System · fetched 2026-11-16 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/HotKeys.lfm](Cheat Engine/HotKeys.lfm)
- [Cheat Engine/HotKeys.lrt](Cheat Engine/HotKeys.lrt)
- [Cheat Engine/HotKeys.pas](Cheat Engine/HotKeys.pas)
- [Cheat Engine/MemoryBrowserFormUnit.lfm](Cheat Engine/MemoryBrowserFormUnit.lfm)
- [Cheat Engine/MemoryBrowserFormUnit.pas](Cheat Engine/MemoryBrowserFormUnit.pas)
- [Cheat Engine/MemoryRecordUnit.pas](Cheat Engine/MemoryRecordUnit.pas)
- [Cheat Engine/OpenSave.pas](Cheat Engine/OpenSave.pas)
- [Cheat Engine/StructuresFrm2.lfm](Cheat Engine/StructuresFrm2.lfm)
- [Cheat Engine/StructuresFrm2.lrt](Cheat Engine/StructuresFrm2.lrt)
- [Cheat Engine/StructuresFrm2.pas](Cheat Engine/StructuresFrm2.pas)
- [Cheat Engine/Structuresfrm.lfm](Cheat Engine/Structuresfrm.lfm)
- [Cheat Engine/Structuresfrm.pas](Cheat Engine/Structuresfrm.pas)
- [Cheat Engine/addresslist.pas](Cheat Engine/addresslist.pas)
- [Cheat Engine/disassemblerviewlinesunit.pas](Cheat Engine/disassemblerviewlinesunit.pas)
- [Cheat Engine/disassemblerviewunit.pas](Cheat Engine/disassemblerviewunit.pas)
- [Cheat Engine/formAddressChangeUnit.lfm](Cheat Engine/formAddressChangeUnit.lfm)
- [Cheat Engine/formAddressChangeUnit.pas](Cheat Engine/formAddressChangeUnit.pas)
- [Cheat Engine/foundlisthelper.pas](Cheat Engine/foundlisthelper.pas)
- [Cheat Engine/frmMemviewPreferencesUnit.lfm](Cheat Engine/frmMemviewPreferencesUnit.lfm)
- [Cheat Engine/frmMemviewPreferencesUnit.lrt](Cheat Engine/frmMemviewPreferencesUnit.lrt)
- [Cheat Engine/frmMemviewPreferencesUnit.pas](Cheat Engine/frmMemviewPreferencesUnit.pas)
- [Cheat Engine/frmStructures2ElementInfoUnit.lfm](Cheat Engine/frmStructures2ElementInfoUnit.lfm)
- [Cheat Engine/frmStructures2ElementInfoUnit.lrt](Cheat Engine/frmStructures2ElementInfoUnit.lrt)
- [Cheat Engine/frmStructures2ElementInfoUnit.pas](Cheat Engine/frmStructures2ElementInfoUnit.pas)
- [Cheat Engine/frmstructuresconfigunit.lfm](Cheat Engine/frmstructuresconfigunit.lfm)
- [Cheat Engine/frmstructuresconfigunit.lrt](Cheat Engine/frmstructuresconfigunit.lrt)
- [Cheat Engine/frmstructuresconfigunit.pas](Cheat Engine/frmstructuresconfigunit.pas)
- [Cheat Engine/hexviewunit.pas](Cheat Engine/hexviewunit.pas)
- [Cheat Engine/hotkeyhandler.pas](Cheat Engine/hotkeyhandler.pas)

</details>



The Memory System is Cheat Engine's core infrastructure for inspecting, manipulating, and visualizing process memory. It provides comprehensive tools for memory browsing, structure analysis, value tracking, and real-time memory editing across multiple views and interaction paradigms.

For information about memory scanning and search functionality, see [Scanning System](#3). For debugging-specific memory features, see [Debugging System](#4).

## Overview

The Memory System consists of four primary components that work together to provide comprehensive memory analysis capabilities:

```mermaid
graph TB
    subgraph "Memory System Core"
        MB["TMemoryBrowser<br/>Main Memory Viewer"]
        AL["TAddresslist<br/>Memory Record Manager"]
        SD["TfrmStructures2<br/>Structure Dissector"]
        HV["THexView<br/>Raw Memory Display"]
    end
    
    subgraph "Memory Records"
        MR["TMemoryRecord<br/>Individual Entries"]
        MRH["TMemoryRecordHotkey<br/>Keyboard Actions"]
        MO["TMemrecOffset<br/>Pointer Offsets"]
    end
    
    subgraph "Structure Analysis"
        DS["TDissectedStruct<br/>Structure Definition"]
        SE["TStructelement<br/>Structure Fields"]
        SC["TStructColumn<br/>Data Columns"]
        SG["TStructGroup<br/>Address Groups"]
    end
    
    MB --> AL
    MB --> HV
    AL --> MR
    MR --> MRH
    MR --> MO
    SD --> DS
    DS --> SE
    SD --> SC
    SD --> SG
    
    AL -.-> SD
    MB -.-> SD
```

Sources: [MemoryBrowserFormUnit.pas:32](), [addresslist.pas:32](), [StructuresFrm2.pas:392](), [hexviewunit.pas:65](), [MemoryRecordUnit.pas:108]()

## Memory Browser

The `TMemoryBrowser` class serves as the primary interface for memory exploration, combining multiple views and debugging tools in a unified interface.

### Core Components

```mermaid
graph LR
    subgraph "TMemoryBrowser"
        DV["disassemblerview<br/>TDisassemblerview"]
        HV["hexview<br/>THexview"]
        RV["RegisterView<br/>TPanel"]
        ST["Stacktrace Panel<br/>TPanel"]
        TB["Debug Toolbar<br/>TToolBar"]
    end
    
    subgraph "Views"
        DV --> DL["TDisassemblerLine<br/>Assembly Display"]
        HV --> PI["TPageinfo<br/>Memory Pages"]
        RV --> REG["Register Labels"]
        ST --> STC["lvStacktraceData<br/>TListView"]
    end
    
    subgraph "Context"
        CTX["context: pointer<br/>Debug Context"]
        CH["contexthandler<br/>TContextInfo"]
        TH["thhandle: Thandle<br/>Thread Handle"]
    end
    
    DV --> CTX
    CTX --> CH
    CH --> TH
```

The memory browser integrates multiple viewing modes through splitter-based layouts, allowing users to simultaneously view disassembled code, raw memory bytes, CPU registers, and call stack information.

Sources: [MemoryBrowserFormUnit.pas:670-675](), [MemoryBrowserFormUnit.pas:184-220]()

### Memory Access Methods

The browser supports multiple memory reading strategies based on debugging context:

```mermaid
graph TD
    MEM["Memory Access Request"]
    
    MEM --> CR3{Has CR3?}
    CR3 -->|Yes| DBVM["ReadProcessMemoryCR3<br/>DBVM Hypervisor"]
    CR3 -->|No| NORMAL["ReadProcessMemory<br/>Standard API"]
    
    NORMAL --> NK["NewKernelHandler<br/>Kernel-level Access"]
    NORMAL --> MAC["macport<br/>macOS Port"]
    
    DBVM --> HYPER["Hypervisor Memory<br/>Direct Physical Access"]
    NK --> PROC["Process Memory<br/>Virtual Address Space"]
    MAC --> MACH["Mach Port<br/>macOS Memory"]
```

Sources: [MemoryBrowserFormUnit.pas:927-934]()

## Memory Records and Address Lists

Memory records represent individual memory locations being tracked, with the address list providing management and display capabilities.

### Memory Record Structure

```mermaid
graph TB
    subgraph "TMemoryRecord Core"
        ID["fID: integer<br/>Unique Identifier"]
        DESC["fDescription: string<br/>User Label"]
        ADDR["interpretableaddress: string<br/>Address Expression"]
        VT["fVarType: TVariableType<br/>Data Type"]
        VAL["CurrentValue: string<br/>Current Memory Value"]
    end
    
    subgraph "State Management"
        ACT["fActive: boolean<br/>Freeze State"]
        FVAL["FrozenValue: string<br/>Frozen Value"]
        UND["UndoValue: string<br/>Undo Buffer"]
        EDIT["editcount: integer<br/>Edit Lock"]
    end
    
    subgraph "Pointer Support"
        POFF["fpointeroffsets<br/>TMemrecOffset[]"]
        BASE["BaseAddress: ptrUint<br/>Calculated Base"]
        REAL["RealAddress: ptrUint<br/>Final Address"]
    end
    
    subgraph "UI Integration"
        TN["treenode: TTreenode<br/>List Display"]
        SEL["isSelected: boolean<br/>Selection State"]
        COL["fColor: TColor<br/>Display Color"]
    end
    
    ID --> ADDR
    ADDR --> POFF
    POFF --> BASE
    BASE --> REAL
    REAL --> VAL
    VAL --> FVAL
    ACT --> FVAL
```

Sources: [MemoryRecordUnit.pas:108-245](), [MemoryRecordUnit.pas:57-98]()

### Address List Management

The `TAddresslist` class provides the primary interface for managing collections of memory records:

```mermaid
graph LR
    subgraph "TAddresslist"
        TV["Treeview<br/>Main Display"]
        HD["header<br/>THeaderControl"]
        ALE["AddressListEditor<br/>TAddressListEditor"]
    end
    
    subgraph "Operations"
        ADD["addaddress()<br/>Create Entry"]
        DEL["DeleteSelected()<br/>Remove Entries"]
        ACT["ActivateSelected()<br/>Enable Freeze"]
        SORT["Sort Methods<br/>Multiple Criteria"]
    end
    
    subgraph "Persistence"
        SAVE["saveTableXMLToNode()<br/>Export to XML"]
        LOAD["loadTableXMLFromNode()<br/>Import from XML"]
        CACHE["descriptionhashlist<br/>Fast Lookup"]
    end
    
    TV --> ADD
    TV --> DEL
    HD --> SORT
    ALE --> SAVE
    SAVE --> LOAD
    CACHE --> ADD
```

Sources: [addresslist.pas:32-216](), [addresslist.pas:125-176]()

## Structure Dissection System

The structure dissector enables detailed analysis of complex memory layouts through visual structure definition and real-time data inspection.

### Structure Definition Architecture

```mermaid
graph TB
    subgraph "Structure Definition"
        DS["TDissectedStruct<br/>Structure Container"]
        SE["TStructelement<br/>Field Definition"]
        CT["fCustomType<br/>TCustomType"]
        VT["fvartype<br/>TVariableType"]
    end
    
    subgraph "Display Organization"
        SG["TStructGroup<br/>Address Group"]
        SC["TStructColumn<br/>Data Column"]
        STN["TStructureTreeNode<br/>Tree Display"]
    end
    
    subgraph "Memory Analysis"
        ADDR["Address Resolution"]
        VAL["Value Extraction"]
        PTR["Pointer Following"]
        NEST["Nested Structures"]
    end
    
    DS --> SE
    SE --> CT
    SE --> VT
    SG --> SC
    SC --> STN
    STN --> ADDR
    ADDR --> VAL
    SE --> PTR
    PTR --> NEST
```

Sources: [StructuresFrm2.pas:135-131](), [StructuresFrm2.pas:56-131](), [StructuresFrm2.pas:240-278]()

### Structure Visualization System

The structure dissector provides multiple viewing modes for memory layout analysis:

```mermaid
graph LR
    subgraph "frmStructures2 UI"
        TV["tvStructureView<br/>TTreeView"]
        HC["HeaderControl1<br/>Column Headers"]
        PG["pnlGroups<br/>Address Groups"]
        SB["sbSelection<br/>Status Info"]
    end
    
    subgraph "Interaction"
        EDIT["Element Editing"]
        NAV["Tree Navigation"]
        RESIZE["Column Resizing"]
        UPDATE["Auto-Update"]
    end
    
    subgraph "Data Flow"
        ADDR["Address Input"]
        PARSE["Structure Parsing"]
        RENDER["Visual Rendering"]
        EXPORT["Data Export"]
    end
    
    PG --> ADDR
    ADDR --> PARSE
    PARSE --> TV
    TV --> RENDER
    HC --> RESIZE
    EDIT --> UPDATE
    RENDER --> EXPORT
```

Sources: [StructuresFrm2.pas:392-683](), [StructuresFrm2.lfm:16-53]()

## Memory Visualization Components

### Hex View System

The `THexView` component provides low-level memory inspection with multiple display formats:

```mermaid
graph TB
    subgraph "THexView Core"
        ADDR["fAddress: ptrUint<br/>Base Address"]
        MM["MemoryMap: TMap<br/>Page Cache"]
        OSB["offscreenBitmap<br/>Rendering Buffer"]
        VSB["verticalscrollbar<br/>Navigation"]
    end
    
    subgraph "Display Configuration"
        DT["fDisplayType<br/>TDisplayType"]
        CE["fCharEncoding<br/>TCharEncoding"]
        BPL["bytesPerLine<br/>Row Width"]
        SEP["fbytesPerSeperator<br/>Grouping"]
    end
    
    subgraph "Editing Support"
        EDIT["editing: boolean<br/>Edit Mode"]
        SEL["selected/selected2<br/>Selection Range"]
        ECUR["editingCursorPos<br/>Cursor Position"]
        ETYPE["editingType<br/>Edit Region"]
    end
    
    ADDR --> MM
    MM --> OSB
    DT --> BPL
    CE --> SEP
    EDIT --> SEL
    SEL --> ECUR
```

Sources: [hexviewunit.pas:65-311](), [hexviewunit.pas:32-46]()

### Memory Page Management

The hex view implements efficient memory caching through page-based access:

```mermaid
graph LR
    subgraph "Memory Caching"
        PI["TPageinfo<br/>4KB Page Cache"]
        BA["baseaddress: ptruint<br/>Page Start"]
        RD["readable: boolean<br/>Access Status"]
        MOD["inModule: boolean<br/>Module Flag"]
        DATA["data: array[0..4095]<br/>Cached Bytes"]
    end
    
    subgraph "Access Patterns"
        REQ["Memory Request"]
        CACHE["GetPageInfo()"]
        LOAD["LoadMemoryRegion()"]
        RENDER["Display Update"]
    end
    
    REQ --> CACHE
    CACHE --> PI
    PI --> BA
    BA --> RD
    RD --> DATA
    LOAD --> DATA
    DATA --> RENDER
```

Sources: [hexviewunit.pas:54-61](), [hexviewunit.pas:151-153]()

## System Integration and Data Flow

The Memory System components integrate through well-defined interfaces and shared data structures:

```mermaid
graph TB
    subgraph "External Input"
        PROC["Target Process"]
        USER["User Actions"]
        SCAN["Memory Scanner"]
    end
    
    subgraph "Memory System Core"
        MB["Memory Browser"]
        AL["Address List"]
        SD["Structure Dissector"]
    end
    
    subgraph "Data Processing"
        MR["Memory Records"]
        PARSE["Address Parsing"]
        CACHE["Value Caching"]
        RENDER["Display Rendering"]
    end
    
    subgraph "Persistence"
        XML["XML Export/Import"]
        STATE["UI State"]
        CONFIG["Configuration"]
    end
    
    PROC --> MB
    USER --> AL
    SCAN --> MR
    
    MB --> PARSE
    AL --> MR
    SD --> CACHE
    
    MR --> RENDER
    PARSE --> CACHE
    CACHE --> RENDER
    
    AL --> XML
    MB --> STATE
    SD --> CONFIG
```

Sources: [MemoryBrowserFormUnit.pas:349-542](), [addresslist.pas:500-573](), [StructuresFrm2.pas:542-683]()

---

