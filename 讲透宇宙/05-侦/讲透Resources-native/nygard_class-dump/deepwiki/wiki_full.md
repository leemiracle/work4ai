# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UnitTests/UnitTests-Info.plist](UnitTests/UnitTests-Info.plist)
- [UnitTests/UnitTests-Prefix.pch](UnitTests/UnitTests-Prefix.pch)
- [class-dump.m](class-dump.m)
- [class-dump.xcodeproj/project.pbxproj](class-dump.xcodeproj/project.pbxproj)
- [class-dump.xcodeproj/project.xcworkspace/contents.xcworkspacedata](class-dump.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [class-dump.xcodeproj/project.xcworkspace/xcuserdata/nygard.xcuserdatad/WorkspaceSettings.xcsettings](class-dump.xcodeproj/project.xcworkspace/xcuserdata/nygard.xcuserdatad/WorkspaceSettings.xcsettings)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/MachObjC.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/MachObjC.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/class-dump.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/class-dump.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/deprotect.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/deprotect.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/formatType.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/formatType.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/xcschememanagement.plist](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/xcschememanagement.plist)
- [keys.txt](keys.txt)

</details>



## Purpose and Scope

class-dump is a command-line utility for examining and extracting Objective-C runtime metadata from Mach-O files. It analyzes the Objective-C segments of executables, frameworks, and libraries to generate human-readable header files containing class declarations, method signatures, properties, and instance variables. This tool is primarily used for reverse engineering, understanding third-party frameworks, and exploring the structure of compiled Objective-C code.

This document covers the overall system architecture, main components, and processing pipeline of the class-dump codebase. For detailed information about specific subsystems, see [Build System and Project Structure](#2), [File Processing Pipeline](#4), [Objective-C Runtime Processing](#5), [Type System](#6), and [Output Generation](#7).

## System Architecture

The class-dump system consists of several key components organized around a core processing pipeline:

```mermaid
graph TB
    subgraph "Executables"
        CLI["class-dump.m<br/>Main CLI Application"]
        Deprotect["deprotect.m<br/>Segment Protection Utility"]
        FormatType["formatType.m<br/>Type String Formatter"]
    end
    
    subgraph "MachObjC Library"
        ClassDump["CDClassDump<br/>Main Orchestrator"]
        FileSystem["CDFile/CDMachOFile/CDFatFile<br/>File Abstraction Layer"]
        ObjCProc["CDObjectiveCProcessor<br/>Runtime Metadata Extraction"]
        TypeSys["CDTypeController/CDType<br/>Type Management System"]
        Visitors["CDVisitor Hierarchy<br/>Output Generation"]
    end
    
    subgraph "Data Structures"
        ObjCData["CDOCClass/CDOCMethod/CDOCProperty<br/>Objective-C Entities"]
        LoadCmds["CDLoadCommand Hierarchy<br/>Mach-O Load Commands"]
        Symbols["CDSymbol/CDLCSymbolTable<br/>Symbol Information"]
    end
    
    CLI --> ClassDump
    ClassDump --> FileSystem
    ClassDump --> ObjCProc
    ClassDump --> TypeSys
    ClassDump --> Visitors
    
    FileSystem --> LoadCmds
    ObjCProc --> ObjCData
    LoadCmds --> Symbols
    
    Deprotect --> FileSystem
    FormatType --> TypeSys
```

**Sources**: [class-dump.m:1-337](), [class-dump.xcodeproj/project.pbxproj:1-1000]()

## Build System Overview

The project uses Xcode with multiple build targets organized in a hierarchical dependency structure:

| Target | Type | Purpose | Dependencies |
|--------|------|---------|-------------|
| `class-dump` | Executable | Main command-line tool | MachObjC library |
| `MachObjC` | Static Library | Core processing functionality | None |
| `deprotect` | Executable | Remove segment protection | MachObjC library |
| `formatType` | Executable | Format type strings | MachObjC library |
| `UnitTests` | Test Bundle | Unit test suite | MachObjC library |
| `all` | Aggregate | Build all targets | All above targets |

**Sources**: [class-dump.xcodeproj/project.pbxproj:10-23](), [class-dump.xcodeproj/project.pbxproj:134-191]()

## Core Processing Pipeline

The system follows a well-defined processing pipeline from input files to generated output:

```mermaid
flowchart TD
    Input["Mach-O Input File"] --> FileFactory["CDFile.fileWithContentsOfFile"]
    FileFactory --> FileType{"File Type Detection"}
    
    FileType -->|"Single Architecture"| MachO["CDMachOFile"]
    FileType -->|"Universal Binary"| Fat["CDFatFile"] 
    Fat --> ArchSelect["Architecture Selection"]
    ArchSelect --> MachO
    
    MachO --> LoadCmds["Load Command Processing<br/>CDLCSegment, CDLCSymbolTable, etc."]
    LoadCmds --> ObjCCheck{"Has Objective-C Data?"}
    
    ObjCCheck -->|"Yes"| ObjCProc["CDObjectiveCProcessor"]
    ObjCCheck -->|"No"| NoObjC["Direct to Output"]
    
    ObjCProc --> Runtime{"Runtime Version"}
    Runtime -->|"1.0"| ObjC1["CDObjectiveC1Processor"]
    Runtime -->|"2.0"| ObjC2["CDObjectiveC2Processor"]
    
    ObjC1 --> Extract["Extract Classes/Categories/Protocols<br/>CDOCClass, CDOCCategory, CDOCProtocol"]
    ObjC2 --> Extract
    
    Extract --> TypeProc["Type Processing<br/>CDTypeParser, CDTypeController"]
    TypeProc --> Visitor["Visitor Pattern<br/>CDTextClassDumpVisitor, CDMultiFileVisitor"]
    
    Visitor --> Output["Generated Headers"]
    NoObjC --> Output
```

**Sources**: [class-dump.m:248-333](), Based on system architecture diagrams

## Main Components

### CDClassDump Orchestrator

`CDClassDump` serves as the central coordinator that manages the entire processing workflow. It maintains configuration state, coordinates file loading, triggers Objective-C processing, and manages the visitor-based output generation.

**Key Responsibilities**:
- File loading and architecture selection
- Objective-C data processing coordination  
- Type registration and management
- Visitor pattern orchestration

**Sources**: [class-dump.m:103](), [class-dump.m:302-331]()

### File Processing Layer

The file processing layer abstracts Mach-O file formats through a hierarchy of classes:

- `CDFile`: Abstract base class for all file types
- `CDMachOFile`: Single-architecture Mach-O files
- `CDFatFile`: Universal binaries containing multiple architectures
- `CDFatArch`: Individual architecture slices within fat files

**Sources**: [class-dump.m:17-20](), Based on project structure analysis

### Objective-C Runtime Processing

The system supports both legacy (1.0) and modern (2.0) Objective-C runtime formats through specialized processors:

- `CDObjectiveCProcessor`: Base processor with common functionality
- `CDObjectiveC1Processor`: Legacy runtime format handler
- `CDObjectiveC2Processor`: Modern runtime format handler

These processors extract and create instances of:
- `CDOCClass`: Objective-C class representations
- `CDOCCategory`: Category implementations  
- `CDOCProtocol`: Protocol definitions
- `CDOCMethod`: Method declarations
- `CDOCProperty`: Property definitions
- `CDOCInstanceVariable`: Instance variable declarations

**Sources**: Based on system architecture analysis and component relationships

### Type System

The type system handles parsing, management, and formatting of Objective-C type encodings:

- `CDTypeParser`: Parses Objective-C type encoding strings
- `CDTypeController`: Manages type registration and resolution
- `CDType`: Represents individual type information
- `CDTypeFormatter`: Formats types for output generation
- `CDStructureTable`: Manages structure definitions and relationships

**Sources**: Based on type system analysis from architecture diagrams

### Output Generation

Output generation uses the visitor pattern to support multiple output formats:

- `CDVisitor`: Abstract base visitor class
- `CDTextClassDumpVisitor`: Generates single consolidated output
- `CDMultiFileVisitor`: Creates separate header files with proper imports
- `CDFindMethodVisitor`: Searches for specific methods
- `CDClassDumpVisitor`: Displays file and architecture information

**Sources**: [class-dump.m:314-330](), Based on visitor pattern implementation analysis

## Command Line Interface

The main `class-dump` executable provides extensive command-line options for controlling processing behavior:

**Key Options**:
- `--arch`: Architecture selection for universal binaries
- `-H`: Generate separate header files  
- `-C`: Filter classes by regular expression
- `-f`: Find methods by name
- `-r`: Recursive framework processing
- `--sdk-root`: SDK path specification

**Sources**: [class-dump.m:23-51](), [class-dump.m:76-96](), [class-dump.m:105-236]()

## Utility Applications

The system includes two additional utility applications:

1. **deprotect**: Removes segment protection from Mach-O files to enable analysis of protected binaries
2. **formatType**: Standalone tool for processing and formatting Objective-C type encoding strings

Both utilities leverage the core MachObjC library functionality.

**Sources**: [class-dump.xcodeproj/project.pbxproj:228-229](), [class-dump.xcodeproj/project.pbxproj:255-256]()

---

# Page: Build System and Project Structure

# Build System and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UnitTests/UnitTests-Info.plist](UnitTests/UnitTests-Info.plist)
- [UnitTests/UnitTests-Prefix.pch](UnitTests/UnitTests-Prefix.pch)
- [class-dump.xcodeproj/project.pbxproj](class-dump.xcodeproj/project.pbxproj)
- [class-dump.xcodeproj/project.xcworkspace/contents.xcworkspacedata](class-dump.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [class-dump.xcodeproj/project.xcworkspace/xcuserdata/nygard.xcuserdatad/WorkspaceSettings.xcsettings](class-dump.xcodeproj/project.xcworkspace/xcuserdata/nygard.xcuserdatad/WorkspaceSettings.xcsettings)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/MachObjC.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/MachObjC.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/class-dump.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/class-dump.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/deprotect.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/deprotect.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/formatType.xcscheme](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/formatType.xcscheme)
- [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/xcschememanagement.plist](class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/xcschememanagement.plist)

</details>



This document covers the Xcode project organization, build targets, dependencies, and file structure for the class-dump codebase. For information about the runtime architecture and component interactions, see [Core Architecture](#3). For details about individual utility applications, see [Utility Applications](#9).

## Project Overview

The class-dump project is organized as a single Xcode project containing multiple build targets that produce a static library and several command-line executables. The build system is designed around a core static library (`MachObjC`) that provides all the Mach-O file processing functionality, with separate executable targets that link against this library.

```mermaid
graph TD
    subgraph "Xcode Project"
        A["class-dump.xcodeproj"]
    end
    
    subgraph "Build Targets"
        B["MachObjC<br/>(Static Library)"]
        C["class-dump<br/>(Main Executable)"]
        D["deprotect<br/>(Utility)"]
        E["formatType<br/>(Utility)"]
        F["UnitTests<br/>(Test Bundle)"]
        G["all<br/>(Aggregate Target)"]
    end
    
    subgraph "Build Products"
        H["libMachObjC.a"]
        I["class-dump"]
        J["deprotect"]
        K["formatType"]
        L["UnitTests.xctest"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
    
    C -.-> B
    D -.-> B
    E -.-> B
    F -.-> B
    G -.-> C
    G -.-> D
    G -.-> E
```

**Sources:** [class-dump.xcodeproj/project.pbxproj:1-6000]()

## Build Targets and Dependencies

### Core Library Target

| Target | Product | Type | Purpose |
|--------|---------|------|---------|
| `MachObjC` | `libMachObjC.a` | Static Library | Core Mach-O processing functionality |

The `MachObjC` target compiles all source files from the `Source/` directory into a static library that provides the complete Mach-O file analysis and Objective-C metadata extraction capabilities.

### Executable Targets

| Target | Product | Dependencies | Purpose |
|--------|---------|--------------|---------|
| `class-dump` | `class-dump` | `libMachObjC.a` | Main command-line interface |
| `deprotect` | `deprotect` | `libMachObjC.a` | Segment deprotection utility |
| `formatType` | `formatType` | `libMachObjC.a` | Type string formatting utility |

### Test and Aggregate Targets

| Target | Product | Dependencies | Purpose |
|--------|---------|--------------|---------|
| `UnitTests` | `UnitTests.xctest` | `libMachObjC.a` | Unit test bundle |
| `all` | N/A | All other targets | Convenience target to build everything |

```mermaid
graph LR
    subgraph "Static Library"
        A["libMachObjC.a"]
    end
    
    subgraph "Executables"
        B["class-dump"]
        C["deprotect"] 
        D["formatType"]
    end
    
    subgraph "Tests"
        E["UnitTests.xctest"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
```

**Sources:** [class-dump.xcodeproj/project.pbxproj:134-191](), [class-dump.xcodeproj/project.pbxproj:10-24]()

## Source File Organization

The project organizes source files into logical groups within the `Source/` directory:

### Foundation Extensions
- `NSArray-CDExtensions.{h,m}`
- `NSData-CDExtensions.{h,m}`  
- `NSError-CDExtensions.{h,m}`
- `NSScanner-CDExtensions.{h,m}`
- `NSString-CDExtensions.{h,m}`

### File Processing Core
- `CDFile.{h,m}` - Abstract file interface
- `CDMachOFile.{h,m}` - Single architecture Mach-O files
- `CDFatFile.{h,m}` - Universal binary files
- `CDFatArch.{h,m}` - Architecture descriptors
- `CDDataCursor.{h,m}` - Binary data navigation
- `CDMachOFileDataCursor.{h,m}` - Mach-O specific data cursor

### Load Command Processing
Files following the pattern `CDLC*.{h,m}` handle specific Mach-O load command types:
- `CDLCSegment.{h,m}` - Memory segments
- `CDLCSymbolTable.{h,m}` - Symbol tables
- `CDLCDylib.{h,m}` - Dynamic library references
- `CDLCEncryptionInfo.{h,m}` - Encryption metadata
- And many others for specialized load commands

### Objective-C Processing
- `CDObjectiveCProcessor.{h,m}` - Base processor
- `CDObjectiveC1Processor.{h,m}` - Legacy runtime support
- `CDObjectiveC2Processor.{h,m}` - Modern runtime support
- `CDOC*.{h,m}` - Objective-C metadata classes (`CDOCClass`, `CDOCMethod`, etc.)

### Type System
- `CDType.{h,m}` - Type representation
- `CDTypeParser.{h,m}` - Type string parsing
- `CDTypeFormatter.{h,m}` - Type output formatting
- `CDTypeController.{h,m}` - Type management
- `CDStructureTable.{h,m}` - Structure processing

### Output Generation
- `CDVisitor.{h,m}` - Visitor pattern base
- `CDTextClassDumpVisitor.{h,m}` - Single output generation
- `CDMultiFileVisitor.{h,m}` - Multiple file generation
- `CDFindMethodVisitor.{h,m}` - Method search functionality
- `CDClassDumpVisitor.{h,m}` - File information display

**Sources:** [class-dump.xcodeproj/project.pbxproj:264-400]()

## Build Configuration and Schemes

### Build Configurations

The project defines standard Debug and Release configurations with appropriate compiler settings for each target type.

### Xcode Schemes

```mermaid
graph TD
    subgraph "Build Schemes"
        A["all.xcscheme<br/>Builds all targets"]
        B["MachObjC.xcscheme<br/>Library + Tests"]
        C["class-dump.xcscheme<br/>Main executable"]
        D["deprotect.xcscheme<br/>Utility tool"]
        E["formatType.xcscheme<br/>Utility tool"]
    end
    
    subgraph "Post-Build Actions"
        F["Copy to /Local/$USER/$CONFIGURATION"]
        G["Create symlinks for development"]
    end
    
    A --> F
    C --> G
    D --> F
    E --> F
```

Each scheme includes post-build actions to copy executables to a local development directory structure at `/Local/$USER/$CONFIGURATION/`, facilitating easy access during development.

**Sources:** [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme:8-25](), [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/class-dump.xcscheme:8-25]()

## Prefix Headers and Build Settings

### Prefix Headers
- `MachObjC-Prefix.pch` - Precompiled header for the static library
- `class-dump-Prefix.pch` - Precompiled header for main executable  
- `deprotect-Prefix.pch` - Precompiled header for deprotect utility
- `formatType-Prefix.pch` - Precompiled header for formatType utility
- `UnitTests-Prefix.pch` - Precompiled header for unit tests

These prefix headers typically include common system frameworks and shared definitions to speed compilation.

### Property Lists
- `Info.plist` - Metadata for the main application bundle
- `UnitTests/UnitTests-Info.plist` - Metadata for the test bundle

**Sources:** [class-dump.xcodeproj/project.pbxproj:261-263](), [UnitTests/UnitTests-Info.plist:1-23]()

## Development Workflow Integration

The build system includes several developer convenience features:

### Automated Deployment
Post-build scripts automatically copy built executables to `/Local/$USER/$CONFIGURATION/` directories, allowing developers to easily access and test builds without navigating to Xcode's derived data directories.

### Aggregate Target
The `all` target provides a single build command to compile all components, useful for continuous integration or complete rebuilds.

### Test Integration
The `UnitTests` target is properly integrated with the `MachObjC` scheme, allowing for easy test execution during library development.

**Sources:** [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/all.xcscheme:11-17](), [class-dump.xcodeproj/xcuserdata/nygard.xcuserdatad/xcschemes/MachObjC.xcscheme:30-42]()

---

# Page: Core Architecture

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

# Page: File Processing Pipeline

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassDumpVisitor.m](Source/CDClassDumpVisitor.m)
- [Source/CDFatFile.h](Source/CDFatFile.h)
- [Source/CDFatFile.m](Source/CDFatFile.m)
- [Source/CDFile.h](Source/CDFile.h)
- [Source/CDFile.m](Source/CDFile.m)
- [Source/CDMachOFile.h](Source/CDMachOFile.h)
- [Source/CDMachOFile.m](Source/CDMachOFile.m)

</details>



This document describes the file processing pipeline in class-dump, which is responsible for loading, parsing, and representing Mach-O files in memory. The pipeline handles both single-architecture Mach-O files and universal (fat) binaries containing multiple architectures.

For information about the actual parsing of Objective-C runtime metadata from these files, see [Objective-C Runtime Processing](#5). For details about load command and segment processing, see [Load Commands and Segments](#4.1).

## Overview and Factory Pattern

The file processing pipeline begins with a factory method that automatically detects file types and returns the appropriate representation. The system uses a hierarchical class structure to handle different file formats.

```mermaid
graph TD
    A["CDFile.fileWithContentsOfFile"] --> B{"File Type Detection"}
    B -->|"FAT_MAGIC found"| C["CDFatFile.initWithData"]
    B -->|"MH_MAGIC* found"| D["CDMachOFile.initWithData"]
    B -->|"Invalid magic"| E["Return nil"]
    
    C --> F["Parse fat_header"]
    F --> G["Create CDFatArch instances"]
    G --> H["Each arch creates CDMachOFile"]
    
    D --> I["Parse mach_header"]
    I --> J["Determine byte order"]
    J --> K["Parse load commands"]
    
    subgraph "Result Objects"
        L["CDFatFile"]
        M["CDMachOFile"]
    end
    
    C --> L
    D --> M
    H --> M
```

**File Type Detection and Factory Creation**

Sources: [Source/CDFile.m:122-131]()

The entry point for file processing uses a factory pattern implemented in `CDFile.fileWithContentsOfFile:searchPathState:`. This method attempts to create a `CDFatFile` first, and falls back to `CDMachOFile` if fat file creation fails.

| File Type | Magic Number | Class | Purpose |
|-----------|-------------|-------|---------|
| Universal Binary | `FAT_MAGIC` (0xcafebabe) | `CDFatFile` | Contains multiple architectures |
| Mach-O Binary | `MH_MAGIC*` variants | `CDMachOFile` | Single architecture executable |

## Architecture Selection and Management

The system provides sophisticated architecture selection logic to handle both explicit architecture requests and automatic best-match selection for the local system.

```mermaid
graph TD
    A["Architecture Request"] --> B{"Specific Arch Requested?"}
    B -->|"Yes"| C["CDFatFile.fatArchWithArch"]
    B -->|"No"| D["CDFatFile.bestMatchForArch"]
    
    D --> E["Try target arch + 64-bit"]
    E --> F["Try target arch + 32-bit"]
    F --> G["Try any arch + 64-bit"]
    G --> H["Try any arch + 32-bit"]
    H --> I["Try any architecture"]
    
    C --> J{"Arch Found?"}
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|"Yes"| K["CDFatArch.machOFile"]
    J -->|"No"| L["Return nil"]
    
    K --> M["CDMachOFile instance"]
```

**Architecture Priority Logic**

Sources: [Source/CDFatFile.m:79-122]()

The `bestMatchForArch:` method implements a fallback hierarchy that prioritizes 64-bit architectures while respecting user-specified architecture preferences. The search order ensures optimal compatibility with the target system.

## Mach-O File Structure Parsing

When a `CDMachOFile` is initialized, it performs comprehensive parsing of the Mach-O file structure, including header validation, byte order detection, and load command processing.

```mermaid
graph TD
    A["CDMachOFile.initWithData"] --> B["Read magic number"]
    B --> C{"Validate Magic"}
    C -->|"Valid"| D["Determine byte order"]
    C -->|"Invalid"| E["Return nil"]
    
    D --> F["CDByteOrder_LittleEndian"]
    D --> G["CDByteOrder_BigEndian"]
    
    F --> H["Parse mach_header fields"]
    G --> H
    
    H --> I["Extract cputype"]
    I --> J["Extract cpusubtype"]
    J --> K["Extract filetype"]
    K --> L["Extract ncmds"]
    L --> M["Extract sizeofcmds"]
    M --> N["Extract flags"]
    
    N --> O{"64-bit ABI?"}
    O -->|"Yes"| P["Read reserved field"]
    O -->|"No"| Q["Skip reserved field"]
    
    P --> R["CDMachOFileDataCursor.init"]
    Q --> R
    R --> S["_readLoadCommands"]
```

**Header Parsing and Validation**

Sources: [Source/CDMachOFile.m:92-134]()

The initialization process reads the Mach-O header using `CDDataCursor` to handle byte order correctly. The magic number determines both file validity and byte order:

- `MH_MAGIC`, `MH_MAGIC_64`: Big-endian files
- `MH_CIGAM`, `MH_CIGAM_64`: Little-endian files (byte-swapped magic)

## Load Command Processing Pipeline

The load command processing phase categorizes and stores different types of load commands for efficient access during later processing phases.

```mermaid
graph TD
    A["_readLoadCommands"] --> B["Create storage arrays"]
    B --> C["For each load command"]
    C --> D["CDLoadCommand.loadCommandWithDataCursor"]
    
    D --> E{"Load Command Type"}
    E -->|"LC_SEGMENT*"| F["Add to segments array"]
    E -->|"LC_LOAD_DYLIB, etc"| G["Add to dylibLoadCommands"]
    E -->|"LC_SYMTAB"| H["Set symbolTable property"]
    E -->|"LC_DYSYMTAB"| I["Set dynamicSymbolTable"]
    E -->|"LC_DYLD_INFO*"| J["Set dyldInfo property"]
    E -->|"LC_ID_DYLIB"| K["Set dylibIdentifier"]
    E -->|"LC_VERSION_MIN*"| L["Set version properties"]
    E -->|"LC_SOURCE_VERSION"| M["Set sourceVersion"]
    E -->|"LC_BUILD_VERSION"| N["Set buildVersion"]
    E -->|"LC_RPATH"| O["Add to runPaths array"]
    
    F --> P["CDLCSegment"]
    G --> Q["CDLCDylib"]
    H --> R["CDLCSymbolTable"]
    I --> S["CDLCDynamicSymbolTable"]
    J --> T["CDLCDyldInfo"]
    
    P --> U["Call machOFileDidReadLoadCommands"]
    Q --> U
    R --> U
    S --> U
    T --> U
```

**Load Command Categorization**

Sources: [Source/CDMachOFile.m:136-182]()

The `_readLoadCommands:count:` method processes each load command and categorizes them into specialized arrays and properties. This organization enables efficient access patterns during later processing phases:

| Category | Property/Array | Purpose |
|----------|---------------|---------|
| Segments | `_segments` | Memory layout and section data |
| Dynamic Libraries | `_dylibLoadCommands` | Dependency tracking |
| Symbols | `_symbolTable`, `_dynamicSymbolTable` | Symbol resolution |
| Runtime Info | `_dyldInfo` | Modern binding information |
| Version Info | `_minVersionMacOSX`, `_sourceVersion` | Compatibility metadata |

## Data Access and Address Resolution

The processed file structure provides methods for translating virtual addresses to file offsets and accessing string data, which is essential for Objective-C metadata processing.

```mermaid
graph TD
    A["Address Resolution Request"] --> B["segmentContainingAddress"]
    B --> C{"Segment Found?"}
    C -->|"No"| D["Log error and exit"]
    C -->|"Yes"| E["CDLCSegment instance"]
    
    E --> F{"Segment Protected?"}
    F -->|"Yes"| G["segment.decryptedData"]
    F -->|"No"| H["Use file data directly"]
    
    G --> I["Calculate offset in decrypted data"]
    H --> J["segment.fileOffsetForAddress"]
    
    I --> K["Return data pointer"]
    J --> L["Calculate file offset"]
    L --> K
    
    A --> M["stringAtAddress"]
    M --> B
    K --> N["Create NSString from bytes"]
```

**String and Data Access Methods**

Sources: [Source/CDMachOFile.m:325-356](), [Source/CDMachOFile.m:358-384]()

The `stringAtAddress:` and `dataOffsetForAddress:` methods handle the complexity of virtual memory to file offset translation, including support for encrypted segments that require decryption before access.

## File Processing State Management

The file processing pipeline maintains comprehensive state about the loaded file, including encryption status, architecture information, and metadata for debugging and analysis.

| State Category | Properties | Usage |
|---------------|------------|-------|
| Architecture | `cputype`, `cpusubtype`, `uses64BitABI` | Processing decisions |
| File Type | `filetype`, `flags` | Behavior customization |
| Security | `isEncrypted`, `hasProtectedSegments` | Decryption handling |
| Dependencies | `dylibLoadCommands`, `runPaths` | Dependency resolution |
| Debugging | `UUID`, `sourceVersion`, `buildVersion` | Analysis and identification |

Sources: [Source/CDMachOFile.m:407-436](), [Source/CDMachOFile.m:564-586]()

The pipeline establishes the foundation for all subsequent processing by ensuring that file structure is properly parsed and accessible through a consistent interface, regardless of whether the source is a single architecture file or a slice from a universal binary.

---

# Page: Load Commands and Segments

# Load Commands and Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSegment.m](Source/CDLCSegment.m)
- [Source/CDLCSymbolTable.h](Source/CDLCSymbolTable.h)
- [Source/CDLCSymbolTable.m](Source/CDLCSymbolTable.m)
- [Source/CDSection.m](Source/CDSection.m)
- [Source/CDSymbol.h](Source/CDSymbol.h)
- [Source/CDSymbol.m](Source/CDSymbol.m)
- [deprotect.m](deprotect.m)

</details>



This document covers the parsing and processing of Mach-O load commands and memory segments within the class-dump system. Load commands define how a Mach-O file should be loaded into memory, including segment layout, symbol tables, and dynamic library dependencies. This page focuses on the core load command types: segments (`CDLCSegment`) and symbol tables (`CDLCSymbolTable`), along with their associated sections and encryption handling.

For information about the broader file processing pipeline that utilizes these load commands, see [File Processing Pipeline](#4). For details about how symbols are used in Objective-C runtime processing, see [Objective-C Runtime Processing](#5).

## Load Command Architecture

The load command system in class-dump follows a hierarchical structure where `CDLoadCommand` serves as the base class for all command types. Each load command type encapsulates specific functionality for different aspects of the Mach-O file format.

### Load Command Class Hierarchy

```mermaid
graph TD
    CDLoadCommand["CDLoadCommand<br/>Abstract Base Class"]
    CDLCSegment["CDLCSegment<br/>Memory Segments"]
    CDLCSymbolTable["CDLCSymbolTable<br/>Symbol Information"]
    CDLCDylib["CDLCDylib<br/>Dynamic Libraries"]
    OtherCommands["Other Load Commands<br/>Various Types"]
    
    CDLoadCommand --> CDLCSegment
    CDLoadCommand --> CDLCSymbolTable
    CDLoadCommand --> CDLCDylib
    CDLoadCommand --> OtherCommands
    
    CDSection["CDSection<br/>Section within Segment"]
    CDSymbol["CDSymbol<br/>Individual Symbol"]
    
    CDLCSegment --> CDSection
    CDLCSymbolTable --> CDSymbol
```

Sources: [Source/CDLCSegment.m:1-359](), [Source/CDLCSymbolTable.m:1-221](), [Source/CDSection.m:1-95](), [Source/CDSymbol.m:1-255]()

## Segment Load Commands

The `CDLCSegment` class handles memory segment definitions that specify how portions of the Mach-O file should be mapped into virtual memory. Segments contain multiple sections and may include encryption protection.

### Segment Processing Flow

```mermaid
flowchart TD
    MachOFile["CDMachOFile"]
    LoadCommands["Load Commands Array"]
    SegmentCommand["CDLCSegment Instance"]
    
    SegmentParsing["Parse Segment Header<br/>segment_command_64"]
    SectionParsing["Parse Section Headers<br/>section_64 structures"]
    EncryptionCheck["Check Protection Status<br/>SG_PROTECTED_VERSION_1"]
    
    MachOFile --> LoadCommands
    LoadCommands --> SegmentCommand
    SegmentCommand --> SegmentParsing
    SegmentParsing --> SectionParsing
    SegmentParsing --> EncryptionCheck
    
    DecryptedData["decryptedData method"]
    EncryptionType["encryptionType detection"]
    AESDecryption["AES Decryption<br/>CDSegmentProtectedMagic_AES"]
    BlowfishDecryption["Blowfish Decryption<br/>CDSegmentProtectedMagic_Blowfish"]
    
    EncryptionCheck --> EncryptionType
    EncryptionType --> DecryptedData
    DecryptedData --> AESDecryption
    DecryptedData --> BlowfishDecryption
```

Sources: [Source/CDLCSegment.m:57-84](), [Source/CDLCSegment.m:138-161](), [Source/CDLCSegment.m:250-356]()

### Segment Structure and Properties

| Property | Type | Description |
|----------|------|-------------|
| `vmaddr` | `NSUInteger` | Virtual memory address |
| `fileoff` | `NSUInteger` | File offset |
| `filesize` | `NSUInteger` | Size in file |
| `initprot` | `vm_prot_t` | Initial protection flags |
| `flags` | `uint32_t` | Segment flags including protection |
| `sections` | `NSArray *` | Array of `CDSection` objects |

The segment command structure is parsed from the Mach-O file using `CDMachOFileDataCursor`:

```mermaid
graph LR
    DataCursor["CDMachOFileDataCursor"]
    SegmentFields["Segment Fields<br/>vmaddr, fileoff, filesize<br/>initprot, flags, nsects"]
    SectionLoop["Section Parsing Loop<br/>CDSection instances"]
    
    DataCursor --> SegmentFields
    SegmentFields --> SectionLoop
```

Sources: [Source/CDLCSegment.m:60-80]()

## Encryption and Protection Handling

Protected segments use the `SG_PROTECTED_VERSION_1` flag and employ different encryption schemes depending on the macOS version. The system supports three encryption types through the `CDSegmentEncryptionType` enumeration.

### Encryption Type Detection

```mermaid
graph TD
    ProtectedCheck["isProtected<br/>SG_PROTECTED_VERSION_1 flag"]
    FileSizeCheck["filesize > 3 * PAGE_SIZE"]
    MagicRead["Read magic at fileoff + 3*PAGE_SIZE"]
    
    ProtectedCheck --> FileSizeCheck
    FileSizeCheck -->|No| AESDefault["CDSegmentEncryptionType_AES<br/>Default assumption"]
    FileSizeCheck -->|Yes| MagicRead
    
    MagicRead --> AESMagic["CDSegmentProtectedMagic_AES<br/>0x6e6f7865"]
    MagicRead --> BlowfishMagic["CDSegmentProtectedMagic_Blowfish<br/>0x66697368"]
    MagicRead --> NoneMagic["CDSegmentProtectedMagic_None<br/>0x6e6f6e65"]
    MagicRead --> UnknownMagic["Unknown Magic<br/>CDSegmentEncryptionType_Unknown"]
```

Sources: [Source/CDLCSegment.m:138-161](), [Source/CDLCSegment.m:146-155]()

### Decryption Implementation

The `decryptedData` method handles the actual decryption process for protected segments:

| Encryption Type | Algorithm | Key Size | Implementation |
|-----------------|-----------|----------|----------------|
| AES | AES-256 | 32 bytes × 2 | CommonCrypto framework |
| Blowfish | Blowfish-CBC | 64 bytes | Custom implementation |
| None | No encryption | N/A | Direct copy |

Sources: [Source/CDLCSegment.m:250-356](), [Source/CDLCSegment.m:312-347](), [Source/CDLCSegment.m:280-311]()

## Symbol Table Load Commands

The `CDLCSymbolTable` class processes symbol table information that provides mappings between names and addresses for functions, variables, and classes within the Mach-O file.

### Symbol Table Structure

```mermaid
graph TD
    SymtabCommand["symtab_command structure"]
    SymbolEntries["Symbol Entries<br/>nlist/nlist_64"]
    StringTable["String Table<br/>Null-terminated strings"]
    
    SymbolProcessing["Symbol Processing"]
    CDSymbol["CDSymbol instances"]
    ClassSymbols["Class Symbol Dictionary<br/>_OBJC_CLASS_$_ prefix"]
    ExternalSymbols["External Symbol Dictionary"]
    
    SymtabCommand --> SymbolEntries
    SymtabCommand --> StringTable
    SymbolEntries --> SymbolProcessing
    StringTable --> SymbolProcessing
    SymbolProcessing --> CDSymbol
    CDSymbol --> ClassSymbols
    CDSymbol --> ExternalSymbols
```

Sources: [Source/CDLCSymbolTable.m:31-61](), [Source/CDLCSymbolTable.m:86-179](), [Source/CDLCSymbolTable.m:112-122]()

### Symbol Loading Process

The symbol loading process differs based on the architecture (32-bit vs 64-bit) but follows the same general pattern:

| Field | 32-bit (`nlist`) | 64-bit (`nlist_64`) | Description |
|-------|------------------|---------------------|-------------|
| `n_strx` | 4 bytes | 4 bytes | String table index |
| `n_type` | 1 byte | 1 byte | Symbol type and flags |
| `n_sect` | 1 byte | 1 byte | Section index |
| `n_desc` | 2 bytes | 2 bytes | Description field |
| `n_value` | 4 bytes | 8 bytes | Symbol value/address |

Sources: [Source/CDLCSymbolTable.m:124-146](), [Source/CDLCSymbolTable.m:149-172]()

## Section Processing

Sections are subdivisions within segments that contain specific types of data. The `CDSection` class represents individual sections and provides methods for accessing section data and address translation.

### Section Structure and Address Translation

```mermaid
graph LR
    SectionHeader["section_64 structure<br/>sectname, segname<br/>addr, size, offset"]
    AddressValidation["Address Range Validation<br/>containsAddress method"]
    FileOffset["File Offset Calculation<br/>fileOffsetForAddress"]
    SectionData["Section Data Access<br/>NSData from file bytes"]
    
    SectionHeader --> AddressValidation
    AddressValidation --> FileOffset
    FileOffset --> SectionData
```

Sources: [Source/CDSection.m:20-51](), [Source/CDSection.m:73-82](), [Source/CDSection.m:55-61]()

### Section Data Access

The section data is lazily loaded from the underlying Mach-O file data when accessed:

```mermaid
graph TD
    DataRequest["data property access"]
    LazyCheck["Check if _data exists"]
    DataCreation["Create NSData from<br/>file bytes + offset"]
    
    DataRequest --> LazyCheck
    LazyCheck -->|No| DataCreation
    LazyCheck -->|Yes| ReturnCached["Return cached _data"]
    DataCreation --> ReturnCached
```

Sources: [Source/CDSection.m:55-61]()

## Symbol Processing and Classification

The `CDSymbol` class encapsulates individual symbol entries and provides classification methods for different symbol types. Symbols are categorized based on their location, visibility, and purpose.

### Symbol Type Classification

```mermaid
graph TD
    SymbolEntry["CDSymbol instance"]
    TypeChecks["Symbol Type Checks"]
    
    External["isExternal<br/>N_EXT flag"]
    Defined["isDefined<br/>type != N_UNDF"]
    Section["isInSection<br/>type == N_SECT"]
    Absolute["isAbsolute<br/>type == N_ABS"]
    
    TextSection["isInTextSection<br/>__TEXT,__text"]
    DataSection["isInDataSection<br/>__DATA,__data"]
    BssSection["isInBssSection<br/>__DATA,__bss"]
    
    SymbolEntry --> TypeChecks
    TypeChecks --> External
    TypeChecks --> Defined
    TypeChecks --> Section
    TypeChecks --> Absolute
    
    Section --> TextSection
    Section --> DataSection
    Section --> BssSection
```

Sources: [Source/CDSymbol.m:117-183](), [Source/CDSymbol.m:137-165]()

### Objective-C Class Symbol Extraction

Class symbols follow a specific naming convention that allows automatic extraction of class names:

| Symbol Prefix | Purpose | Example |
|---------------|---------|---------|
| `_OBJC_CLASS_$_` | Class symbol | `_OBJC_CLASS_$_NSString` → `NSString` |

Sources: [Source/CDSymbol.m:80-86](), [Source/CDSymbol.h:8]()

## Integration with Deprotect Utility

The deprotect utility demonstrates practical usage of the segment encryption handling by removing protection from Mach-O files. It processes protected segments and writes unencrypted versions to new files.

### Deprotect Processing Flow

```mermaid
flowchart TD
    InputFile["Input Mach-O File"]
    ArchSelection["Architecture Selection<br/>CDArch targetArch"]
    FileLoading["CDFile.fileWithContentsOfFile"]
    
    FatFile["CDFatFile<br/>Universal Binary"]
    MachOFile["CDMachOFile<br/>Single Architecture"]
    
    SegmentIteration["Iterate Load Commands"]
    ProtectionCheck["segment.isProtected"]
    DecryptData["segment.decryptedData"]
    FlagModification["Remove SG_PROTECTED_VERSION_1"]
    
    OutputFile["Deprotected Output File"]
    
    InputFile --> ArchSelection
    ArchSelection --> FileLoading
    FileLoading --> FatFile
    FileLoading --> MachOFile
    FatFile --> MachOFile
    
    MachOFile --> SegmentIteration
    SegmentIteration --> ProtectionCheck
    ProtectionCheck -->|Yes| DecryptData
    DecryptData --> FlagModification
    FlagModification --> OutputFile
```

Sources: [deprotect.m:33-78](), [deprotect.m:124-160]()

---

# Page: Objective-C Runtime Processing

# Objective-C Runtime Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassFrameworkVisitor.m](Source/CDClassFrameworkVisitor.m)
- [Source/CDOCClass.h](Source/CDOCClass.h)
- [Source/CDOCClass.m](Source/CDOCClass.m)
- [Source/CDObjectiveC1Processor.m](Source/CDObjectiveC1Processor.m)
- [Source/CDObjectiveC2Processor.m](Source/CDObjectiveC2Processor.m)

</details>



This document covers the extraction and processing of Objective-C runtime metadata from Mach-O files. The system handles both legacy Objective-C 1.0 and modern Objective-C 2.0 runtime formats, converting raw binary structures into structured representations for analysis and output generation.

For information about the overall file processing pipeline, see [File Processing Pipeline](#4). For details about how the extracted class structures are represented, see [Class Structure Representation](#5.1).

## Runtime Version Detection and Processing

The Objective-C runtime processing system automatically detects and handles different runtime versions through specialized processor classes that inherit from a common base `CDObjectiveCProcessor`.

```mermaid
graph TD
    A["CDObjectiveCProcessor"] --> B["CDObjectiveC1Processor"]
    A --> C["CDObjectiveC2Processor"]
    
    D["Mach-O File"] --> E["Runtime Detection"]
    E --> F{"Runtime Version?"}
    F -->|"Legacy 1.0"| B
    F -->|"Modern 2.0"| C
    
    B --> G["Process __OBJC Segment"]
    C --> H["Process __DATA_CONST Segment"]
    
    G --> I["CDOCClass Objects"]
    H --> I
    
    I --> J["Type System Integration"]
    I --> K["Visitor Pattern Output"]
```

**Sources:** [Source/CDObjectiveC1Processor.m:148-155](), [Source/CDObjectiveC2Processor.m:24-26]()

## Objective-C 2.0 Runtime Processing

The modern Objective-C 2.0 runtime stores metadata in structured sections within the `__DATA_CONST` segment. The `CDObjectiveC2Processor` class handles this format through a series of specialized loading methods.

### Section-Based Loading Strategy

```mermaid
graph LR
    A["__DATA_CONST Segment"] --> B["__objc_classlist"]
    A --> C["__objc_catlist"] 
    A --> D["__objc_protolist"]
    A --> E["__objc_imageinfo"]
    
    B --> F["loadClasses"]
    C --> G["loadCategories"]
    D --> H["loadProtocols"]
    
    F --> I["loadClassAtAddress:"]
    G --> J["loadCategoryAtAddress:"]
    H --> K["protocolAtAddress:"]
    
    I --> L["CDOCClass"]
    J --> M["CDOCCategory"]
    K --> N["CDOCProtocol"]
```

**Sources:** [Source/CDObjectiveC2Processor.m:37-49](), [Source/CDObjectiveC2Processor.m:51-60](), [Source/CDObjectiveC2Processor.m:28-35]()

### Class Structure Processing

The processor extracts class information by reading the `cd_objc2_class` and `cd_objc2_class_ro_t` structures, handling both the class itself and its metaclass for class methods.

| Component | Address Source | Processing Method |
|-----------|---------------|-------------------|
| Instance Methods | `objc2ClassData.baseMethods` | `loadMethodsAtAddress:` |
| Instance Variables | `objc2ClassData.ivars` | `loadIvarsAtAddress:` |
| Properties | `objc2ClassData.baseProperties` | `loadPropertiesAtAddress:` |
| Protocols | `objc2ClassData.baseProtocols` | `protocolAddressListAtAddress:` |
| Class Methods | `objc2Class.isa` (metaclass) | `loadMethodsOfMetaClassAtAddress:` |

**Sources:** [Source/CDObjectiveC2Processor.m:202-309](), [Source/CDObjectiveC2Processor.m:262-299]()

### Protocol and Extended Method Types

The ObjC 2.0 processor handles advanced protocol features including extended method types for improved type information:

```mermaid
graph TD
    A["Protocol Structure"] --> B["Basic Protocol Data"]
    A --> C["Extended Method Types"]
    
    B --> D["Instance Methods"]
    B --> E["Class Methods"]
    B --> F["Optional Methods"]
    B --> G["Properties"]
    
    C --> H["extendedMethodTypesCursor"]
    H --> I["Enhanced Type Strings"]
    I --> D
    I --> E
    I --> F
```

**Sources:** [Source/CDObjectiveC2Processor.m:88-96](), [Source/CDObjectiveC2Processor.m:415-418]()

## Objective-C 1.0 Runtime Processing

The legacy Objective-C 1.0 runtime uses a module-based organization within the `__OBJC` segment. The `CDObjectiveC1Processor` handles this format through module and symbol table processing.

### Module-Based Organization

```mermaid
graph TD
    A["__OBJC Segment"] --> B["__module_info Section"]
    B --> C["cd_objc_module Structures"]
    
    C --> D["Module Name"]
    C --> E["Symbol Table Address"]
    
    E --> F["processSymtabAtAddress:"]
    F --> G["cd_objc_symtab Structure"]
    
    G --> H["Class Definition Count"]
    G --> I["Category Definition Count"]
    
    H --> J["processClassDefinitionAtAddress:"]
    I --> K["processCategoryDefinitionAtAddress:"]
    
    J --> L["CDOCClass Objects"]
    K --> M["CDOCCategory Objects"]
```

**Sources:** [Source/CDObjectiveC1Processor.m:159-193](), [Source/CDObjectiveC1Processor.m:195-232]()

### Legacy Class Structure Processing

The ObjC 1.0 format requires processing both the class structure and its associated metaclass for complete method extraction:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `cd_objc_class` | Main class data | `name`, `super_class`, `ivars`, `methods` |
| `cd_objc_class` (metaclass) | Class methods | `methods` (accessed via `isa` pointer) |
| `cd_objc_ivar_list` | Instance variables | Count + array of `cd_objc_ivar` |
| `cd_objc_method_list` | Methods | Count + array of `cd_objc_method` |

**Sources:** [Source/CDObjectiveC1Processor.m:234-333](), [Source/CDObjectiveC1Processor.m:298-326]()

## Protocol Processing Differences

Both runtime versions handle protocols differently, reflecting the evolution of the Objective-C runtime:

```mermaid
graph LR
    subgraph "ObjC 1.0 Protocol Processing"
        A1["__protocol Section"] --> B1["cd_objc_protocol Structures"]
        B1 --> C1["protocolAtAddress:"]
        C1 --> D1["Basic Protocol Info"]
        D1 --> E1["Instance/Class Methods Only"]
    end
    
    subgraph "ObjC 2.0 Protocol Processing"
        A2["__objc_protolist Section"] --> B2["Protocol Address List"]
        B2 --> C2["cd_objc2_protocol Structures"]
        C2 --> D2["Extended Protocol Info"]
        D2 --> E2["Optional Methods"]
        D2 --> F2["Properties"]
        D2 --> G2["Extended Method Types"]
    end
```

**Sources:** [Source/CDObjectiveC1Processor.m:504-512](), [Source/CDObjectiveC2Processor.m:62-136]()

## Swift Class Detection

The ObjC 2.0 processor includes logic to detect Swift classes, which use the Objective-C runtime but have special characteristics:

```mermaid
graph TD
    A["Class Data Pointer"] --> B["Extract Low Bits"]
    B --> C{"Bit 0 Set?"}
    C -->|"Yes"| D["isSwiftClass = YES"]
    C -->|"No"| E["isSwiftClass = NO"]
    
    F["Actual Data Address"] --> G["value & ~7"]
    G --> H["Clean Address for Processing"]
```

**Sources:** [Source/CDObjectiveC2Processor.m:222-224]()

## Integration with Type System

Both processors integrate with the broader type system through the `CDTypeController` registration process, ensuring all extracted type information is properly processed:

```mermaid
graph TD
    A["Runtime Processors"] --> B["CDOCClass Objects"]
    B --> C["registerTypesWithObject:phase:"]
    C --> D["Instance Variable Types"]
    C --> E["Method Parameter Types"]
    C --> F["Method Return Types"]
    
    D --> G["CDTypeController"]
    E --> G
    F --> G
    
    G --> H["Type System Processing"]
```

**Sources:** [Source/CDOCClass.m:48-55]()

---

# Page: Class Structure Representation

# Class Structure Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassFrameworkVisitor.m](Source/CDClassFrameworkVisitor.m)
- [Source/CDOCClass.h](Source/CDOCClass.h)
- [Source/CDOCClass.m](Source/CDOCClass.m)
- [Source/CDOCMethod.h](Source/CDOCMethod.h)
- [Source/CDOCMethod.m](Source/CDOCMethod.m)
- [Source/CDOCProperty.m](Source/CDOCProperty.m)
- [Source/CDObjectiveC1Processor.m](Source/CDObjectiveC1Processor.m)
- [Source/CDObjectiveC2Processor.m](Source/CDObjectiveC2Processor.m)
- [Source/CDObjectiveCProcessor.h](Source/CDObjectiveCProcessor.h)
- [Source/CDObjectiveCProcessor.m](Source/CDObjectiveCProcessor.m)

</details>



This document explains how Objective-C classes, methods, properties, and instance variables are represented within the class-dump system after being extracted from Mach-O runtime metadata. For information about the parsing process that creates these representations, see [Objective-C Runtime Processing](#5).

## Overview

The class-dump system transforms low-level Objective-C runtime structures found in Mach-O files into a hierarchical object model that can be easily traversed and output. The representation classes provide a unified interface for both Objective-C 1.0 and 2.0 runtime data, abstracting away the differences in the underlying binary formats.

## Core Representation Classes

The system uses several key classes to represent different Objective-C constructs:

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| `CDOCClass` | Represents Objective-C classes | name, superclass reference, instance variables, methods, properties |
| `CDOCMethod` | Represents instance and class methods | name, type string, implementation address |
| `CDOCProperty` | Represents declared properties | name, attributes, type information |
| `CDOCInstanceVariable` | Represents instance variables | name, type string, memory offset |
| `CDOCCategory` | Represents class categories | name, target class reference, methods, properties |
| `CDOCProtocol` | Represents protocols | name, methods, properties, protocol inheritance |

## Class Hierarchy and Relationships

```mermaid
classDiagram
    class CDOCProtocol {
        +NSString name
        +NSArray instanceMethods
        +NSArray classMethods  
        +NSArray properties
        +NSArray protocols
        +addInstanceMethod()
        +addClassMethod()
        +addProperty()
        +addProtocol()
    }
    
    class CDOCClass {
        +CDOCClassReference superClassRef
        +NSArray instanceVariables
        +BOOL isExported
        +BOOL isSwiftClass
        +superClassName()
        +methodSearchContext()
    }
    
    class CDOCCategory {
        +CDOCClassReference classRef
        +className()
    }
    
    class CDOCMethod {
        +NSString name
        +NSString typeString
        +NSUInteger address
        +parsedMethodTypes()
        +appendToString()
    }
    
    class CDOCProperty {
        +NSString name
        +NSString attributeString
        +CDType type
        +BOOL isReadOnly
        +BOOL isDynamic
        +getter()
        +setter()
    }
    
    class CDOCInstanceVariable {
        +NSString name
        +NSString typeString
        +NSUInteger offset
        +CDType type
    }
    
    class CDOCClassReference {
        +NSString className
        +CDSymbol classSymbol
        +CDOCClass classObject
        +isExternalClass()
    }
    
    CDOCProtocol <|-- CDOCClass
    CDOCProtocol <|-- CDOCCategory
    CDOCClass --> CDOCClassReference : superClassRef
    CDOCCategory --> CDOCClassReference : classRef
    CDOCClass --> CDOCInstanceVariable : instanceVariables
    CDOCProtocol --> CDOCMethod : methods
    CDOCProtocol --> CDOCProperty : properties
    CDOCProtocol --> CDOCProtocol : protocols
```

Sources: [Source/CDOCClass.h:1-21](), [Source/CDOCMethod.h:1-24](), [Source/CDOCProperty.m:1-156]()

## Data Extraction and Object Creation

The representation objects are created by the Objective-C processors as they parse runtime metadata from specific Mach-O sections:

### Objective-C 2.0 Data Extraction Flow

```mermaid
flowchart TD
    A["__objc_classlist section"] --> B["CDObjectiveC2Processor.loadClasses"]
    B --> C["loadClassAtAddress()"]
    C --> D["Read cd_objc2_class structure"]
    D --> E["Read cd_objc2_class_ro_t structure"]
    E --> F["Create CDOCClass instance"]
    
    G["__objc_catlist section"] --> H["CDObjectiveC2Processor.loadCategories"]
    H --> I["loadCategoryAtAddress()"]
    I --> J["Read cd_objc2_category structure"]
    J --> K["Create CDOCCategory instance"]
    
    E --> L["loadMethodsAtAddress()"]
    L --> M["Read cd_objc2_method structures"]
    M --> N["Create CDOCMethod instances"]
    
    E --> O["loadPropertiesAtAddress()"]
    O --> P["Read cd_objc2_property structures"]
    P --> Q["Create CDOCProperty instances"]
    
    E --> R["loadIvarsAtAddress()"]
    R --> S["Read cd_objc2_ivar structures"]
    S --> T["Create CDOCInstanceVariable instances"]
    
    F --> N
    F --> Q
    F --> T
    K --> N
    K --> Q
```

Sources: [Source/CDObjectiveC2Processor.m:37-61](), [Source/CDObjectiveC2Processor.m:138-200](), [Source/CDObjectiveC2Processor.m:202-309]()

### Method Representation Details

Methods are created from both instance and class method lists, with different handling for Objective-C 1.0 and 2.0 formats:

```mermaid
graph TD
    A["Raw Method Data"] --> B{ObjC Version?}
    B -->|"1.0"| C["cd_objc_method structure"]
    B -->|"2.0"| D["cd_objc2_method structure"]
    
    C --> E["processMethodsAtAddress()"]
    D --> F["loadMethodsAtAddress()"]
    
    E --> G["CDOCMethod.initWithName:typeString:address:"]
    F --> G
    
    G --> H["CDOCMethod instance"]
    H --> I["name property"]
    H --> J["typeString property"]
    H --> K["address property"]
    H --> L["parsedMethodTypes lazy parsing"]
```

Sources: [Source/CDObjectiveC2Processor.m:385-430](), [Source/CDObjectiveC1Processor.m:356-401](), [Source/CDOCMethod.m:34-46]()

## Property Attribute Parsing

Properties contain encoded attribute strings that must be parsed to extract type information and behavioral flags:

| Attribute | Meaning | Example |
|-----------|---------|---------|
| `T` | Type encoding | `T@"NSString"` |
| `R` | Read-only | `R` |
| `C` | Copy semantics | `C` |
| `&` | Strong reference | `&` |
| `N` | Non-atomic | `N` |
| `G<name>` | Custom getter | `GcustomGetter` |
| `S<name>` | Custom setter | `ScustomSetter:` |
| `D` | Dynamic implementation | `D` |

The parsing logic handles complex type encodings including C++ types:

```mermaid
sequenceDiagram
    participant Client
    participant CDOCProperty
    participant CDTypeParser
    participant CDTypeLexer
    
    Client->>CDOCProperty: initWithName:attributes:
    CDOCProperty->>CDOCProperty: _parseAttributes()
    CDOCProperty->>CDTypeParser: parseType:
    CDTypeParser->>CDTypeLexer: scan tokens
    CDTypeLexer-->>CDTypeParser: type tokens
    CDTypeParser-->>CDOCProperty: CDType instance
    CDOCProperty->>CDOCProperty: parse remaining attributes
    CDOCProperty-->>Client: initialized property
```

Sources: [Source/CDOCProperty.m:107-153](), [Source/CDOCProperty.m:71-95]()

## Class Reference System

The system uses `CDOCClassReference` to handle both internal and external class references, supporting symbol resolution for classes defined in other frameworks:

```mermaid
graph LR
    A["CDOCClassReference"] --> B{Reference Type}
    B -->|"Internal"| C["classObject: CDOCClass"]
    B -->|"External Symbol"| D["classSymbol: CDSymbol"]
    B -->|"External Name"| E["className: NSString"]
    
    C --> F["Class defined in current binary"]
    D --> G["Class from linked framework"]
    E --> H["Unresolved external class"]
    
    G --> I["CDSymbol.dylibLoadCommand"]
    I --> J["Framework path resolution"]
```

Sources: [Source/CDObjectiveC2Processor.m:176-197](), [Source/CDObjectiveC2Processor.m:274-296](), [Source/CDClassFrameworkVisitor.m:50-55]()

## Type Integration

All representation objects integrate with the type system for proper formatting and structure resolution. Instance variables and method parameters register their types during processing phases:

```mermaid
graph TD
    A["CDOCClass.registerTypesWithObject:phase:"] --> B["Call super implementation"]
    B --> C["Process instance methods"]
    C --> D["Process class methods"] 
    D --> E["Process properties"]
    E --> F["Process protocols"]
    
    A --> G["Process instance variables"]
    G --> H["CDOCInstanceVariable.type.registerTypesWithObject:"]
    
    H --> I["CDTypeController phase processing"]
    I --> J["Structure table registration"]
    J --> K["Type name generation"]
```

Sources: [Source/CDOCClass.m:48-55](), [Source/CDObjectiveCProcessor.m:165-175]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSubFramework.m](Source/CDLCSubFramework.m)
- [Source/CDType.h](Source/CDType.h)
- [Source/CDType.m](Source/CDType.m)
- [Source/CDTypeController.h](Source/CDTypeController.h)
- [Source/CDTypeController.m](Source/CDTypeController.m)
- [Source/CDTypeFormatter.h](Source/CDTypeFormatter.h)
- [Source/CDTypeFormatter.m](Source/CDTypeFormatter.m)
- [Source/CDTypeParser.m](Source/CDTypeParser.m)

</details>



The type system is responsible for parsing, representing, managing, and formatting Objective-C type encodings extracted from Mach-O files. It transforms raw type strings from the Objective-C runtime into structured representations that can be processed, merged, and output as readable C/Objective-C declarations.

For information about how types are initially extracted from Objective-C runtime data, see [Objective-C Runtime Processing](#5). For details on how formatted types are incorporated into final output, see [Output Generation](#7).

## Core Components Overview

The type system consists of four primary components that work together in a coordinated processing pipeline:

```mermaid
graph TD
    A["CDType"] --> B["CDTypeController"]
    C["CDTypeParser"] --> A
    A --> D["CDTypeFormatter"]
    B --> D
    E["CDStructureTable"] --> B
    F["Type Strings<br/>(@\"NSString\", {CGRect=ffff})"] --> C
    D --> G["Formatted Output<br/>(NSString *, struct CGRect)"]
    
    B --> H["Phase Processing<br/>(0,1,2,3)"]
    H --> I["Structure Registration<br/>& Merging"]
    
    style A fill:#e8f5e8
    style B fill:#e1f5fe
    style C fill:#fff3e0
    style D fill:#fce4ec
```

**Core Type System Components**

Sources: [Source/CDType.h:1-67](), [Source/CDTypeController.h:1-64](), [Source/CDTypeParser.m:1-538](), [Source/CDTypeFormatter.h:1-26]()

## Type Representation

The `CDType` class serves as the fundamental type representation, supporting all Objective-C type encodings including primitives, pointers, structures, unions, arrays, and blocks.

### Type Categories

```mermaid
graph TB
    subgraph "CDType Primitive Types"
        A["Simple Types<br/>'c','i','f','d','v'"]
        B["Object Types<br/>'@', T_NAMED_OBJECT"]
        C["Pointer Types<br/>'^'"]
        D["Structure Types<br/>'{'"]
        E["Union Types<br/>'('"]
        F["Array Types<br/>'['"]
        G["Bitfield Types<br/>'b'"]
        H["Block Types<br/>T_BLOCK_TYPE"]
        I["Function Pointer Types<br/>T_FUNCTION_POINTER_TYPE"]
        J["Modifier Types<br/>'r','n','N','o','O','R','V','A'"]
    end
    
    K["CDType._primitiveType"] --> A
    K --> B
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    K --> I
    K --> J
```

**Type Category Mapping**

| Category | Primitive | Properties | Example |
|----------|-----------|------------|---------|
| Simple | `'c','i','f','d','v'` | None | `int`, `char`, `void` |
| Object | `'@'`, `T_NAMED_OBJECT` | `_typeName`, `_protocols` | `id`, `NSString *` |
| Pointer | `'^'` | `_subtype` | `char *`, `int **` |
| Structure | `'{'` | `_typeName`, `_members` | `struct CGRect` |
| Array | `'['` | `_subtype`, `_arraySize` | `int[10]` |
| Block | `T_BLOCK_TYPE` | `_types` | `void (^)(int)` |

Sources: [Source/CDType.m:22-65](), [Source/CDType.m:80-204](), [Source/CDType.h:25-34]()

### Type Construction and Merging

The type system supports merging compatible types to consolidate structure definitions and resolve anonymous types:

```mermaid
graph LR
    A["Type A<br/>{CGRect=}"] --> C["canMergeWithType:"]
    B["Type B<br/>{CGRect=ffff}"] --> C
    C --> D{"Compatible?"}
    D -->|Yes| E["mergeWithType:"]
    D -->|No| F["Reject Merge"]
    E --> G["Merged Type<br/>{CGRect=ffff}"]
```

**Type Merging Process**

Sources: [Source/CDType.m:650-731](), [Source/CDType.m:735-819]()

## Type Parsing

The `CDTypeParser` class converts Objective-C type encoding strings into structured `CDType` objects using a recursive descent parser with lookahead.

### Parser Architecture

```mermaid
graph TD
    A["Type String Input<br/>(@\"NSString\"i{CGRect=ffff})"] --> B["CDTypeLexer"]
    B --> C["Token Stream<br/>(TK_QUOTED_STRING, 'i', '{', etc.)"]
    C --> D["CDTypeParser"]
    D --> E["parseMethodType"]
    D --> F["_parseType"]
    F --> G["_parseTypeInStruct"]
    G --> H["parseOptionalMembers"]
    G --> I["parseTypeName"]
    E --> J["Array of CDMethodType"]
    F --> K["CDType Object"]
```

**Type Parsing Pipeline**

### Parsing Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `parseMethodType:` | Parse complete method signatures | `NSArray<CDMethodType *>` |
| `_parseType` | Parse individual type | `CDType *` |
| `_parseTypeInStruct:` | Parse type within structure context | `CDType *` |
| `parseOptionalMembers` | Parse structure/union members | `NSArray<CDType *>` |
| `parseTypeName` | Parse type names with templates | `CDTypeName *` |

Sources: [Source/CDTypeParser.m:156-173](), [Source/CDTypeParser.m:191-326](), [Source/CDTypeParser.m:355-398]()

### Token Recognition

The parser recognizes distinct token sets for different parsing contexts:

```mermaid
graph TB
    A["isTokenInTypeStartSet"] --> B["Type Start Tokens<br/>'r','n','N','o','O','R','V','A','^','b','@','{','(','['"]
    C["isTokenInSimpleTypeSet"] --> D["Simple Type Tokens<br/>'c','i','s','l','q','C','I','S','L','Q','f','d','D','B','v','*','#',':','%','?'"]
    E["isTokenInModifierSet"] --> F["Modifier Tokens<br/>'j','r','n','N','o','O','R','V','A'"]
    
    A --> G["Parser Entry Points"]
    C --> G
    E --> G
```

**Token Classification System**

Sources: [Source/CDTypeParser.m:458-536]()

## Type Formatting

The `CDTypeFormatter` class converts `CDType` objects back into human-readable C/Objective-C type declarations, with support for different formatting contexts and expansion levels.

### Formatter Configuration

```mermaid
graph LR
    A["CDTypeController"] --> B["ivarTypeFormatter<br/>shouldAutoExpand=YES"]
    A --> C["methodTypeFormatter<br/>shouldAutoExpand=NO"]
    A --> D["propertyTypeFormatter<br/>shouldAutoExpand=NO"]
    A --> E["structDeclarationTypeFormatter<br/>shouldExpand=YES"]
    
    B --> F["Instance Variable Formatting"]
    C --> G["Method Signature Formatting"]
    D --> H["Property Type Formatting"]
    E --> I["Structure Declaration Formatting"]
```

**Formatter Specialization by Context**

### Formatting Features

- **Special Case Handling**: Converts `'c'` primitive type to `BOOL` in appropriate contexts
- **Method Signature Formatting**: Parses method type strings and formats with parameter names
- **Structure Expansion Control**: Manages when to expand inline vs. reference by typedef
- **Protocol Integration**: Handles protocol specifications in object types

Sources: [Source/CDTypeFormatter.m:56-85](), [Source/CDTypeFormatter.m:106-180](), [Source/CDTypeFormatter.m:182-256]()

## Type Management and Control

The `CDTypeController` class orchestrates the entire type processing pipeline, managing structure tables and coordinating multi-phase processing.

### Controller Architecture

```mermaid
graph TB
    A["CDTypeController"] --> B["CDStructureTable<br/>_structureTable"]
    A --> C["CDStructureTable<br/>_unionTable"]
    A --> D["CDTypeFormatter<br/>_ivarTypeFormatter"]
    A --> E["CDTypeFormatter<br/>_methodTypeFormatter"]
    A --> F["CDTypeFormatter<br/>_propertyTypeFormatter"]
    A --> G["CDTypeFormatter<br/>_structDeclarationTypeFormatter"]
    
    B --> H["Structure Management<br/>anonymousBaseName: CDStruct_"]
    C --> I["Union Management<br/>anonymousBaseName: CDUnion_"]
    
    A --> J["Multi-Phase Processing<br/>workSomeMagic"]
    J --> K["Phase 0: Registration"]
    J --> L["Phase 1: Discovery"]
    J --> M["Phase 2: Merging"]
    J --> N["Phase 3: Finalization"]
```

**Type Controller Organization**

Sources: [Source/CDTypeController.m:37-89](), [Source/CDTypeController.m:184-205]()

### Structure Table Management

The type controller maintains separate tables for structures and unions, each with distinct processing characteristics:

| Table | Base Name | Primitive Type | Purpose |
|-------|-----------|----------------|---------|
| `_structureTable` | `CDStruct_` | `'{'` | Manage struct definitions and typedef generation |
| `_unionTable` | `CDUnion_` | `'('` | Manage union definitions and typedef generation |

Sources: [Source/CDTypeController.m:66-74]()

## Multi-Phase Processing Pipeline

The type system employs a sophisticated four-phase processing pipeline to handle complex type relationships, structure merging, and typedef generation.

### Phase Processing Overview

```mermaid
stateDiagram-v2
    [*] --> Phase0: "Initial Registration"
    
    state "Phase 0: Top-Level Registration" as Phase0 {
        [*] --> RegisterStructures: "phase0RegisterStructure:usedInMethod:"
        RegisterStructures --> FixNames: "phase0RecursivelyFixStructureNames:"
        FixNames --> [*]
    }
    
    Phase0 --> Phase1: "endPhase:0"
    
    state "Phase 1: Recursive Discovery" as Phase1 {
        [*] --> BuildLists: "runPhase1"
        BuildLists --> RegisterNested: "phase1RegisterStructure:"
        RegisterNested --> CalculateDepth: "Calculate max depth"
        CalculateDepth --> [*]
    }
    
    Phase1 --> Phase2: "startPhase2"
    
    state "Phase 2: Bottom-Up Merging" as Phase2 {
        [*] --> DepthProcessing: "runPhase2AtDepth:"
        DepthProcessing --> MergeTypes: "Merge by depth level"
        MergeTypes --> BuildReplacements: "Create replacement mappings"
        BuildReplacements --> [*]
    }
    
    Phase2 --> Phase3: "startPhase3"
    
    state "Phase 3: Final Integration" as Phase3 {
        [*] --> ApplyReplacements: "phase2ReplacementOnPhase0"
        ApplyReplacements --> BuildExceptions: "buildPhase3Exceptions"
        BuildExceptions --> RegisterFinal: "runPhase3"
        RegisterFinal --> GenerateNames: "generateTypedefNames"
        GenerateNames --> [*]
    }
    
    Phase3 --> [*]: "Complete"
```

**Multi-Phase Type Processing State Machine**

### Phase Details

#### Phase 0: Initial Registration
- **Purpose**: Register top-level structures encountered during Objective-C processing
- **Actions**: 
  - Call `phase0RegisterStructure:usedInMethod:` for each discovered structure
  - Fix compiler-generated names (replace `$` prefixes with `?`)
  - Track usage context (method vs. instance variable)

#### Phase 1: Recursive Discovery
- **Purpose**: Build comprehensive lists of all nested structures and unions
- **Actions**:
  - Recursively traverse all registered structures to find nested types
  - Calculate maximum nesting depth for phase 2 processing order
  - Register all discovered structures for further processing

#### Phase 2: Bottom-Up Merging
- **Purpose**: Merge compatible structures starting from deepest nesting level
- **Actions**:
  - Process structures by depth level (deepest first)
  - Merge structures with compatible signatures
  - Build replacement mappings for merged types

#### Phase 3: Final Integration
- **Purpose**: Apply all merges and generate final typedef names
- **Actions**:
  - Apply phase 2 replacements to all phase 0 structures
  - Generate typedef names for anonymous structures used in methods or referenced multiple times
  - Generate member names for unnamed structure fields

Sources: [Source/CDTypeController.m:220-312](), [Source/CDType.m:888-1027]()

### Phase Coordination Methods

```mermaid
graph TD
    A["workSomeMagic"] --> B["startPhase1"]
    A --> C["startPhase2"]
    A --> D["startPhase3"]
    A --> E["generateTypedefNames"]
    A --> F["generateMemberNames"]
    
    B --> G["structureTable.runPhase1"]
    B --> H["unionTable.runPhase1"]
    B --> I["structureTable.finishPhase1"]
    B --> J["unionTable.finishPhase1"]
    
    C --> K["runPhase2AtDepth: for each depth"]
    C --> L["structureTable.finishPhase2"]
    C --> M["unionTable.finishPhase2"]
    
    D --> N["phase2ReplacementOnPhase0"]
    D --> O["buildPhase3Exceptions"]
    D --> P["runPhase3"]
    D --> Q["finishPhase3"]
```

**Phase Coordination in CDTypeController**

Sources: [Source/CDTypeController.m:184-312]()

## Integration with Output Generation

The type system provides formatted type information to the output generation system through specialized formatters:

- **Structure Declarations**: Generated via `appendStructuresToString:` using `structDeclarationTypeFormatter`
- **Method Signatures**: Formatted through `formatMethodName:typeString:` for visitor pattern
- **Instance Variables**: Processed via `formatVariable:type:` with `ivarTypeFormatter`
- **Property Types**: Handled by `propertyTypeFormatter` for property declarations

The multi-phase processing ensures that by the time output generation occurs, all type merging is complete and typedef names are generated for optimal readability.

Sources: [Source/CDTypeController.m:144-167](), [Source/CDTypeFormatter.m:87-104](), [Source/CDTypeFormatter.m:182-256]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDFindMethodVisitor.m](Source/CDFindMethodVisitor.m)
- [Source/CDMultiFileVisitor.m](Source/CDMultiFileVisitor.m)
- [Source/CDTextClassDumpVisitor.m](Source/CDTextClassDumpVisitor.m)
- [Source/CDVisitor.h](Source/CDVisitor.h)
- [Source/CDVisitor.m](Source/CDVisitor.m)

</details>



This document covers the output generation system in class-dump, which uses the visitor pattern to produce different formats of Objective-C header information from parsed Mach-O runtime metadata. The system supports multiple output formats including single consolidated output, separate header files, and method search results.

For information about the underlying Objective-C metadata processing, see [Objective-C Runtime Processing](#5). For details about type formatting and structure generation, see [Type System](#6).

## Visitor Pattern Architecture

The output generation system is built around the visitor pattern, with `CDVisitor` serving as the abstract base class that defines the interface for traversing Objective-C runtime structures.

### Visitor Class Hierarchy

```mermaid
classDiagram
    class CDVisitor {
        +CDClassDump classDump
        +BOOL shouldShowStructureSection
        +BOOL shouldShowProtocolSection
        +willBeginVisiting()
        +didEndVisiting()
        +willVisitClass(CDOCClass)
        +didVisitClass(CDOCClass)
        +willVisitCategory(CDOCCategory)
        +didVisitCategory(CDOCCategory)
        +willVisitProtocol(CDOCProtocol)
        +didVisitProtocol(CDOCProtocol)
        +visitClassMethod(CDOCMethod)
        +visitInstanceMethod(CDOCMethod, CDVisitorPropertyState)
        +visitIvar(CDOCInstanceVariable)
        +visitProperty(CDOCProperty)
    }
    
    class CDTextClassDumpVisitor {
        -NSMutableString resultString
        +writeResultToStandardOutput()
        -_visitProperty(CDOCProperty, CDType, NSArray)
    }
    
    class CDMultiFileVisitor {
        -NSString outputPath
        -NSDictionary frameworkNamesByClassName
        -NSMutableSet referencedClassNames
        -NSMutableSet referencedProtocolNames
        -NSUInteger referenceLocation
        +createOutputPathIfNecessary()
        +buildClassFrameworks()
        +generateStructureHeader()
        -importStringForClassName(NSString)
        -importStringForProtocolName(NSString)
    }
    
    class CDFindMethodVisitor {
        -NSString searchString
        -NSMutableString resultString
        -CDOCProtocol context
        -BOOL hasShownContext
        +setContext(CDOCProtocol)
        +showContextIfNecessary()
    }
    
    CDVisitor <|-- CDTextClassDumpVisitor
    CDVisitor <|-- CDMultiFileVisitor
    CDVisitor <|-- CDFindMethodVisitor
```

Sources: [Source/CDVisitor.h:9-54](), [Source/CDTextClassDumpVisitor.m:25-37](), [Source/CDMultiFileVisitor.m:43-62](), [Source/CDFindMethodVisitor.m:26-44]()

### Visitor Method Categories

The visitor interface is organized into several categories of methods that correspond to different phases of traversal:

| Method Category | Purpose | Example Methods |
|---|---|---|
| Lifecycle | Overall visit control | `willBeginVisiting`, `didEndVisiting` |
| Class Visiting | Class structure traversal | `willVisitClass`, `didVisitClass` |
| Category Visiting | Category structure traversal | `willVisitCategory`, `didVisitCategory` |
| Protocol Visiting | Protocol structure traversal | `willVisitProtocol`, `didVisitProtocol` |
| Member Visiting | Individual member output | `visitClassMethod`, `visitInstanceMethod`, `visitIvar` |
| Property Visiting | Property-specific handling | `visitProperty`, `visitRemainingProperties` |

Sources: [Source/CDVisitor.h:13-53]()

## Output Generation Flow

The output generation process follows a consistent pattern across all visitor implementations:

```mermaid
flowchart TD
    A["CDClassDump.recursivelyVisit()"] --> B["willBeginVisiting()"]
    B --> C["Setup output context"]
    C --> D["Visit structures if needed"]
    D --> E["Visit protocols"]
    E --> F["Visit classes"]
    F --> G["Visit categories"]
    
    G --> H["For each class/category/protocol"]
    H --> I["willVisitClass/Category/Protocol"]
    I --> J["Setup reference tracking"]
    J --> K["Visit members"]
    
    K --> L["visitClassMethod()"]
    K --> M["visitInstanceMethod()"]
    K --> N["visitProperty()"]
    K --> O["visitIvar()"]
    
    L --> P["didVisitClass/Category/Protocol"]
    M --> P
    N --> P
    O --> P
    
    P --> Q["Generate imports/references"]
    Q --> R["Write output"]
    R --> S["didEndVisiting()"]
```

Sources: [Source/CDVisitor.m:29-136](), [Source/CDTextClassDumpVisitor.m:41-297](), [Source/CDMultiFileVisitor.m:66-389]()

## Single File Output Generation

`CDTextClassDumpVisitor` generates a single consolidated output containing all classes, categories, and protocols. This is the default output format used by the command-line tool.

### Key Features

- **Consolidated Output**: All Objective-C declarations in a single stream
- **Property Synthesis**: Automatically handles property-to-method mapping using `CDVisitorPropertyState`
- **Attribute Processing**: Parses and formats property attributes into readable form
- **Standard Output**: Direct output to stdout via `writeResultToStandardOutput`

### Property Processing

The visitor handles complex property attribute parsing to generate proper `@property` declarations:

```mermaid
flowchart LR
    A["Property Attributes"] --> B["Parse T-type"]
    B --> C["Process R,C,&,G,S,V,N,W,P,D attributes"]
    C --> D["Generate @property declaration"]
    D --> E["Add synthesis comments"]
    
    F["visitInstanceMethod()"] --> G["Check CDVisitorPropertyState"]
    G --> H{Property exists?}
    H -->|Yes| I["visitProperty() if not used"]
    H -->|No| J["Output method declaration"]
```

Sources: [Source/CDTextClassDumpVisitor.m:122-139](), [Source/CDTextClassDumpVisitor.m:217-295]()

## Multi-File Header Generation

`CDMultiFileVisitor` generates separate `.h` files for each class, category, and protocol, along with proper import statements and forward declarations.

### File Generation Strategy

| Entity Type | Filename Pattern | Example |
|---|---|---|
| Class | `{ClassName}.h` | `NSString.h` |
| Category | `{ClassName}-{CategoryName}.h` | `NSString-MyAdditions.h` |
| Protocol | `{ProtocolName}-Protocol.h` | `NSCoding-Protocol.h` |
| Structures | `CDStructures.h` | `CDStructures.h` |

### Reference Tracking System

The multi-file visitor maintains several data structures to track dependencies:

```mermaid
graph TD
    A["referencedClassNames"] --> B["Forward class declarations"]
    C["referencedProtocolNames"] --> D["Protocol imports"]
    E["weaklyReferencedProtocolNames"] --> F["Protocol forward declarations"]
    G["frameworkNamesByClassName"] --> H["System framework imports"]
    I["frameworkNamesByProtocolName"] --> J["Protocol framework imports"]
    
    K["referenceLocation"] --> L["Insertion point for references"]
    
    M["CDTypeController delegate"] --> A
    M --> E
```

Sources: [Source/CDMultiFileVisitor.m:16-39](), [Source/CDMultiFileVisitor.m:193-201]()

### Import Generation Logic

The visitor generates different import statements based on framework mapping:

- **System Framework Classes**: `#import <Foundation/NSString.h>`
- **Local Classes**: `#import "MyClass.h"`
- **System Framework Protocols**: `#import <Foundation/NSCoding-Protocol.h>`
- **Local Protocols**: `#import "MyProtocol-Protocol.h"`

Sources: [Source/CDMultiFileVisitor.m:222-247]()

### Framework Mapping Integration

The multi-file visitor uses `CDClassFrameworkVisitor` to determine which framework each class belongs to, enabling proper import statement generation:

```mermaid
sequenceDiagram
    participant MFV as CDMultiFileVisitor
    participant CFV as CDClassFrameworkVisitor
    participant CD as CDClassDump
    
    MFV->>CFV: buildClassFrameworks()
    MFV->>CD: recursivelyVisit(CFV)
    CFV->>CFV: Build framework mappings
    CFV-->>MFV: frameworkNamesByClassName
    CFV-->>MFV: frameworkNamesByProtocolName
    
    Note over MFV: Use mappings for import generation
    MFV->>MFV: importStringForClassName()
    MFV->>MFV: importStringForProtocolName()
```

Sources: [Source/CDMultiFileVisitor.m:358-366]()

## Method Search Output

`CDFindMethodVisitor` provides method search functionality, showing only methods that match a search string along with their containing context.

### Search Process

1. **Context Tracking**: Maintains current class/category/protocol being visited
2. **String Matching**: Uses `NSRange` to find search string in method names  
3. **Lazy Context Display**: Shows context only when first match is found
4. **Minimal Output**: Focuses on matching methods only

### Context Management

```mermaid
stateDiagram-v2
    [*] --> ContextSet: willVisitClass/Category/Protocol
    ContextSet --> ContextShown: showContextIfNecessary (on first match)
    ContextShown --> ContextShown: Additional matches
    ContextShown --> [*]: didVisitClass/Category/Protocol
    ContextSet --> [*]: didVisitClass/Category/Protocol (no matches)
```

Sources: [Source/CDFindMethodVisitor.m:119-141](), [Source/CDFindMethodVisitor.m:149-164]()

## Reference Management for Multi-File Output

The multi-file visitor implements a sophisticated reference tracking system to generate minimal but complete import statements.

### Reference Categories

- **Strong References**: Classes that need `#import` statements (inheritance, composition)
- **Weak References**: Classes that can use `@class` forward declarations  
- **Protocol References**: Protocols that need `#import` statements
- **Weak Protocol References**: Protocols that can use `@protocol` forward declarations

### Reference String Generation

The `referenceString` method assembles the complete set of imports and forward declarations:

```mermaid
flowchart TD
    A["referenceString"] --> B["Protocol imports"]
    B --> C["@class forward declarations"]
    C --> D["@protocol forward declarations"]
    
    E["referencedProtocolNames"] --> F["importStringForProtocolName()"]
    F --> B
    
    G["referencedClassNames"] --> H["@class ClassName1, ClassName2;"]
    H --> C
    
    I["weaklyReferencedProtocolNames"] --> J["@protocol Protocol1, Protocol2;"]
    J --> D
```

Sources: [Source/CDMultiFileVisitor.m:322-354]()

## Integration with Type System

Output visitors integrate closely with the type system through the `CDTypeController` delegate pattern:

### Type Controller Callbacks

- `typeController:didReferenceClassName:` - Called when types reference classes
- `typeController:didReferenceProtocolNames:` - Called when types reference protocols

These callbacks ensure that all type-based dependencies are properly tracked for import generation.

Sources: [Source/CDMultiFileVisitor.m:193-201]()

---

# Page: Multi-File Header Generation

# Multi-File Header Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDFindMethodVisitor.m](Source/CDFindMethodVisitor.m)
- [Source/CDLCSubFramework.m](Source/CDLCSubFramework.m)
- [Source/CDMultiFileVisitor.m](Source/CDMultiFileVisitor.m)
- [Source/CDTextClassDumpVisitor.m](Source/CDTextClassDumpVisitor.m)
- [Source/CDType.h](Source/CDType.h)
- [Source/CDType.m](Source/CDType.m)
- [Source/CDTypeController.h](Source/CDTypeController.h)
- [Source/CDTypeController.m](Source/CDTypeController.m)
- [Source/CDTypeFormatter.h](Source/CDTypeFormatter.h)
- [Source/CDTypeFormatter.m](Source/CDTypeFormatter.m)
- [Source/CDTypeParser.m](Source/CDTypeParser.m)
- [Source/CDVisitor.h](Source/CDVisitor.h)
- [Source/CDVisitor.m](Source/CDVisitor.m)

</details>



This document covers the multi-file header generation system implemented by `CDMultiFileVisitor`, which produces separate `.h` files for each Objective-C class, category, and protocol, along with proper import statements and forward declarations. For information about single-file output generation, see [Output Generation](#7).

The multi-file generation system creates a complete set of header files that can be used as a foundation for reimplementation or analysis, with each file containing only the relevant declarations and appropriate dependency imports.

## Architecture Overview

The multi-file header generation is built on the visitor pattern, extending the base `CDVisitor` class to handle file creation and dependency management.

### Core Components

```mermaid
graph TB
    subgraph "Multi-File Generation System"
        A[CDMultiFileVisitor] --> B["Reference Tracking"]
        A --> C["Framework Detection"] 
        A --> D["File Generation"]
        A --> E["Import Management"]
    end
    
    subgraph "Dependencies"
        F[CDClassFrameworkVisitor] --> C
        G[CDTypeController] --> H["Structure Header"]
        I[CDTypeFormatter] --> J["Type Formatting"]
    end
    
    subgraph "Output Files"
        K["ClassName.h"]
        L["ClassName-CategoryName.h"] 
        M["ProtocolName-Protocol.h"]
        N["CDStructures.h"]
    end
    
    A --> K
    A --> L
    A --> M
    A --> N
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [Source/CDMultiFileVisitor.m:1-389](), [Source/CDVisitor.h:1-54]()

## Reference Tracking System

The multi-file visitor maintains comprehensive tracking of class and protocol references to generate proper import statements and forward declarations.

### Reference Collection Architecture

```mermaid
graph LR
    subgraph "Reference Types"
        A[referencedClassNames] --> B["@class forward declarations"]
        C[referencedProtocolNames] --> D["#import protocol headers"]
        E[weaklyReferencedProtocolNames] --> F["@protocol forward declarations"]
    end
    
    subgraph "Collection Points"
        G["Type Formatting"] --> A
        H["Protocol Conformance"] --> C
        I["Type System"] --> E
        J["Inheritance"] --> A
    end
    
    subgraph "Output Generation"
        B --> K["Header File Imports"]
        D --> K
        F --> K
    end
```

The visitor tracks three distinct types of references:

| Reference Type | Purpose | Output Format |
|---------------|---------|---------------|
| `referencedClassNames` | Classes used in types | `@class ClassName;` |
| `referencedProtocolNames` | Protocols requiring full definition | `#import "ProtocolName-Protocol.h"` |
| `weaklyReferencedProtocolNames` | Protocols needing forward declaration | `@protocol ProtocolName;` |

Sources: [Source/CDMultiFileVisitor.m:29-31](), [Source/CDMultiFileVisitor.m:249-292]()

### Reference Tracking Implementation

```mermaid
sequenceDiagram
    participant V as "CDMultiFileVisitor"
    participant TC as "CDTypeController" 
    participant TF as "CDTypeFormatter"
    
    V->>V: removeAllClassNameProtocolNameReferences()
    V->>TF: Format types during visit
    TF->>TC: Reference class/protocol names
    TC->>V: didReferenceClassName()
    TC->>V: didReferenceProtocolNames()
    V->>V: Store references in sets
    V->>V: Generate reference string
    V->>V: Insert at reference location
```

Sources: [Source/CDMultiFileVisitor.m:191-201](), [Source/CDMultiFileVisitor.m:287-292]()

## Framework Detection and Import Generation

The system automatically detects which framework each class belongs to and generates appropriate import statements.

### Framework Mapping Process

```mermaid
graph TD
    A[CDClassFrameworkVisitor] --> B["Build framework mappings"]
    B --> C[frameworkNamesByClassName]
    B --> D[frameworkNamesByProtocolName]
    
    C --> E["Import Generation"]
    D --> E
    
    E --> F{Framework Known?}
    F -->|Yes| G["#import <Framework/Class.h>"]
    F -->|No| H["#import \"Class.h\""]
    
    I["CoreFoundation -> Foundation"] --> J["Special mapping for NS* classes"]
    J --> G
```

The framework detection handles special cases like mapping CoreFoundation classes that start with "NS" to the Foundation framework:

```mermaid
graph LR
    A["CoreFoundation NSString"] --> B["Foundation Mapping"]
    B --> C["#import <Foundation/NSString.h>"]
    
    D["Unknown Framework MyClass"] --> E["Local Import"]
    E --> F["#import \"MyClass.h\""]
```

Sources: [Source/CDMultiFileVisitor.m:358-366](), [Source/CDMultiFileVisitor.m:205-232]()

## File Generation Workflow

Each class, category, and protocol follows a structured generation process with proper dependency resolution.

### Class File Generation

```mermaid
sequenceDiagram
    participant V as "CDMultiFileVisitor"
    participant RS as "resultString"
    participant FS as "File System"
    
    V->>V: willVisitClass()
    V->>RS: Clear and add header
    V->>V: Import superclass header
    V->>V: Mark reference location
    V->>V: Visit class content (properties, methods)
    V->>V: didVisitClass()
    V->>V: Remove self-references
    V->>V: Generate reference string
    V->>RS: Insert references at marked location
    V->>FS: Write "ClassName.h"
```

### Category File Generation

Categories follow a similar pattern but use a different naming convention:

```mermaid
graph LR
    A["Category: NSString (MyAdditions)"] --> B["Import: NSString.h"]
    B --> C["Generate: NSString-MyAdditions.h"]
    
    D["Protocol References"] --> E["@protocol declarations"]
    E --> C
    
    F["Class References"] --> G["@class declarations"] 
    G --> C
```

Sources: [Source/CDMultiFileVisitor.m:82-120](), [Source/CDMultiFileVisitor.m:122-158]()

## Reference String Generation

The system generates a consolidated reference section for each header file containing all necessary imports and forward declarations.

### Reference String Structure

```mermaid
graph TD
    A["Reference String Generation"] --> B["Protocol Imports"]
    B --> C["#import \"ProtocolName-Protocol.h\""]
    
    A --> D["Class Forward Declarations"]  
    D --> E["@class Class1, Class2, Class3;"]
    
    A --> F["Protocol Forward Declarations"]
    F --> G["@protocol Protocol1, Protocol2;"]
    
    H["Sorted Arrays"] --> B
    H --> D
    H --> F
    
    I["Insert at referenceLocation"] --> J["Final Header File"]
    C --> I
    E --> I
    G --> I
```

The reference string follows this format:
1. Protocol imports (full definitions needed)
2. Class forward declarations (alphabetically sorted)
3. Protocol forward declarations (alphabetically sorted)

Sources: [Source/CDMultiFileVisitor.m:322-354](), [Source/CDMultiFileVisitor.m:251-264]()

## Structure Header Generation

A special `CDStructures.h` file is generated containing all structure and union definitions used throughout the codebase.

### Structure Header Components

```mermaid
graph TB
    A["generateStructureHeader()"] --> B["Clear result string"]
    B --> C["Add standard header"]
    C --> D["Mark reference location"]
    D --> E["CDTypeController appendStructuresToString()"]
    E --> F["Generate reference string"]
    F --> G["Insert references"]
    G --> H["Write CDStructures.h"]
    
    I["Structure Categories"] --> J["Function Pointers"]
    I --> K["Block Types"]
    I --> L["Named Structures"] 
    I --> M["Typedef'd Structures"]
    I --> N["Named Unions"]
    I --> O["Typedef'd Unions"]
    
    J --> E
    K --> E
    L --> E
    M --> E
    N --> E
    O --> E
```

The structure header includes:
- Unknown function pointer type definitions
- Unknown block type definitions  
- Named structures with `#pragma mark` sections
- Typedef'd structures and unions
- Proper reference tracking for dependencies

Sources: [Source/CDMultiFileVisitor.m:368-387](), [Source/CDTypeController.m:144-167]()

## Output Directory Management

```mermaid
graph LR
    A["Output Path Configuration"] --> B{Directory Exists?}
    B -->|No| C["Create Directory Tree"]
    B -->|Yes| D{Is Directory?}
    D -->|No| E["Error: File Exists"]
    D -->|Yes| F["Use Existing Directory"]
    C --> F
    F --> G["Generate Files"]
    
    H["File Naming"] --> I["ClassName.h"]
    H --> J["ClassName-CategoryName.h"]
    H --> K["ProtocolName-Protocol.h"] 
    H --> L["CDStructures.h"]
```

The system handles directory creation and validates the output path before generating files, ensuring proper error handling for existing files or permission issues.

Sources: [Source/CDMultiFileVisitor.m:296-315]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class-dump.m](class-dump.m)

</details>



This document covers the main command line interface implementation for the class-dump utility, including argument parsing, option handling, and execution flow. The CLI serves as the primary entry point for users to interact with the class-dump functionality.

For information about the output generation system that the CLI controls, see [Output Generation](#7). For details about the utility applications that provide alternative interfaces, see [Utility Applications](#9).

## Overview

The command line interface is implemented in [class-dump.m:61-336]() and provides a comprehensive set of options for controlling how Mach-O files are processed and how Objective-C metadata is extracted and formatted. The CLI uses standard Unix conventions with both short and long option formats, implemented using the `getopt_long` function.

## Command Line Argument Processing

The CLI follows a standard pattern of argument parsing followed by file processing and output generation. The main execution flow coordinates between option processing, file loading, and visitor-based output generation.

### Main Execution Flow

```mermaid
flowchart TD
    A["main()"] --> B["Parse command line options"]
    B --> C{"Check for errors?"}
    C -->|Yes| D["print_usage()"]
    D --> E["exit(2)"]
    
    C -->|No| F{"Version requested?"}
    F -->|Yes| G["Print version"]
    G --> H["exit(0)"]
    
    F -->|No| I{"List arches requested?"}
    I -->|Yes| J["CDFile.fileWithContentsOfFile"]
    J --> K["Print architecture names"]
    K --> L["exit(0)"]
    
    I -->|No| M["Create CDClassDump instance"]
    M --> N["Configure with parsed options"]
    N --> O["CDFile.fileWithContentsOfFile"]
    O --> P["classDump.loadFile"]
    P --> Q["classDump.processObjectiveCData"]
    Q --> R["classDump.registerTypes"]
    R --> S{"Output mode?"}
    
    S -->|Method search| T["CDFindMethodVisitor"]
    S -->|Multiple headers| U["CDMultiFileVisitor"]
    S -->|Standard output| V["CDClassDumpVisitor"]
    
    T --> W["classDump.recursivelyVisit"]
    U --> W
    V --> W
    W --> X["exit(0)"]
```

Sources: [class-dump.m:61-336]()

### Option Parsing Structure

The CLI uses a two-tiered approach with both short single-character options and long descriptive options. Custom option constants are defined for options that don't have short equivalents.

```mermaid
graph LR
    A["getopt_long()"] --> B["Short options<br/>-a, -A, -C, etc."]
    A --> C["Long options<br/>--arch, --list-arches, etc."]
    A --> D["Custom constants<br/>CD_OPT_ARCH, CD_OPT_SDK_IOS"]
    
    B --> E["Switch statement<br/>case processing"]
    C --> E
    D --> E
    
    E --> F["CDClassDump configuration"]
    E --> G["Local variables<br/>searchString, outputPath"]
    E --> H["Boolean flags<br/>shouldGenerateSeparateHeaders"]
```

Sources: [class-dump.m:53-96](), [class-dump.m:105-236]()

## Available Options

The command line interface provides extensive configuration options organized into several categories:

### Display and Formatting Options

| Short | Long | Description | CDClassDump Property |
|-------|------|-------------|---------------------|
| `-a` | `--show-ivar-offsets` | Show instance variable offsets | `shouldShowIvarOffsets` |
| `-A` | `--show-imp-addr` | Show implementation addresses | `shouldShowMethodAddresses` |
| `-t` | `--suppress-header` | Suppress header in output | `shouldShowHeader = NO` |
| `-s` | `--sort` | Sort classes and categories by name | `shouldSortClasses` |
| `-S` | `--sort-methods` | Sort methods by name | `shouldSortMethods` |
| `-I` | `--sort-by-inheritance` | Sort by inheritance hierarchy | `shouldSortClassesByInheritance` |

### Filtering and Search Options

| Short | Long | Description | Implementation |
|-------|------|-------------|----------------|
| `-C` | `--match` | Filter classes by regular expression | `regularExpression` property |
| `-f` | `--find` | Find string in method names | `CDFindMethodVisitor` |
| | `--hide` | Hide specific sections (structures, protocols, all) | `hiddenSections` set |

### Architecture and File Options

| Short | Long | Description | Processing |
|-------|------|-------------|-----------|
| | `--arch` | Choose specific architecture | `targetArch` selection |
| | `--list-arches` | List available architectures | Architecture enumeration |
| `-r` | `--recursive` | Recursively expand frameworks | `shouldProcessRecursively` |

### Output Generation Options

| Short | Long | Description | Visitor Class |
|-------|------|-------------|---------------|
| `-H` | `--generate-multiple-files` | Generate separate header files | `CDMultiFileVisitor` |
| `-o` | `--output-dir` | Specify output directory | Used with `-H` option |

### SDK and Environment Options

| Short | Long | Description | Configuration |
|-------|------|-------------|---------------|
| | `--sdk-ios` | Specify iOS SDK version | Constructs iOS SDK path |
| | `--sdk-mac` | Specify macOS SDK version | Constructs macOS SDK path |
| | `--sdk-root` | Specify full SDK root path | Direct SDK path setting |

Sources: [class-dump.m:23-51](), [class-dump.m:76-96]()

## Configuration Mapping

The CLI options directly configure the `CDClassDump` instance and control the selection of output visitors. This design separates presentation concerns from the core processing logic.

```mermaid
graph TD
    A["Command Line Options"] --> B["CDClassDump Configuration"]
    A --> C["Output Visitor Selection"]
    A --> D["Local Processing Variables"]
    
    B --> E["shouldShowIvarOffsets"]
    B --> F["shouldShowMethodAddresses"]
    B --> G["shouldSortClasses"]
    B --> H["shouldSortMethods"]
    B --> I["regularExpression"]
    B --> J["sdkRoot"]
    
    C --> K["CDFindMethodVisitor<br/>for method search"]
    C --> L["CDMultiFileVisitor<br/>for header generation"]
    C --> M["CDClassDumpVisitor<br/>for standard output"]
    
    D --> N["searchString"]
    D --> O["outputPath"]
    D --> P["targetArch"]
    D --> Q["hiddenSections"]
```

Sources: [class-dump.m:103-236](), [class-dump.m:313-330]()

## SDK Path Resolution

The CLI provides convenience options for specifying SDK paths for iOS and macOS development. The system attempts to locate SDKs in standard Xcode installation locations.

```mermaid
flowchart TD
    A["--sdk-ios <version>"] --> B{"Xcode.app exists?"}
    A2["--sdk-mac <version>"] --> B
    
    B -->|Yes| C["Applications/Xcode.app path"]
    B -->|No| D{"Developer directory exists?"}
    D -->|Yes| E["Developer/Platforms path"]
    D -->|No| F["No SDK path set"]
    
    C --> G["Set classDump.sdkRoot"]
    E --> G
    
    A3["--sdk-root <path>"] --> H["Direct path assignment"]
    H --> G
```

Sources: [class-dump.m:127-161]()

## Error Handling and Validation

The CLI implements comprehensive error handling for various failure scenarios including invalid arguments, missing files, and processing errors.

### Input Validation

| Error Condition | Detection | Response |
|----------------|-----------|----------|
| Unknown architecture | `CDArchFromName()` returns invalid | Print error, set error flag |
| Invalid regex pattern | `NSRegularExpression` creation fails | Print localized error |
| Missing input file | No arguments provided | Print usage, exit |
| Unreadable file | File permissions check | Descriptive error message |
| Invalid Mach-O file | `CDFile.fileWithContentsOfFile` returns nil | Format-specific error |

### File Processing Errors

```mermaid
flowchart TD
    A["File path validation"] --> B{"File exists?"}
    B -->|No| C["File does not exist error"]
    B -->|Yes| D{"File readable?"}
    D -->|No| E["Permission error"]
    D -->|Yes| F["CDFile.fileWithContentsOfFile"]
    F --> G{"Valid Mach-O?"}
    G -->|No| H["Invalid format error"]
    G -->|Yes| I["classDump.loadFile"]
    I --> J{"Load successful?"}
    J -->|No| K["Print localized error"]
    J -->|Yes| L["Continue processing"]
    
    C --> M["exit(1)"]
    E --> M
    H --> M
    K --> M
```

Sources: [class-dump.m:269-290](), [class-dump.m:305-309]()

## Output Mode Selection

The CLI selects different visitor implementations based on the combination of options provided. This design allows the same core processing logic to produce different output formats.

### Visitor Selection Logic

```mermaid
flowchart TD
    A["Option processing complete"] --> B{"searchString set?"}
    B -->|Yes| C["CDFindMethodVisitor"]
    C --> D["Search for methods matching string"]
    
    B -->|No| E{"shouldGenerateSeparateHeaders?"}
    E -->|Yes| F["CDMultiFileVisitor"]
    F --> G["Generate separate .h files"]
    
    E -->|No| H["CDClassDumpVisitor"]
    H --> I["Standard consolidated output"]
    
    D --> J["classDump.recursivelyVisit"]
    G --> J
    I --> J
```

Sources: [class-dump.m:313-330]()

The visitor pattern implementation allows each output mode to handle the same processed Objective-C data differently, providing flexibility in output formatting while maintaining consistent core processing. For detailed information about visitor implementations, see [Output Generation](#7).

---

# Page: Utility Applications

# Utility Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSegment.m](Source/CDLCSegment.m)
- [Source/CDOCInstanceVariable.h](Source/CDOCInstanceVariable.h)
- [Source/CDOCInstanceVariable.m](Source/CDOCInstanceVariable.m)
- [Source/CDSection.m](Source/CDSection.m)
- [deprotect.m](deprotect.m)
- [formatType.m](formatType.m)

</details>



This document covers the additional utility applications provided with class-dump beyond the main command-line interface. These utilities leverage the core MachObjC library to provide specialized functionality for Mach-O file processing and Objective-C type manipulation.

For information about the main class-dump application, see [Command Line Interface](#8). For details about the core file processing system these utilities use, see [File Processing Pipeline](#4).

## Overview

The class-dump project includes two standalone utility applications that complement the main class-dump functionality:

| Utility | Purpose | Primary Use Case |
|---------|---------|------------------|
| `deprotect` | Remove encryption from protected Mach-O segments | Decrypt binaries for analysis |
| `formatType` | Format and validate Objective-C type strings | Debug type parsing and formatting |

Both utilities are built as separate executables that link against the MachObjC static library, reusing the same core components as the main class-dump application.

## Utility Architecture

```mermaid
flowchart TD
    subgraph "Utility Applications"
        A["deprotect executable"]
        B["formatType executable"]
    end
    
    subgraph "MachObjC Library"
        C["CDFile Factory"]
        D["CDMachOFile"]
        E["CDFatFile"] 
        F["CDLCSegment"]
        G["CDTypeFormatter"]
        H["CDBalanceFormatter"]
        I["CDOCInstanceVariable"]
    end
    
    subgraph "Core Services"
        J["Architecture Selection"]
        K["Segment Decryption"]
        L["Type Parsing"]
        M["Format Output"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> J
    A --> K
    
    B --> G
    B --> H
    B --> I
    B --> L
    B --> M
    
    C --> D
    C --> E
    D --> F
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
```

**Sources:** [deprotect.m:1-164](), [formatType.m:1-152]()

## Deprotect Utility Architecture

The `deprotect` utility removes encryption from protected Mach-O segments, enabling analysis of previously encrypted binaries.

### Deprotect Workflow

```mermaid
flowchart TD
    A["Command Line Input"] --> B["Parse Arguments"]
    B --> C{"Architecture Specified?"}
    C -->|No| D["Use Local Architecture"]
    C -->|Yes| E["Validate Architecture"]
    D --> F["Load Input File"]
    E --> F
    F --> G["CDFile Factory"]
    G --> H{"File Type?"}
    H -->|Single| I["CDMachOFile"]
    H -->|Universal| J["CDFatFile"]
    J --> K["Select Architecture"]
    K --> I
    I --> L["Process Load Commands"]
    L --> M["Find CDLCSegment Commands"]
    M --> N{"Segment Protected?"}
    N -->|No| O["Skip Segment"]
    N -->|Yes| P["Decrypt Segment Data"]
    P --> Q["Clear Protection Flags"]
    Q --> R["Update File Data"]
    O --> S["Next Segment"]
    R --> S
    S --> T{"More Segments?"}
    T -->|Yes| M
    T -->|No| U["Write Output File"]
```

**Sources:** [deprotect.m:80-164](), [deprotect.m:33-78]()

### Segment Decryption Process

The core decryption logic in `saveDeprotectedFileToPath` handles multiple encryption types:

```mermaid
flowchart TD
    A["Protected Segment"] --> B["Get Decrypted Data"]
    B --> C["CDLCSegment.decryptedData"]
    C --> D{"Encryption Type?"}
    D -->|None| E["Copy Original Data"]
    D -->|AES| F["AES Decryption"]
    D -->|Blowfish| G["Blowfish Decryption"]
    E --> H["Replace Segment Data"]
    F --> H
    G --> H
    H --> I["Clear SG_PROTECTED_VERSION_1 Flag"]
    I --> J["Update Mach-O Header"]
```

The utility supports architecture selection and handles both single-architecture and universal binary files. Protection flag removal is performed by clearing the `SG_PROTECTED_VERSION_1` bit in the segment flags field.

**Sources:** [deprotect.m:33-78](), [Source/CDLCSegment.m:250-356]()

## FormatType Utility Architecture

The `formatType` utility processes Objective-C type strings and formats them according to different output modes.

### FormatType Operation Modes

```mermaid
flowchart TD
    A["Input File"] --> B["Parse Command Line"]
    B --> C{"Format Mode?"}
    C -->|Default| D["CDFormat_Ivar"]
    C -->|"-m"| E["CDFormat_Method"]
    C -->|"-b"| F["CDFormat_Balance"]
    
    D --> G["CDTypeFormatter with Expansion"]
    E --> H["CDTypeFormatter without Expansion"]
    F --> I["CDBalanceFormatter"]
    
    G --> J["Process as Instance Variable"]
    H --> K["Process as Method Signature"]
    I --> L["Process as Balanced Expression"]
    
    J --> M["Format Variable Declaration"]
    K --> N["Format Method Declaration"]
    L --> O["Format Balanced Brackets"]
    
    M --> P["Output Result"]
    N --> P
    O --> P
```

**Sources:** [formatType.m:30-34](), [formatType.m:87-91](), [formatType.m:123-138]()

### Type Processing Pipeline

The formatType utility reads input files line by line, expecting pairs of lines containing name and type information:

```mermaid
flowchart LR
    A["Input Lines"] --> B{"Line Type?"}
    B -->|Comment/Empty| C["Echo to Output"]
    B -->|Name| D["Store Name"]
    B -->|Type| E["Store Type"]
    
    D --> F["Wait for Type"]
    E --> G["Create Processing Object"]
    
    G --> H{"Format Mode?"}
    H -->|Ivar| I["CDOCInstanceVariable"]
    H -->|Method| J["CDTypeFormatter.formatMethodName"]
    H -->|Balance| K["CDBalanceFormatter"]
    
    I --> L["CDTypeFormatter.formatVariable"]
    J --> M["Format Method"]
    K --> N["Format Balance"]
    
    L --> O["Output Formatted Result"]
    M --> O
    N --> O
    
    C --> P["Continue Processing"]
    O --> P
```

The utility creates different formatter objects based on the selected mode:
- **Ivar mode**: Uses `CDOCInstanceVariable` with type expansion enabled
- **Method mode**: Uses `CDTypeFormatter` with expansion disabled  
- **Balance mode**: Uses `CDBalanceFormatter` for bracket balancing

**Sources:** [formatType.m:110-147](), [formatType.m:39-47](), [Source/CDOCInstanceVariable.m:31-44]()

## Integration with Core System

Both utilities leverage the same core infrastructure as the main class-dump application:

| Component | deprotect Usage | formatType Usage |
|-----------|-----------------|------------------|
| `CDFile` | File loading and architecture detection | Not used |
| `CDMachOFile` | Mach-O parsing and segment access | Not used |
| `CDLCSegment` | Segment decryption and flag manipulation | Not used |
| `CDTypeFormatter` | Not used | Type string formatting |
| `CDOCInstanceVariable` | Not used | Instance variable creation |

The utilities demonstrate the modularity of the class-dump architecture, where the core parsing and processing components can be reused for different specialized tasks beyond the main class dumping functionality.

**Sources:** [deprotect.m:14-18](), [formatType.m:12-15]()

---

# Page: Deprotect Utility

# Deprotect Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSegment.m](Source/CDLCSegment.m)
- [Source/CDSection.m](Source/CDSection.m)
- [deprotect.m](deprotect.m)

</details>



The deprotect utility is a command-line tool that removes segment protection from Mach-O files. It identifies segments marked with the `SG_PROTECTED_VERSION_1` flag, decrypts their content, and generates an unprotected version of the file. This utility is particularly useful for analyzing applications that have encrypted segments, as it creates a version that can be properly examined by class-dump and other analysis tools.

For information about the main class-dump analysis functionality, see [Command Line Interface](#8). For details about other utility tools, see [FormatType Utility](#9.2).

## Command Line Interface

The deprotect utility provides a simple command-line interface for processing Mach-O files:

```bash
deprotect [options] <input file> <output file>
```

### Supported Options

| Option | Description |
|--------|-------------|
| `--arch <arch>` | Select specific architecture from universal binary (ppc, ppc64, i386, x86_64, armv6, armv7, armv7s, arm64) |

The tool accepts both single-architecture Mach-O files and universal (fat) binaries. When processing universal binaries, if no architecture is specified, it automatically selects the best match for the local architecture.

Sources: [deprotect.m:20-31](), [deprotect.m:92-113]()

## Overall Processing Flow

```mermaid
flowchart TD
    A["Input: Mach-O File"] --> B["CDFile.fileWithContentsOfFile"]
    B --> C{"File Type?"}
    
    C -->|"CDMachOFile"| D["Single Architecture"]
    C -->|"CDFatFile"| E["Universal Binary"]
    E --> F["Select Target Architecture"]
    F --> G["Extract CDMachOFile"]
    G --> D
    
    D --> H["saveDeprotectedFileToPath"]
    H --> I["Scan Load Commands"]
    I --> J{"CDLCSegment?"}
    J -->|"Yes"| K["Check segment.isProtected"]
    J -->|"No"| L["Skip Command"]
    L --> I
    
    K --> M{"Protected?"}
    M -->|"Yes"| N["Process Protected Segment"]
    M -->|"No"| O["Skip Segment"]
    O --> I
    N --> P["segment.decryptedData"]
    P --> Q["Replace Encrypted Data"]
    Q --> R["Clear SG_PROTECTED_VERSION_1 Flag"]
    R --> I
    
    I --> S{"More Commands?"}
    S -->|"Yes"| J
    S -->|"No"| T{"Has Protected Segments?"}
    T -->|"Yes"| U["Write Output File"]
    T -->|"No"| V["Error: No Protection Found"]
    
    U --> W["Success"]
    V --> X["Exit with Error"]
```

Sources: [deprotect.m:123-164](), [deprotect.m:33-78]()

## Protection Detection and Removal

The core protection removal logic operates on individual segments within the Mach-O file:

### Segment Protection Detection

The `CDLCSegment` class provides methods to detect and handle protected segments:

```mermaid
flowchart TD
    A["CDLCSegment"] --> B["isProtected()"]
    B --> C{"flags & SG_PROTECTED_VERSION_1"}
    C -->|"True"| D["Protected Segment"]
    C -->|"False"| E["Unprotected Segment"]
    
    D --> F["encryptionType()"]
    F --> G{"filesize > 3*PAGE_SIZE?"}
    G -->|"Yes"| H["Read Magic at Offset 3*PAGE_SIZE"]
    G -->|"No"| I["Return CDSegmentEncryptionType_AES"]
    
    H --> J{"Magic Value?"}
    J -->|"CDSegmentProtectedMagic_None"| K["CDSegmentEncryptionType_None"]
    J -->|"CDSegmentProtectedMagic_AES"| L["CDSegmentEncryptionType_AES"]
    J -->|"CDSegmentProtectedMagic_Blowfish"| M["CDSegmentEncryptionType_Blowfish"]
    J -->|"Other"| N["CDSegmentEncryptionType_Unknown"]
```

Sources: [Source/CDLCSegment.m:133-161]()

### Decryption Process

The deprotect utility handles different encryption schemes used across macOS versions:

| Encryption Type | macOS Version | Magic Value | Decryption Method |
|-----------------|---------------|-------------|-------------------|
| None | N/A | `CDSegmentProtectedMagic_None` | Direct copy |
| AES | 10.5 | `CDSegmentProtectedMagic_AES` | Dual AES-256 cryptors |
| Blowfish | 10.6+ | `CDSegmentProtectedMagic_Blowfish` | 64-byte key Blowfish |

```mermaid
stateDiagram-v2
    [*] --> CheckProtection
    CheckProtection --> Unprotected: flags & SG_PROTECTED_VERSION_1 == 0
    CheckProtection --> Protected: flags & SG_PROTECTED_VERSION_1 != 0
    
    Unprotected --> [*]: Return nil
    
    Protected --> DetermineEncryption
    DetermineEncryption --> CopyPlaintext: filesize <= 3*PAGE_SIZE
    DetermineEncryption --> ReadMagic: filesize > 3*PAGE_SIZE
    
    ReadMagic --> DecryptNone: magic == CDSegmentProtectedMagic_None
    ReadMagic --> DecryptAES: magic == CDSegmentProtectedMagic_AES  
    ReadMagic --> DecryptBlowfish: magic == CDSegmentProtectedMagic_Blowfish
    ReadMagic --> Error: Unknown magic
    
    CopyPlaintext --> CopyFirstThreePages
    DecryptNone --> CopyFirstThreePages
    DecryptAES --> CopyFirstThreePages
    DecryptBlowfish --> CopyFirstThreePages
    
    CopyFirstThreePages --> ProcessRemaining
    ProcessRemaining --> [*]: Return decrypted data
    
    Error --> [*]: Exit with error
```

Sources: [Source/CDLCSegment.m:250-356](), [Source/CDLCSegment.m:266-311]()

### Flag Modification Process

After decryption, the utility modifies the segment flags to remove protection:

```mermaid
flowchart TD
    A["Protected Segment Found"] --> B["Get Decrypted Data"]
    B --> C["Calculate Flag Offset"]
    C --> D{"64-bit ABI?"}
    D -->|"Yes"| E["offset + offsetof(segment_command_64, flags)"]
    D -->|"No"| F["offset + offsetof(segment_command, flags)"]
    
    E --> G["Read Current Flags"]
    F --> G
    G --> H["Verify Flags Match Segment"]
    H --> I["flags &= ~SG_PROTECTED_VERSION_1"]
    I --> J{"Big Endian?"}
    J -->|"Yes"| K["OSWriteBigInt32"]
    J -->|"No"| L["OSWriteLittleInt32"]
    
    K --> M["Update Mutable Data"]
    L --> M
    M --> N["Continue Processing"]
```

Sources: [deprotect.m:44-68]()

## Architecture Handling

The deprotect utility supports both single-architecture and universal binary files:

### Universal Binary Processing

```mermaid
flowchart TD
    A["CDFatFile Detected"] --> B{"Architecture Specified?"}
    B -->|"No"| C["file.bestMatchForLocalArch"]
    B -->|"Yes"| D["Use Specified Architecture"]
    
    C --> E["Get Local Architecture"]
    D --> F["CDArchFromName"]
    E --> G["fatFile.machOFileWithArch"]
    F --> H{"Valid Architecture?"}
    H -->|"No"| I["Error: Unknown arch"]
    H -->|"Yes"| G
    
    G --> J{"Architecture Found?"}
    J -->|"No"| K["Error: Arch not in file"]
    J -->|"Yes"| L["Extract CDMachOFile"]
    
    I --> M["Exit with Error"]
    K --> M
    L --> N["Process Single Architecture"]
```

Sources: [deprotect.m:133-153]()

## Error Handling

The deprotect utility implements comprehensive error handling for various failure scenarios:

| Error Condition | Exit Code | Description |
|-----------------|-----------|-------------|
| Invalid arguments | `EX_USAGE` | Wrong number of arguments or invalid options |
| Invalid input file | `EX_DATAERR` | File is not Mach-O or fat archive |
| Architecture not found | `EX_DATAERR` | Specified architecture not in universal binary |
| No protection found | `EX_DATAERR` | Input file has no protected segments |
| Internal errors | `EX_SOFTWARE` | Unexpected state or validation failures |

### Validation Logic

The utility performs several validation checks during processing:

```mermaid
flowchart TD
    A["Validation Checks"] --> B["Input File Exists"]
    B --> C["File is Mach-O or Fat"]
    C --> D["Architecture Available"]
    D --> E["Segments Are Protected"]
    E --> F["Decryption Successful"]
    F --> G["Flag Verification"]
    
    B -->|"Fail"| H["EX_DATAERR"]
    C -->|"Fail"| H
    D -->|"Fail"| H
    E -->|"Fail"| H
    F -->|"Fail"| I["EX_SOFTWARE"]
    G -->|"Fail"| I
```

Sources: [deprotect.m:118-164](), [deprotect.m:56-61]()

## Dependencies and Integration

The deprotect utility leverages several core class-dump components:

- `CDFile` - Base file handling and architecture detection
- `CDMachOFile` - Single architecture Mach-O file processing  
- `CDFatFile` - Universal binary handling
- `CDLCSegment` - Segment processing and decryption
- `CDMachOFileDataCursor` - Binary data reading with endianness handling

Sources: [deprotect.m:14-18](), [deprotect.m:127-143]()

---

# Page: FormatType Utility

# FormatType Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDOCInstanceVariable.h](Source/CDOCInstanceVariable.h)
- [Source/CDOCInstanceVariable.m](Source/CDOCInstanceVariable.m)
- [formatType.m](formatType.m)

</details>



The `formatType` utility is a standalone command-line tool that processes and formats Objective-C type strings. It serves as a testing and development aid for the type formatting subsystem, allowing developers to experiment with type string parsing and formatting outside the context of full Mach-O file processing.

This document covers the `formatType` utility's functionality and implementation. For information about the core type system used by this utility, see [Type System](#6). For details about the main class-dump tool, see [Command Line Interface](#8).

## Overview

The `formatType` utility reads text files containing name and type string pairs, then applies different formatting strategies to demonstrate how the class-dump type system processes Objective-C type encodings. It supports three distinct formatting modes: instance variable formatting, method signature formatting, and balance checking.

**Utility Architecture**
```mermaid
flowchart TD
    A["Command Line Input"] --> B["Option Parsing"]
    B --> C{"Format Type Selection"}
    C -->|"-m"| D["CDFormat_Method"]
    C -->|"-b"| E["CDFormat_Balance"] 
    C -->|"default"| F["CDFormat_Ivar"]
    
    G["Input File Processing"] --> H["Line Parsing"]
    H --> I["Name/Type Pair Extraction"]
    
    D --> J["CDTypeFormatter (Method Mode)"]
    E --> K["CDBalanceFormatter"]
    F --> L["CDTypeFormatter (Ivar Mode)"]
    
    I --> M["CDOCInstanceVariable Creation"]
    M --> L
    I --> J
    I --> K
    
    J --> N["Formatted Output"]
    K --> N
    L --> N
```

Sources: [formatType.m:30-35](), [formatType.m:87-91]()

## Command Line Interface

The utility accepts the following command-line options:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-m` | `--method` | Format type strings as method signatures |
| `-b` | `--balance` | Apply balance formatting for bracket/parentheses checking |
| (default) | | Format type strings as instance variables (expanded) |

**Command Syntax**
```
formatType [options] <input_file> [input_file...]
```

The utility processes multiple input files sequentially, displaying separator lines between each file's output.

Sources: [formatType.m:17-28](), [formatType.m:49-53](), [formatType.m:65-80]()

## Input File Format

Input files must contain alternating lines of names and type strings, with optional comments:

```
// This is a comment line
variableName
@"NSString"
methodName
v24@0:8@16
// Another comment
propertyName
^{CGRect={CGPoint=dd}{CGSize=dd}}
```

**File Processing Rules:**
- Lines starting with `//` are treated as comments and passed through unchanged
- Empty lines are passed through unchanged  
- Non-comment lines alternate between name and type string
- Each name/type pair generates one formatted output

Sources: [formatType.m:106-147]()

## Processing Modes

### Instance Variable Mode (Default)

Creates `CDOCInstanceVariable` objects and formats them using an expanded type formatter configuration:

**Configuration:**
- `shouldExpand = YES` - Expands nested structures
- `shouldAutoExpand = YES` - Automatically expands anonymous structures
- `baseLevel = 0` - No indentation offset

```mermaid
graph LR
    A["Name + Type String"] --> B["CDOCInstanceVariable"]
    B --> C["CDTypeFormatter (Ivar)"]
    C --> D["Expanded Type Declaration"]
    
    E["CDTypeFormatter Config"] --> C
    E --> F["shouldExpand: YES"]
    E --> G["shouldAutoExpand: YES"] 
    E --> H["baseLevel: 0"]
```

Sources: [formatType.m:39-42](), [formatType.m:125-127]()

### Method Mode

Formats type strings as method signatures using a compact type formatter configuration:

**Configuration:**
- `shouldExpand = NO` - Does not expand structures inline
- `shouldAutoExpand = NO` - Preserves anonymous structure references
- `baseLevel = 0` - No indentation offset

Sources: [formatType.m:44-47](), [formatType.m:130-132]()

### Balance Mode

Uses `CDBalanceFormatter` to check and format bracket/parentheses balancing in type strings. This mode is primarily used for debugging malformed type encodings.

Sources: [formatType.m:134-137]()

## Internal Architecture

**Type Formatting Pipeline**
```mermaid
flowchart TD
    A["Input File"] --> B["Line-by-Line Processing"]
    B --> C{"Line Type Check"}
    C -->|"Comment/Empty"| D["Pass Through"]
    C -->|"Name"| E["Store Name"]
    C -->|"Type String"| F["Create Formatter Input"]
    
    E --> G["Name Storage"]
    F --> H{"Format Mode"}
    
    H -->|"Ivar"| I["CDOCInstanceVariable.initWithName:typeString:offset:"]
    I --> J["CDTypeFormatter.formatVariable:type:"]
    
    H -->|"Method"| K["CDTypeFormatter.formatMethodName:typeString:"]
    
    H -->|"Balance"| L["CDBalanceFormatter.initWithString:"]
    L --> M["CDBalanceFormatter.format"]
    
    J --> N["Formatted Output"]
    K --> N
    M --> N
    
    D --> O["Direct Output"]
    N --> P["Console Display"]
    O --> P
```

Sources: [formatType.m:110-147]()

The utility demonstrates the integration between several core class-dump components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `CDTypeFormatter` | Primary type string formatting | Two distinct configurations for ivar vs method display |
| `CDOCInstanceVariable` | Instance variable representation | Used as intermediary for ivar formatting |
| `CDBalanceFormatter` | Bracket/parentheses validation | Standalone formatter for debugging |

## Error Handling

The utility includes basic error handling for common failure scenarios:

- **File Reading Errors**: Reports `NSError` details when input files cannot be read
- **Type Formatting Errors**: Displays "Error formatting type." when formatter returns `nil`
- **Command Line Errors**: Shows usage information for invalid options

**Error Reporting Flow**
```mermaid
graph TD
    A["File Input"] --> B{"File Read Success?"}
    B -->|"No"| C["NSLog Error Details"]
    B -->|"Yes"| D["Type Processing"]
    
    D --> E{"Format Success?"}
    E -->|"No"| F["Display: Error formatting type."]
    E -->|"Yes"| G["Display Formatted Output"]
    
    H["Command Line"] --> I{"Valid Options?"}
    I -->|"No"| J["print_usage() + exit(2)"]
    I -->|"Yes"| A
```

Sources: [formatType.m:100-104](), [formatType.m:139-142](), [formatType.m:82-85]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tests/doTests.py](Tests/doTests.py)

</details>



This document covers the testing framework and development workflow for the class-dump project. The testing infrastructure provides comprehensive validation of class-dump functionality across different platforms, architectures, and binary types through automated comparison testing.

For information about the command-line interface and usage patterns, see [Command Line Interface](#8). For details about specific utility tools, see [Utility Applications](#9).

## Testing Framework Overview

The class-dump project uses a comprehensive Python-based testing framework that validates functionality by comparing output between different versions of the tool. The primary testing infrastructure is implemented in `Tests/doTests.py`, which provides automated testing across multiple platforms and architectures.

### Test Framework Architecture

```mermaid
graph TB
    doTests["doTests.py<br/>Main Test Controller"]
    
    subgraph "Platform Detection"
        xcodebuild["xcodebuild<br/>SDK Detection"]
        sdkPaths["SDK Path Resolution"]
        developerRoot["Developer Root Discovery"]
    end
    
    subgraph "Test Data Sources"
        macFrameworks["mac_frameworks()<br/>System & Xcode Frameworks"]
        macApps["mac_apps()<br/>Applications"]
        macBundles["mac_bundles()<br/>Bundles & Plugins"]
        iosFrameworks["build_ios_paths()<br/>iOS SDK Frameworks"]
    end
    
    subgraph "Binary Analysis"
        archDetection["--list-arches<br/>Architecture Detection"]
        binaryTypes["Framework/App/Bundle<br/>Classification"]
    end
    
    subgraph "Test Execution"
        oldCD["OLD_CD<br/>Reference Version"]
        newCD["NEW_CD<br/>Version Under Test"]
        testOutput["Test Output Generation"]
    end
    
    subgraph "Result Comparison"
        testDirOld["TESTDIR_OLD<br/>/tmp/cdt/old"]
        testDirNew["TESTDIR_NEW<br/>/tmp/cdt/new"]
        diffTool["ksdiff<br/>Visual Comparison"]
    end
    
    doTests --> xcodebuild
    doTests --> macFrameworks
    doTests --> macApps
    doTests --> macBundles
    doTests --> iosFrameworks
    
    macFrameworks --> archDetection
    macApps --> archDetection
    macBundles --> archDetection
    iosFrameworks --> archDetection
    
    archDetection --> oldCD
    archDetection --> newCD
    
    oldCD --> testDirOld
    newCD --> testDirNew
    
    testDirOld --> diffTool
    testDirNew --> diffTool
```

Sources: [Tests/doTests.py:1-292]()

### Test Configuration Constants

The testing framework uses several key configuration constants that define the test environment:

| Constant | Purpose | Default Value |
|----------|---------|---------------|
| `TESTDIR` | Base test directory | `/tmp/cdt` |
| `TESTDIR_OLD` | Reference output directory | `/tmp/cdt/old` |
| `TESTDIR_NEW` | New version output directory | `/tmp/cdt/new` |
| `OLD_CD` | Reference class-dump binary | `~/Unix/bin/class-dump-3.5` |
| `NEW_CD` | Development class-dump binary | `/Local/nygard/Debug/class-dump` |
| `ARCH_CD` | Architecture detection binary | `/Local/nygard/Debug/class-dump` |

Sources: [Tests/doTests.py:45-58]()

## Test Data Source Discovery

The testing framework automatically discovers test targets from system locations, providing comprehensive coverage of real-world binaries.

### Platform-Specific Path Discovery

```mermaid
flowchart TD
    platformCheck{Platform Type}
    
    platformCheck -->|macOS| macPaths["Mac Path Discovery"]
    platformCheck -->|iOS| iosPaths["iOS Path Discovery"]
    
    macPaths --> macFrameworkPaths["mac_frameworks()<br/>System & Xcode Frameworks"]
    macPaths --> macAppPaths["mac_apps()<br/>Applications"]
    macPaths --> macBundlePaths["mac_bundles()<br/>Bundles & Plugins"]
    
    iosPaths --> iosFrameworkPaths["build_ios_paths()<br/>SDK Frameworks"]
    
    subgraph "Mac Framework Locations"
        sysFrameworks["/System/Library/Frameworks"]
        privFrameworks["/System/Library/PrivateFrameworks"]
        devFrameworks["developer_root/Library/Frameworks"]
        xcodeFrameworks["developer_root/../Frameworks"]
    end
    
    subgraph "Mac Application Locations"
        apps["/Applications"]
        utilities["/Applications/Utilities"]
        coreServices["/System/Library/CoreServices"]
        userApps["~/Applications"]
    end
    
    subgraph "iOS Framework Locations"
        iosSystemFrameworks["sdk_root/System/Library/Frameworks"]
        iosPrivateFrameworks["sdk_root/System/Library/PrivateFrameworks"]
    end
    
    macFrameworkPaths --> sysFrameworks
    macFrameworkPaths --> privFrameworks
    macFrameworkPaths --> devFrameworks
    macFrameworkPaths --> xcodeFrameworks
    
    macAppPaths --> apps
    macAppPaths --> utilities
    macAppPaths --> coreServices
    macAppPaths --> userApps
    
    iosFrameworkPaths --> iosSystemFrameworks
    iosFrameworkPaths --> iosPrivateFrameworks
```

Sources: [Tests/doTests.py:66-115]()

### Test Target Filtering

The framework applies filtering to exclude problematic binaries:

```python
apps = [app for app in apps if not os.path.basename(app).startswith("Hopper")]
```

This filtering removes applications that may cause issues during testing, such as reverse engineering tools that might interfere with the analysis process.

Sources: [Tests/doTests.py:196]()

## Architecture Detection and Testing

The testing framework handles multi-architecture binaries by detecting available architectures and testing each one separately.

### Architecture Detection Process

```mermaid
sequenceDiagram
    participant TF as "Test Framework"
    participant ARCH_CD as "class-dump --list-arches"
    participant Binary as "Target Binary"
    participant TestGen as "Test Generation"
    
    TF->>ARCH_CD: Execute with --list-arches
    ARCH_CD->>Binary: Analyze Mach-O headers
    Binary-->>ARCH_CD: Return architecture list
    ARCH_CD-->>TF: Architecture string (space-separated)
    
    Note over TF: Parse architecture list
    
    loop For each architecture
        TF->>TestGen: Generate test for architecture
        Note over TestGen: Create OLD_CD and NEW_CD test runs
        TestGen-->>TF: Test output files
    end
    
    Note over TF: Handle "none" case for non-Mach-O files
```

Sources: [Tests/doTests.py:217-250]()

The architecture detection uses the `--list-arches` option to determine which architectures are present in each binary:

```python
proc = Popen([ARCH_CD, "--list-arches", path], shell=False, stdout=PIPE)
arches = proc.stdout.readline().rstrip().split(" ")
```

For each detected architecture, the framework generates separate test runs with the `--arch` option to ensure architecture-specific functionality is validated.

Sources: [Tests/doTests.py:217-218]()

## Test Execution Workflow

The testing process follows a systematic approach to generate comparable output from both reference and development versions of class-dump.

### Test Command Generation

```mermaid
graph LR
    subgraph "Command Construction"
        baseCmd["Base Command"]
        archOpt["Architecture Option"]
        platformOpts["Platform Options"]
        finalCmd["Final Command"]
    end
    
    subgraph "Output File Naming"
        baseName["Binary Base Name"]
        extension["Binary Extension"]
        architecture["Architecture"]
        outputName["Output Filename"]
    end
    
    subgraph "Execution Context"
        oldVersion["OLD_CD Reference"]
        newVersion["NEW_CD Development"]
        outputDir["Output Directory"]
    end
    
    baseCmd --> archOpt
    archOpt --> platformOpts
    platformOpts --> finalCmd
    
    baseName --> outputName
    extension --> outputName
    architecture --> outputName
    
    finalCmd --> oldVersion
    finalCmd --> newVersion
    outputName --> outputDir
    
    oldVersion --> outputDir
    newVersion --> outputDir
```

Sources: [Tests/doTests.py:224-250]()

### Command Option Handling

The framework applies different options based on the testing platform:

| Platform | Reference Options | Development Options |
|----------|-------------------|-------------------|
| macOS | `[]` (empty) | `[]` (empty) |
| iOS | `[]` (empty) | `["--sdk-root", sdk_root]` |

For iOS testing, the SDK root path is automatically detected using `xcodebuild -version -sdk iphoneos Path` and passed to the development version to ensure proper symbol resolution.

Sources: [Tests/doTests.py:171-183]()

## Test Output Organization

The testing framework organizes output files in a structured manner that facilitates comparison and analysis.

### Output File Naming Convention

Test output files follow a consistent naming pattern:

- Single architecture: `{basename}-{extension}.txt`
- Multi-architecture: `{basename}-{architecture}-{extension}.txt`
- No architecture info: `{basename}-{extension}.txt`

This naming scheme allows for easy identification of test results and automated comparison between reference and development versions.

Sources: [Tests/doTests.py:227-248]()

### Directory Structure

```mermaid
graph TB
    testDir["TESTDIR<br/>/tmp/cdt"]
    
    testDir --> oldDir["TESTDIR_OLD<br/>/tmp/cdt/old"]
    testDir --> newDir["TESTDIR_NEW<br/>/tmp/cdt/new"]
    testDir --> new32Dir["TESTDIR_NEW_32<br/>/tmp/cdt/new32"]
    testDir --> new64Dir["TESTDIR_NEW_64<br/>/tmp/cdt/new64"]
    
    oldDir --> oldOutput["Reference Version Output<br/>basename-arch-ext.txt"]
    newDir --> newOutput["Development Version Output<br/>basename-arch-ext.txt"]
    new32Dir --> arch32Output["32-bit Architecture Links"]
    new64Dir --> arch64Output["64-bit Architecture Links"]
    
    oldOutput -.-> comparison["Automated Comparison"]
    newOutput -.-> comparison
```

Sources: [Tests/doTests.py:45-49](), [Tests/doTests.py:204-206]()

## Development Workflow Integration

The testing framework integrates with common development tools to provide seamless validation during development.

### Automated Comparison

After test execution, the framework automatically launches a visual diff tool to compare results:

```python
Popen("ksdiff %s %s" % (TESTDIR_OLD, TESTDIR_NEW), shell=True)
```

This integration with `ksdiff` (Kaleidoscope's command-line tool) provides immediate visual feedback on differences between reference and development versions.

Sources: [Tests/doTests.py:258]()

### SDK Integration

The framework provides seamless integration with Xcode's SDK system:

```python
# Show available SDKs
subprocess.call(shlex.split("xcodebuild -showsdks"))

# Get SDK path
sdk_root = subprocess.check_output(shlex.split("xcodebuild -version -sdk %s Path" % args.sdk))
```

This allows developers to easily test against different SDK versions and ensures compatibility across iOS and macOS platforms.

Sources: [Tests/doTests.py:145](), [Tests/doTests.py:151]()

## Command Line Interface

The testing framework provides several command-line options for different testing scenarios:

| Option | Purpose | Usage |
|--------|---------|-------|
| `--show-sdks` | List available SDKs | `./doTests.py --show-sdks` |
| `--sdk <version>` | Specify SDK version | `./doTests.py --sdk macosx10.15` |
| `--ios` | Test iOS targets | `./doTests.py --ios` |

The framework supports testing against specific SDKs and platforms, enabling targeted validation of changes that might affect specific environments.

Sources: [Tests/doTests.py:137-146]()

---

# Page: Symbol Table Processing

# Symbol Table Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSymbolTable.h](Source/CDLCSymbolTable.h)
- [Source/CDLCSymbolTable.m](Source/CDLCSymbolTable.m)
- [Source/CDSymbol.h](Source/CDSymbol.h)
- [Source/CDSymbol.m](Source/CDSymbol.m)

</details>



## Purpose and Scope

The Symbol Table Processing system extracts and manages symbol information from Mach-O binary files. This system parses the `LC_SYMTAB` load command to access symbol tables, creates structured representations of individual symbols, and provides specialized handling for Objective-C class symbols. The processed symbol data supports class resolution, external dependency analysis, and address-to-name mapping throughout the class-dump tool.

For information about load command processing in general, see [Load Commands and Segments](#4.1). For details on how symbol information integrates with Objective-C runtime processing, see [Objective-C Runtime Processing](#5).

## Symbol Table Architecture

The symbol table processing system consists of two primary components that work together to extract and represent symbol information from Mach-O files:

```mermaid
graph TB
    subgraph "Mach-O File Structure"
        A[MachOFile] --> B["LC_SYMTAB Load Command"]
        B --> C["Symbol Table Data"]
        B --> D["String Table Data"]
    end
    
    subgraph "Symbol Processing Classes"
        E["CDLCSymbolTable"] --> F["loadSymbols()"]
        F --> G["CDSymbol instances"]
        G --> H["classSymbols dictionary"]
        G --> I["externalClassSymbols dictionary"]
        G --> J["symbols array"]
    end
    
    subgraph "Symbol Categories"
        K["Local Class Symbols<br/>_OBJC_CLASS_$_ClassName"]
        L["External Class Symbols<br/>_OBJC_CLASS_$_ClassName"]
        M["Other Symbols<br/>Functions, Variables, etc."]
    end
    
    A --> E
    C --> F
    D --> F
    H --> K
    I --> L
    J --> M
    
    style E fill:#e1f5fe
    style G fill:#f3e5f5
```

Sources: [Source/CDLCSymbolTable.h:1-25](), [Source/CDLCSymbolTable.m:1-221](), [Source/CDSymbol.h:1-45]()

## Symbol Representation

The `CDSymbol` class provides a high-level interface to the low-level `nlist` and `nlist_64` structures from the Mach-O format. Each symbol encapsulates key information needed for analysis and resolution:

### Symbol Properties and Classification

```mermaid
graph TB
    subgraph "CDSymbol Core Data"
        A["nlist/nlist_64 structure"] --> B["name (NSString)"]
        A --> C["value (uint64_t)"]
        A --> D["type flags"]
        A --> E["section index"]
        A --> F["descriptor flags"]
    end
    
    subgraph "Derived Properties"
        B --> G["isExternal"]
        D --> H["isDefined"]
        D --> I["isAbsolute"]
        D --> J["isInSection"]
        E --> K["section (CDSection)"]
        F --> L["referenceType"]
    end
    
    subgraph "Section Classification"
        K --> M["isInTextSection"]
        K --> N["isInDataSection"]
        K --> O["isInBssSection"]
    end
    
    subgraph "Special Symbol Types"
        B --> P["classNameFromSymbolName"]
        P --> Q["Objective-C Class Detection"]
    end
    
    style A fill:#e8f5e8
    style Q fill:#fff3e0
```

Sources: [Source/CDSymbol.h:17-38](), [Source/CDSymbol.m:88-253]()

The symbol classification system supports multiple symbol types and provides convenient boolean properties for common checks:

| Property | Purpose | Implementation |
|----------|---------|----------------|
| `isDefined` | Symbol has a value in this binary | `self.type != N_UNDF` |
| `isExternal` | Symbol visible outside this binary | `(_nlist.n_type & N_EXT) == N_EXT` |
| `isInTextSection` | Symbol in executable code section | `__TEXT,__text` section check |
| `isInDataSection` | Symbol in initialized data section | `__DATA,__data` section check |
| `isCommon` | Common symbol (uninitialized global) | `!isDefined && isExternal && value != 0` |

Sources: [Source/CDSymbol.m:117-183]()

## Symbol Table Loading Process

The `CDLCSymbolTable` class manages the complete symbol table loading process, handling both 32-bit and 64-bit Mach-O files:

```mermaid
flowchart TD
    A["CDLCSymbolTable.loadSymbols()"] --> B["Find base address from RW segment"]
    B --> C["Allocate storage arrays"]
    C --> D{"Check ABI"}
    
    D -->|32-bit| E["Read nlist structures"]
    D -->|64-bit| F["Read nlist_64 structures"]
    
    E --> G["Extract symbol data"]
    F --> G
    
    G --> H["Lookup name in string table"]
    H --> I["Create CDSymbol instance"]
    I --> J["Add to symbols array"]
    J --> K{"Is Objective-C class symbol?"}
    
    K -->|Yes| L{"Has value?"}
    K -->|No| M["Continue to next symbol"]
    
    L -->|Yes| N["Add to classSymbols"]
    L -->|No| O["Add to externalClassSymbols"]
    
    N --> M
    O --> M
    M --> P{"More symbols?"}
    P -->|Yes| G
    P -->|No| Q["Store final arrays"]
```

Sources: [Source/CDLCSymbolTable.m:86-179]()

### Base Address Resolution

The system determines the base address for relocation calculations by finding the first read-write segment:

```objective-c
// Iterate through load commands to find first RW segment
for (CDLoadCommand *loadCommand in [self.machOFile loadCommands]) {
    if ([loadCommand isKindOfClass:[CDLCSegment class]]) {
        CDLCSegment *segment = (CDLCSegment *)loadCommand;
        if (([segment initprot] & CD_VM_PROT_RW) == CD_VM_PROT_RW) {
            _baseAddress = [segment vmaddr];
            _flags.didFindBaseAddress = YES;
            break;
        }
    }
}
```

Sources: [Source/CDLCSymbolTable.m:88-99]()

## Objective-C Class Symbol Processing

A key function of the symbol table system is identifying and categorizing Objective-C class symbols. The system recognizes class symbols by their naming convention and separates them into local and external categories:

### Class Symbol Detection

The `CDSymbol` class provides class name extraction from symbol names:

```mermaid
graph LR
    A["Symbol Name<br/>_OBJC_CLASS_$_NSString"] --> B["classNameFromSymbolName"]
    B --> C["Check for prefix<br/>_OBJC_CLASS_$_"]
    C -->|Found| D["Extract class name<br/>NSString"]
    C -->|Not found| E["Return nil"]
    
    style A fill:#e8f5e8
    style D fill:#fff3e0
```

Sources: [Source/CDSymbol.m:80-86](), [Source/CDSymbol.m:15]()

### Symbol Categorization

During symbol loading, class symbols are automatically categorized based on whether they have a defined value:

| Category | Condition | Storage | Purpose |
|----------|-----------|---------|---------|
| Local Classes | `symbol.value != 0` | `classSymbols` | Classes defined in this binary |
| External Classes | `symbol.value == 0` | `externalClassSymbols` | Classes from other binaries/frameworks |

The categorization logic in the loading process:

```objective-c
NSString *className = [CDSymbol classNameFromSymbolName:symbol.name];
if (className != nil) {
    if (symbol.value != 0)
        classSymbols[className] = symbol;
    else
        externalClassSymbols[className] = symbol;
}
```

Sources: [Source/CDLCSymbolTable.m:115-122]()

## Symbol Lookup and Resolution

The `CDLCSymbolTable` provides efficient lookup methods for accessing symbol information:

```mermaid
graph TB
    subgraph "Lookup Methods"
        A["symbolForClassName:"] --> B["classSymbols dictionary"]
        C["symbolForExternalClassName:"] --> D["externalClassSymbols dictionary"]
    end
    
    subgraph "Use Cases"
        E["Class Resolution"] --> A
        F["External Dependency Analysis"] --> C
        G["Address-to-Name Mapping"] --> H["symbols array iteration"]
    end
    
    B --> I["CDSymbol with address"]
    D --> J["CDSymbol for external reference"]
    H --> K["Symbol at specific address"]
    
    style B fill:#e1f5fe
    style D fill:#f3e5f5
```

Sources: [Source/CDLCSymbolTable.h:22-23](), [Source/CDLCSymbolTable.m:211-219]()

## Integration with Class-Dump Pipeline

The symbol table processing system integrates with the broader class-dump pipeline to support various analysis tasks:

```mermaid
graph TB
    subgraph "Input Processing"
        A["CDMachOFile"] --> B["CDLCSymbolTable"]
        B --> C["Symbol Loading"]
    end
    
    subgraph "Symbol Analysis"
        C --> D["Class Symbol Extraction"]
        C --> E["External Reference Analysis"]
        C --> F["Address Resolution"]
    end
    
    subgraph "Integration Points"
        D --> G["CDObjectiveCProcessor<br/>Class resolution"]
        E --> H["Dependency Analysis"]
        F --> I["Method Address Mapping"]
    end
    
    subgraph "Output Generation"
        G --> J["Class Header Generation"]
        H --> K["Import Statement Generation"]
        I --> L["Debug Information"]
    end
    
    style B fill:#e1f5fe
    style G fill:#fff3e0
```

Sources: [Source/CDLCSymbolTable.m:1-221](), [Source/CDSymbol.m:1-255]()

The symbol table system provides the foundation for resolving class names, understanding external dependencies, and mapping addresses to symbolic names throughout the class-dump analysis process. Its efficient categorization of Objective-C class symbols enables the higher-level processing systems to quickly locate and process class definitions and references.