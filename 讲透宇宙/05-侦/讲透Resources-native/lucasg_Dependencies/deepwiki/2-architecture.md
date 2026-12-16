<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/include/ApiSet.h](ClrPhlib/include/ApiSet.h)
- [ClrPhlib/include/ClrPhlib.h](ClrPhlib/include/ClrPhlib.h)
- [ClrPhlib/include/UnmanagedPh.h](ClrPhlib/include/UnmanagedPh.h)
- [ClrPhlib/src/managed/PE.cpp](ClrPhlib/src/managed/PE.cpp)
- [ClrPhlib/src/managed/PeExport.cpp](ClrPhlib/src/managed/PeExport.cpp)
- [ClrPhlib/src/managed/PeImport.cpp](ClrPhlib/src/managed/PeImport.cpp)
- [ClrPhlib/src/managed/Phlib.cpp](ClrPhlib/src/managed/Phlib.cpp)
- [ClrPhlib/src/unmanaged/UnmanagedPE.cpp](ClrPhlib/src/unmanaged/UnmanagedPE.cpp)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)

</details>



This document provides an overview of the Dependencies project architecture, a modern reimplementation of the classic Dependency Walker tool for analyzing PE (Portable Executable) file dependencies on Windows. For information about specific components like the PE Analysis Core, see [PE Analysis Core (DependenciesLib)](#2.3), and for details about the Native Bridge, see [Native Bridge (ClrPhlib)](#2.4).

## Overview

Dependencies is designed to analyze PE files (executables, DLLs) and display their dependency chains, imports, exports, and other metadata. The system uses several strategies to accurately resolve dependencies, including ApiSet resolution, Side-by-Side (SxS) manifest parsing, and Windows DLL search path rules.

## High-Level Architecture

The following diagram illustrates the major components of the Dependencies system and their relationships:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe\nCommand Line Tool"]
        GUI["DependenciesGui.exe\nWPF Application"]
    end
    
    subgraph "Core Libraries"
        DL["DependenciesLib\nDependency Analysis Core"]
        BC["BinaryCache\nPE File Caching"]
        FindPe["FindPe\nDLL Resolution"]
        SXS["SxsManifest\nManifest Parser"]
    end
    
    subgraph "Native Bridge"
        CP["ClrPhlib\nManaged C++ Bridge"]
        PE["PE Class\nPE File Analysis"]
        PhSym["PhSymbolProvider\nSymbol Demangling"]
    end
    
    CLI --> DL
    GUI --> DL
    
    DL --> BC
    DL --> FindPe
    DL --> SXS
    DL --> CP
    
    BC --> CP
    FindPe --> SXS
    
    CP --> PE
    CP --> PhSym
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs](), [Dependencies/Program.cs](), [DependenciesLib/BinaryCache.cs](), [ClrPhlib/include/ClrPhlib.h]()

## Key Component Descriptions

### User Interfaces

1. **Command-Line Interface (Dependencies.exe)**
   - Provides command-line options for analyzing PE files
   - Supports multiple output modes (standard output or JSON)
   - Can display imports, exports, ApiSets, SxS dependencies, etc.

2. **GUI Application (DependenciesGui.exe)**
   - WPF-based graphical interface with a tree view of dependencies
   - Multiple panes showing module information, imports, and exports
   - Support for tabbed windows to analyze multiple binaries simultaneously

### Core Libraries

1. **Binary Cache**
   - Prevents file locking by copying PE files to a temporary location
   - Implemented as a singleton with LRU (Least Recently Used) caching
   - Two implementations: `BinaryCacheImpl` (with caching) and `BinaryNoCacheImpl` (direct loading)

2. **PE Analysis Engine**
   - Parses PE headers, imports, exports, and resources
   - Builds dependency trees based on import tables
   - Handles special cases like delay-loaded DLLs, ApiSets, and SxS manifests

3. **DLL Resolution System**
   - Implements various strategies to locate DLL dependencies
   - Emulates the Windows loader's search behavior
   - Handles ApiSet resolution, SxS manifests, Known DLLs, and search paths

4. **Native Bridge (ClrPhlib)**
   - Managed C++ bridge to access native Windows APIs
   - Wraps the process of mapping PE files into memory
   - Provides access to PE structures, ApiSet schemas, and other system information

## Core Data Structures

The following diagram shows the primary data structures used to represent PE files and their dependencies:

```mermaid
classDiagram
    class PE {
        +String Filepath
        +Boolean LoadSuccessful
        +PeProperties Properties
        +Load()
        +Unload()
        +GetExports()
        +GetImports()
        +GetManifest()
        +IsWow64Dll()
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImportDll~ Imports
        +List~PeExport~ Exports
        +ModuleSearchStrategy Location
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
        +string GetTreeNodeHeaderName()
    }
    
    class PeImportDll {
        +String Name
        +Int64 Flags
        +List~PeImport~ ImportList
        +bool IsDelayLoad()
    }
    
    class PeImport {
        +String Name
        +UInt16 Hint
        +UInt16 Ordinal
        +Boolean ImportByOrdinal
        +Boolean DelayImport
    }
    
    class PeExport {
        +String Name
        +UInt16 Ordinal
        +Int64 VirtualAddress
        +String ForwardedName
        +Boolean ExportByOrdinal
    }
    
    PE --> "0..*" PeImportDll : contains
    PE --> "0..*" PeExport : contains
    PeImportDll --> "0..*" PeImport : contains
    DisplayModuleInfo --> "0..*" PeImportDll : references
    DisplayModuleInfo --> "0..*" PeExport : references
    ModuleTreeViewItem --> "1" DisplayModuleInfo : references
```

Sources: [ClrPhlib/include/ClrPhlib.h](), [DependenciesGui/Models/ModuleInfo.cs](), [DependenciesGui/DependencyWindow.xaml.cs](), [ClrPhlib/src/managed/PeImport.cpp](), [ClrPhlib/src/managed/PeExport.cpp]()

## Process Flows

### PE Loading Process

The following diagram illustrates how Dependencies loads and analyzes a PE file:

```mermaid
sequenceDiagram
    participant App as Application
    participant BC as BinaryCache
    participant PE as PE Class
    participant UPE as UnmanagedPE
    
    App->>BC: LoadPe(filepath)
    alt BinaryCache enabled
        BC->>BC: Check if in cache
        BC->>BC: If not, copy to cache dir
    else BinaryCache disabled
        BC->>BC: Use file directly
    end
    
    BC->>PE: Create new PE(filepath)
    PE->>UPE: Create UnmanagedPE
    PE->>UPE: LoadPE(filepath)
    UPE-->>PE: Return success/failure
    
    alt Load successful
        PE->>PE: InitProperties()
        PE->>PE: Parse PE headers
    end
    
    PE-->>BC: Return PE object
    BC-->>App: Return PE object
```

Sources: [DependenciesLib/BinaryCache.cs:69-72](), [ClrPhlib/src/managed/PE.cpp:32-52](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:20-37]()

### Dependency Resolution Process

This diagram shows how Dependencies resolves DLL dependencies:

```mermaid
flowchart TD
    Start[["Start Analysis"]] --> LoadPE["Load PE via BinaryCache"]
    LoadPE --> ExtractImports["Extract Import Table"]
    ExtractImports --> LoopImports["For Each Import"]
    
    LoopImports --> CheckApiSet{"Is ApiSet?"}
    CheckApiSet -->|"Yes"| ResolveApiSet["Lookup in ApiSet Schema"]
    CheckApiSet -->|"No"| CheckDirect["Direct Module Lookup"]
    
    ResolveApiSet --> LookupModule["FindPe.FindPeFromDefault()"]
    CheckDirect --> LookupModule
    
    LookupModule --> ModuleFound{"Module Found?"}
    ModuleFound -->|"Yes"| LoadModule["Load Module via BinaryCache"]
    ModuleFound -->|"No"| MarkNotFound["Mark as NotFound"]
    
    LoadModule --> RecursionCheck{"TreeBuildingBehaviour?"}
    RecursionCheck -->|"ChildOnly"| NextImport["Next Import"]
    RecursionCheck -->|"Recursive"| ProcessRecursively["Process Module Recursively"]
    RecursionCheck -->|"RecursiveOnlyOnDirectImports"| DelayCheck{"Is DelayLoad?"}
    
    DelayCheck -->|"Yes"| NextImport
    DelayCheck -->|"No"| ProcessRecursively
    
    ProcessRecursively --> NextImport
    MarkNotFound --> NextImport
    
    NextImport --> ImportsDone{"All Imports\nProcessed?"}
    ImportsDone -->|"No"| LoopImports
    ImportsDone -->|"Yes"| BuildTree["Build Dependency Tree"]
    BuildTree --> End[["End Analysis"]]
```

Sources: [DependenciesLib/BinaryCache.cs:94-124](), [DependenciesGui/DependencyWindow.xaml.cs:613-673](), [DependenciesGui/DependencyWindow.xaml.cs:975-1003]()

### DLL Resolution Strategies

The system uses multiple strategies to locate DLLs, in the following order:

```mermaid
flowchart LR
    Start[["Module Name"]] --> ApiSetCheck{"Is ApiSet?"}
    ApiSetCheck -->|"Yes"| ApiSetSchema["ApiSet Schema Lookup"]
    ApiSetCheck -->|"No"| SxSCheck{"In SxS Manifest?"}
    
    ApiSetSchema --> Return[["Return Path"]]
    
    SxSCheck -->|"Yes"| SxSResolve["SxS Manifest Resolution"]
    SxSCheck -->|"No"| KnownDLLCheck{"In KnownDLLs?"}
    
    SxSResolve --> Return
    
    KnownDLLCheck -->|"Yes"| KnownDLLPath["System Known DLL Path"]
    KnownDLLCheck -->|"No"| AppDirCheck["Check Application Directory"]
    
    KnownDLLPath --> Return
    
    AppDirCheck -->|"Found"| Return
    AppDirCheck -->|"Not Found"| SysPathCheck["Check System32/SysWOW64"]
    
    SysPathCheck -->|"Found"| Return
    SysPathCheck -->|"Not Found"| WinDirCheck["Check Windows Directory"]
    
    WinDirCheck -->|"Found"| Return
    WinDirCheck -->|"Not Found"| WorkDirCheck["Check Working Directory"]
    
    WorkDirCheck -->|"Found"| Return
    WorkDirCheck -->|"Not Found"| EnvPathCheck["Check PATH Environment"]
    
    EnvPathCheck -->|"Found"| Return
    EnvPathCheck -->|"Not Found"| CustomPathCheck["Check Custom Search Folders"]
    
    CustomPathCheck -->|"Found"| Return
    CustomPathCheck -->|"Not Found"| NotFound["Mark as Not Found"]
    
    NotFound --> Return
```

Sources: [DependenciesLib/BinaryCache.cs:94-124](), [ClrPhlib/src/managed/Phlib.cpp:111-134]()

## User Interface Components

### GUI Component Structure

The GUI uses a hierarchical structure to display dependency information:

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
    }
    
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +ConstructDependencyTree()
        +ProcessPe()
    }
    
    class DllTreeView {
        +TreeView Control
    }
    
    class DependencyModuleList {
        +SetModules(List~DisplayModuleInfo~)
        +AddModule(DisplayModuleInfo)
    }
    
    class DependencyImportList {
        +SetImports(string, List~PeImportDll~)
    }
    
    class DependencyExportList {
        +SetExports(List~PeExport~)
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" DependencyModuleList : contains
    DependencyWindow "1" *-- "1" DependencyImportList : contains
    DependencyWindow "1" *-- "1" DependencyExportList : contains
```

Sources: [DependenciesGui/DependencyWindow.xaml](), [DependenciesGui/DependencyModuleList.xaml.cs](), [DependenciesGui/DependencyWindow.xaml.cs:513-547]()

## Configuration Options

Dependencies provides several configuration options that affect system behavior:

| Option | Description | Default |
|--------|-------------|---------|
| TreeBuildingBehaviour | Controls recursion depth during analysis | ChildOnly |
| BinaryCacheOption | Enables/disables binary cache to prevent file locking | Yes |
| FullPath | Whether to display full paths or just filenames | False |
| PeViewerPath | Path to external PE viewer application | - |

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101](), [DependenciesGui/DependencyWindow.xaml.cs:108-160](), [DependenciesGui/App.xaml.cs:72-80]()

## Native Bridge (ClrPhlib)

The ClrPhlib component serves as a bridge between the managed .NET code and the native Windows PE handling functions. It wraps the Process Hacker library (phlib) to provide PE analysis capabilities.

```mermaid
classDiagram
    class Phlib {
        +static bool InitializePhLib()
        +static CLRPH_ARCH GetClrPhArch()
        +static List~String~ GetKnownDlls(bool)
        +static ApiSetSchema GetApiSetSchema()
    }
    
    class PE {
        +String Filepath
        +Boolean LoadSuccessful
        +PeProperties Properties
        +bool Load()
        +void Unload()
        +List~PeExport~ GetExports()
        +List~PeImportDll~ GetImports()
        +String GetManifest()
    }
    
    class UnmanagedPE {
        -bool m_bImageLoaded
        +PH_MAPPED_IMAGE m_PvMappedImage
        +bool LoadPE(LPWSTR)
        +void UnloadPE()
        +bool GetPeManifest(BYTE**, INT*)
    }
    
    class ApiSetSchema {
        <<abstract>>
        +List~KeyValuePair~String, ApiSetTarget~~ GetAll()
        +ApiSetTarget Lookup(String)
    }
    
    PE --> UnmanagedPE : uses
    PE ..> Phlib : uses
    Phlib --> ApiSetSchema : creates
```

Sources: [ClrPhlib/include/ClrPhlib.h:45-205](), [ClrPhlib/src/managed/PE.cpp](), [ClrPhlib/src/managed/Phlib.cpp](), [ClrPhlib/include/UnmanagedPh.h]()

## Binary Cache System

The Binary Cache system is a key optimization that prevents file locking issues by copying PE files before analysis:

```mermaid
classDiagram
    class BinaryCache {
        <<abstract>>
        +static BinaryCache Instance
        +static void InitializeBinaryCache(bool)
        +static PE LoadPe(string)
        +static Tuple~ModuleSearchStrategy,PE~ ResolveModule(PE, string)
        +static string LookupApiSetLibrary(string)
        +abstract PE GetBinary(string)
        +abstract void Load()
        +abstract void Unload()
    }
    
    class BinaryCacheImpl {
        -Dictionary~string,PE~ BinaryDatabase
        -Dictionary~string,PE~ FilepathDatabase
        -List~string~ LruCache
        -string BinaryCacheFolderPath
        -int MaxBinaryCount
        +PE GetBinary(string)
        +void Load()
        +void Unload()
        -string GetBinaryHash(string)
        -void UpdateLru(string)
    }
    
    class BinaryNoCacheImpl {
        +PE GetBinary(string)
        +void Load()
        +void Unload()
    }
    
    BinaryCache <|-- BinaryCacheImpl
    BinaryCache <|-- BinaryNoCacheImpl
```

Sources: [DependenciesLib/BinaryCache.cs:17-289](), [DependenciesLib/BinaryCache.cs:291-512](), [DependenciesGui/App.xaml.cs:49-69]()

The Binary Cache works in two possible modes:
1. **Cache Mode** (`BinaryCacheImpl`): Copies PE files to a cache directory in the user's AppData folder, preventing the original files from being locked
2. **Direct Mode** (`BinaryNoCacheImpl`): Loads PE files directly, which is faster but locks the files until the application is closed

## Conclusion

The Dependencies architecture provides a modular and extensible system for analyzing PE files and their dependencies. By separating concerns between the user interface, core analysis logic, and native PE handling, the system remains maintainable while providing powerful analysis capabilities.

Key architectural strengths include:
- The Binary Cache system that prevents file locking
- A comprehensive DLL resolution system that emulates the Windows loader
- Support for special cases like ApiSet contracts and SxS manifests
- Multiple user interfaces (CLI and GUI) sharing the same core analysis engine

---

