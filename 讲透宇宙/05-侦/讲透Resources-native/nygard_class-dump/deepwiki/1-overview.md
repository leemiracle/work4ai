<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 1 Overview · fetched 2026-11-16 -->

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

