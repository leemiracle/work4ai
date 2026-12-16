<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 2 Build System and Project Structure · fetched 2026-11-16 -->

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

