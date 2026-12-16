<!-- source: DeepWiki mcp.deepwiki.com · repo tobefuturer/restore-symbol · page 5 External Tool Integration · fetched 2026-11-16 -->

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [restore-symbol.xcodeproj/project.pbxproj](restore-symbol.xcodeproj/project.pbxproj)
- [search_oc_block/ida_search_block.py](search_oc_block/ida_search_block.py)

</details>



This document explains how restore-symbol integrates with external reverse engineering tools and dependencies to perform comprehensive symbol restoration. The integration encompasses static analysis tools, Mach-O parsing libraries, and iOS deployment infrastructure that work together to enable the complete reverse engineering workflow.

For information about the core symbol restoration engine that uses these integrations, see [Core Symbol Restoration Engine](#3). For details about the build system that manages these dependencies, see [Build System Architecture](#6.1).

## Integration Architecture Overview

The restore-symbol tool integrates with multiple external tools and libraries to provide a complete symbol restoration pipeline:

```mermaid
graph TB
    subgraph "External Static Analysis"
        IDA["IDA Pro"]
        IDAPy["ida_search_block.py"]
        IDA --> IDAPy
    end
    
    subgraph "External Libraries"
        CDProj["class-dump.xcodeproj"]
        CDLib["libMachObjC.a"]
        Foundation["Foundation.framework"]
        CDProj --> CDLib
    end
    
    subgraph "restore-symbol Core"
        Main["main.m"]
        Core["restore-symbol.m"]
        Visitor["RSScanMethodVisitor.m"]
        Collector["RSSymbolCollector.m"]
    end
    
    subgraph "Symbol Sources"
        JSONSym["JSON Symbol Files"]
        OCMethods["Objective-C Methods"]
    end
    
    subgraph "iOS Deployment"
        Deploy["ios-deploy"]
        CodeSign["codesign"]
        LLDB["lldb"]
    end
    
    IDAPy --> JSONSym
    CDLib --> Visitor
    CDLib --> Core
    Foundation --> Core
    JSONSym --> Collector
    OCMethods --> Collector
    Core --> Deploy
    Deploy --> CodeSign
    CodeSign --> LLDB
    
    style IDAPy fill:#f9f9f9
    style CDLib fill:#f9f9f9
    style Core fill:#e8e8e8
```

**Integration Dependencies Flow**

Sources: [restore-symbol.xcodeproj/project.pbxproj:85-100](), [search_oc_block/ida_search_block.py:1-200]()

## IDA Pro Block Detection Integration

The `ida_search_block.py` script provides automated Objective-C block detection capabilities within IDA Pro, generating JSON symbol files that restore-symbol can consume.

### Block Detection Algorithm

```mermaid
flowchart TD
    A["IDA Pro Binary Analysis"] --> B{"Architecture Detection"}
    B -->|32-bit| C["IS32BIT = True"]
    B -->|64-bit| D["IS32BIT = False"]
    B -->|Mac| E["IS_MAC = True"]
    B -->|iOS| F["IS_MAC = False"]
    
    C --> G["GlobalBlockAddr = __NSConcreteGlobalBlock"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Scan DataRefsTo(GlobalBlockAddr)"]
    H --> I["Extract func pointer at offset 12/16"]
    
    I --> J["AllGlobalBlockMap[func] = info"]
    
    G --> K["Find __NSConcreteStackBlock references"]
    K --> L["Filter TEXT section references"]
    L --> M["Scan surrounding instructions"]
    M --> N["Extract function pointers"]
    N --> O["isPossibleStackBlockForFunc()"]
    O -->|Valid| P["allPossibleStackBlockFunc"]
    
    J --> Q["findBlockName() for each block"]
    P --> Q
    Q --> R["Generate JSON output"]
    R --> S["block_symbol.json"]
    
    style S fill:#e8e8e8
```

**IDA Pro Block Detection Pipeline**

The script implements a dual-phase block detection strategy:

1. **Global Block Detection**: Identifies blocks referenced through `__NSConcreteGlobalBlock` at [search_oc_block/ida_search_block.py:23-47]()
2. **Stack Block Detection**: Locates stack-allocated blocks through `__NSConcreteStackBlock` references at [search_oc_block/ida_search_block.py:132-166]()

### Block Validation Logic

The validation function `isPossibleStackBlockForFunc()` ensures discovered function pointers are legitimate Objective-C blocks:

| Validation Check | Purpose | Implementation |
|-----------------|---------|----------------|
| TEXT Section | Block must be in executable code | [search_oc_block/ida_search_block.py:56-57]() |
| Function Start | Block address must be function start | [search_oc_block/ida_search_block.py:59-60]() |
| No Direct Calls | Blocks aren't called directly | [search_oc_block/ida_search_block.py:63-65]() |
| TEXT References | All references from TEXT section | [search_oc_block/ida_search_block.py:68-72]() |
| Single Parent | Referenced from exactly one function | [search_oc_block/ida_search_block.py:75-79]() |

### JSON Output Format

The script generates structured JSON containing block symbols:

```json
[
  {
    "address": "0x12345678",
    "name": "-[ClassName methodName]_block"
  }
]
```

This format is consumed by the `RSSymbol` deserialization system documented in [Symbol Data Model](#4.1).

Sources: [search_oc_block/ida_search_block.py:12-200]()

## class-dump Library Integration

The restore-symbol project integrates the class-dump library through multiple mechanisms to leverage its Mach-O analysis capabilities.

### Integration Architecture

```mermaid
graph TB
    subgraph "class-dump Repository"
        CDXcode["class-dump.xcodeproj"]
        CDSource["Source Files"]
        CDLib["libMachObjC.a"]
        CDHeaders["Header Files"]
        
        CDXcode --> CDLib
        CDSource --> CDLib
    end
    
    subgraph "restore-symbol Integration"
        RSXcode["restore-symbol.xcodeproj"]
        Submodule["Git Submodule Reference"]
        DirectInclude["Direct Source Inclusion"]
        BuildDep["Build Dependency"]
        
        RSXcode --> Submodule
        RSXcode --> DirectInclude  
        RSXcode --> BuildDep
    end
    
    subgraph "Included class-dump Components"
        CDClassDump["CDClassDump.m"]
        CDVisitor["CDVisitor.m"]
        CDTypeController["CDTypeController.m"]
        CDSearchPath["CDSearchPathState.m"]
        CDStructTable["CDStructureTable.m"]
        CDStructInfo["CDStructureInfo.m"]
    end
    
    Submodule --> CDSource
    DirectInclude --> CDClassDump
    DirectInclude --> CDVisitor
    DirectInclude --> CDTypeController
    DirectInclude --> CDSearchPath
    DirectInclude --> CDStructTable
    DirectInclude --> CDStructInfo
    BuildDep --> CDLib
    
    style CDLib fill:#f0f0f0
    style DirectInclude fill:#e8e8e8
```

**class-dump Integration Methods**

### Xcode Project Integration

The restore-symbol Xcode project references class-dump through project dependencies:

| Integration Type | File Reference | Purpose |
|-----------------|----------------|---------|
| Project Reference | [restore-symbol.xcodeproj/project.pbxproj:85]() | Links to `class-dump/class-dump.xcodeproj` |
| Library Dependency | [restore-symbol.xcodeproj/project.pbxproj:154]() | Links `libMachObjC.a` static library |
| Target Dependency | [restore-symbol.xcodeproj/project.pbxproj:294-298]() | Ensures MachObjC target builds first |

### Direct Source File Inclusion

Key class-dump source files are directly included in the restore-symbol build:

```mermaid
graph LR
    subgraph "class-dump Source Files"
        CD1["CDClassDump.m"]
        CD2["CDVisitor.m"] 
        CD3["CDTypeController.m"]
        CD4["CDSearchPathState.m"]
        CD5["CDStructureTable.m"]
        CD6["CDStructureInfo.m"]
    end
    
    subgraph "restore-symbol Build"
        Build["Sources Build Phase"]
    end
    
    CD1 --> Build
    CD2 --> Build
    CD3 --> Build
    CD4 --> Build
    CD5 --> Build
    CD6 --> Build
    
    style Build fill:#e8e8e8
```

**Direct Source Inclusion References**

These files are referenced with paths like `../class-dump/Source/CDClassDump.m` in [restore-symbol.xcodeproj/project.pbxproj:95-100]().

### Build Configuration

The Xcode project configures header search paths to access class-dump headers:

- **Header Search Path**: `$(SRCROOT)/class-dump/Source/**` at [restore-symbol.xcodeproj/project.pbxproj:389]()
- **Prefix Header**: Includes class-dump declarations via [restore-symbol.xcodeproj/project.pbxproj:386]()
- **Linker Flags**: `-all_load` ensures all class-dump symbols are linked at [restore-symbol.xcodeproj/project.pbxproj:387]()

### RSScanMethodVisitor Integration

The `RSScanMethodVisitor` class extends class-dump's visitor pattern to scan Objective-C method symbols, as detailed in [Objective-C Method Scanning](#4.3).

Sources: [restore-symbol.xcodeproj/project.pbxproj:85-100](), [restore-symbol.xcodeproj/project.pbxproj:154-175](), [restore-symbol.xcodeproj/project.pbxproj:294-298](), [restore-symbol.xcodeproj/project.pbxproj:386-400]()

## Foundation Framework Dependency

The restore-symbol tool depends on Apple's Foundation framework for core Objective-C runtime functionality and data structures.

### Framework Integration

The Foundation framework provides essential services used throughout the restore-symbol codebase:

| Foundation Component | Usage in restore-symbol | Purpose |
|---------------------|------------------------|---------|
| NSString | Symbol name handling | String manipulation and memory management |
| NSArray | Symbol collections | Dynamic arrays for symbol lists |
| NSDictionary | Symbol metadata | Key-value storage for symbol attributes |
| NSData | Binary data handling | Mach-O file content manipulation |
| NSFileManager | File operations | Input/output file handling |

### Build Integration

Foundation framework integration is configured in the Xcode project:

- **Framework Reference**: [restore-symbol.xcodeproj/project.pbxproj:94]() - `Foundation.framework` system reference
- **Framework Linking**: [restore-symbol.xcodeproj/project.pbxproj:108]() - Added to Frameworks build phase
- **SDK Root**: [restore-symbol.xcodeproj/project.pbxproj:342]() - Uses macOS SDK for Foundation access

The Foundation framework enables the restore-symbol tool to operate as a native Objective-C application with full access to system-level APIs required for Mach-O binary manipulation.

Sources: [restore-symbol.xcodeproj/project.pbxproj:94](), [restore-symbol.xcodeproj/project.pbxproj:108](), [restore-symbol.xcodeproj/project.pbxproj:342]()

## External Tool Workflow Integration

The restore-symbol tool integrates into a broader reverse engineering workflow that spans multiple external tools and deployment stages.

### Complete Workflow Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDA as "IDA Pro"
    participant RS as "restore-symbol"
    participant XCode as "Xcode Build"
    participant iOS as "iOS Device"
    participant LLDB as "LLDB Debugger"
    
    Dev->>IDA: Load stripped binary
    IDA->>IDA: Run ida_search_block.py
    IDA->>RS: Generate block_symbol.json
    
    Dev->>XCode: Build restore-symbol
    XCode->>XCode: Compile with class-dump
    XCode->>RS: Generate executable
    
    Dev->>RS: Execute with binary + JSON
    RS->>RS: Process Objective-C methods
    RS->>RS: Inject symbols into Mach-O
    RS->>iOS: Deploy modified binary
    
    iOS->>iOS: codesign binary
    iOS->>iOS: ios-deploy to device
    iOS->>LLDB: Launch with symbols
    LLDB->>Dev: Enhanced debugging session
    
    style RS fill:#e8e8e8
```

**Multi-Tool Integration Sequence**

This workflow demonstrates how restore-symbol serves as the central integration point between static analysis tools (IDA Pro), build systems (Xcode), and dynamic analysis tools (LLDB).

### Tool Chain Dependencies

The external tool integration enables several key capabilities:

1. **Static Analysis Input**: IDA Pro script generates comprehensive block symbol information
2. **Mach-O Processing**: class-dump library provides robust binary analysis capabilities  
3. **Runtime Support**: Foundation framework enables native Objective-C execution
4. **Build Integration**: Xcode project manages complex dependency relationships
5. **Deployment Pipeline**: Integration with iOS toolchain for device deployment

This integration architecture allows restore-symbol to function as a bridge between different phases of the reverse engineering workflow, from initial static analysis through to dynamic debugging with restored symbols.

Sources: [search_oc_block/ida_search_block.py:181-200](), [restore-symbol.xcodeproj/project.pbxproj:222-230]()

---

