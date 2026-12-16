<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassDump.h](Source/CDClassDump.h)
- [Source/CDClassDump.m](Source/CDClassDump.m)
- [Source/CDClassDumpVisitor.m](Source/CDClassDumpVisitor.m)
- [Source/CDFatFile.h](Source/CDFatFile.h)
- [Source/CDFatFile.m](Source/CDFatFile.m)
- [Source/CDFile.h](Source/CDFile.h)
- [Source/CDFile.m](Source/CDFile.m)
- [Source/CDMachOFile.h](Source/CDMachOFile.h)
- [Source/CDMachOFile.m](Source/CDMachOFile.m)
- [Source/CDStructureTable.h](Source/CDStructureTable.h)
- [Source/CDStructureTable.m](Source/CDStructureTable.m)
- [Source/NSArray-CDExtensions.m](Source/NSArray-CDExtensions.m)

</details>



This document describes the overall system architecture of class-dump, explaining how the main components interact to process Mach-O files and extract Objective-C metadata. This covers the fundamental design patterns, core classes, and data flow through the system.

For details about the file processing pipeline, see [File Processing Pipeline](#4). For information about specific Objective-C runtime processing, see [Objective-C Runtime Processing](#5). For the type system implementation, see [Type System](#6).

## System Overview

Class-dump is built around a multi-stage pipeline that transforms Mach-O binary files into readable Objective-C interface declarations. The architecture follows several key design patterns:

- **Factory Pattern**: File type detection and instantiation
- **Visitor Pattern**: Output generation and traversal
- **Strategy Pattern**: Different processors for Objective-C runtime versions
- **Multi-Phase Processing**: Complex type resolution system

## Core Components

### File Abstraction Layer

The system uses a hierarchical file abstraction to handle different Mach-O file formats:

```mermaid
graph TD
    A["CDFile<br/>(Abstract Base)"] --> B["CDFatFile<br/>(Universal Binary)"]
    A --> C["CDMachOFile<br/>(Single Architecture)"]
    B --> D["CDFatArch<br/>(Architecture Slice)"]
    D --> C
    
    E["fileWithContentsOfFile<br/>(Factory Method)"] --> A
    F["NSData<br/>(File Contents)"] --> E
    G["CDSearchPathState<br/>(Path Resolution)"] --> E
```

**File Type Detection and Instantiation**

```mermaid
flowchart TD
    A["Input File"] --> B["CDFile.fileWithContentsOfFile"]
    B --> C["Read Magic Number"]
    C --> D{Magic Type?}
    
    D -->|"FAT_MAGIC"| E["CDFatFile"]
    D -->|"MH_MAGIC*"| F["CDMachOFile"]
    D -->|Invalid| G["nil"]
    
    E --> H["Multiple CDFatArch"]
    H --> I["CDMachOFile per architecture"]
    F --> J["Single architecture processing"]
    I --> J
```

Sources: [Source/CDFile.m:121-131](), [Source/CDFatFile.m:29-54](), [Source/CDMachOFile.m:87-134]()

### Central Orchestrator

`CDClassDump` serves as the main coordinator that manages the entire processing pipeline:

```mermaid
graph TD
    A["CDClassDump<br/>(Main Orchestrator)"] --> B["CDSearchPathState<br/>(Path Management)"]
    A --> C["machOFiles<br/>(NSArray)"]
    A --> D["objcProcessors<br/>(NSArray)"]
    A --> E["CDTypeController<br/>(Type Management)"]
    A --> F["targetArch<br/>(CDArch)"]
    
    C --> G["CDMachOFile instances"]
    D --> H["CDObjectiveCProcessor instances"]
    E --> I["CDStructureTable instances"]
    
    J["regularExpression<br/>(NSRegularExpression)"] --> A
    K["Configuration Flags"] --> A
```

**Main Processing Flow**

```mermaid
flowchart TD
    A["CDClassDump.init"] --> B["loadFile:"]
    B --> C["CDFile.fileWithContentsOfFile"]
    C --> D["machOFileWithArch:"]
    D --> E["Add to machOFiles array"]
    
    E --> F{shouldProcessRecursively?}
    F -->|Yes| G["Process dylib dependencies"]
    F -->|No| H["processObjectiveCData"]
    G --> H
    
    H --> I["Create CDObjectiveCProcessor"]
    I --> J["processor.process"]
    J --> K["Add to objcProcessors"]
    
    K --> L["registerTypes"]
    L --> M["typeController.workSomeMagic"]
    M --> N["recursivelyVisit:"]
```

Sources: [Source/CDClassDump.m:55-75](), [Source/CDClassDump.m:117-179](), [Source/CDClassDump.m:183-190]()

### Mach-O File Representation

`CDMachOFile` is the core class that represents a single-architecture Mach-O file and handles load command processing:

**CDMachOFile Structure**

| Property | Type | Purpose |
|----------|------|---------|
| `magic` | `uint32_t` | File format identifier |
| `cputype` | `cpu_type_t` | Target CPU architecture |
| `filetype` | `uint32_t` | Executable, dylib, etc. |
| `loadCommands` | `NSArray` | All load commands |
| `segments` | `NSArray` | Memory segments |
| `symbolTable` | `CDLCSymbolTable` | Symbol information |
| `byteOrder` | `CDByteOrder` | Endianness |

```mermaid
graph TB
    A["CDMachOFile"] --> B["Load Command Processing"]
    B --> C["CDLCSegment<br/>(Memory Segments)"]
    B --> D["CDLCSymbolTable<br/>(Symbol Data)"]
    B --> E["CDLCDylib<br/>(Dependencies)"]
    B --> F["CDLCDyldInfo<br/>(Dynamic Linking)"]
    
    C --> G["__TEXT, __DATA, __OBJC segments"]
    D --> H["Symbol resolution"]
    E --> I["Recursive dependency loading"]
    F --> J["Modern symbol binding"]
    
    K["Header Parsing"] --> L["magic, cputype, filetype"]
    K --> M["uses64BitABI determination"]
    K --> N["Byte order detection"]
```

Sources: [Source/CDMachOFile.m:87-134](), [Source/CDMachOFile.m:136-182](), [Source/CDMachOFile.h:19-93]()

## Architecture Selection and Processing

### Runtime Version Detection

The system automatically detects which Objective-C runtime version is used:

```mermaid
flowchart TD
    A["CDMachOFile.processorClass"] --> B{Has __OBJC segment?}
    B -->|Yes| C["CDObjectiveC1Processor<br/>(Legacy Runtime)"]
    B -->|No| D{Has __objc_imageinfo?}
    
    D -->|Yes| E["CDObjectiveC2Processor<br/>(Modern Runtime)"]
    D -->|No| F["No Objective-C data"]
    
    G["hasObjectiveC1Data"] --> H["segmentWithName:@'__OBJC'"]
    I["hasObjectiveC2Data"] --> J["dataConstSegment.sectionWithName:@'__objc_imageinfo'"]
```

**Architecture Matching Algorithm**

```mermaid
flowchart TD
    A["Target Architecture Request"] --> B{Fat File?}
    B -->|Yes| C["CDFatFile.bestMatchForArch:"]
    B -->|No| D["CDMachOFile.bestMatchForArch:"]
    
    C --> E["Search order:<br/>1. Target arch + 64-bit<br/>2. Target arch + 32-bit<br/>3. Any arch + 64-bit<br/>4. Any arch + 32-bit<br/>5. First available"]
    
    D --> F["Single arch always matches"]
    E --> G["Return matched CDMachOFile"]
    F --> G
```

Sources: [Source/CDMachOFile.m:564-586](), [Source/CDFatFile.m:79-122]()

## Type Processing System

### Multi-Phase Type Resolution

The type system uses a sophisticated multi-phase approach managed by `CDStructureTable`:

```mermaid
stateDiagram-v2
    [*] --> Phase0: "Initial Registration"
    
    state "Phase 0: Discovery" as Phase0 {
        [*] --> RegisterTopLevel: "phase0RegisterStructure"
        RegisterTopLevel --> NormalizeNames: "Rename $-prefixed structs"
        NormalizeNames --> TrackUsage: "Mark isUsedInMethod"
        TrackUsage --> [*]
    }
    
    Phase0 --> Phase1: "finishPhase0"
    
    state "Phase 1: Recursive Analysis" as Phase1 {
        [*] --> RecursiveRegister: "phase1RegisterStructure"
        RecursiveRegister --> GroupByDepth: "Organize by nesting level"
        GroupByDepth --> CalculateMaxDepth: "phase1_maxDepth"
        CalculateMaxDepth --> [*]
    }
    
    Phase1 --> Phase2: "finishPhase1"
    
    state "Phase 2: Bottom-up Merging" as Phase2 {
        [*] --> DepthTraversal: "runPhase2AtDepth"
        DepthTraversal --> MergeSubstructures: "phase2MergeWithTypeController"
        MergeSubstructures --> ResolveConflicts: "Group by name/signature"
        ResolveConflicts --> [*]
    }
    
    Phase2 --> Phase3: "finishPhase2"
    
    state "Phase 3: Final Integration" as Phase3 {
        [*] --> ApplyReplacements: "phase2ReplacementOnPhase0"
        ApplyReplacements --> BuildExceptions: "buildPhase3Exceptions"
        BuildExceptions --> FinalRegister: "runPhase3"
        FinalRegister --> [*]
    }
    
    Phase3 --> [*]: "Ready for output"
```

**Phase Processing Detail**

| Phase | Input | Process | Output |
|-------|-------|---------|---------|
| 0 | Raw types from classes/methods | Normalize names, track usage | `phase0_structureInfo` |
| 1 | Phase 0 types | Recursive registration by depth | `phase1_groupedByDepth` |
| 2 | Grouped types | Bottom-up merging | `phase2_namedStructureInfo`, `phase2_anonStructureInfo` |
| 3 | Merged types | Apply to original types | Final resolved types |

Sources: [Source/CDStructureTable.m:131-145](), [Source/CDStructureTable.m:179-229](), [Source/CDStructureTable.m:243-389]()

## Output Generation System

### Visitor Pattern Implementation

The system uses the visitor pattern for flexible output generation:

```mermaid
graph LR
    A["CDVisitor<br/>(Abstract Base)"] --> B["CDTextClassDumpVisitor<br/>(Single Output)"]
    A --> C["CDMultiFileVisitor<br/>(Multiple Headers)"]
    A --> D["CDClassDumpVisitor<br/>(File Info)"]
    A --> E["CDFindMethodVisitor<br/>(Method Search)"]
    
    F["Objective-C Objects"] --> G["CDOCClass"]
    F --> H["CDOCCategory"]
    F --> I["CDOCProtocol"]
    
    G --> A
    H --> A
    I --> A
    
    J["willBeginVisiting"] --> A
    K["didEndVisiting"] --> A
    L["visitClassMethod"] --> A
    M["visitInstanceMethod"] --> A
```

**Visitor Method Flow**

```mermaid
sequenceDiagram
    participant CD as "CDClassDump"
    participant V as "CDVisitor"
    participant P as "CDObjectiveCProcessor"
    participant C as "CDOCClass"
    
    CD->>V: recursivelyVisit:
    V->>V: willBeginVisiting
    V->>P: recursivelyVisit:
    P->>C: visitClass:
    C->>V: willVisitClass:
    C->>V: visitInstanceMethod: (for each method)
    C->>V: visitProperty: (for each property)
    C->>V: didVisitClass:
    V->>V: didEndVisiting
```

Sources: [Source/CDClassDump.m:193-202](), [Source/CDClassDumpVisitor.m:27-43]()

This architecture provides a clean separation of concerns, allowing the system to handle complex Mach-O file formats while maintaining flexibility in how the extracted Objective-C metadata is processed and presented.

---

