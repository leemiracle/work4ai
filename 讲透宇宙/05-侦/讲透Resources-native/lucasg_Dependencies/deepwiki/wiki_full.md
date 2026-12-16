# Page: Dependencies: A Modern Dependency Walker

# Dependencies: A Modern Dependency Walker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/AssemblyInfo.cpp](ClrPhlib/AssemblyInfo.cpp)
- [ClrPhlib/ClrPhlib.manifest](ClrPhlib/ClrPhlib.manifest)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [Dependencies/Properties/AssemblyInfo.cs](Dependencies/Properties/AssemblyInfo.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/Properties/AssemblyInfo.cs](DependenciesGui/Properties/AssemblyInfo.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/Properties/AssemblyInfo.cs](DependenciesLib/Properties/AssemblyInfo.cs)
- [README.md](README.md)
- [screenshots/RamEater.PNG](screenshots/RamEater.PNG)
- [screenshots/UsageExemple.gif](screenshots/UsageExemple.gif)
- [screenshots/UserOptions.png](screenshots/UserOptions.png)

</details>



Dependencies is an open-source tool designed as a modern reimplementation of the legacy Dependency Walker software. It helps Windows developers troubleshoot DLL load dependency issues by providing a comprehensive analysis of PE (Portable Executable) file dependencies.

The tool offers both command-line (Dependencies.exe) and graphical (DependenciesGui.exe) interfaces, with capabilities for examining imports, exports, resolving dependencies, parsing manifest files, handling Windows ApiSet schemas, and much more.

This page provides an overview of the Dependencies project, its architecture, and core functionality. For detailed instructions on using the GUI and CLI tools, see [Quick Start Guide](#1.2).

## System Architecture

Dependencies consists of several key components working together to analyze PE files, resolve their dependencies, and present the results to users.

### High-Level Component Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe\nCLI Tool"]
        GUI["DependenciesGui.exe\nWPF Application"]
    end
    
    subgraph "Core Libraries"
        DL["DependenciesLib\nDependency Analysis Core"]
        BC["BinaryCache\nPE File Caching"]
        FindPe["DLL Resolver\nLooking up DLLs"]
        SXS["SxsManifest\nManifest Parser"]
    end
    
    subgraph "Native Bridge"
        CP["ClrPhlib\nManaged C++ Bridge"]
        PE["PE Class\nPE Analysis Tools"]
        PhSym["PhSymbolProvider\nSymbol Demangling"]
    end
    
    subgraph "External Libraries"
        phlib["phlib\nPE Parsing"]
        demumble["demumble\nC++ Symbol Demangling"]
        llvm["llvm-demangle\nAlternative Demangler"]
        Dragablz["Dragablz\nDockable UI"]
    end
    
    CLI --> DL
    GUI --> DL
    GUI --> Dragablz
    
    DL --> BC
    DL --> FindPe
    DL --> SXS
    DL --> CP
    
    BC --> CP
    FindPe --> SXS
    
    CP --> PE
    CP --> PhSym
    CP --> phlib
    PhSym --> demumble
    PhSym --> llvm
```

Sources:
- [DependenciesGui/App.xaml.cs:50-79]()
- [Dependencies/Program.cs:693-889]()
- [DependenciesLib/BinaryCache.cs:11-17]()
- [README.md:15-17]()

### Core Component Relationships

```mermaid
classDiagram
    class PE {
        +bool Load()
        +List~PeImportDll~ GetImports()
        +List~PeExport~ GetExports()
        +string GetManifest()
        +ApiSetSchema GetApiSetSchema()
    }
    
    class BinaryCache {
        +static PE LoadPe(string path)
        +static Tuple ResolveModule()
        +static string LookupApiSetLibrary()
        +static void InitializeBinaryCache()
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImportDll~ Imports
        +List~PeExport~ Exports
    }
    
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +ConstructDependencyTree()
        +ProcessPe()
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
    }
    
    BinaryCache --> PE : manages
    DependencyWindow --> PE : analyzes
    DependencyWindow --> DisplayModuleInfo : creates
    ModuleTreeViewItem --> DisplayModuleInfo : references
```

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:22-42]()
- [DependenciesGui/Models/ModuleInfo.cs:148-199]()
- [DependenciesLib/BinaryCache.cs:17-72]()
- [DependenciesGui/DependencyModuleList.xaml.cs:14-54]()

## Key Features

### Binary Cache

Dependencies implements a binary cache system to prevent file locking issues with analyzed PE files. This solves the common problem with dependency analysis tools where they lock the analyzed files, preventing modification or replacement.

The binary cache system works by:
1. Copying the target PE file to a temp location in AppData
2. Loading the cached copy for analysis 
3. Maintaining references to prevent multiple copies

This feature is configurable and can be enabled/disabled via settings:

```mermaid
graph TD
    Start([File to analyze]) --> CacheCheck{"Cache enabled?"}
    CacheCheck -->|Yes| Copy["Copy to AppData cache"]
    CacheCheck -->|No| DirectLoad["Load file directly"]
    Copy --> Load["Load PE from cache"]
    DirectLoad --> Return
    Load --> Return([Return PE object])
```

Sources:
- [DependenciesLib/BinaryCache.cs:10-37]()
- [DependenciesLib/BinaryCache.cs:292-312]()
- [DependenciesGui/DependencyWindow.xaml.cs:108-120]()
- [README.md:52-56]()

### DLL Resolution Strategy

Dependencies employs a sophisticated multi-step strategy to resolve DLL dependencies, mimicking the Windows loader's behavior:

| Resolution Step | Description | Priority |
|-----------------|-------------|----------|
| ApiSet Resolution | Resolves Windows API Set schema virtual DLLs (api-ms-win-*.dll, ext-ms-win-*.dll) | 1 |
| SxS Manifest | Checks Windows Side-by-Side manifest files for assembly redirections | 2 |
| Known DLLs | Searches Windows registry for known system DLLs | 3 |
| Application Directory | Looks in the same directory as the analyzed PE | 4 |
| System32/SysWOW64 | Checks appropriate system directories based on architecture | 5 |
| Windows Directory | Looks in the Windows directory | 6 |
| Working Directory | Looks in the current working directory | 7 |
| PATH Environment | Searches all directories in the PATH environment variable | 8 |
| Custom Search Folders | Checks user-defined search locations | 9 |

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:613-673]()
- [DependenciesLib/BinaryCache.cs:94-124]()
- [README.md:70-77]()

### Tree Building Behavior

Dependencies offers three different modes for building dependency trees to balance between completeness and performance:

| Mode | Description | Memory Usage |
|------|-------------|-------------|
| ChildOnly | Only processes direct dependencies of the analyzed PE (default) | Low |
| RecursiveOnlyOnDirectImports | Recursively resolves dependencies, but skips delay-loaded DLLs | Medium |
| Recursive | Full recursive analysis of all dependencies | High |

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:48-82]()
- [README.md:52-66]()

## PE Analysis Process Flow

The core functionality of Dependencies revolves around analyzing PE files and their dependencies. The process follows these steps:

```mermaid
flowchart TD
    Start([Start Analysis]) --> LoadPE["Load PE File through BinaryCache"]
    LoadPE --> ExtractImports["Extract Import Table"]
    ExtractImports --> ProcessImports["For Each Import"]
    ProcessImports --> ApiCheck{"Is ApiSet?"}
    ApiCheck -->|Yes| ResolveApiSet["Resolve through ApiSet Schema"]
    ApiCheck -->|No| DirectLookup["Direct Path Lookup"]
    
    ResolveApiSet --> FindModule["Find Module using Resolution Strategy"]
    DirectLookup --> FindModule
    
    FindModule --> ModuleFound{"Module Found?"}
    ModuleFound -->|Yes| LoadModule["Load Module via BinaryCache"]
    ModuleFound -->|No| MarkNotFound["Mark as Not Found"]
    
    LoadModule --> BuildMode{"Tree Build Mode?"}
    BuildMode -->|Child Only| NextImport["Process Next Import"]
    BuildMode -->|Recursive Direct| DelayCheck{"Is Delay Import?"}
    BuildMode -->|Recursive| Recurse["Recursively Analyze"]
    
    DelayCheck -->|Yes| NextImport
    DelayCheck -->|No| Recurse
    Recurse --> NextImport
    MarkNotFound --> NextImport
    
    NextImport --> AllDone{"All Imports Done?"}
    AllDone -->|No| ProcessImports
    AllDone -->|Yes| BuildTree["Build Dependency Tree"]
    
    BuildTree --> DisplayResults["Display Results"]
    DisplayResults --> End([End Analysis])
```

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:924-983]()
- [DependenciesGui/DependencyWindow.xaml.cs:984-1017]()
- [DependenciesLib/BinaryCache.cs:69-135]()

## User Interfaces

Dependencies provides two main interfaces for analyzing PE files:

### Command-Line Interface (Dependencies.exe)

The CLI tool offers various commands for analyzing PE files and extracting specific information:

```
Dependencies.exe [OPTIONS] <FILE>
```

Key options include:
- `-json`: Output results in JSON format
- `-depth`: Limit recursion depth for analysis
- `-chain`: Show complete dependency chain
- `-imports`: Display import list
- `-exports`: Display export list
- `-apisets`: Show ApiSet schema mappings
- `-sxsentries`: List Side-by-Side assembly entries

Sources:
- [Dependencies/Program.cs:783-807]()
- [Dependencies/Program.cs:821-889]()
- [README.md:47-51]()

### Graphical Interface (DependenciesGui.exe)

The GUI provides a comprehensive visual interface with several key components:

1. **Dependency Tree View**: Hierarchical display of dependencies with color coding for issues
2. **Module List**: Detailed information about each module including machine type, size, etc.
3. **Import View**: Lists all imports for the selected module
4. **Export View**: Lists all exports for the selected module

```mermaid
graph TD
    subgraph "DependencyWindow"
        TreeView["DllTreeView\nHierarchical dependency tree"]
        ModulesList["ModulesList\nFlat list of all modules"]
        ImportList["ImportList\nImports of selected module"]
        ExportList["ExportList\nExports of selected module"]
    end
    
    subgraph "Visual Elements"
        Icons["Shell32 Icons\nPE file type visualization"]
        Overlays["Status Overlays\nError/warning indicators"]
        ContextMenus["Context Menus\nFile operations"]
    end
    
    MainWindow --> DependencyWindow
    TreeView --> ModuleTreeViewItem
    ModulesList --> DisplayModuleInfo
    ImportList --> PeImport
    ExportList --> PeExport
    
    ModuleTreeViewItem --> Icons
    ModuleTreeViewItem --> Overlays
    ModuleTreeViewItem --> ContextMenus
```

Sources:
- [DependenciesGui/DependencyWindow.xaml:1-225]()
- [DependenciesGui/DependencyModuleList.xaml:1-118]()
- [DependenciesGui/Shell32IconExtractor.cs:18-171]()

## Special Features

### ApiSet Schema Resolution

Dependencies supports Windows ApiSet schema resolution, which is a Windows feature introduced to decouple the API from its implementation. This allows it to correctly resolve virtual DLLs like `api-ms-win-core-*.dll` and `ext-ms-win-*.dll` to their actual implementation DLLs.

Example of ApiSet resolution:
- `api-ms-win-core-file-l1-1-0.dll` → `kernel32.dll`
- `ext-ms-win-ntuser-window-l1-1-0.dll` → `user32.dll`

Sources:
- [DependenciesLib/BinaryCache.cs:127-148]()
- [Dependencies/Program.cs:63-92]()
- [README.md:41-42]()

### SxS Manifest Processing

Side-by-Side assemblies (SxS) is a Windows feature that allows multiple versions of the same component to exist on a system. Dependencies can parse SxS manifests embedded in PE files and use this information to correctly resolve dependencies to their SxS-redirected locations.

Sources:
- [Dependencies/Program.cs:95-154]()
- [Dependencies/Program.cs:225-251]()
- [README.md:41-42]()

### Advanced Module Detection

Dependencies can detect additional module dependencies beyond what's in the import table:

1. **AppInit DLLs**: Detects DLLs that are loaded via the AppInit registry key
2. **CLR/.NET References**: For .NET applications, detects both managed assembly references and native DLL imports

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:693-766]()
- [DependenciesGui/DependencyWindow.xaml.cs:768-916]()

## Implementation Details

### Binary Cache Implementation

The binary cache system is implemented as a singleton to ensure consistent behavior across the application. It offers two implementations:

1. `BinaryCacheImpl`: Copies files to a cache directory in AppData to prevent locking
2. `BinaryNoCacheImpl`: Directly loads files without caching (may cause file locking)

The cache maintains an LRU (Least Recently Used) list to manage cache size and automatically clean up old entries.

Sources:
- [DependenciesLib/BinaryCache.cs:17-56]()
- [DependenciesLib/BinaryCache.cs:291-488]()
- [DependenciesLib/BinaryCache.cs:491-512]()

### Module Information Representation

Dependencies uses several key classes to represent module information:

1. `DisplayModuleInfo`: Represents a module with its metadata, imports, and exports
2. `ApiSetModuleInfo`: Special representation for ApiSet virtual DLLs
3. `NotFoundModuleInfo`: Represents modules that could not be found
4. `ModuleTreeViewItem`: UI representation of a module in the dependency tree

Sources:
- [DependenciesGui/Models/ModuleInfo.cs:148-494]()
- [DependenciesGui/Models/ModuleInfo.cs:107-146]()
- [DependenciesGui/Models/ModuleInfo.cs:80-105]()
- [DependenciesGui/DependencyWindow.xaml.cs:226-507]()

## Conclusion

Dependencies is a powerful modern alternative to the classic Dependency Walker tool, offering improved functionality for analyzing PE files on modern Windows systems. It handles complex scenarios like ApiSets, SxS manifests, and provides multiple analysis modes to balance between performance and thoroughness.

The combination of both GUI and CLI interfaces makes it versatile for various workflows, and its ability to prevent file locking through the binary cache feature solves a common pain point in dependency analysis tools.

For more detailed information on specific components, refer to the other sections in this wiki.

Sources:
- [README.md:15-17]()
- [README.md:69-76]()
- [DependenciesGui/Properties/AssemblyInfo.cs:9-17]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/AssemblyInfo.cpp](ClrPhlib/AssemblyInfo.cpp)
- [ClrPhlib/ClrPhlib.manifest](ClrPhlib/ClrPhlib.manifest)
- [Dependencies/Dependencies.csproj](Dependencies/Dependencies.csproj)
- [Dependencies/Properties/AssemblyInfo.cs](Dependencies/Properties/AssemblyInfo.cs)
- [Dependencies/packages.config](Dependencies/packages.config)
- [DependenciesGui/Properties/AssemblyInfo.cs](DependenciesGui/Properties/AssemblyInfo.cs)
- [DependenciesGui/packages.config](DependenciesGui/packages.config)
- [DependenciesLib/Properties/AssemblyInfo.cs](DependenciesLib/Properties/AssemblyInfo.cs)
- [README.md](README.md)
- [screenshots/RamEater.PNG](screenshots/RamEater.PNG)
- [screenshots/UsageExemple.gif](screenshots/UsageExemple.gif)
- [screenshots/UserOptions.png](screenshots/UserOptions.png)

</details>



This document provides an overview of the Dependencies project's organization, including its main components, their interactions, and the underlying architecture. For information about building and deploying the project, see [Building and Deployment](#5).

## Project Overview

Dependencies is a modern reimplementation of the classic Dependency Walker tool for analyzing PE (Portable Executable) file dependencies on Windows. It provides both a command-line interface and a graphical user interface to help developers troubleshoot DLL load dependency issues.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe<br>CLI Tool"]
        GUI["DependenciesGui.exe<br>WPF Application"]
    end
    
    subgraph "Core Libraries"
        DL["DependenciesLib<br>Dependency Analysis Core"]
        BC["BinaryCache<br>PE File Caching"]
        FindPe["DLL Resolver<br>Looking up DLLs"]
        SXS["SxsManifest<br>Manifest Parser"]
    end
    
    subgraph "Native Bridge"
        CP["ClrPhlib<br>Managed C++ Bridge"]
        PE["PE Class<br>PE Analysis Tools"]
        PhSym["PhSymbolProvider<br>Symbol Demangling"]
    end
    
    subgraph "External Libraries"
        phlib["phlib<br>PE Parsing"]
        demumble["demumble<br>C++ Symbol Demangling"]
        llvm["llvm-demangle<br>Alternative Demangler"]
        Dragablz["Dragablz<br>Dockable UI"]
    end
    
    CLI --> DL
    GUI --> DL
    GUI --> Dragablz
    
    DL --> BC
    DL --> FindPe
    DL --> SXS
    DL --> CP
    
    BC --> CP
    FindPe --> SXS
    
    CP --> PE
    CP --> PhSym
    CP --> phlib
    PhSym --> demumble
    PhSym --> llvm
```

Sources: [README.md:15-17]()

## Main Components

The Dependencies solution consists of four primary components:

### 1. Dependencies.exe (CLI Tool)

The command-line interface provides scriptable access to the dependency analysis functionality:

- Implemented in the `Dependencies` project
- Enables batch processing of PE files
- Uses NDesk.Options for command-line argument parsing
- Added in v1.7 of the project

**Key Files:**
- `Dependencies/Program.cs`: Main entry point for the CLI application
- `Dependencies/Dependencies.csproj`: Project configuration

**External Dependencies:**
- Mono.Cecil (v0.11.4)
- NDesk.Options (v0.2.1)
- Newtonsoft.Json (v13.0.1)

Sources: [Dependencies/Dependencies.csproj:83-109](), [Dependencies/packages.config:3-5](), [README.md:37-38]()

### 2. DependenciesGui.exe (WPF Application)

The graphical user interface provides an interactive experience with visual representation of dependencies:

- Implemented in the `DependenciesGui` project
- Features dockable UI elements using Dragablz
- Displays detailed views of imports, exports, and modules
- Initial project component since v1.0

**Key Files:**
- `DependenciesGui/Properties/AssemblyInfo.cs`: Assembly metadata
- UI components for displaying dependency trees and detailed information

**External Dependencies:**
- Mono.Cecil (v0.11.4)
- Dragablz (UI library for dockable tabs)

Sources: [DependenciesGui/Properties/AssemblyInfo.cs:10-16](), [DependenciesGui/packages.config:3](), [README.md:92-93]()

### 3. DependenciesLib (Core Library)

The shared core library used by both CLI and GUI interfaces:

- Contains the central dependency analysis logic
- Manages binary caching to prevent file locking
- Implements DLL resolution strategies
- Handles ApiSet schema and SxS manifest parsing

Sources: [DependenciesLib/Properties/AssemblyInfo.cs:8-13](), [README.md:69-77]()

### 4. ClrPhlib (Native Bridge)

A managed C++ bridge to native Windows APIs for PE file analysis:

- Wraps the Process Hacker library (phlib)
- Provides PE file parsing functionality to .NET code
- Handles symbol demangling through multiple engines
- Requires Visual C++ Redistributable to run properly

**Key Files:**
- `ClrPhlib/AssemblyInfo.cpp`: Assembly metadata
- `ClrPhlib/ClrPhlib.manifest`: Application manifest

Sources: [ClrPhlib/AssemblyInfo.cpp:12-17](), [ClrPhlib/ClrPhlib.manifest:3-9](), [README.md:8]()

## Project References and Dependencies

The following diagram illustrates how the project components reference each other and external libraries:

```mermaid
graph LR
    subgraph "Dependencies Solution"
        CLI["Dependencies.exe<br>(CLI Tool)"]
        GUI["DependenciesGui.exe<br>(WPF Application)"]
        DL["DependenciesLib<br>(Core Library)"]
        CP["ClrPhlib<br>(Native Bridge)"]
    end
    
    subgraph "Third-Party Libraries"
        PH["phlib<br>(Process Hacker Library)"]
        MC["Mono.Cecil<br>(v0.11.4)"]
        NO["NDesk.Options<br>(v0.2.1)"]
        NJ["Newtonsoft.Json<br>(v13.0.1)"]
        DZ["Dragablz<br>(WPF UI Library)"]
        DM["demumble<br>(Symbol Demangler)"]
        LD["llvm-demangle<br>(Symbol Demangler)"]
    end
    
    CLI -->|References| DL
    CLI -->|References| CP
    CLI -->|NuGet| MC
    CLI -->|NuGet| NO
    CLI -->|NuGet| NJ
    
    GUI -->|References| DL
    GUI -->|References| CP
    GUI -->|NuGet| MC
    GUI -->|NuGet| DZ
    
    DL -->|References| CP
    
    CP -->|Uses| PH
    CP -->|Uses| DM
    CP -->|Uses| LD
```

Sources: [Dependencies/Dependencies.csproj:122-129](), [Dependencies/packages.config:3-5](), [DependenciesGui/packages.config:3](), [README.md:89-96]()

## Version Information

The Dependencies project uses the following versioning scheme:

| Component | Current Version | Source |
|-----------|----------------|--------|
| DependenciesGui | 1.11.1.0 | [DependenciesGui/Properties/AssemblyInfo.cs:54]() |
| Dependencies (CLI) | 1.10.0.0 | [Dependencies/Properties/AssemblyInfo.cs:35]() |
| ClrPhlib | 1.10.* | [ClrPhlib/AssemblyInfo.cpp:32]() |
| DependenciesLib | 1.10.0.0 | [DependenciesLib/Properties/AssemblyInfo.cs:35]() |

## Build Configurations

The project supports multiple build configurations:

| Configuration | Platform | Description |
|---------------|----------|-------------|
| Debug | x86 | Debug build for 32-bit systems |
| Release | x86 | Release build for 32-bit systems |
| Debug | x64 | Debug build for 64-bit systems |
| Release | x64 | Release build for 64-bit systems |
| Appx | x86/x64 | Windows Store App package build |

Sources: [Dependencies/Dependencies.csproj:19-82](), [README.md:81-82]()

## Core Analysis Process

The PE file analysis process follows this workflow:

```mermaid
flowchart TD
    Start([Start Analysis]) --> LoadPE["Load PE File"]
    LoadPE --> Cache{"In BinaryCache?"}
    Cache -->|"Yes"| GetFromCache["Return Cached PE"]
    Cache -->|"No"| CopyToCache["Copy to Cache Directory"]
    CopyToCache --> ParsePE["Parse PE File"]
    ParsePE --> AddToCache["Add to Cache"]
    AddToCache --> GetFromCache
    
    GetFromCache --> AnalyzeDeps["Analyze Dependencies"]
    AnalyzeDeps --> ExtractImports["Extract Import Table"]
    
    ExtractImports --> ProcessImports["For Each Import"]
    ProcessImports --> CheckApiSet{"Is ApiSet?"}
    CheckApiSet -->|"Yes"| ResolveApiSet["Resolve ApiSet"]
    CheckApiSet -->|"No"| DirectLookup["Direct Lookup"]
    
    ResolveApiSet --> FindModule["Find Module"]
    DirectLookup --> FindModule
    
    FindModule --> NF{"Module Found?"}
    NF -->|"Yes"| LoadModule["Load Module via BinaryCache"]
    NF -->|"No"| MarkNotFound["Mark as Not Found"]
    
    LoadModule --> BuildMode{"Tree Build Mode?"}
    BuildMode -->|"ChildOnly"| NextImport["Next Import"]
    BuildMode -->|"Recursive"| RecurseAnalyze["Recursively Analyze"]
    BuildMode -->|"RecursiveOnlyOnDirectImports"| CheckDelay{"Is Delay Import?"}
    CheckDelay -->|"Yes"| NextImport
    CheckDelay -->|"No"| RecurseAnalyze
    
    RecurseAnalyze --> NextImport
    MarkNotFound --> NextImport
    
    NextImport --> AllDone{"All Imports Processed?"}
    AllDone -->|"No"| ProcessImports
    AllDone -->|"Yes"| BuildTree["Build Dependency Tree"]
    BuildTree --> End([End Analysis])
```

Sources: [README.md:52-66]()

## DLL Resolution Strategy

Dependencies mimics the Windows loader's DLL resolution strategy:

```mermaid
flowchart LR
    Start(["Module Name"]) --> ApiSetCheck{"Is ApiSet?"}
    ApiSetCheck -->|"Yes"| ApiSetSchema["ApiSet Schema Lookup"]
    ApiSetCheck -->|"No"| SxSCheck{"In SxS Manifest?"}
    
    ApiSetSchema --> Return(["Return Resolved Path"])
    
    SxSCheck -->|"Yes"| SxSResolve["SxS Manifest Resolution"]
    SxSCheck -->|"No"| KnownDLLCheck{"In KnownDLLs?"}
    
    SxSResolve --> Return
    
    KnownDLLCheck -->|"Yes"| KnownDLLPath["System Known DLL Path"]
    KnownDLLCheck -->|"No"| AppDirCheck["Application Directory"]
    
    KnownDLLPath --> Return
    
    AppDirCheck -->|"Found"| Return
    AppDirCheck -->|"Not Found"| SysPathCheck["System32/SysWOW64"]
    
    SysPathCheck -->|"Found"| Return
    SysPathCheck -->|"Not Found"| WinDirCheck["Windows Directory"]
    
    WinDirCheck -->|"Found"| Return
    WinDirCheck -->|"Not Found"| WorkDirCheck["Working Directory"]
    
    WorkDirCheck -->|"Found"| Return
    WorkDirCheck -->|"Not Found"| EnvPathCheck["PATH Environment"]
    
    EnvPathCheck -->|"Found"| Return
    EnvPathCheck -->|"Not Found"| CustomPathCheck["Custom Search Folders"]
    
    CustomPathCheck -->|"Found"| Return
    CustomPathCheck -->|"Not Found"| NotFound["Mark as Not Found"]
    
    NotFound --> Return
```

Sources: [README.md:71-76]()

## GUI Component Structure

The GUI application uses the following structure to display dependency information:

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
    }
    
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +DllTreeView TreeView
        +ModulesList ModulesView
        +ImportList ImportsView
        +ExportList ExportsView
        +ConstructDependencyTree()
        +ProcessPe()
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImport~ Imports
        +List~PeExport~ Exports
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" ModulesList : contains
    DependencyWindow "1" *-- "1" ImportList : contains
    DependencyWindow "1" *-- "1" ExportList : contains
    DllTreeView "1" *-- "*" ModuleTreeViewItem : contains
    ModuleTreeViewItem "1" --> "1" DisplayModuleInfo : references
```

Sources: [README.md:55-65]()

## Configuration Options

Dependencies supports various configuration options, including:

- Tree build behaviors:
  - `ChildOnly` (default): Only process immediate child imports
  - `RecursiveOnlyOnDirectImports`: Recursively analyze direct imports but not delay-loaded DLLs
  - `Recursive`: Full recursive analysis (memory-intensive)

- User customization:
  - Search folders for finding DLLs
  - Working directory settings

Sources: [README.md:52-66](), [screenshots/UserOptions.png]()

## Conclusion

The Dependencies project uses a modular architecture with clear separation between user interfaces, core analysis logic, and native code bridges. This design enables the same core functionality to be exposed through both CLI and GUI interfaces while maintaining a clean separation of concerns.

For information on getting started with Dependencies, see the [Quick Start Guide](#1.2).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/AssemblyInfo.cpp](ClrPhlib/AssemblyInfo.cpp)
- [ClrPhlib/ClrPhlib.manifest](ClrPhlib/ClrPhlib.manifest)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [Dependencies/Properties/AssemblyInfo.cs](Dependencies/Properties/AssemblyInfo.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/MainWindow.xaml](DependenciesGui/MainWindow.xaml)
- [DependenciesGui/MainWindow.xaml.cs](DependenciesGui/MainWindow.xaml.cs)
- [DependenciesGui/Properties/AssemblyInfo.cs](DependenciesGui/Properties/AssemblyInfo.cs)
- [DependenciesGui/SearchFolder.xaml](DependenciesGui/SearchFolder.xaml)
- [DependenciesGui/SearchFolder.xaml.cs](DependenciesGui/SearchFolder.xaml.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/Properties/AssemblyInfo.cs](DependenciesLib/Properties/AssemblyInfo.cs)
- [README.md](README.md)
- [screenshots/RamEater.PNG](screenshots/RamEater.PNG)
- [screenshots/UsageExemple.gif](screenshots/UsageExemple.gif)
- [screenshots/UserOptions.png](screenshots/UserOptions.png)

</details>



This guide provides step-by-step instructions for getting started with Dependencies, a modern alternative to the classic Dependency Walker tool. Dependencies helps Windows developers analyze and troubleshoot DLL dependencies for PE (Portable Executable) files such as EXEs and DLLs. This guide covers both the command-line (Dependencies.exe) and graphical (DependenciesGui.exe) interfaces.

For detailed architecture information, see [Architecture](#2).

## Installation

1. Download the latest release from GitHub:
   - Standard version: Go to the [release page](https://github.com/lucasg/Dependencies/releases) or use the direct link in the README
   - If your antivirus flags the standard version (due to included PEview.exe), use the alternative download without PEview.exe

2. Extract the ZIP archive to a location of your choice - no installation required

3. Ensure you have Visual C++ Redistributable installed (required due to /clr compilation limitations)

4. Run either DependenciesGui.exe (graphical interface) or Dependencies.exe (command-line interface)

Sources: [README.md:8-8]()

## Using the GUI (DependenciesGui.exe)

### Loading a Binary

There are three ways to load a PE file for analysis:

```mermaid
flowchart LR
    Start([Start DependenciesGui]) --> M{"Choose Method"}
    M -->|"Method 1"| O["Open via Menu\n(File -> Open)"]
    M -->|"Method 2"| D["Drag and Drop\nFile onto Window"]
    M -->|"Method 3"| C["Command Line\n(with file path)"]
    O --> Load["Load and Analyze PE"]
    D --> Load
    C --> Load
    Load --> Display["Display Dependency Tree"]
```

1. **Open via Menu**: Click `File → Open` or press `Ctrl+O` to browse for a file
2. **Drag and Drop**: Drag a file from Explorer directly into the application window
3. **Command Line**: Start the application with a file path as an argument

### Understanding the Interface

```mermaid
flowchart TD
    subgraph "Dependencies Main Window"
        MainMenu["Main Menu Bar"]
        TabControl["Dependency Windows (Tabs)"]
        subgraph "Dependency Window"
            TreeView["Dependency Tree View\n(Hierarchical DLL Dependencies)"]
            ModulesView["Modules List\n(Flat list of all modules)"]
            ImportsView["Imports List\n(Function imports)"]
            ExportsView["Exports List\n(Function exports)"]
        end
        StatusBar["Status Bar (Optional)"]
    end
    
    MainMenu --> TabControl
    TabControl --> TreeView
    TreeView -- "Select module" --> ModulesView
    ModulesView -- "Show imports" --> ImportsView
    ModulesView -- "Show exports" --> ExportsView
```

The interface consists of:
- **Main window** with tabbed interface for multiple files
- **Dependency tree view** showing hierarchical dependencies
- **Module list** displaying all modules in a flat list
- **Import/Export lists** showing function imports and exports

### Customizing Analysis

Access key settings via the main menu:

1. **View Menu**:
   - `Full Paths` (F9): Toggle full/short paths
   - `Undecorate C++ Functions` (F10): Toggle C++ name demangling
   - `Status Bar`: Show/hide status bar

2. **Options Menu**:
   - `Customize search folders`: Add additional paths for DLL lookup
   - `Properties`: Configure application-wide settings

3. **Tree Build Behavior** (in Properties):
   - `ChildOnly` (default): Only process direct imports (safest option)
   - `RecursiveOnlyOnDirectImports`: Process all except delay-loaded DLLs
   - `Recursive`: Full recursive analysis (can consume significant memory)

### Working with the Dependency Tree

- **Color coding** indicates status (red = not found, yellow = has errors in children)
- **Select a module** to view its properties, imports, and exports
- **Right-click menu** provides additional options
- **F5** refreshes the analysis

Sources: [DependenciesGui/MainWindow.xaml.cs:134-145](), [DependenciesGui/MainWindow.xaml:70-113](), [DependenciesGui/App.xaml.cs:49-70](), [README.md:48-66]()

## Using the CLI (Dependencies.exe)

The command-line interface provides powerful options for scripting and automation.

### Basic Syntax

```
Dependencies.exe [OPTIONS] <FILE>
```

### Common Commands

```mermaid
flowchart LR
    CLI["Dependencies.exe"] --> CMDS{"Commands"}
    
    CMDS --> C1["chain\n(Dependency Tree)"]
    CMDS --> C2["imports\n(Import Tables)"]
    CMDS --> C3["exports\n(Export Tables)"]
    CMDS --> C4["modules\n(Resolved Modules)"]
    CMDS --> C5["apisets\n(ApiSet Mappings)"]
    CMDS --> C6["sxsentries\n(SxS Dependencies)"]
    CMDS --> C7["knowndll\n(System Known DLLs)"]
    
    C1 --> F["<FILE>"]
    C2 --> F
    C3 --> F
    C4 --> F
```

### Example Commands

Analyze a PE file's dependency chain:
```
Dependencies.exe -chain path\to\file.exe
```

View imports:
```
Dependencies.exe -imports path\to\file.dll
```

View exports:
```
Dependencies.exe -exports path\to\file.dll
```

List ApiSet mappings:
```
Dependencies.exe -apisets
```

List system Known DLLs:
```
Dependencies.exe -knowndll
```

### CLI Options

| Option | Description |
|--------|-------------|
| `-h`, `-help` | Display help information |
| `-json` | Export results in JSON format |
| `-cache` | Use binary cache to prevent file locking |
| `-depth=N` | Limit recursion depth when analyzing (default is infinite) |
| `-chain` | Show complete dependency chain |
| `-imports` | List imports |
| `-exports` | List exports |
| `-modules` | Show resolved modules |
| `-sxsentries` | Show SxS dependencies |
| `-apisets` | Show ApiSet schema mappings |
| `-knowndll` | List system Known DLLs |

Sources: [Dependencies/Program.cs:784-804](), [Dependencies/Program.cs:819-848]()

## Understanding DLL Resolution

Dependencies uses the same DLL resolution strategies as Windows:

```mermaid
flowchart TD
    Start["Module Name"] --> ApiSetCheck{"Is ApiSet?"}
    ApiSetCheck -->|"Yes"| ApiSetSchema["ApiSet Schema Lookup"]
    ApiSetCheck -->|"No"| SxSCheck{"In SxS Manifest?"}
    ApiSetSchema --> Return["Return Path"]
    SxSCheck -->|"Yes"| SxSResolve["SxS Manifest Resolution"]
    SxSCheck -->|"No"| KnownDLLCheck{"In KnownDLLs?"}
    SxSResolve --> Return
    KnownDLLCheck -->|"Yes"| KnownDLLPath["System Known DLL Path"]
    KnownDLLCheck -->|"No"| SearchPaths["Search Paths Sequence:"]
    KnownDLLPath --> Return
    
    subgraph "Search Paths Sequence"
        Path1["1. Application Directory"]
        Path2["2. System32/SysWOW64"]
        Path3["3. Windows Directory"]
        Path4["4. Working Directory"]
        Path5["5. PATH Environment"]
        Path6["6. Custom Search Folders"]
    end
    
    SearchPaths --> Path1
    Path1 -->|"Not Found"| Path2
    Path2 -->|"Not Found"| Path3
    Path3 -->|"Not Found"| Path4
    Path4 -->|"Not Found"| Path5
    Path5 -->|"Not Found"| Path6
    Path6 --> NotFound["Mark as Not Found"]
    
    Path1 -->|"Found"| Return
    Path2 -->|"Found"| Return
    Path3 -->|"Found"| Return
    Path4 -->|"Found"| Return
    Path5 -->|"Found"| Return
    Path6 -->|"Found"| Return
    NotFound --> Return
```

The search order is:
1. **ApiSet resolution** for api-*.dll or ext-*.dll
2. **SxS manifest** for side-by-side assemblies
3. **Known DLLs** from system registry
4. **Directory search order**:
   - Application directory
   - System32/SysWOW64
   - Windows directory
   - Current working directory
   - PATH environment variable
   - Custom search folders (user-defined)

You can customize search folders in the GUI via `Options → Customize search folders`.

Sources: [DependenciesLib/BinaryCache.cs:94-124](), [DependenciesGui/SearchFolder.xaml.cs:54-176]()

## Common Tasks

### Identifying Missing Dependencies

1. Load your application or DLL in Dependencies
2. Look for items highlighted in red (missing) in the dependency tree
3. Check the module search path or add custom search folders

### Troubleshooting ApiSet Redirections

1. Use `-apisets` in CLI or examine ApiSet dependencies in GUI
2. Identify which actual DLL implements the Api-set contract

### Examining Import/Export Mismatches

1. Select a module in the tree view
2. Examine the import list to find potential missing functions
3. Compare with the exports list of the dependency

### Analyzing Side-by-Side (SxS) Dependencies

1. Use `-sxsentries` in CLI or examine SxS entries in GUI
2. Identify SxS assembly dependencies and their resolution paths

Sources: [Dependencies/Program.cs:729-763](), [DependenciesGui/SearchFolder.xaml:1-169]()

## Binary Cache Option

By default, Dependencies copies PE files to a cache directory before analyzing them. This prevents file locking issues but requires extra disk space.

- In CLI: Use `-cache` to control caching behavior
- In GUI: Configure via Options → Properties

Sources: [DependenciesLib/BinaryCache.cs:38-54](), [Dependencies/Program.cs:836-836]()

## Performance Considerations

- The default `ChildOnly` tree build mode is fastest but only shows direct dependencies
- `Recursive` mode provides complete dependency information but can be memory-intensive
- For large applications, limit recursion depth with `-depth=N` in CLI

Sources: [README.md:52-66]()

This Quick Start Guide covers the essentials to begin using Dependencies effectively. For more detailed information about the architecture and components, refer to other sections of this documentation.

---

# Page: Architecture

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

# Page: CLI Tool (Dependencies.exe)

# CLI Tool (Dependencies.exe)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/Dependencies.csproj](Dependencies/Dependencies.csproj)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [Dependencies/packages.config](Dependencies/packages.config)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/packages.config](DependenciesGui/packages.config)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)

</details>



The Dependencies.exe command-line interface (CLI) tool provides a powerful utility for analyzing dependencies in Windows Portable Executable (PE) files. It allows developers and system administrators to inspect DLL imports, exports, manifests, and build complete dependency trees through a simple command-line interface.

For information about the graphical user interface, see [GUI Tool (DependenciesGui.exe)](#2.2).

## Overview

Dependencies.exe is the command-line counterpart to the graphical DependenciesGui application. It provides equivalent functionality for analyzing PE files, but is designed for:

- Automation in scripts and build pipelines
- Quick analysis from the command prompt
- JSON output that can be consumed by other tools
- Headless environments where a GUI is not available

The CLI tool uses the same core dependency analysis engine as the GUI version, providing consistent results across both interfaces.

```mermaid
flowchart TD
    subgraph "Dependencies CLI Tool"
        Command["Command Parser"]
        Analyzer["PE Analyzer"]
        OutputFormatter["Output Formatter"]
    end
    
    subgraph "Core Libraries"
        DependenciesLib["DependenciesLib"]
        BinaryCache["Binary Cache"]
        SxsManifest["SxS Manifest Parser"]
        ClrPhlib["ClrPhlib Bridge"]
    end
    
    subgraph "Analysis Targets"
        ImportExport["Imports/Exports"]
        Manifests["Manifests"]
        ApiSets["ApiSet Schema"]
        KnownDlls["Known DLLs"]
        DependencyChain["Dependency Chain"]
    end
    
    Command --> Analyzer
    Analyzer --> OutputFormatter
    
    Analyzer --> DependenciesLib
    DependenciesLib --> BinaryCache
    DependenciesLib --> SxsManifest
    DependenciesLib --> ClrPhlib
    
    Analyzer --> ImportExport
    Analyzer --> Manifests
    Analyzer --> ApiSets
    Analyzer --> KnownDlls
    Analyzer --> DependencyChain
```

Sources: [Dependencies/Program.cs:693-891](), [Dependencies/Dependencies.csproj:1-135]()

## Command-Line Options

Dependencies.exe provides a variety of command-line options to control its behavior and specify what information to retrieve from PE files.

| Option | Description |
|--------|-------------|
| `-h`, `-help` | Display help information |
| `-json` | Export results in JSON format |
| `-cache` | Load and use binary cache to prevent DLL file locking |
| `-depth <value>` | Limit recursion depth when analyzing dependency chains (default: infinite) |
| `-knowndll` | Dump all system known DLLs (x86 and x64) |
| `-apisets` | Dump the system's ApiSet schema (api set DLL → host DLL) |
| `-apisetsdll` | Dump the ApiSet schema from a specific file |
| `-manifest` | Dump a file's embedded manifest |
| `-sxsentries` | Dump a file's SxS dependencies |
| `-imports` | Dump a file's imports |
| `-exports` | Dump a file's exports |
| `-assemblyrefs` | Dump .NET assembly references |
| `-modulerefs` | Dump module references |
| `-chain` | Dump the entire dependency chain |
| `-modules` | Dump resolved modules |

Sources: [Dependencies/Program.cs:783-808](), [Dependencies/Program.cs:833-848]()

## Architecture

The CLI tool is structured around a set of specialized analyzers that process different aspects of PE files and present the results to the user.

### Analysis Components

The CLI implements a variety of analysis classes, each responsible for a specific aspect of PE file analysis:

```mermaid
classDiagram
    class IPrettyPrintable {
        <<interface>>
        +PrettyPrint()
    }
    
    class Program {
        +Main(string[] args)
        +JsonPrinter(IPrettyPrintable)
        +PrettyPrinter(IPrettyPrintable)
    }
    
    class NtKnownDlls {
        +List~String~ x64
        +List~String~ x86
        +PrettyPrint()
    }
    
    class NtApiSet {
        +ApiSetSchema Schema
        +PrettyPrint()
    }
    
    class PEManifest {
        +string Manifest
        +XDocument XmlManifest
        +PrettyPrint()
    }
    
    class PEImports {
        +List~PeImportDll~ Imports
        +PrettyPrint()
    }
    
    class PEExports {
        +List~PeExport~ Exports
        +PrettyPrint()
    }
    
    class PeDependencies {
        +PeDependencyItem Root
        +int MaxRecursion
        +PrettyPrint()
    }
    
    class SxsDependencies {
        +SxsEntries SxS
        +PrettyPrint()
    }
    
    class PeDependencyItem {
        +string ModuleName
        +string Filepath
        +ModuleSearchStrategy SearchStrategy
        +List~PeDependencyItem~ Dependencies
        +PrettyPrint()
    }
    
    IPrettyPrintable <|.. NtKnownDlls
    IPrettyPrintable <|.. NtApiSet
    IPrettyPrintable <|.. PEManifest
    IPrettyPrintable <|.. PEImports
    IPrettyPrintable <|.. PEExports
    IPrettyPrintable <|.. PeDependencies
    IPrettyPrintable <|.. SxsDependencies
    IPrettyPrintable <|.. PeDependencyItem
    
    Program --> IPrettyPrintable : uses
    PeDependencies --> PeDependencyItem : contains
```

Sources: [Dependencies/Program.cs:16-607]()

### Dependency Resolution Process

When analyzing dependencies, the CLI tool employs a sophisticated resolution process to locate and analyze all required modules.

```mermaid
flowchart TD
    Start["PE File Input"] --> Initialize["Initialize Analysis"]
    Initialize --> BinaryCache["Load PE via BinaryCache"]
    BinaryCache --> ExtractImports["Extract Imports"]
    
    ExtractImports --> ProcessImport["Process Import"]
    ProcessImport --> CheckApiSet{"Is ApiSet?"}
    
    CheckApiSet -->|"Yes"| ResolveApiSet["Resolve ApiSet to Host DLL"]
    CheckApiSet -->|"No"| ResolvePath["Resolve Module Path"]
    
    ResolveApiSet --> ResolvePath
    
    ResolvePath --> FindModule["FindPe.FindPeFromDefault()"]
    FindModule --> CheckFound{"Module Found?"}
    
    CheckFound -->|"Yes"| LoadModule["Load Module via BinaryCache"]
    CheckFound -->|"No"| MarkNotFound["Mark as Not Found"]
    
    LoadModule --> CheckDepth{"Check Recursion Depth"}
    
    CheckDepth -->|"Continue"| Recurse["Recursively Analyze Module"]
    CheckDepth -->|"Max Depth Reached"| NextImport["Process Next Import"]
    
    Recurse --> NextImport
    MarkNotFound --> NextImport
    
    NextImport --> CheckDone{"All Imports Processed?"}
    CheckDone -->|"No"| ProcessImport
    CheckDone -->|"Yes"| OutputResults["Output Results"]
    
    OutputResults --> End["End Analysis"]
```

Sources: [Dependencies/Program.cs:397-492](), [DependenciesLib/BinaryCache.cs:93-124]()

### Binary Cache System

To prevent PE file locking (which is a common issue with the original Dependency Walker), Dependencies implements a Binary Cache system that copies PE files to a temporary location before analysis.

```mermaid
flowchart TD
    Start["GetBinary(path)"] --> FileExists{"File Exists?"}
    
    FileExists -->|"No"| ReturnNull["Return null"]
    FileExists -->|"Yes"| CheckCache{"In FilepathDatabase?"}
    
    CheckCache -->|"Yes"| ReturnCached["Return Cached PE"]
    CheckCache -->|"No"| ComputeHash["Compute File Hash"]
    
    ComputeHash --> CheckHash{"Hash in BinaryDatabase?"}
    
    CheckHash -->|"Yes"| UpdateLRU["Update LRU Cache"]
    CheckHash -->|"No"| CopyToCache["Copy to Cache Directory"]
    
    CopyToCache --> LoadPE["Load PE File"]
    LoadPE --> AddToCache["Add to Cache & LRU"]
    
    AddToCache --> UpdateLRU
    UpdateLRU --> ReturnPE["Return PE Object"]
    
    ReturnPE --> End["End"]
    ReturnCached --> End
    ReturnNull --> End
```

Sources: [DependenciesLib/BinaryCache.cs:402-457]()

## Usage Examples

### Basic PE File Analysis

To analyze the imports of a PE file:

```
Dependencies.exe -imports C:\Windows\System32\kernel32.dll
```

This will display all imports of kernel32.dll with their names or ordinals.

### Building a Full Dependency Tree

To analyze the complete dependency chain of a PE file:

```
Dependencies.exe -chain C:\path\to\your\application.exe
```

This will recursively analyze all dependencies and display them in a tree structure.

### Exporting Results as JSON

To export the dependency chain as JSON:

```
Dependencies.exe -json -chain C:\path\to\your\application.exe > dependencies.json
```

This command writes the complete dependency information in JSON format to the dependencies.json file.

### Using Binary Cache to Prevent File Locking

To enable the binary cache when analyzing files:

```
Dependencies.exe -cache -chain C:\path\to\your\application.exe
```

This prevents locking of the original files by copying them to a cache directory before analysis.

### Limiting Analysis Depth

To limit the recursion depth when analyzing dependencies:

```
Dependencies.exe -depth 2 -chain C:\path\to\your\application.exe
```

This will analyze dependencies only up to a depth of 2 levels.

Sources: [Dependencies/Program.cs:819-889]()

## Advanced Features

### ApiSet Resolution

The CLI tool can analyze the Windows ApiSet schema, which is a redirection mechanism used by Windows to implement API sets:

```
Dependencies.exe -apisets
```

This will display the mappings between ApiSet names (like api-ms-win-core-file-l1-1-0.dll) and their actual implementation DLLs.

### SxS Dependencies

Side-by-Side (SxS) assembly dependencies can be analyzed using:

```
Dependencies.exe -sxsentries C:\path\to\your\application.exe
```

This will display all SxS dependencies of the application, which are typically used for C++ runtime libraries and other components that support side-by-side versioning.

### .NET Assembly Analysis

For .NET applications and libraries, you can analyze assembly references:

```
Dependencies.exe -assemblyrefs C:\path\to\your\application.exe
```

This displays all referenced .NET assemblies, which is helpful for identifying dependencies in .NET applications.

Sources: [Dependencies/Program.cs:711-721](), [Dependencies/Program.cs:729-757]()

## Implementation Details

The CLI tool leverages several key interfaces and classes:

1. `IPrettyPrintable` - Base interface for all analysis components that can output their results
2. `BinaryCache` - Singleton class that manages loading PE files without locking them
3. `PeDependencies` - Core class that builds and analyzes the dependency tree
4. `ModuleSearchStrategy` - Enum that tracks how dependencies were located (ApiSet, SxS, Known DLLs, etc.)

The program flow starts in `Main()`, which:
1. Initializes the phlib native library
2. Parses command line arguments
3. Enables the binary cache if requested
4. Loads the target PE file
5. Executes the requested analysis command
6. Outputs the results in the desired format

Sources: [Dependencies/Program.cs:821-890](), [DependenciesLib/BinaryCache.cs:17-52]()

---

For more detailed information on core components like the dependency analysis engine, see [PE Analysis Core (DependenciesLib)](#2.3) and [Native Bridge (ClrPhlib)](#2.4).

---

# Page: GUI Tool (DependenciesGui.exe)

# GUI Tool (DependenciesGui.exe)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/MainWindow.xaml](DependenciesGui/MainWindow.xaml)
- [DependenciesGui/MainWindow.xaml.cs](DependenciesGui/MainWindow.xaml.cs)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/SearchFolder.xaml](DependenciesGui/SearchFolder.xaml)
- [DependenciesGui/SearchFolder.xaml.cs](DependenciesGui/SearchFolder.xaml.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)

</details>



DependenciesGui.exe is the graphical user interface component of the Dependencies project. It provides a rich visual interface for analyzing PE (Portable Executable) file dependencies on Windows, allowing users to inspect module dependency trees, imports, exports, and module details. This document describes the architecture, components, and functionality of the GUI tool.

For information about the command-line interface, see [CLI Tool (Dependencies.exe)](#2.1). For details about the core dependency analysis functionality, see [PE Analysis Core (DependenciesLib)](#2.3).

## 1. Overview

DependenciesGui is a WPF application that uses a tabbed interface to analyze multiple PE files simultaneously. It displays a comprehensive view of module dependencies, including hierarchical trees, detailed module information, and import/export tables.

### 1.1 Key Features

- Graphical dependency tree visualization
- Detailed module information (machine type, imports, exports, etc.)
- Import and export table views with filtering
- Customizable DLL search paths
- API Set resolution visualization
- Detection of delay-loaded DLLs, missing imports, and other special cases
- Support for CLR assembly references
- Tab-based interface with drag and dock capabilities

### 1.2 Main Components

The following diagram shows the main components of the GUI tool and their relationships:

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
    }
    
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +string WorkingDirectory
        +List~string~ CustomSearchFolders
        +InitializeView()
        +ConstructDependencyTree()
    }
    
    class DllTreeView {
        +Items
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
        +string ModuleFilePath
    }
    
    class DependencyModuleList {
        +SetModules()
        +AddModule()
    }
    
    class DependencyImportList {
        +SetImports()
    }
    
    class DependencyExportList {
        +SetExports()
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImport~ Imports
        +List~PeExport~ Exports
    }
    
    class SearchFolder {
        +ObservableCollection~SearchFolderItem~ SearchFolders
        +string WorkingDirectory
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" DependencyModuleList : contains
    DependencyWindow "1" *-- "1" DependencyImportList : contains
    DependencyWindow "1" *-- "1" DependencyExportList : contains
    DllTreeView "1" *-- "*" ModuleTreeViewItem : contains
    ModuleTreeViewItem "1" --> "1" DisplayModuleInfo : references
    DependencyModuleList "1" --> "*" DisplayModuleInfo : displays
    MainWindow "1" --> "0..1" SearchFolder : configures
    DependencyWindow "1" --> "1" SearchFolder : provides data to
```

Sources: [DependenciesGui/MainWindow.xaml.cs:83-175](), [DependenciesGui/DependencyWindow.xaml.cs:513-607](), [DependenciesGui/Models/ModuleInfo.cs:148-202](), [DependenciesGui/SearchFolder.xaml.cs:48-76]()

## 2. Application Architecture

### 2.1 Main Window

The MainWindow class serves as the entry point of the application and manages the tabbed interface. It uses the Dragablz library to provide tab control with docking capabilities, allowing users to:
- Open multiple PE files in separate tabs
- Tear off tabs into separate windows
- Dock windows back together

```mermaid
flowchart TD
    Start([Application Start]) --> MainWindow["MainWindow
    (Application Container)"]
    MainWindow --> TabControl["TabablzControl
    (Tab Management)"]
    MainWindow --> RecentFiles["Recent Files List"]
    MainWindow --> Settings["User Settings"]
    
    TabControl --> DependencyWindow1["DependencyWindow Tab 1"]
    TabControl --> DependencyWindow2["DependencyWindow Tab 2"]
    TabControl --> DependencyWindowN["DependencyWindow Tab N"]
    
    RecentFiles --> OpenFile["Open Recent File"]
    OpenFile --> NewDependencyWindow["Create New DependencyWindow"]
    NewDependencyWindow --> TabControl
    
    FileDialog["Open File Dialog"] --> NewDependencyWindow
    DragDrop["Drag and Drop File"] --> NewDependencyWindow
```

Sources: [DependenciesGui/MainWindow.xaml.cs:83-175](), [DependenciesGui/MainWindow.xaml:1-208]()

The MainWindow provides several ways to open files:
- File menu with Open command (Ctrl+O)
- Recent files list
- Drag and drop of PE files
- Command-line arguments at startup

### 2.2 Dependency Analysis Window

Each open PE file is represented by a DependencyWindow, which is implemented as a TabItem. The DependencyWindow is responsible for:
- Loading and analyzing the PE file
- Building and displaying the dependency tree
- Showing module information, imports, and exports

The window is divided into three main sections:
1. Dependency tree view (left)
2. Import/Export views (right)
3. Module list (bottom)

```mermaid
flowchart TB
    subgraph DependencyWindow["DependencyWindow"]
        direction TB
        subgraph TopSection["Top Section"]
            direction LR
            DllTreeView["Dependency Tree View"] --- GridSplitter1["|"]
            GridSplitter1 --- ImportExportSection["Import/Export Section"]
            
            subgraph ImportExportSection
                direction TB
                ImportList["Import List"] --- GridSplitter2["-"]
                GridSplitter2 --- ExportList["Export List"]
            end
        end
        
        GridSplitter3["-"] --- BottomSection["Bottom Section"]
        
        subgraph BottomSection
            ModulesList["Modules List"]
        end
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml:1-225]()

### 2.3 Module Processing Workflow

When a PE file is opened, the DependencyWindow performs the following operations:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant DependencyWindow
    participant BinaryCache
    participant BackgroundWorker
    participant TreeView
    
    User->>MainWindow: Open PE file
    MainWindow->>DependencyWindow: Create new tab
    DependencyWindow->>BinaryCache: Load binary
    BinaryCache-->>DependencyWindow: Return PE object
    
    DependencyWindow->>DependencyWindow: Initialize view
    DependencyWindow->>BackgroundWorker: Process PE in background
    
    BackgroundWorker->>BackgroundWorker: Process PE imports
    BackgroundWorker->>BackgroundWorker: Resolve dependencies
    BackgroundWorker->>BackgroundWorker: Handle special cases (API sets, CLR, etc.)
    
    BackgroundWorker-->>DependencyWindow: Return processed imports
    DependencyWindow->>TreeView: Build dependency tree
    DependencyWindow->>ModulesList: Populate module list
    
    DependencyWindow-->>MainWindow: Display analysis
    MainWindow-->>User: Show dependency information
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:530-987]()

## 3. Key Components

### 3.1 Dependency Tree View

The dependency tree view shows the hierarchical relationship between the analyzed PE file and all its dependencies. It is implemented using a TreeView with custom ModuleTreeViewItem nodes.

#### 3.1.1 Tree Node Structure

Each node in the tree represents a module (DLL or EXE) and has the following features:
- Icon representing the module type
- Overlay icons for special cases (delay load, missing, etc.)
- Error indicators for modules with issues
- Context menu with actions

The tree construction behavior can be configured to:
- Child Only: Only show direct dependencies
- Recursive Only on Direct Imports: Recursively analyze only direct imports
- Recursive: Fully analyze all dependencies recursively

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-102](), [DependenciesGui/DependencyWindow.xaml:42-175]()

#### 3.1.2 Module Tree View Item

The ModuleTreeViewItem class extends TreeViewItem to provide specialized functionality for dependency tree nodes:

```mermaid
classDiagram
    class TreeViewItem {
        +Header
        +IsExpanded
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +ModuleTreeViewItem ParentModule
        +bool HasErrors
        +bool HasChildErrors
        +string ModuleFilePath
        +string Tooltip
        +ModuleFlag Flags
        +VerifyModuleImports()
        +OpenPeviewer()
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImportDll~ Imports
        +List~PeExport~ Exports
        +string Status
    }
    
    TreeViewItem <|-- ModuleTreeViewItem
    ModuleTreeViewItem --> DisplayModuleInfo : contains
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:226-506]()

### 3.2 Module Information Display

The module list at the bottom of the window shows all modules involved in the dependency tree. It provides detailed information about each module, including:

| Column | Description |
|--------|-------------|
| Icon | Module icon with overlay for special cases |
| Module | Module name or full path |
| Machine | CPU architecture (i386, AMD64, etc.) |
| Type | Module type (DLL, Executable) |
| File Size | Size of the module file |
| Image Base | Base address where the module is loaded |
| Virtual Size | Size of the module in memory |
| Entry Point | Address of the module entry point |
| Subsystem | Windows subsystem (GUI, Console, etc.) |
| Subsystem Ver. | Subsystem version |
| Checksum | File checksum with validity indicator |

Sources: [DependenciesGui/DependencyModuleList.xaml:67-117](), [DependenciesGui/Models/ModuleInfo.cs:148-494]()

### 3.3 Import and Export Lists

The right side of the window is split between import and export lists:

#### 3.3.1 Import List

Shows the imports of the selected module:
- Function name
- Hint
- Type (import by name or ordinal)
- Ordinal value
- Delay load status

#### 3.3.2 Export List

Shows the exports of the selected module:
- Function name
- Ordinal
- Relative virtual address (RVA)
- Forwarded status

### 3.4 Custom Search Folders

The application allows customizing the search paths used to resolve DLL dependencies. This is managed through the SearchFolder dialog:

```mermaid
classDiagram
    class SearchFolder {
        +ObservableCollection~SearchFolderItem~ SearchFolders
        +string WorkingDirectory
        +EnsureSearchFolderHasDummyEntry()
    }
    
    class SearchFolderItem {
        +string Folder
        +bool IsEditable
        +bool Dummy
    }
    
    class DependencyWindow {
        +string WorkingDirectory
        +List~string~ CustomSearchFolders
    }
    
    SearchFolder --> SearchFolderItem : contains
    SearchFolder --> DependencyWindow : configures
```

Sources: [DependenciesGui/SearchFolder.xaml.cs:48-414](), [DependenciesGui/SearchFolder.xaml:1-169]()

## 4. Module Processing and Dependency Resolution

### 4.1 PE File Analysis

When a PE file is opened, the DependencyWindow performs the following steps:

1. Load the PE file using BinaryCache (prevents file locking)
2. Create a symbol provider for demangling
3. Extract SxS manifest entries
4. Initialize the API set schema
5. Create a root module for the PE file
6. Build the dependency tree

Sources: [DependenciesGui/DependencyWindow.xaml.cs:548-606]()

### 4.2 Dependency Tree Construction

The dependency tree is built recursively using a background worker to prevent UI freezing:

```mermaid
flowchart TD
    Start([Start Construction]) --> LoadPE[Load PE via BinaryCache]
    LoadPE --> ProcessPE[Process PE in Background]
    ProcessPE --> ExtractImports[Extract Imports]
    
    ExtractImports --> ForEachImport[For Each Import]
    ForEachImport --> ResolveImport[Resolve Import]
    ResolveImport --> CheckApiSet{Is ApiSet?}
    
    CheckApiSet -->|Yes| MarkApiSet[Mark as ApiSet]
    CheckApiSet -->|No| CheckLocation{Found?}
    
    MarkApiSet --> LookupApiSet[Lookup ApiSet Library]
    LookupApiSet --> CheckLocation
    
    CheckLocation -->|Yes| CheckDelayLoad{Is Delay Load?}
    CheckLocation -->|No| MarkNotFound[Mark as Not Found]
    
    CheckDelayLoad -->|Yes| MarkDelayLoad[Mark as Delay Load]
    CheckDelayLoad -->|No| NextImport[Process Next Import]
    
    MarkNotFound --> NextImport
    MarkDelayLoad --> NextImport
    
    NextImport --> AllProcessed{All Imports Done?}
    AllProcessed -->|No| ForEachImport
    AllProcessed -->|Yes| ProcessSpecial[Process Special Cases]
    
    ProcessSpecial --> ProcessAppInit[Process AppInit DLLs]
    ProcessAppInit --> ProcessCLR[Process CLR References]
    ProcessCLR --> CreateNodes[Create Tree Nodes]
    
    CreateNodes --> ApplyBehavior[Apply Tree Building Behavior]
    ApplyBehavior --> End([End Construction])
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:924-987](), [DependenciesGui/DependencyWindow.xaml.cs:613-673]()

### 4.3 Special Case Handling

The DependencyWindow handles several special cases during dependency analysis:

1. **API Sets**: Windows API Sets (api-ms-*, ext-ms-*) are resolved to their implementation DLLs
2. **AppInit DLLs**: DLLs loaded via the AppInit registry key when user32.dll is loaded
3. **CLR References**: .NET assembly references extracted from CLR-based executables
4. **Delay Loaded DLLs**: DLLs that are loaded on-demand rather than at startup

Sources: [DependenciesGui/DependencyWindow.xaml.cs:693-916]()

## 5. User Interface Features

### 5.1 Icons and Visual Indicators

The GUI uses several visual indicators to represent module states:

| Indicator | Meaning |
|-----------|---------|
| System icon | Native icon for the module type |
| Red overlay | Module could not be found |
| Orange overlay | A child dependency has errors |
| Hourglass overlay | Delay-loaded module |
| CLR reference overlay | .NET assembly reference |

Sources: [DependenciesGui/Shell32IconExtractor.cs:134-171](), [DependenciesGui/DependencyWindow.xaml:95-157]()

### 5.2 Context Menus

Various context menus provide additional functionality:

1. **Tree View Context Menu**:
   - Highlight matching module in list
   - Expand/collapse all nodes
   - Toggle full paths
   - Open module in separate window
   - View module in PE viewer

2. **Module List Context Menu**:
   - Highlight matching module in tree
   - Copy module information
   - View module search order
   - View module in PE viewer

Sources: [DependenciesGui/DependencyWindow.xaml:54-90](), [DependenciesGui/DependencyModuleList.xaml:23-62]()

### 5.3 Settings and Configuration

The application provides several settings that can be configured:

1. **Tree Building Behavior**:
   - Child Only
   - Recursive Only on Direct Imports
   - Recursive

2. **Display Options**:
   - Full paths
   - Undecorate C++ functions
   - Show status bar

3. **Binary Cache**:
   - Enable/disable to prevent file locking

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101](), [DependenciesGui/DependencyWindow.xaml.cs:108-160]()

## 6. Common Workflows

### 6.1 Opening and Analyzing a PE File

1. Open a PE file using File → Open, drag and drop, or from recent files
2. The dependency tree is automatically built and displayed
3. Click on modules in the tree to view their imports and exports
4. The module list at the bottom shows all modules involved

### 6.2 Configuring Search Paths

1. Select Options → Customize search folders
2. Add, edit, or remove search folders
3. Change the working directory if needed
4. Click OK to apply changes and re-analyze the PE file

### 6.3 Finding Modules with Issues

1. Look for modules with red or orange overlays in the tree
2. Click on these modules to view their status
3. Check the module list for detailed information
4. Use the module search order feature to understand why a module wasn't found

## 7. Conclusion

DependenciesGui.exe provides a powerful graphical interface for analyzing PE file dependencies on Windows. Its rich feature set and intuitive UI make it a valuable tool for developers, system administrators, and security researchers who need to understand the complex relationships between modules in Windows applications.

For information about the underlying dependency analysis core, see [PE Analysis Core (DependenciesLib)](#2.3). To learn about the command-line interface, see [CLI Tool (Dependencies.exe)](#2.1).

---

# Page: PE Analysis Core (DependenciesLib)

# PE Analysis Core (DependenciesLib)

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
- [DependenciesGui/DependenciesGui.csproj](DependenciesGui/DependenciesGui.csproj)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/DependenciesLib.csproj](DependenciesLib/DependenciesLib.csproj)
- [DependenciesLib/FindPeModule.cs](DependenciesLib/FindPeModule.cs)

</details>



DependenciesLib is the central library that provides core PE (Portable Executable) file analysis functionality for the Dependencies project. It handles all aspects of analyzing Windows executable and DLL files, including dependency resolution, binary caching, and module search strategies. This document describes the architecture and components of this core library, which serves as the foundation for both the CLI tool ([CLI Tool (Dependencies.exe)](#2.1)) and the GUI tool ([GUI Tool (DependenciesGui.exe)](#2.2)).

## Architecture Overview

DependenciesLib serves as a bridge between the user interfaces and the low-level PE analysis functionality provided by the [Native Bridge (ClrPhlib)](#2.4). It implements high-level PE analysis operations while delegating the actual PE parsing to ClrPhlib.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe\nCommand Line Interface"]
        GUI["DependenciesGui.exe\nGraphical Interface"]
    end
    
    subgraph "DependenciesLib"
        BinCache["BinaryCache\nManages PE file loading"]
        FindPe["FindPe\nDLL resolution logic"]
        PeDep["PeDependencies\nDependency analysis"]
        SxsManifest["SxsManifest\nSide-by-Side assembly support"]
    end
    
    subgraph "Native Bridge"
        ClrPhlib["ClrPhlib\nManaged C++ bridge"]
    end
    
    CLI --> BinCache
    CLI --> PeDep
    GUI --> BinCache
    GUI --> PeDep
    
    BinCache --> FindPe
    BinCache --> ClrPhlib
    FindPe --> SxsManifest
    PeDep --> BinCache
    
    style User_Interfaces fill:#f9f9f9,stroke:#333,stroke-width:1px
    style DependenciesLib fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Native_Bridge fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [DependenciesLib/DependenciesLib.csproj:85-96](), [ClrPhlib/include/ClrPhlib.h:144-205]()

## Core Components

### BinaryCache System

The BinaryCache is a critical component that solves the problem of file locking when analyzing PE files. When Windows loads a PE file for analysis, it typically locks the file, preventing other operations. The BinaryCache creates a local copy of the PE file in a dedicated cache directory and works with that copy instead.

```mermaid
classDiagram
    class BinaryCache {
        <<abstract>>
        +static InitializeBinaryCache(bool)
        +static LoadPe(string) PE
        +static ResolveModule(...) Tuple
        +static LookupApiSetLibrary(string) string
        +Load() void
        +Unload() void
        +GetBinary(string) PE
    }
    
    class BinaryCacheImpl {
        -Dictionary~string,PE~ BinaryDatabase
        -Dictionary~string,PE~ FilepathDatabase
        -List~string~ LruCache
        -string BinaryCacheFolderPath
        -int MaxBinaryCount
        +GetBinary(string) PE
        +Load() void
        +Unload() void
        -GetBinaryHash(string) string
        -UpdateLru(string) void
    }
    
    class BinaryNoCacheImpl {
        +GetBinary(string) PE
        +Load() void
        +Unload() void
    }
    
    BinaryCache <|-- BinaryCacheImpl
    BinaryCache <|-- BinaryNoCacheImpl
```

The BinaryCache operates as a singleton and provides two implementations:

1. **BinaryCacheImpl**: A full implementation that maintains an LRU (Least Recently Used) cache of PE files
2. **BinaryNoCacheImpl**: A simplified implementation that does not use caching, primarily for testing or scenarios where caching is not needed

#### Key Operations

- **Initialization**: The cache is initialized during application startup and uses the local application data folder to store cached files
- **Cache Management**: Implements LRU (Least Recently Used) caching strategy to limit memory usage
- **PE Loading**: Loads PE files through the cache to prevent locking the original files

Sources: [DependenciesLib/BinaryCache.cs:17-512](), [DependenciesGui/App.xaml.cs:76-79]()

### Module Resolution System

The FindPe class implements the logic for locating DLL dependencies, following Windows' DLL search order strategies.

```mermaid
flowchart TD
    Start["ResolveModule(PE rootPe, string moduleName)"] --> ApiSet{"Is ApiSet\nLibrary?"}
    
    ApiSet -->|"Yes"| ApiSetResolve["Resolve via ApiSetSchema"]
    ApiSet -->|"No"| SxsCheck{"Check SxS\nManifests"}
    
    ApiSetResolve --> FindDll["Find PE file\nvia search order"]
    
    SxsCheck -->|"Found"| SxsResolve["Return SxS path"]
    SxsCheck -->|"Not Found"| KnownDll{"Check in\nKnownDLLs?"}
    
    KnownDll -->|"Yes"| KnownDllPath["Return System32/SysWOW64 path"]
    KnownDll -->|"No"| SearchOrder["Search in order:\n1. Application directory\n2. System32/SysWOW64\n3. Windows directory\n4. Working directory\n5. PATH\n6. Custom folders"]
    
    KnownDllPath --> ReturnPE["Load and return PE"]
    SxsResolve --> ReturnPE
    SearchOrder --> ReturnPE
    
    ReturnPE --> End["Return Tuple<ModuleSearchStrategy, PE>"]
```

The module resolution implements the following search strategies, in order:

1. **SxS Manifests**: Check for entries in Side-by-Side manifests
2. **ApiSet Schema**: Resolve Windows API Set virtual DLLs
3. **KnownDLLs**: Check the system's list of known DLLs
4. **Application Directory**: Look in the same directory as the root PE
5. **System Directories**: Search in System32/SysWOW64 and Windows directories
6. **Working Directory**: Search in the current working directory
7. **PATH Environment**: Search in directories listed in the PATH environment variable
8. **Custom Search Folders**: Look in user-defined search paths

These strategies are represented in the `ModuleSearchStrategy` enum:

```
ModuleSearchStrategy:
  SxS                  = 0
  ApiSetSchema         = 1
  WellKnownDlls        = 2
  ApplicationDirectory = 3
  System32Folder       = 4
  WindowsFolder        = 5
  WorkingDirectory     = 6
  Environment          = 7
  AppInitDLL           = 8
  Fullpath             = 9
  ClrAssembly          = 10
  UserDefined          = 0xfe
  NOT_FOUND            = 0xff
  ROOT                 = -1
```

Sources: [DependenciesLib/FindPeModule.cs:11-255](), [DependenciesLib/BinaryCache.cs:74-124]()

### Dependency Analysis

The dependency analysis system builds a tree representation of a PE file's dependencies. It's centered around the `PeDependencies` class, which creates and manages the dependency tree.

```mermaid
classDiagram
    class PeDependencies {
        +PeDependencyItem Root
        +int MaxRecursion
        -PE RootPe
        -SxsEntries SxsEntriesCache
        -ModuleEntries ModulesCache
        -Dictionary ModulesVisited
        +Tuple ResolveModule(string)
        +bool isModuleCached(string, string)
        +PeDependencyItem GetModuleItem(...)
        +bool VisitModule(string, string)
    }
    
    class PeDependencyItem {
        +string ModuleName
        +string Filepath
        +ModuleSearchStrategy SearchStrategy
        +List~PeDependencyItem~ Dependencies
        -List~PeDependencyItem~ FullDependencies
        -List~PeDependencyItem~ ResolvedImports
        -List~ImportDll~ Imports
        -PeDependencies Root
        -int RecursionLevel
        +LoadPe()
        +ResolveDependencies()
        +bool IsNewModule()
    }
    
    class ModuleEntries {
        +PrettyPrint()
    }
    
    class ImportDll {
        +string Name
        +static ImportDll From(PeImportDll)
        +static ImportDll From(ModuleReference)
    }
    
    PeDependencies "1" *-- "1" PeDependencyItem : creates root
    PeDependencies "1" *-- "*" PeDependencyItem : manages
    PeDependencies "1" *-- "1" ModuleEntries : contains
    PeDependencyItem "1" *-- "*" ImportDll : contains
```

#### Dependency Resolution Process

1. **Initialization**: The process begins with creating a `PeDependencies` object for the root PE file
2. **Root Analysis**: The root's imports are analyzed
3. **Recursive Resolution**: For each import, the system:
   - Resolves the module path using FindPe
   - Checks if the module is already in the cache
   - Creates a PeDependencyItem for the module
   - Recursively analyzes its dependencies (up to MaxRecursion depth)
4. **Tree Building**: The result is a tree structure representing the dependency hierarchy

#### Key Classes

- **PeDependencies**: The main class that manages the entire dependency tree
- **PeDependencyItem**: Represents a single node in the dependency tree
- **ModuleEntries**: A collection of all resolved modules
- **ImportDll**: A simplified representation of an imported DLL

Sources: [Dependencies/Program.cs:374-689]()

## SxS Manifest Support

The Side-by-Side (SxS) manifest system is a critical part of modern Windows DLL resolution. DependenciesLib provides support for parsing and processing SxS manifests to resolve assembly dependencies correctly.

```mermaid
flowchart TD
    GetSxsEntries["GetSxsEntries(PE)"] --> ExtractManifest["Extract manifest from PE"]
    ExtractManifest --> ParseManifest["Parse manifest XML"]
    ParseManifest --> LookupAssemblyIdentity["Extract assembly identity elements"]
    LookupAssemblyIdentity --> BuildSxSEntries["Build SxSEntries collection"]
    BuildSxSEntries --> ResolvePaths["Resolve actual file paths"]
    ResolvePaths --> Return["Return SxSEntries"]
    
    subgraph "Assembly Resolution"
        ResolvePaths --> CheckWinSxS["Check Windows\\WinSxS"]
        ResolvePaths --> CheckWinSxSManifests["Check Windows\\WinSxS\\Manifests"]
        ResolvePaths --> CheckWinSxSAssembly["Check Windows\\WinSxS\\{assembly}"]
    end
```

SxS manifest processing allows Dependencies to correctly identify and locate assembly dependencies, which are essential for modern Windows applications.

Sources: [Dependencies/Program.cs:225-251]()

## Integration with User Interfaces

The DependenciesLib provides a simple and consistent API that's used by both the CLI and GUI interfaces.

### CLI Integration

The CLI tool uses DependenciesLib through these key steps:

1. Initialize the BinaryCache
2. Load the specified PE file
3. Create a PeDependencies object
4. Process dependencies with the specified recursion depth
5. Display the results in the requested format (text or JSON)

### GUI Integration

The GUI integrates with DependenciesLib through the Application class, which:

1. Initializes the BinaryCache on startup
2. Uses the LoadBinary method to load PE files through the cache
3. Creates and manages DependencyWindow objects for each PE analysis

Sources: [Dependencies/Program.cs:693-890](), [DependenciesGui/App.xaml.cs:49-70]()

## Summary

DependenciesLib serves as the core analysis engine for the Dependencies project, providing:

1. A PE binary caching system to prevent file locking
2. A comprehensive DLL resolution system that mimics Windows' search strategies
3. A dependency tree builder that analyzes PE file import relationships
4. SxS manifest processing for modern assembly resolution

The library bridges the gap between the user interfaces (CLI and GUI) and the low-level PE analysis functionality provided by ClrPhlib. It implements the business logic that makes Dependencies a valuable tool for understanding and troubleshooting PE file dependencies.

---

# Page: Native Bridge (ClrPhlib)

# Native Bridge (ClrPhlib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/ClrPhlib.vcxproj](ClrPhlib/ClrPhlib.vcxproj)
- [ClrPhlib/include/ApiSet.h](ClrPhlib/include/ApiSet.h)
- [ClrPhlib/include/ClrPhlib.h](ClrPhlib/include/ClrPhlib.h)
- [ClrPhlib/include/UnmanagedPh.h](ClrPhlib/include/UnmanagedPh.h)
- [ClrPhlib/src/managed/PE.cpp](ClrPhlib/src/managed/PE.cpp)
- [ClrPhlib/src/managed/PeExport.cpp](ClrPhlib/src/managed/PeExport.cpp)
- [ClrPhlib/src/managed/PeImport.cpp](ClrPhlib/src/managed/PeImport.cpp)
- [ClrPhlib/src/managed/Phlib.cpp](ClrPhlib/src/managed/Phlib.cpp)
- [ClrPhlib/src/unmanaged/UnmanagedPE.cpp](ClrPhlib/src/unmanaged/UnmanagedPE.cpp)
- [third_party/Dragablz/Dragablz/Dragablz.net45.csproj](third_party/Dragablz/Dragablz/Dragablz.net45.csproj)
- [third_party/demumble/demumble.vcxproj](third_party/demumble/demumble.vcxproj)
- [third_party/demumble/demumble.vcxproj.filters](third_party/demumble/demumble.vcxproj.filters)
- [third_party/llvm-demangle/llvm-demangle.vcxproj](third_party/llvm-demangle/llvm-demangle.vcxproj)
- [third_party/phlib/phlib.vcxproj](third_party/phlib/phlib.vcxproj)

</details>



## Purpose and Scope

The Native Bridge (ClrPhlib) is a managed C++ component that provides an interface between the .NET code in the Dependencies project and native Windows APIs for PE (Portable Executable) file analysis. It serves as a critical translation layer that enables the application to analyze binary files while maintaining the benefits of a .NET-based architecture.

ClrPhlib wraps the functionality of several native libraries:
- `phlib`: The core PE parsing library from the Process Hacker project
- `demumble`: For C++ symbol demangling
- `llvm-demangle`: Alternative demangler for different symbol formats

For information about how PE files are analyzed at a higher level, see [PE Analysis Core (DependenciesLib)](#2.3).

Sources: [ClrPhlib/include/ClrPhlib.h:1-15](), [ClrPhlib/ClrPhlib.vcxproj:29-35]()

## Architecture Overview

### ClrPhlib in the Dependencies Project

The diagram below shows how ClrPhlib fits into the broader Dependencies project architecture:

```mermaid
flowchart TB
    subgraph UserInterfaces["User Interfaces"]
        CLI["Dependencies.exe"]
        GUI["DependenciesGui.exe"]
    end
    
    subgraph CoreLibraries["Core Libraries"]
        DL["DependenciesLib"]
        BC["BinaryCache"]
        FindPe["DLL Resolver"]
    end
    
    subgraph NativeBridge["Native Bridge (ClrPhlib)"]
        CP["ClrPhlib Bridge"]
        PE["PE Class"]
        PeImport["PeImport/PeExport Classes"]
        ApiSet["ApiSetSchema"]
    end
    
    subgraph NativeLibraries["Native Libraries"]
        phlib["phlib"]
        demumble["demumble"]
        llvm["llvm-demangle"]
    end
    
    CLI --> DL
    GUI --> DL
    
    DL --> BC
    DL --> FindPe
    DL --> CP
    
    BC --> CP
    
    CP --> PE
    CP --> PeImport
    CP --> ApiSet
    
    PE --> phlib
    PeImport --> phlib
    ApiSet --> phlib
    CP --> demumble
    CP --> llvm
```

Sources: [ClrPhlib/include/ClrPhlib.h:44-205](), [ClrPhlib/ClrPhlib.vcxproj:140-173]()

### Managed-to-Native Bridge Pattern

ClrPhlib implements a bridge pattern between managed and native code. For each managed class, there is typically a corresponding native implementation that performs the actual work:

```mermaid
flowchart TD
    subgraph ManagedCode[".NET Managed Code"]
        DependenciesLib["DependenciesLib (.NET)"]
        BinaryCache["BinaryCache"]
    end
    
    subgraph Bridge["ClrPhlib Bridge"]
        PE["PE (Managed C++)"]
        Phlib["Phlib (Static Class)"]
        SymProvider["PhSymbolProvider"]
    end
    
    subgraph NativeCode["Native Code"]
        UnmanagedPE["UnmanagedPE (C++)"]
        PhApi["phlib API"]
        Demanglers["Symbol Demanglers"]
    end
    
    DependenciesLib --> BinaryCache
    BinaryCache --> PE
    
    PE --> UnmanagedPE
    PE --> Phlib
    Phlib --> PhApi
    SymProvider --> Demanglers
    
    UnmanagedPE --> PhApi
```

Sources: [ClrPhlib/include/ClrPhlib.h:145-196](), [ClrPhlib/include/UnmanagedPh.h:7-46]()

## Key Components

### ClrPhlib Class Hierarchy

The diagram below illustrates the main classes in ClrPhlib and their relationships:

```mermaid
classDiagram
    class PE {
        +String^ Filepath
        +Boolean LoadSuccessful
        +PeProperties^ Properties
        +Load() Boolean
        +Unload() void
        +GetExports() List~PeExport~
        +GetImports() List~PeImportDll~
        +GetManifest() String^
        +IsWow64Dll() Boolean
    }
    
    class UnmanagedPE {
        +PH_MAPPED_IMAGE m_PvMappedImage
        +PH_MAPPED_IMAGE_EXPORTS m_PvExports
        +PH_MAPPED_IMAGE_IMPORTS m_PvImports
        +LoadPE(LPWSTR) bool
        +UnloadPE() void
        +GetPeManifest() bool
    }
    
    class PeImport {
        +UInt16 Hint
        +UInt16 Ordinal
        +String^ Name
        +String^ ModuleName
        +Boolean ImportByOrdinal
        +Boolean DelayImport
    }
    
    class PeImportDll {
        +Int64 Flags
        +String^ Name
        +Int64 NumberOfEntries
        +List~PeImport~ ImportList
        +IsDelayLoad() bool
    }
    
    class PeExport {
        +UInt16 Ordinal
        +String^ Name
        +Boolean ExportByOrdinal
        +Int64 VirtualAddress
        +String^ ForwardedName
    }
    
    class Phlib {
        +static InitializePhLib() bool
        +static GetKnownDlls() List~String~
        +static GetApiSetSchema() ApiSetSchema^
    }
    
    class ApiSetSchema {
        +GetAll() List~KeyValuePair~
        +Lookup(String^) ApiSetTarget^
    }
    
    PE o-- UnmanagedPE : Contains
    PE o-- "many" PeImportDll : Retrieves
    PE o-- "many" PeExport : Retrieves
    PeImportDll o-- "many" PeImport : Contains
    PE --> Phlib : Uses
    Phlib --> ApiSetSchema : Creates
```

Sources: [ClrPhlib/include/ClrPhlib.h:68-205]()

### PE Class

The `PE` class is the primary interface for PE file analysis. It wraps an instance of `UnmanagedPE` which does the actual work of parsing PE files through phlib.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PE as "PE Class"
    participant UPE as "UnmanagedPE"
    participant phlib as "phlib API"
    
    Client->>+PE: Create PE(filepath)
    PE->>+UPE: Create UnmanagedPE()
    UPE-->>-PE: Instance created
    PE-->>-Client: Instance created
    
    Client->>+PE: Load()
    PE->>+UPE: LoadPE(filepath)
    UPE->>+phlib: PhLoadMappedImage()
    phlib-->>-UPE: Status
    UPE-->>-PE: Success/failure
    
    alt if load successful
        PE->>PE: InitProperties()
    end
    
    PE-->>-Client: Success/failure
    
    Client->>+PE: GetImports()
    
    alt if not initialized
        PE->>+UPE: PhGetMappedImageImports()
        UPE->>+phlib: Process imports
        phlib-->>-UPE: Raw import data
        UPE-->>-PE: PH_MAPPED_IMAGE_IMPORTS
        
        PE->>+UPE: PhGetMappedImageDelayImports()
        UPE->>+phlib: Process delay imports
        phlib-->>-UPE: Raw delay import data
        UPE-->>-PE: PH_MAPPED_IMAGE_IMPORTS
        
        PE->>PE: Create PeImportDll objects
    end
    
    PE-->>-Client: List<PeImportDll^>
    
    Client->>+PE: Unload()
    PE->>+UPE: UnloadPE()
    UPE->>+phlib: PhUnloadMappedImage()
    phlib-->>-UPE: Complete
    UPE-->>-PE: Complete
    PE-->>-Client: Complete
```

Key methods:
- `Load()`: Maps the PE file into memory using phlib
- `GetImports()`: Extracts import table (both standard and delay-load)
- `GetExports()`: Extracts export table
- `GetManifest()`: Extracts embedded manifest
- `IsWow64Dll()`: Detects if the PE is 32-bit

Sources: [ClrPhlib/src/managed/PE.cpp:9-216](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:9-88]()

### Phlib Static Class

The `Phlib` static class provides utility methods for initializing the phlib library and accessing system information:

| Method | Description |
|--------|-------------|
| `InitializePhLib()` | Initializes the phlib library, must be called before any other functions |
| `GetKnownDlls()` | Returns a list of DLLs in the Windows KnownDLLs registry key |
| `GetApiSetSchema()` | Returns the ApiSet schema for the current Windows version |

Sources: [ClrPhlib/src/managed/Phlib.cpp:18-31](), [ClrPhlib/src/managed/Phlib.cpp:98-105]()

### ApiSet Schema Resolution

The ApiSet schema is a Windows feature that provides DLL redirection. ClrPhlib includes robust support for parsing and querying the ApiSet schema across different Windows versions:

```mermaid
flowchart TD
    subgraph ApiSetResolution["ApiSet Schema Resolution"]
        GetSchema["GetApiSetSchema()"]
        Parse["ParseApiSetSchema()"]
        
        subgraph VersionSpecific["Version-Specific Parsers"]
            V2["GetApiSetSchemaV2\n(Windows 7)"]
            V4["GetApiSetSchemaV4\n(Windows 8.1)"]
            V6["GetApiSetSchemaV6\n(Windows 10+)"]
        end
        
        Lookup["Lookup(name)"]
    end
    
    GetSchema --> Parse
    Parse --> CheckVersion{"Check Schema\nVersion"}
    CheckVersion --> |"Version 2"| V2
    CheckVersion --> |"Version 4"| V4
    CheckVersion --> |"Version 6"| V6
    
    V2 --> SchemaObject["Create Schema Object"]
    V4 --> SchemaObject
    V6 --> SchemaObject
    
    SchemaObject --> Lookup
    Lookup --> |"e.g., api-ms-win-core-..."| ProcessName["1. Convert to lowercase\n2. Remove api- prefix\n3. Binary search in schema"]
    ProcessName --> ReturnTargets["Return matching\nDLL target(s)"]
```

The ApiSet resolution process:
1. Retrieves the ApiSet schema from the current process's PEB
2. Determines the schema version (2, 4, or 6)
3. Parses the schema into a managed representation
4. Provides lookup functionality to resolve ApiSet names to their actual DLL implementations

Sources: [ClrPhlib/src/managed/Phlib.cpp:314-359](), [ClrPhlib/include/ApiSet.h:8-114]()

## Import and Export Handling

ClrPhlib provides structures for working with PE imports and exports:

### PeImport and PeImportDll

The `PeImport` class represents a single imported function:
- `Name`: Function name
- `ModuleName`: DLL the function is imported from
- `Ordinal`: Function ordinal (if imported by ordinal)
- `ImportByOrdinal`: Flag indicating if the import is by ordinal
- `DelayImport`: Flag indicating if this is a delay-loaded import

The `PeImportDll` class represents a DLL from which functions are imported:
- `Name`: Name of the imported DLL
- `NumberOfEntries`: Number of functions imported from this DLL
- `ImportList`: List of `PeImport` objects
- `IsDelayLoad()`: Method to check if this is a delay-loaded DLL

Sources: [ClrPhlib/include/ClrPhlib.h:68-104](), [ClrPhlib/src/managed/PeImport.cpp:9-106]()

### PeExport

The `PeExport` class represents a single exported function:
- `Name`: Function name
- `Ordinal`: Export ordinal
- `ExportByOrdinal`: Flag indicating if exported by ordinal only
- `VirtualAddress`: RVA of the exported function
- `ForwardedName`: Target name if this is a forwarded export

Sources: [ClrPhlib/include/ClrPhlib.h:106-119](), [ClrPhlib/src/managed/PeExport.cpp:7-58]()

## Native Library Integration

ClrPhlib integrates with several native libraries:

| Library | Purpose | Integration Point |
|---------|---------|-------------------|
| `phlib` | PE file parsing and analysis | Core functionality for PE analysis |
| `demumble` | C++ symbol demangling | Used for demangling C++ symbols |
| `llvm-demangle` | Alternative symbol demangling | Provides additional demangling capabilities |

The project configuration links these libraries statically:

```
AdditionalDependencies=$(OutputPath)\phlib.lib;$(OutputPath)\demumble.lib;$(OutputPath)\llvm-demangle.lib;bcrypt.lib;
```

Sources: [ClrPhlib/ClrPhlib.vcxproj:151-152](), [ClrPhlib/ClrPhlib.vcxproj:169-170](), [ClrPhlib/ClrPhlib.vcxproj:185-186]()

## Architecture Considerations

ClrPhlib uses C++/CLI (Common Language Infrastructure) to bridge between managed .NET code and native C++ code. This allows it to leverage:

1. Managed memory and exception handling from .NET
2. Direct access to native Windows APIs and data structures
3. Integration with native libraries without P/Invoke overhead

Key architectural patterns in ClrPhlib include:

1. **Wrapper Pattern**: Managed classes wrapping native implementations
2. **Facade Pattern**: Simplified interfaces hiding complex native functions
3. **Factory Methods**: Static methods that create and initialize complex objects

Sources: [ClrPhlib/ClrPhlib.vcxproj:40-43](), [ClrPhlib/include/ClrPhlib.h:3-13]()

## Integration with DependenciesLib

The Dependencies project's main .NET library (DependenciesLib) interacts with ClrPhlib primarily through the `PE` class. The typical usage pattern is:

1. Create a `PE` instance with a file path
2. Call `Load()` to parse the PE file
3. Use methods like `GetImports()` and `GetExports()` to analyze the PE
4. Call `Unload()` when finished to release file handles

This integration allows the Dependencies application to maintain a clean .NET architecture while still having full access to the powerful PE analysis capabilities of native Windows APIs.

Sources: [ClrPhlib/include/ClrPhlib.h:145-205]()

---

# Page: Core Components

# Core Components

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



This document provides an overview of the key components that make up the core functionality of the Dependencies project. These components handle the essential operations for analyzing PE files and their dependencies, forming the foundation upon which both the CLI and GUI tools operate. For information about the CLI and GUI tools specifically, see [CLI Tool (Dependencies.exe)](#2.1) and [GUI Tool (DependenciesGui.exe)](#2.2).

## Overview of Core Components

```mermaid
graph TD
    subgraph "Core Components"
        BC["BinaryCache"]
        PEA["PE Analysis"]
        DR["Dependency Resolution"]
        ASR["API Set Resolution"]
        SX["SxS Manifest Processing"]
        SD["Symbol Demangling"]
    end
    
    BC --> PEA
    PEA --> DR
    DR --> ASR
    DR --> SX
    PEA --> SD
    
    subgraph "System Interactions"
        FS["File System"]
        WL["Windows Loader Logic"]
        WR["Windows Registry"]
    end
    
    BC --- FS
    DR --- WL
    ASR --- WR
    
    subgraph "User Interfaces"
        CLI["CLI Tool"]
        GUI["GUI Tool"]
    end
    
    CLI --> BC
    CLI --> PEA
    GUI --> BC
    GUI --> PEA
```

The diagram above shows the main components and their relationships. These core components provide all the functionality needed to analyze PE files, resolve their dependencies, and present the results to users.

Sources: 
- [DependenciesLib/BinaryCache.cs]()
- [ClrPhlib/include/ClrPhlib.h]()
- [Dependencies/Program.cs]()

## Binary Cache

The Binary Cache component solves one of the primary challenges in PE file analysis: preventing file locking. When a PE file is directly mapped into memory for analysis, it remains locked by the process until the application closes. The Binary Cache addresses this by creating copies of the files in a designated cache location.

```mermaid
classDiagram
    class BinaryCache {
        <<abstract>>
        +static BinaryCache Instance
        +static void InitializeBinaryCache(bool UseCache)
        +static PE LoadPe(string)
        +static Tuple~ModuleSearchStrategy,PE~ ResolveModule(string)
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
        +override PE GetBinary(string)
        +override void Load()
        +override void Unload()
    }
    
    class BinaryNoCacheImpl {
        +override PE GetBinary(string)
        +override void Load()
        +override void Unload()
    }
    
    BinaryCache <|-- BinaryCacheImpl
    BinaryCache <|-- BinaryNoCacheImpl
```

Sources:
- [DependenciesLib/BinaryCache.cs:17-56]()
- [DependenciesLib/BinaryCache.cs:291-512]()

### Cache Implementation Details

The Binary Cache uses a singleton pattern to ensure it's accessible throughout the application. It provides two implementations:

1. **BinaryCacheImpl**: Creates copies of PE files in the `%LocalAppData%\Dependencies\BinaryCache\[platform]` directory.
2. **BinaryNoCacheImpl**: Directly loads PE files without caching, which is faster but locks the files.

```mermaid
sequenceDiagram
    participant App as Application
    participant BC as BinaryCache
    participant FS as FileSystem
    participant PE as PE Analyzer

    App->>BC: LoadPe(filepath)
    alt Cache Enabled
        BC->>FS: Check if in cache
        alt File already in cache
            FS-->>BC: Return cached file path
        else File not in cache
            BC->>FS: Copy to cache directory
            FS-->>BC: Return cached file path
        end
        BC->>PE: Load from cached path
    else Cache Disabled
        BC->>PE: Load file directly
    end
    PE-->>BC: Return PE object
    BC-->>App: Return PE object
```

When enabled, the Binary Cache component:
1. Computes a hash for each PE file
2. Stores a copy in the cache directory with the hash as the filename
3. Maintains an LRU (Least Recently Used) list to manage cache size
4. Upon application exit, cleans up older cached files

Sources:
- [DependenciesLib/BinaryCache.cs:402-457]()
- [DependenciesGui/App.xaml.cs:49-70]()

### Configuration

The Binary Cache can be enabled or disabled through application settings:

```mermaid
flowchart TD
    Start([Initialization]) --> CheckConfig{"BinaryCacheOption.GetGlobalBehaviour()"}
    CheckConfig -->|"Yes (prevents file locking)"| CreateCache["Create BinaryCacheImpl"]
    CheckConfig -->|"No (faster, but locks DLLs)"| CreateNoCache["Create BinaryNoCacheImpl"]
    CreateCache --> Initialize["Initialize Cache"]
    CreateNoCache --> Initialize
    Initialize --> End([End])
```

Sources:
- [DependenciesLib/BinaryCache.cs:38-54]()
- [DependenciesGui/DependencyWindow.xaml.cs:108-160]()

## PE File Analysis

The PE (Portable Executable) analysis component is responsible for parsing Windows executable files and extracting their metadata. It bridges between the high-level C# code and the low-level PE format using ClrPhlib.

```mermaid
classDiagram
    class PE {
        +string Filepath
        +bool LoadSuccessful
        +PeProperties Properties
        -UnmanagedPE* m_Impl
        -List~PeImportDll~ m_Imports
        -List~PeExport~ m_Exports
        +bool Load()
        +void Unload()
        +bool IsWow64Dll()
        +bool IsArm32Dll()
        +string GetProcessor()
        +List~PeExport~ GetExports()
        +List~PeImportDll~ GetImports()
        +String GetManifest()
    }
    
    class UnmanagedPE {
        -bool m_bImageLoaded
        +PH_MAPPED_IMAGE m_PvMappedImage
        +PH_MAPPED_IMAGE_EXPORTS m_PvExports
        +PH_MAPPED_IMAGE_IMPORTS m_PvImports
        +PH_MAPPED_IMAGE_IMPORTS m_PvDelayImports
        +bool LoadPE(LPWSTR)
        +void UnloadPE()
        +bool GetPeManifest(BYTE**, INT*)
    }
    
    class PeProperties {
        +Int16 Machine
        +DateTime Time
        +Int16 Magic
        +Int64 ImageBase
        +Int32 SizeOfImage
        +Int64 EntryPoint
        +Int32 Checksum
        +Boolean CorrectChecksum
        +Int16 Subsystem
        +Tuple~Int16,Int16~ SubsystemVersion
        +Int16 Characteristics
        +Int16 DllCharacteristics
        +UInt64 FileSize
    }
    
    PE --> UnmanagedPE : "uses"
    PE --> PeProperties : "contains"
```

Sources:
- [ClrPhlib/include/ClrPhlib.h:145-205]()
- [ClrPhlib/src/managed/PE.cpp:9-216]()
- [ClrPhlib/include/UnmanagedPh.h:10-46]()

### PE Loading Process

The PE loading process involves several steps:

1. Creating a new PE object with the file path
2. Memory mapping the file (using a cached copy if Binary Cache is enabled)
3. Parsing the NT headers and initializing the PE properties
4. On-demand extraction of imports, exports, and other metadata

```mermaid
sequenceDiagram
    participant App as Application
    participant BC as BinaryCache
    participant PE as PE Class
    participant UPE as UnmanagedPE
    
    App->>BC: LoadBinary(path)
    BC->>PE: new PE(filepath)
    PE->>UPE: new UnmanagedPE()
    PE->>UPE: LoadPE(filepath)
    UPE->>UPE: PhLoadMappedImage()
    PE->>PE: InitProperties()
    
    opt When needed
        App->>PE: GetImports()
        PE->>UPE: PhGetMappedImageImports()
        UPE-->>PE: Return imports
        
        App->>PE: GetExports()
        PE->>UPE: PhGetMappedImageExports()
        UPE-->>PE: Return exports
        
        App->>PE: GetManifest()
        PE->>UPE: GetPeManifest()
        UPE-->>PE: Return manifest
    end
```

Sources:
- [ClrPhlib/src/managed/PE.cpp:32-52]()
- [ClrPhlib/src/managed/PE.cpp:106-132]()
- [ClrPhlib/src/managed/PE.cpp:135-165]()
- [ClrPhlib/src/managed/PE.cpp:169-192]()

### PE Imports and Exports

The PE class provides methods to extract and analyze imports and exports from PE files:

```mermaid
classDiagram
    class PeImport {
        +UInt16 Hint
        +UInt16 Ordinal
        +String Name
        +String ModuleName
        +Boolean ImportByOrdinal
        +Boolean DelayImport
    }
    
    class PeImportDll {
        +Int64 Flags
        +String Name
        +Int64 NumberOfEntries
        +List~PeImport~ ImportList
        +bool IsDelayLoad()
    }
    
    class PeExport {
        +UInt16 Ordinal
        +String Name
        +Boolean ExportByOrdinal
        +Int64 VirtualAddress
        +String ForwardedName
    }
    
    PeImportDll "1" *-- "*" PeImport
```

Sources:
- [ClrPhlib/include/ClrPhlib.h:68-104]()
- [ClrPhlib/include/ClrPhlib.h:106-120]()
- [ClrPhlib/src/managed/PeImport.cpp:9-106]()
- [ClrPhlib/src/managed/PeExport.cpp:7-58]()

## Dependency Resolution

The dependency resolution component is responsible for locating the DLLs that a PE file depends on, implementing the same search order as the Windows loader.

```mermaid
flowchart TD
    Start([Module Name]) --> WrapCheck{"Need extension?"}
    WrapCheck -->|Yes| AddDllExt["Add .dll extension"]
    WrapCheck -->|No| ApiSetCheck
    AddDllExt --> ApiSetCheck
    
    ApiSetCheck{"Is ApiSet\n(api-*/ext-*)?"}
    ApiSetCheck -->|Yes| ApiSetSchema["Resolve via ApiSet schema"]
    ApiSetCheck -->|No| SearchLocations
    
    ApiSetSchema --> FoundCheck
    
    SearchLocations["FindPeFromDefault()"]
    SearchLocations --> FoundCheck{"Module found?"}
    
    FoundCheck -->|Yes| LoadModule["Load PE via LoadPe()"]
    FoundCheck -->|No| ReturnNull["Return null PE"]
    
    LoadModule --> ReturnResult["Return Module + Location"]
    ReturnNull --> ReturnResult
```

Sources:
- [DependenciesLib/BinaryCache.cs:94-124]()
- [DependenciesGui/DependencyWindow.xaml.cs:613-673]()

### Search Order Strategies

Dependencies implements the standard Windows module search order with several strategies, represented by the `ModuleSearchStrategy` enumeration:

| Strategy | Description |
| -------- | ----------- |
| ROOT | The original PE being analyzed |
| NOT_FOUND | Module could not be located |
| KnownDll | Found in the system's Known DLLs list |
| ApiSetSchema | Resolved through Windows API Set schema |
| System32 | Found in System32 or SysWOW64 directory |
| ApplicationDirectory | Found in the same directory as the PE |
| SxS | Resolved through Windows Side-by-Side assembly |
| WindowsDirectory | Found in the Windows directory |
| CustomSearchPath | Found in user-specified search paths |
| WorkingDirectory | Found in the current working directory |
| PATH | Found in a directory in the PATH environment variable |
| ClrAssembly | Resolved as a CLR assembly reference |
| AppInitDLL | Loaded via the AppInit_DLLs mechanism |

The search priority follows this order, stopping at the first location where the module is found.

Sources:
- [DependenciesLib/BinaryCache.cs:74-124]()
- [DependenciesGui/DependencyWindow.xaml.cs:627-673]()

### Module Information Representation

Module information is represented by a hierarchy of classes:

```mermaid
classDiagram
    class DisplayModuleInfo {
        +string _Name
        +string _Filepath
        +ModuleFlag _Flags
        +ModuleInfo _Info
        +virtual string ModuleName
        +virtual string Filepath
        +virtual List~PeImportDll~ Imports
        +virtual List~PeExport~ Exports
        +virtual string Status
    }
    
    class NotFoundModuleInfo {
        +override string Filepath
        +override List~PeImportDll~ Imports
        +override List~PeExport~ Exports
        +override ModuleSearchStrategy Location
    }
    
    class ApiSetModuleInfo {
        -DisplayModuleInfo UnderlyingModule
        +override string ModuleName
        +override string Filepath
        +override List~PeImportDll~ Imports
        +override List~PeExport~ Exports
    }
    
    class ApiSetNotFoundModuleInfo {
        -string _HostName
        +override string ModuleName
    }
    
    DisplayModuleInfo <|-- NotFoundModuleInfo
    DisplayModuleInfo <|-- ApiSetModuleInfo
    NotFoundModuleInfo <|-- ApiSetNotFoundModuleInfo
```

Sources:
- [DependenciesGui/Models/ModuleInfo.cs:148-494]()
- [DependenciesGui/Models/ModuleInfo.cs:80-104]()
- [DependenciesGui/Models/ModuleInfo.cs:107-146]()
- [DependenciesGui/Models/ModuleInfo.cs:60-78]()

## API Set Resolution

API Sets are a Windows feature that allows for API contract redirection. Dependencies handles API Sets by extracting the system's API Set schema and resolving API Set contracts to their implementation DLLs.

```mermaid
classDiagram
    class ApiSetSchema {
        <<interface>>
        +List~KeyValuePair~String,ApiSetTarget~~ GetAll()
        +ApiSetTarget Lookup(String)
    }
    
    class ApiSetTarget {
        <<collection>>
        List~String~
    }
    
    class V2V4ApiSetSchema {
        -List~KeyValuePair~String,ApiSetTarget~~ All
        +List~KeyValuePair~String,ApiSetTarget~~ GetAll()
        +ApiSetTarget Lookup(String)
    }
    
    class V6ApiSetSchema {
        -List~KeyValuePair~String,ApiSetTarget~~ All
        -List~KeyValuePair~String,ApiSetTarget~~ HashedAll
        +List~KeyValuePair~String,ApiSetTarget~~ GetAll()
        +ApiSetTarget Lookup(String)
    }
    
    class Phlib {
        +static ApiSetSchema GetApiSetSchema()
    }
    
    ApiSetSchema <|.. V2V4ApiSetSchema
    ApiSetSchema <|.. V6ApiSetSchema
    Phlib --> ApiSetSchema : "creates"
```

Sources:
- [ClrPhlib/include/ClrPhlib.h:35-42]()
- [ClrPhlib/src/managed/Phlib.cpp:151-159]()
- [ClrPhlib/src/managed/Phlib.cpp:258-282]()
- [ClrPhlib/include/ApiSet.h:106-114]()

### API Set Schema Versions

The API Set resolution supports multiple Windows versions by handling different schema formats:

```mermaid
flowchart TD
    Start([GetApiSetSchema]) --> GetNamespace["Get ApiSet Namespace via PEB"]
    GetNamespace --> CheckVersion{"ApiSet Version?"}
    CheckVersion -->|"2 (Win7)"| ParseV2["Parse ApiSetNameSpaceV2"]
    CheckVersion -->|"4 (Win8.1)"| ParseV4["Parse ApiSetNameSpaceV4"]
    CheckVersion -->|"6 (Win10+)"| ParseV6["Parse ApiSetNameSpaceV6"]
    CheckVersion -->|Unknown| EmptySchema["Return Empty Schema"]
    
    ParseV2 --> Return([Return Schema])
    ParseV4 --> Return
    ParseV6 --> Return
    EmptySchema --> Return
```

When lookup is performed on API Sets:
1. For api-* modules, removes the "api-" prefix and does a case-insensitive lookup
2. For ext-* modules, removes the "ext-" prefix and performs the lookup
3. Returns the first target host DLL if found, otherwise returns an empty string

Sources:
- [ClrPhlib/src/managed/Phlib.cpp:111-137]()
- [ClrPhlib/src/managed/Phlib.cpp:339-358]()
- [DependenciesLib/BinaryCache.cs:127-148]()

## Symbol Demangling

Symbol demangling is the process of converting mangled C++ function names back to their readable form. Dependencies supports multiple demangling methods to handle different compiler symbols.

```mermaid
classDiagram
    class CLRPH_DEMANGLER {
        <<enumeration>>
        None
        Demumble
        LLVMItanium
        LLVMMicrosoft
        Microsoft
        Default
    }
    
    class PhSymbolProvider {
        +PhSymbolProvider()
        +String UndecorateName(String DecoratedName)
    }
```

The demangling process is used when displaying import and export functions, particularly for C++ symbols which are mangled by compilers. The `Default` option tries all available demanglers in sequence until one succeeds.

Sources:
- [ClrPhlib/include/ClrPhlib.h:16-31]()

## SxS Manifest Processing

Side-by-Side (SxS) manifests are XML documents that describe assembly dependencies. Dependencies processes these manifests to correctly resolve assembly references.

```mermaid
classDiagram
    class SxsManifest {
        +static XDocument ParseSxsManifest(Stream)
        +static SxsEntries GetSxsEntries(PE)
    }
    
    class SxsEntries {
        <<collection>>
        List~SxsEntry~
    }
    
    class SxsEntry {
        +string Name
        +string Path
    }
    
    class PEManifest {
        +string Manifest
        +XDocument XmlManifest
        +string Exception
        -PE Application
    }
    
    SxsManifest --> SxsEntries : "creates"
    PEManifest --> SxsManifest : "uses"
```

Sources:
- [Dependencies/Program.cs:95-154]()
- [Dependencies/Program.cs:225-251]()

### Manifest Extraction and Parsing

The manifest extraction process:

1. Retrieves the raw manifest data from the PE's resources section
2. Parses the XML content into an XDocument structure
3. Extracts assembly references
4. Resolves the actual file paths using the Windows SxS folder structure

```mermaid
sequenceDiagram
    participant App as Application
    participant PE as PE File
    participant Sxs as SxsManifest
    
    App->>PE: GetManifest()
    PE->>PE: Extract manifest from resources
    PE-->>App: Return manifest text
    
    App->>Sxs: ParseSxsManifest(manifest)
    Sxs->>Sxs: Parse XML content
    Sxs->>Sxs: Extract assembly references
    Sxs->>Sxs: Resolve file paths
    Sxs-->>App: Return SxsEntries
```

SxS manifests are particularly important for resolving Visual C++ Runtime dependencies and other shared components installed in the Windows WinSxS folder.

Sources:
- [ClrPhlib/src/managed/PE.cpp:169-192]()
- [Dependencies/Program.cs:98-125]()
- [Dependencies/Program.cs:225-246]()

## Integration in the Dependency Analysis Process

All these core components work together in the dependency analysis process:

```mermaid
flowchart TD
    Start([Start Analysis]) --> LoadPE["Load Root PE File\nvia BinaryCache"]
    LoadPE --> ExtractImports["Extract Import Table"]
    ExtractImports --> ForEach["For Each Import"]
    
    ForEach --> ApiSetCheck{"Is ApiSet?"}
    ApiSetCheck -->|Yes| ResolveApiSet["Resolve via ApiSetSchema"]
    ApiSetCheck -->|No| SxsCheck{"In SxS Manifest?"}
    
    ResolveApiSet --> FindModule["Find Module Location"]
    
    SxsCheck -->|Yes| ResolveSxs["Resolve via SxS"]
    SxsCheck -->|No| OtherStrategies["Try Other Search Strategies"]
    
    ResolveSxs --> FindModule
    OtherStrategies --> FindModule
    
    FindModule --> Found{"Module Found?"}
    Found -->|Yes| LoadModule["Load Module via BinaryCache"]
    Found -->|No| MarkNotFound["Mark as NotFoundModuleInfo"]
    
    LoadModule --> ProcessNext["Process Next Import"]
    MarkNotFound --> ProcessNext
    
    ProcessNext --> AllDone{"All Imports Done?"}
    AllDone -->|No| ForEach
    AllDone -->|Yes| BuildTree["Build Dependency Tree"]
    
    BuildTree --> End([End Analysis])
```

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:924-1040]()
- [Dependencies/Program.cs:375-493]()

Each iteration of the analysis process:

1. The Binary Cache loads the PE file
2. The PE Analysis extracts imports
3. The Dependency Resolution finds the imported modules
4. API Set Resolution handles API set contracts
5. SxS Processing resolves assembly references
6. Symbol Demangling formats function names for display

This integrated approach ensures Dependencies provides accurate dependency information that matches the Windows loader's behavior.

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:548-606]()
- [DependenciesGui/DependencyWindow.xaml.cs:975-987]()

---

# Page: Binary Cache

# Binary Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/Program.cs](Dependencies/Program.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [test/binarycache-test/binarycache-test.csproj](test/binarycache-test/binarycache-test.csproj)
- [test/binarycache-test/packages.config](test/binarycache-test/packages.config)
- [test/demangler-test/demangler-test.csproj](test/demangler-test/demangler-test.csproj)
- [test/demangler-test/packages.config](test/demangler-test/packages.config)

</details>



The Binary Cache system is a component of the Dependencies project that prevents file locking during PE (Portable Executable) file analysis. When analyzing binaries, direct loading of files can cause them to become locked by the application, preventing other processes from accessing them. The Binary Cache solves this by creating copies of analyzed files in a dedicated cache directory and performing analysis on these copies instead of the original files.

For information about the actual PE file analysis process, see [PE File Analysis](#3.2), and for details about how dependencies are resolved, see [Dependency Resolution](#3.3).

## 1. Problem Statement and Solution

When the Dependencies application analyzes PE files, it uses the phlib library which maps files into memory for analysis. This creates a file lock that prevents other applications from modifying those files while Dependencies is running. This can be problematic when:

- Analyzing files that need to be modified by other applications
- Updating files that are currently being analyzed
- Working with files that are in use by running applications

The Binary Cache solves this by:
1. Creating a copy of each PE file in a dedicated cache directory
2. Performing all analysis on the copy instead of the original file
3. Tracking the original file paths to maintain proper path references in results
4. Managing cache size using a Least Recently Used (LRU) strategy

Sources: [DependenciesLib/BinaryCache.cs:11-16]()

## 2. Binary Cache Architecture

The Binary Cache is implemented using the Singleton pattern to ensure a single, application-wide cache instance. It's defined as an abstract class with two concrete implementations:

```mermaid
classDiagram
    class BinaryCache {
        <<abstract>>
        +static Instance: BinaryCache
        +static InitializeBinaryCache(bool UseCache)
        +static LoadPe(string PePath): PE
        +static ResolveModule(PE RootPe, string ModuleName): Tuple~ModuleSearchStrategy,PE~
        +static LookupApiSetLibrary(string ImportDllName): string
        #abstract GetBinary(string PePath): PE
        #abstract Load(): void
        #abstract Unload(): void
    }
    
    class BinaryCacheImpl {
        -Dictionary~string,PE~ BinaryDatabase
        -Dictionary~string,PE~ FilepathDatabase
        -List~string~ LruCache
        -string BinaryCacheFolderPath
        -int MaxBinaryCount
        +GetBinary(string PePath): PE
        +Load(): void
        +Unload(): void
        -GetBinaryHash(string PePath): string
        -UpdateLru(string PeHash): void
    }
    
    class BinaryNoCacheImpl {
        +GetBinary(string PePath): PE
        +Load(): void
        +Unload(): void
    }
    
    BinaryCache <|-- BinaryCacheImpl
    BinaryCache <|-- BinaryNoCacheImpl
```

The Binary Cache contains several key components:

1. **Singleton Access Point**: Static `Instance` property that provides global access to the cache
2. **PE Loading API**: Static methods like `LoadPe` that forward to the singleton instance
3. **Module Resolution API**: Methods to find and resolve module dependencies
4. **Two Implementations**:
   - `BinaryCacheImpl`: Full implementation with caching mechanism
   - `BinaryNoCacheImpl`: Pass-through implementation for when caching is disabled

Sources: [DependenciesLib/BinaryCache.cs:17-289]()

## 3. Caching Process

The Binary Cache uses a caching strategy that combines file copying, hashing, and LRU (Least Recently Used) management. Here's how the process works:

```mermaid
flowchart TD
    Start["LoadPe(path)"] --> CheckExists["File exists on disk?"]
    CheckExists -->|No| ReturnNull["Return null"]
    CheckExists -->|Yes| CheckCache["Check file in cache"]
    
    CheckCache -->|"Already cached"| GetFromCache["Return cached PE"]
    CheckCache -->|"Not cached"| GenerateHash["Generate file hash"]
    
    GenerateHash --> HashLookup["BinaryDatabase lookup"]
    HashLookup -->|"Hash found"| UpdateLRU["Update LRU position"]
    HashLookup -->|"Hash not found"| CopyToCache["Copy to cache directory"]
    
    CopyToCache --> ParsePE["Parse PE file"]
    ParsePE --> AddToCache["Add to BinaryDatabase"]
    AddToCache --> AddToLRU["Add to LRU cache"]
    
    AddToLRU --> ReturnPE["Return PE object"]
    UpdateLRU --> ReturnPE
    GetFromCache --> ReturnPE
    
    ReturnNull --> End["End"]
    ReturnPE --> End
```

Key aspects of the caching implementation:

1. **Hash-Based Identification**: Files are identified by a partial hash computed from the first 1KB of the file
2. **Two-Level Cache**:
   - `BinaryDatabase`: Maps file hashes to PE objects
   - `FilepathDatabase`: Maps original file paths to PE objects
3. **LRU Cache Management**: Recently used files are moved to the front of the LRU list
4. **Cache Directory**: Files are stored in `%LocalAppData%\Dependencies\BinaryCache\[platform]`
5. **Cache Size Control**: When the cache exceeds the maximum size (default 200 files), least recently used files are deleted

Sources: [DependenciesLib/BinaryCache.cs:402-458](), [DependenciesLib/BinaryCache.cs:459-476]()

## 4. Module Resolution System

The Binary Cache also handles module resolution, which is the process of finding a DLL file given its name. The module resolution process works as follows:

```mermaid
flowchart TD
    Start["ResolveModule(PE, ModuleName)"] --> ApiSetCheck["Check if ApiSet library"]
    ApiSetCheck -->|"Is ApiSet"| ResolveApiSet["Resolve to implementation DLL"]
    ApiSetCheck -->|"Not ApiSet"| FindPE["Call FindPeFromDefault"]
    
    ResolveApiSet --> CreateResult["Create result tuple"]
    FindPE --> CreateResult
    
    CreateResult --> LoadModule["Load resolved module via LoadPe"]
    LoadModule --> ReturnResult["Return (Strategy, PE) tuple"]
    
    ReturnResult --> End["End"]
```

The module resolution system has these important components:

1. **ApiSet Resolution**: Resolves Windows API Set virtual DLLs to their actual implementation DLLs
2. **Search Strategies**: Uses `FindPe.FindPeFromDefault()` to locate modules using multiple search strategies
3. **Status Tracking**: Returns both the resolved PE and the search strategy used (e.g., ApiSetSchema, KnownDll, System32)

The search strategies are implemented in the FindPe component, which is covered in more detail in the [Dependency Resolution](#3.3) page.

Sources: [DependenciesLib/BinaryCache.cs:94-124](), [DependenciesLib/BinaryCache.cs:134-148]()

## 5. Integration with Dependencies Tools

The Binary Cache is integrated into both the CLI and GUI tools in the Dependencies project:

### 5.1 CLI Integration

In the command-line interface, the Binary Cache can be enabled with the `-cache` option:

```
Dependencies.exe -cache -chain path\to\file.dll
```

When enabled, the Binary Cache is initialized during program startup and used for all PE loading operations, preventing file locking.

Sources: [Dependencies/Program.cs:836](), [Dependencies/Program.cs:862]()

### 5.2 GUI Integration

In the graphical interface, the Binary Cache is enabled by default but can be configured in the application settings:

```mermaid
sequenceDiagram
    participant App as App.xaml.cs
    participant BC as BinaryCache
    participant Settings as BinaryCacheOption
    
    App->>Settings: GetGlobalBehaviour()
    Settings-->>App: BinaryCacheOptionValue
    App->>BC: InitializeBinaryCache(useCache)
    BC->>BC: Instance = new BinaryCacheImpl()
    BC->>BC: Load()
    
    Note over App,BC: Application runs...
    
    App->>BC: LoadBinary(path)
    BC-->>App: PE object
    
    Note over App,BC: Application exits...
    
    App->>BC: Instance.Unload()
    BC->>BC: Clear and cleanup cache
```

The GUI handles Binary Cache initialization during startup and cleanup during application exit. It also includes status bar messages that indicate when files are being loaded through the cache.

Sources: [DependenciesGui/App.xaml.cs:78-80](), [DependenciesGui/App.xaml.cs:116]()

## 6. Technical Details

### 6.1 Cache Location and Structure

The Binary Cache stores files in a platform-specific directory:
- Default location: `%LocalAppData%\Dependencies\BinaryCache\[x86|x64]`
- Files are stored using their partial hash as filename
- Separate caches are maintained for 32-bit and 64-bit versions of the application

Sources: [DependenciesLib/BinaryCache.cs:302-306]()

### 6.2 Preloading Known DLLs

During initialization, the Binary Cache preloads all Windows "Known DLLs" to improve performance:

1. System32 Known DLLs for 64-bit processing
2. SysWOW64 Known DLLs for 32-bit processing
3. Special handling for WOW64 components that are actually 64-bit

This preloading improves performance for commonly used system DLLs that are frequently referenced by applications.

Sources: [DependenciesLib/BinaryCache.cs:308-345]()

### 6.3 Cache Cleanup

When the application exits or the cache needs to be cleaned:

1. The LRU list is trimmed to the maximum cache size
2. Files not in the trimmed LRU list are unloaded and deleted
3. The cache databases are cleared

If other instances of Dependencies are running, they may prevent some files from being deleted due to file locking, but this is handled gracefully with error catching.

Sources: [DependenciesLib/BinaryCache.cs:348-383]()

### 6.4 Performance Considerations

The Binary Cache includes several optimizations:

1. **Asynchronous Loading**: Through the `GetBinaryAsync` method that uses background workers
2. **Partial Hashing**: Only the first 1KB of each file is hashed to identify it
3. **Lock-Free Reads**: When a file is already in the cache, it can be returned without locking
4. **Thread Safety**: Uses synchronization locks only when modifying the cache databases

Sources: [DependenciesLib/BinaryCache.cs:385-400](), [DependenciesLib/BinaryCache.cs:459-462]()

## 7. Summary

The Binary Cache is a critical component of the Dependencies project that solves the file locking problem associated with PE analysis. By creating copies of files and analyzing those copies instead, it allows users to analyze binaries without preventing other applications from accessing those files. The implementation uses efficient caching strategies, careful memory management, and integration with the module resolution system to provide a seamless experience in both the CLI and GUI tools.

---

# Page: PE File Analysis

# PE File Analysis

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
- [third_party/phlib/include/mapimg.h](third_party/phlib/include/mapimg.h)
- [third_party/phlib/mapimg.c](third_party/phlib/mapimg.c)

</details>



This document details how the Dependencies project parses and analyzes PE (Portable Executable) files, which is the native executable file format for Windows. For dependency resolution strategies and DLL location, see [Dependency Resolution](#3.3).

## Overview

The PE file analysis subsystem is responsible for:

1. Loading PE files into memory safely (without locking the original file)
2. Parsing PE headers and sections
3. Extracting import and export tables
4. Analyzing PE file properties and characteristics

This component serves as the foundation for dependency analysis, providing the raw data about what modules a PE file depends on.

```mermaid
flowchart TD
    subgraph "PE File Analysis Components"
        ClrPE["PE Class\n.NET Interface"]
        UnmanagedPE["UnmanagedPE\nNative Implementation"]
        PhMapping["PhLib Mapping\nNative PE Parser"]
        PEAnalysis["PE Structure Analysis"]
        ImportAnalysis["Import Table Analysis"]
        ExportAnalysis["Export Table Analysis"]
    end

    subgraph "External Systems"
        DependencyModule["Dependency Resolution"] -.-> ClrPE
        BinaryCache["Binary Cache"] ----> ClrPE
        GUI["GUI Display"] -.-> ClrPE
    end

    ClrPE --> UnmanagedPE
    UnmanagedPE --> PhMapping
    PhMapping --> PEAnalysis
    PEAnalysis --> ImportAnalysis
    PEAnalysis --> ExportAnalysis

    ImportAnalysis --> ApiSet["ApiSet Schema Resolution"]
    
    style ClrPE fill:white
    style UnmanagedPE fill:white
    style PhMapping fill:white
    style PEAnalysis fill:white
    style ImportAnalysis fill:white
    style ExportAnalysis fill:white
    style ApiSet fill:white
    style DependencyModule fill:white
    style BinaryCache fill:white
    style GUI fill:white
```

Sources: [ClrPhlib/include/ClrPhlib.h:144-205](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:1-88](), [third_party/phlib/mapimg.c:45-123]()

## PE Loading Architecture

The PE loading process involves several layers of abstraction, moving from managed .NET code down to native Windows APIs:

```mermaid
classDiagram
    class PE {
        +String^ Filepath
        +Boolean LoadSuccessful
        +PeProperties^ Properties
        +Load()
        +Unload()
        +GetExports()
        +GetImports()
        +GetManifest()
        +IsWow64Dll()
    }

    class UnmanagedPE {
        +PH_MAPPED_IMAGE m_PvMappedImage
        +LoadPE(LPWSTR Filepath)
        +UnloadPE()
        +GetPeManifest()
    }

    class PH_MAPPED_IMAGE {
        +PVOID ViewBase
        +SIZE_T Size
        +PIMAGE_NT_HEADERS NtHeaders
        +ULONG NumberOfSections
        +PIMAGE_SECTION_HEADER Sections
        +USHORT Magic
    }

    class PeProperties {
        +Int16 Machine
        +DateTime^ Time
        +Int16 Magic
        +Int64 ImageBase
        +Int32 SizeOfImage
        +Int64 EntryPoint
        +Int32 Checksum
        +Boolean CorrectChecksum
        +Int16 Subsystem
        +Int16 Characteristics
        +Int16 DllCharacteristics
    }

    PE --> UnmanagedPE : "uses"
    UnmanagedPE --> PH_MAPPED_IMAGE : "contains"
    PE --> PeProperties : "contains"
```

Sources: [ClrPhlib/include/ClrPhlib.h:121-142](), [ClrPhlib/include/UnmanagedPh.h:7-46](), [ClrPhlib/src/managed/PE.cpp:9-51]()

### PE Loading Process Flow

The loading process follows these steps to ensure safe file access:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PE as "PE Class"
    participant UnmanagedPE as "UnmanagedPE"
    participant PhLib as "PhLib Functions"
    participant FileSystem as "File System"
    
    Client->>PE: new PE(filePath)
    PE->>PE: Initialize members
    
    Client->>PE: Load()
    PE->>UnmanagedPE: LoadPE(filepath)
    
    UnmanagedPE->>PhLib: PhLoadMappedImage()
    PhLib->>PhLib: PhMapViewOfEntireFile()
    PhLib->>FileSystem: Open file
    FileSystem-->>PhLib: File handle
    PhLib->>FileSystem: Map file into memory
    FileSystem-->>PhLib: View base
    
    PhLib->>PhLib: PhInitializeMappedImage()
    PhLib->>PhLib: Parse DOS header
    PhLib->>PhLib: Locate NT headers
    PhLib->>PhLib: Parse section table
    
    PhLib-->>UnmanagedPE: Success status
    UnmanagedPE-->>PE: Success status
    
    PE->>PE: InitProperties()
    PE->>PE: Parse PE headers into PeProperties
    
    PE-->>Client: Success status
```

Sources: [ClrPhlib/src/managed/PE.cpp:32-52](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:20-37](), [third_party/phlib/mapimg.c:125-159]()

## PE Structure Analysis

Once a PE file is loaded into memory, the system analyzes its structure to extract important information.

### PE Headers and Properties

The `InitProperties` method in the `PE` class extracts basic PE file properties from the NT headers:

```mermaid
flowchart LR
    subgraph "PE File Structure"
        DOSHeader["DOS Header\nMZ Signature"]
        NTHeaders["NT Headers\nPE Signature"]
        FileHeader["File Header\nMachine, Characteristics"]
        OptHeader["Optional Header\nImageBase, SizeOfImage"]
        SectionTable["Section Table\nCode, Data, Resources"]
        DataDirectories["Data Directories\nExport, Import, Resources"]
    end

    DOSHeader --> NTHeaders
    NTHeaders --> FileHeader
    NTHeaders --> OptHeader
    NTHeaders --> SectionTable
    OptHeader --> DataDirectories
    
    PeProperties["PeProperties Class"] -.-> NTHeaders
    PeProperties -.-> FileHeader
    PeProperties -.-> OptHeader
    
    style DOSHeader fill:white
    style NTHeaders fill:white
    style FileHeader fill:white
    style OptHeader fill:white
    style SectionTable fill:white
    style DataDirectories fill:white
    style PeProperties fill:white
```

Key properties extracted include:
- Machine type (x86, x64, ARM)
- Timestamp
- ImageBase address
- Size of image
- Entry point
- Subsystem
- Characteristics flags

Sources: [ClrPhlib/src/managed/PE.cpp:60-104](), [ClrPhlib/include/ClrPhlib.h:121-142]()

## Import Table Analysis

Import analysis identifies the external functions and modules that a PE file depends on.

### Import Directory Structure

```mermaid
flowchart TD
    subgraph "Import Directory Structure"
        ImportDir["Import Directory"]
        ImportDescs["Import Descriptors\n(One per imported DLL)"]
        LookupTable["Import Lookup Table\n(Array of Import Entries)"]
        NameTable["Import Name Table"]
        AddressTable["Import Address Table"]
    end

    ImportDir --> ImportDescs
    ImportDescs --> LookupTable
    LookupTable --> NameTable
    LookupTable --> AddressTable
    
    subgraph "C# Model"
        PeImportDll["PeImportDll Class\nOne per DLL"]
        PeImport["PeImport Class\nOne per imported function"]
    end
    
    ImportDescs -.-> PeImportDll
    NameTable -.-> PeImport
    
    style ImportDir fill:white
    style ImportDescs fill:white
    style LookupTable fill:white
    style NameTable fill:white
    style AddressTable fill:white
    style PeImportDll fill:white
    style PeImport fill:white
```

The import table is processed through these steps:
1. Locate the Import Directory in the PE data directories
2. Process each import descriptor (one per imported DLL)
3. For each DLL, process its lookup table to find all imported functions
4. Handle both name-based imports and ordinal-based imports
5. Also process any delay-loaded imports using the same pattern

Sources: [ClrPhlib/src/managed/PE.cpp:135-165](), [third_party/phlib/mapimg.c:950-1273](), [ClrPhlib/src/managed/PeImport.cpp:9-106]()

### Import Classes

Two key classes manage import information:

| Class | Purpose | Key Properties |
|-------|---------|---------------|
| `PeImportDll` | Represents one imported DLL | Name, Flags, NumberOfEntries, ImportList |
| `PeImport` | Represents one imported function | Name, Ordinal, ImportByOrdinal, DelayImport |

Sources: [ClrPhlib/include/ClrPhlib.h:68-104](), [ClrPhlib/src/managed/PeImport.cpp:9-106]()

## Export Table Analysis

The export table lists all functions that a DLL makes available to other modules.

### Export Directory Structure

```mermaid
flowchart TD
    subgraph "Export Directory Structure"
        ExportDir["Export Directory"]
        ExportDesc["Export Descriptor"]
        AddressTable["Export Address Table"]
        NameTable["Export Name Table"]
        OrdinalTable["Export Ordinal Table"]
    end

    ExportDir --> ExportDesc
    ExportDesc --> AddressTable
    ExportDesc --> NameTable
    ExportDesc --> OrdinalTable
    
    subgraph "C# Model"
        PeExport["PeExport Class\nOne per exported function"]
    end
    
    AddressTable -.-> PeExport
    NameTable -.-> PeExport
    OrdinalTable -.-> PeExport
    
    style ExportDir fill:white
    style ExportDesc fill:white
    style AddressTable fill:white
    style NameTable fill:white
    style OrdinalTable fill:white
    style PeExport fill:white
```

Key export handling features:
- Support for both named exports and ordinal-only exports
- Detection of forwarded exports (where a DLL forwards calls to another DLL)
- Extraction of virtual address information for debugging

Sources: [ClrPhlib/src/managed/PE.cpp:106-132](), [third_party/phlib/mapimg.c:638-746](), [ClrPhlib/src/managed/PeExport.cpp:7-58]()

## ApiSet Schema Resolution

The Windows ApiSet schema is a special virtual DLL mechanism that requires specific handling.

```mermaid
flowchart LR
    subgraph "ApiSet Schema Versions"
        ApiSetV2["ApiSet Schema v2\n(Windows 7)"]
        ApiSetV4["ApiSet Schema v4\n(Windows 8/8.1)"]
        ApiSetV6["ApiSet Schema v6\n(Windows 10+)"]
    end
    
    subgraph "Schema Structure"
        Namespace["ApiSet Namespace"]
        Entries["Namespace Entries"]
        Values["Value Entries\n(Implementations)"]
    end
    
    ApiSetV2 --> Namespace
    ApiSetV4 --> Namespace
    ApiSetV6 --> Namespace
    
    Namespace --> Entries
    Entries --> Values
    
    subgraph "C# Model"
        ApiSetSchema["ApiSetSchema Class"]
        Targets["ApiSetTarget Class\n(List of implementations)"]
    end
    
    Values -.-> Targets
    Namespace -.-> ApiSetSchema
    
    style ApiSetV2 fill:white
    style ApiSetV4 fill:white
    style ApiSetV6 fill:white
    style Namespace fill:white
    style Entries fill:white
    style Values fill:white
    style ApiSetSchema fill:white
    style Targets fill:white
```

ApiSet schema resolution handles:
- Extracting the ApiSet schema from the current process or a PE file
- Supporting multiple Windows versions (7, 8.1, 10+) with different formats
- Resolving virtual DLL names (like api-ms-win-core-*.dll) to their actual implementations
- Efficient lookup using binary search within the schema

Sources: [ClrPhlib/include/ApiSet.h:1-119](), [ClrPhlib/src/managed/Phlib.cpp:314-358]()

## Manifest Extraction

PE files can contain embedded manifests that provide additional information, such as:
- Assembly identity information
- Version information
- Dependencies on Visual C++ redistributables
- Requested privilege levels
- DPI awareness settings

The `GetManifest` method extracts these manifests from the PE resources:

```mermaid
flowchart LR
    PE["PE Class"] --> UnmanagedPE["UnmanagedPE"]
    UnmanagedPE --> Resources["PE Resources Section"]
    Resources --> Manifest["RT_MANIFEST Resource"]
    Manifest --> UTF8["UTF-8 Manifest XML"]
    UTF8 --> String[".NET String Conversion"]
    
    style PE fill:white
    style UnmanagedPE fill:white
    style Resources fill:white
    style Manifest fill:white
    style UTF8 fill:white
    style String fill:white
```

Sources: [ClrPhlib/src/managed/PE.cpp:169-192](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:49-88]()

## PE Architecture Detection

The PE class provides methods to detect the architecture of a loaded module:

```mermaid
flowchart LR
    PE["PE Class"] --> MachineType["Machine Type Field"]
    MachineType --> IsWow64Dll["IsWow64Dll()\nDetects x86 PE"]
    MachineType --> IsArm32Dll["IsArm32Dll()\nDetects ARM32 PE"]
    MachineType --> GetProcessor["GetProcessor()\nReturns Architecture String"]
    
    style PE fill:white
    style MachineType fill:white
    style IsWow64Dll fill:white
    style IsArm32Dll fill:white
    style GetProcessor fill:white
```

The system can detect:
- x86 (32-bit) modules
- x64 (64-bit) modules
- ARM32 modules
- ARM64 modules

Sources: [ClrPhlib/src/managed/PE.cpp:194-214]()

## Integration with Dependency Analysis

The PE File Analysis subsystem integrates with the broader Dependencies application:

- The Binary Cache uses PE loading to prevent file locking
- The Dependency Resolution system uses the extracted imports to locate dependencies
- The GUI displays information about PE characteristics, imports, and exports

This component forms the foundation for all higher-level analysis performed by the Dependencies tool.

---

# Page: Dependency Resolution

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/include/NativeFile.h](ClrPhlib/include/NativeFile.h)
- [ClrPhlib/src/managed/NativeFile.cpp](ClrPhlib/src/managed/NativeFile.cpp)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/DependenciesGui.csproj](DependenciesGui/DependenciesGui.csproj)
- [DependenciesGui/Models/PeExport.cs](DependenciesGui/Models/PeExport.cs)
- [DependenciesGui/Models/PeImport.cs](DependenciesGui/Models/PeImport.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/DependenciesLib.csproj](DependenciesLib/DependenciesLib.csproj)
- [DependenciesLib/FindPeModule.cs](DependenciesLib/FindPeModule.cs)
- [DependenciesLib/SxsManifest.cs](DependenciesLib/SxsManifest.cs)

</details>



This document explains how the Dependencies tool resolves and locates DLL dependencies in Windows executables (PE files). The resolution process carefully follows the rules that the Windows operating system uses for its DLL loading, ensuring accurate dependency analysis. For information about the PE file analysis process itself, see [PE File Analysis](#3.2).

## 1. Overview of Dependency Resolution

The Dependencies tool needs to determine where each imported DLL would be found by the Windows loader at runtime. This is a complex process involving several search strategies, special cases like ApiSets, and SxS assembly redirection. 

The resolution process takes a PE file's imports and:
1. Resolves ApiSet redirections if applicable
2. Applies Windows DLL search order rules to locate the actual file
3. Loads and examines the dependencies recursively (if recursive analysis is enabled)

### Diagram: Dependency Resolution Process

```mermaid
flowchart TD
    A["PE File Import"] --> B{"Is ApiSet?"}
    B -->|Yes| C["Resolve via\nApiSet Schema"]
    B -->|No| D{"In SxS Manifest?"}
    C --> F["Physical File Path"]
    D -->|Yes| E["Resolve via\nSxS Manifest"]
    D -->|No| G["Apply Search Order Rules"]
    E --> F
    G --> F
    F --> H["Load PE from Cache"]
    H --> I["Return Module + Resolution Strategy"]
```

Sources: [DependenciesLib/BinaryCache.cs:93-124](), [DependenciesLib/FindPeModule.cs:96-109]()

## 2. DLL Search Order Implementation

The `FindPe` class implements Windows' standard DLL search order. When resolving a dependency, it follows a specific sequence defined by Windows to locate the requested module.

### Diagram: DLL Search Order Hierarchy

```mermaid
flowchart TD
    A["Dependency Name"] --> SXS["SxS Manifest\nCheck"]
    SXS -->|Found| Result["Resolved Module"]
    SXS -->|Not Found| API["ApiSet Schema\nCheck"]
    API -->|Found| Result
    API -->|Not Found| KnownDLLs["Known DLLs\nCheck"]
    KnownDLLs -->|Found| Result
    KnownDLLs -->|Not Found| AppDir["Application\nDirectory"]
    AppDir -->|Found| Result
    AppDir -->|Not Found| SysDir["System32/SysWOW64\nFolders"]
    SysDir -->|Found| Result
    SysDir -->|Not Found| WinDir["Windows\nDirectory"]
    WinDir -->|Found| Result
    WinDir -->|Not Found| WorkDir["Working\nDirectory"]
    WorkDir -->|Found| Result
    WorkDir -->|Not Found| EnvPath["PATH Environment\nVariable"]
    EnvPath -->|Found| Result
    EnvPath -->|Not Found| User["User-Defined\nCustom Paths"]
    User -->|Found| Result
    User -->|Not Found| NotFound["Module Not Found"]
```

Sources: [DependenciesLib/FindPeModule.cs:124-253]()

The search order is implemented in `FindPeFromDefault` method and follows these steps:

1. **SxS Manifest Resolution** - Check if the module is specified in an SxS manifest
2. **Known DLLs List** - Check the system's registry of Known DLLs
3. **Application Directory** - Look in the same folder as the analyzed PE file
4. **System Directories** - Check System32/SysWOW64 based on the architecture
5. **Windows Directory** - Look in the Windows folder
6. **Working Directory** - Check the current working directory
7. **PATH Environment** - Search all directories in the PATH environment variable
8. **Custom Paths** - Check user-defined search folders

Each search strategy is represented in the `ModuleSearchStrategy` enum:

```
ModuleSearchStrategy:
- SxS
- ApiSetSchema
- WellKnownDlls
- ApplicationDirectory
- System32Folder
- WindowsFolder
- WorkingDirectory
- Environment
- UserDefined
- NOT_FOUND
```

Sources: [DependenciesLib/FindPeModule.cs:11-29]()

## 3. ApiSet Resolution

The ApiSet system is a Windows feature that allows redirection of API contracts to their implementing libraries. For example, `api-ms-win-core-file-l1-1-0.dll` may redirect to `kernel32.dll`.

### ApiSet Resolution Process

The tool handles ApiSet resolution before applying the standard search order:

1. When an import starts with "api-" or "ext-", it's identified as a potential ApiSet
2. The system's ApiSet schema is queried to find the actual implementation DLL
3. The resulting implementation DLL is used instead of the ApiSet name

This is crucial for accurate dependency analysis, as ApiSets are a virtual layer added in modern Windows.

```mermaid
flowchart LR
    A["API Import\napi-ms-win-core-file-l1-1-0.dll"] --> B["ApiSetSchema\nLookup"]
    B --> C["Target Implementation\nkernel32.dll"]
    C --> D["Standard\nDLL Search"]
```

Sources: [DependenciesLib/BinaryCache.cs:127-148](), [Dependencies/Program.cs:60-92]()

## 4. SxS (Side-by-Side) Manifest Processing

Side-by-Side assembly resolution is another complex aspect of Windows DLL loading that Dependencies needs to emulate. SxS allows multiple versions of the same component to coexist on a system.

### SxS Resolution Flow

```mermaid
flowchart TD
    A["Check for SxS Entry"] --> B{"Entry Found?"}
    B -->|Yes| C["Get Assembly Path\nfrom Manifest"]
    B -->|No| D["Continue with\nNormal Search Order"]
    C --> E["Return SxS\nResolved Path"]
```

The `SxsManifest` class handles the parsing and interpretation of SxS manifests to find the appropriate assembly version. The search strategy follows a specific order:

1. Look in the WinSxS folder
2. Check application directory for assemblies
3. Check for assembly manifests
4. Explore subdirectories named after the assembly

Sources: [DependenciesLib/SxsManifest.cs:93-323](), [DependenciesLib/FindPeModule.cs:140-150]()

## 5. Binary Cache System

The tool implements a PE binary cache to prevent file locking issues. This is essential because analyzing a PE file requires memory-mapping it, which can lock the file.

```mermaid
flowchart TD
    A["Request to Load PE"] --> B{"In Cache?"}
    B -->|Yes| C["Return Cached PE"]
    B -->|No| D["Copy to Cache Directory"]
    D --> E["Load PE from Cache Copy"]
    E --> F["Add to Cache"]
    F --> C
```

The `BinaryCache` class manages this caching process and provides a clean interface for loading PEs without worrying about the underlying file system operations.

Sources: [DependenciesLib/BinaryCache.cs:17-189](), [DependenciesLib/BinaryCache.cs:291-457]()

## 6. Recursive Dependency Resolution

When analyzing a module's dependencies, the tool can operate in different modes:

1. **Direct imports only** - Only analyze immediate dependencies
2. **Recursive** - Analyze the entire dependency tree
3. **Recursive direct imports** - Recursively analyze direct imports but skip delay-loaded imports

The `PeDependencyItem` class implements this recursive resolution, tracking visited modules to avoid circular references.

```mermaid
flowchart TD
    A["Start with Root PE"] --> B["Load PE and Extract Imports"]
    B --> C["For Each Import"]
    C --> D["Resolve Import Location"]
    D --> E{"Already Processed?"}
    E -->|Yes| F["Skip Recursive Analysis"]
    E -->|No| G["Process New Module"]
    G --> H["Resolve Module's Dependencies"]
    H --> C
    C -->|All Done| I["Complete Dependency Tree"]
```

Sources: [Dependencies/Program.cs:427-492](), [Dependencies/Program.cs:609-625]()

## 7. Architecture Handling

The Dependencies tool correctly handles different processor architectures:

- **x86** - 32-bit modules
- **x64** - 64-bit modules 
- **WOW64** - 32-bit modules running on 64-bit Windows

When resolving dependencies, the tool ensures architecture compatibility, directing searches to the appropriate system folders (System32 for native architecture, SysWOW64 for WOW64).

```mermaid
flowchart TD
    A["PE Module"] --> B{"Architecture?"}
    B -->|x86| C["Use SysWOW64\nSearch Paths"]
    B -->|x64| D["Use System32\nSearch Paths"]
    B -->|ARM32| E["Use SysArm32\nSearch Paths"]
```

The `NativeFile` class helps handle WOW64 file system redirection, ensuring that file operations work correctly regardless of the process's architecture.

Sources: [DependenciesLib/FindPeModule.cs:38-50](), [ClrPhlib/src/managed/NativeFile.cpp:19-41]()

## 8. Dependency Resolution in the User Interface

In the GUI application, dependency resolution results are displayed in a tree view, with each node showing:

1. The module name
2. The resolution strategy used (e.g., ApiSetSchema, WellKnownDlls)
3. The file path where the module was found

Color-coded overlays indicate resolution status:
- Missing dependencies
- Delayed imports
- Potential architecture mismatches

The dependency tree is built on-demand when a module is expanded, optimizing performance for large applications with many dependencies.

Sources: [DependenciesGui/App.xaml.cs:49-70](), [Dependencies/Program.cs:499-531]()

## 9. Key Classes and Interfaces

| Class | Role |
|-------|------|
| `FindPe` | Implements Windows DLL search order rules |
| `BinaryCache` | Caches loaded modules and prevents file locking |
| `SxsManifest` | Handles Side-by-Side assembly resolution |
| `PeDependencyItem` | Represents a node in the dependency tree |
| `PeDependencies` | Manages the overall dependency analysis process |
| `ModuleSearchStrategy` | Enum defining the search strategies in priority order |

Sources: [DependenciesLib/BinaryCache.cs:17-189](), [DependenciesLib/FindPeModule.cs:36-254](), [Dependencies/Program.cs:373-565](), [Dependencies/Program.cs:609-689]()

## 10. Summary

The dependency resolution system in the Dependencies tool accurately emulates Windows DLL loading behavior by:

1. Following the Windows DLL search order
2. Supporting ApiSet schema resolution
3. Handling SxS assembly redirection
4. Accounting for architecture differences
5. Preventing file locking with a binary cache
6. Building a complete dependency tree recursively

This ensures that the analysis results closely match what would happen at runtime, making the tool valuable for diagnosing DLL loading issues, analyzing application dependencies, and understanding module relationships.

---

# Page: Symbol Demangling

# Symbol Demangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/ClrPhlib.vcxproj.filters](ClrPhlib/ClrPhlib.vcxproj.filters)
- [ClrPhlib/include/ClrPhSymbolProvider.h](ClrPhlib/include/ClrPhSymbolProvider.h)
- [ClrPhlib/include/UnmanagedSymPrv.h](ClrPhlib/include/UnmanagedSymPrv.h)
- [ClrPhlib/src/managed/PhSymbolProvider.cpp](ClrPhlib/src/managed/PhSymbolProvider.cpp)
- [ClrPhlib/src/unmanaged/UnmanagedSymPrv.cpp](ClrPhlib/src/unmanaged/UnmanagedSymPrv.cpp)
- [ClrPhlib/src/unmanaged/demangle.cpp](ClrPhlib/src/unmanaged/demangle.cpp)
- [test/demangler-test/Program.cs](test/demangler-test/Program.cs)

</details>



## Purpose and Scope

This document details the symbol demangling system used in the Dependencies project. Symbol demangling is the process of converting mangled C++ function and variable names back into their human-readable form. The system supports multiple demangling formats including Microsoft Visual C++, GCC/Clang (Itanium ABI), and other compiler-specific name mangling schemes. For information about the broader PE file analysis process, see [PE File Analysis](#3.2).

## Overview

In C++, compilers mangle (encode) symbol names to incorporate information about function parameters, return types, namespaces, and calling conventions. This mangling allows for function overloading and other C++ features but makes the raw symbols difficult for humans to read. The Dependencies project implements a robust demangling system that attempts multiple demangling methods to provide readable function names when displaying imports and exports.

```mermaid
flowchart TD
    subgraph "Managed Layer (.NET)"
        PSP["PhSymbolProvider
        Managed wrapper class"]
    end

    subgraph "Native Bridge Layer (C++/CLI)"
        USP["UnmanagedSymPrv
        Native symbol provider"]
    end

    subgraph "Demangler Implementations"
        Demumble["DemumbleDemangleName
        Demumble library"]
        LLVMItanium["LLVMItaniumDemangleName
        LLVM Itanium ABI demangler"]
        LLVMMicrosoft["LLVMMicrosoftDemangleName
        LLVM Microsoft demangler"]
        MSVC["UndecorateSymbolDemangleName
        Microsoft UnDecorateSymbolNameW"]
    end

    PSP --> USP
    USP --> Demumble
    USP --> LLVMItanium
    USP --> LLVMMicrosoft
    USP --> MSVC
```

Sources: [ClrPhlib/src/managed/PhSymbolProvider.cpp:9-56](), [ClrPhlib/src/unmanaged/demangle.cpp:53-326](), [ClrPhlib/include/UnmanagedSymPrv.h:10-74]()

## Demangling Process

When the Dependencies application encounters a mangled symbol name (typically from a DLL's import or export table), it attempts to demangle the name using multiple approaches in sequence until one succeeds.

```mermaid
flowchart TD
    Start["Start with mangled symbol name"] --> Demumble{"Try Demumble
    demangler"}
    
    Demumble -->|Success| Return["Return demangled name"]
    Demumble -->|Failure| CheckItanium{"Check if name
    starts with '_Z'"}
    
    CheckItanium -->|Yes| LLVMItanium{"Try LLVM
    Itanium demangler"}
    CheckItanium -->|No| MSVC{"Try Microsoft
    UnDecorateSymbolNameW"}
    
    LLVMItanium -->|Success| Return
    LLVMItanium -->|Failure| MSVC
    
    MSVC -->|Success| Return
    MSVC -->|Failure| LLVMMicrosoft{"Try LLVM
    Microsoft demangler"}
    
    LLVMMicrosoft -->|Success| Return
    LLVMMicrosoft -->|Failure| Failed["Return original
    mangled name"]
```

Sources: [ClrPhlib/src/unmanaged/demangle.cpp:254-326]()

## Demangler Implementations

The Dependencies project uses four different demangling implementations:

1. **Demumble** - A third-party library that handles both GCC and MSVC mangled names
2. **LLVM Itanium** - LLVM's implementation of the Itanium C++ ABI demangler (used by GCC, Clang)
3. **Microsoft Native** - Windows API's `UnDecorateSymbolNameW` function via Process Hacker library
4. **LLVM Microsoft** - LLVM's implementation of Microsoft Visual C++ name demangling

### Demangler Priority and Usage

The system attempts to use these demanglers in a specific order to maximize success rate:

| Priority | Demangler | Used For | Implementation Function |
|----------|-----------|----------|-------------------------|
| 1 | Demumble | GCC/MSVC symbols | `DemumbleDemangleName` |
| 2 | LLVM Itanium | GCC/Clang symbols (starting with "_Z") | `LLVMItaniumDemangleName` |
| 3 | Microsoft Native | MSVC symbols | `UndecorateSymbolDemangleName` |
| 4 | LLVM Microsoft | MSVC symbols (fallback) | `LLVMMicrosoftDemangleName` |

Sources: [ClrPhlib/src/unmanaged/demangle.cpp:54-205](), [ClrPhlib/include/UnmanagedSymPrv.h:37-67]()

## Symbol Demangling API

The demangling functionality is exposed through the following key interfaces:

### Native Layer (C++)

The `UnmanagedSymPrv` class provides the core demangling functionality:

```cpp
bool DemangleName(
    _In_ wchar_t* DecoratedName,
    _In_ size_t DecoratedNameLen,
    _Out_ wchar_t** UndecoratedName,
    _Out_ size_t* UndecoratedNameLen,
    _Out_ Dependencies::ClrPh::CLRPH_DEMANGLER *Demangler
);
```

This function attempts all available demanglers in sequence and returns the first successful result along with the demangler that was used.

Sources: [ClrPhlib/src/unmanaged/demangle.cpp:254-326](), [ClrPhlib/include/UnmanagedSymPrv.h:20-26]()

### Managed Layer (.NET)

The `PhSymbolProvider` class provides a managed wrapper for the demangling functionality:

```cpp
virtual Tuple<CLRPH_DEMANGLER, String^>^ UndecorateName(_In_ String ^DecoratedName);
```

This method returns both the demangled name and the demangler that was used to successfully demangle the name.

The class also provides specialized methods for using specific demanglers:

```cpp
String^ UndecorateNameDemumble(_In_ String ^DecoratedName);
String^ UndecorateNameLLVMItanium(_In_ String ^DecoratedName);
String^ UndecorateNameLLVMMicrosoft(_In_ String ^DecoratedName);
String^ UndecorateNamePh(_In_ String ^DecoratedName);
```

Sources: [ClrPhlib/src/managed/PhSymbolProvider.cpp:33-53](), [ClrPhlib/include/ClrPhSymbolProvider.h:9-30]()

## Demangler Types

The system defines an enumeration of available demanglers:

```mermaid
classDiagram
    class CLRPH_DEMANGLER {
        None
        Default
        Demumble
        LLVMItanium
        LLVMMicrosoft
        Microsoft
    }
```

| Enum Value | Description |
|------------|-------------|
| `None` | No demangling was performed or successful |
| `Default` | Use the default demangling strategy (try all demanglers) |
| `Demumble` | Use only the Demumble demangler |
| `LLVMItanium` | Use only the LLVM Itanium ABI demangler |
| `LLVMMicrosoft` | Use only the LLVM Microsoft demangler |
| `Microsoft` | Use only Microsoft's UnDecorateSymbolNameW function |

Sources: [test/demangler-test/Program.cs:17-43](), [ClrPhlib/src/unmanaged/demangle.cpp:267-325]()

## Example Mangled Names

The following table shows examples of mangled names and their demangled versions:

| Mangled Name | Demangled Name | Typical Demangler |
|--------------|----------------|-------------------|
| `??1type_info@@UEAA@XZ` | `public: virtual __cdecl type_info::~type_info(void) __ptr64` | Microsoft |
| `?what@exception@@UEBAPEBDXZ` | `public: virtual char const * __ptr64 __cdecl exception::what(void)const __ptr64` | Microsoft |
| `_ZN9wikipedia7article6formatEv` | `wikipedia::article::format()` | Itanium |
| `_Z1fii` | `f(int, int)` | Itanium |
| `?swap@?$basic_streambuf@_WU?$char_traits@_W@std@@@std@@IEAAXAEAV12@@Z` | `protected: void __cdecl std::basic_streambuf<wchar_t,struct std::char_traits<wchar_t> >::swap(class std::basic_streambuf<wchar_t,struct std::char_traits<wchar_t> > & __ptr64) __ptr64` | Microsoft |

Sources: [test/demangler-test/Program.cs:77-86]()

## Testing and Debugging

The Dependencies project includes a dedicated test application for the demangling functionality in `test/demangler-test/Program.cs`. This tool can:

1. Test demangling a specific symbol
2. Process all exports and imports from a specified PE file
3. Test against a set of known inputs
4. Allow selection of a specific demangler implementation

Debug logs can be enabled by setting `DEMANGLER_DEBUGLOG_ON` to `true` in the demangler code, which outputs detailed information about each demangling attempt.

Sources: [test/demangler-test/Program.cs:46-187](), [ClrPhlib/src/unmanaged/demangle.cpp:13-51]()

## Integration with Dependency Analysis

The symbol demangling system integrates with the rest of the Dependencies application to provide human-readable function names when displaying:

1. Import tables - showing what functions a module imports from other DLLs
2. Export tables - showing what functions a module provides to other DLLs

This integration enhances the usability of the Dependencies tool by making complex C++ symbols readable to users analyzing dependencies between modules.

Sources: [test/demangler-test/Program.cs:101-108](), [test/demangler-test/Program.cs:117-120]()

---

# Page: SxS Manifest Processing

# SxS Manifest Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/include/NativeFile.h](ClrPhlib/include/NativeFile.h)
- [ClrPhlib/src/managed/NativeFile.cpp](ClrPhlib/src/managed/NativeFile.cpp)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/Models/PeExport.cs](DependenciesGui/Models/PeExport.cs)
- [DependenciesGui/Models/PeImport.cs](DependenciesGui/Models/PeImport.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/SxsManifest.cs](DependenciesLib/SxsManifest.cs)

</details>



## Purpose and Scope

This document details the Side-by-Side (SxS) manifest processing system within the Dependencies project. The SxS manifest processor is responsible for parsing Windows application and component manifests to properly resolve assembly dependencies that cannot be determined through traditional PE import table analysis. This system is crucial for correctly resolving modern Windows dependencies, particularly for applications using the Windows Side-by-Side assembly system.

For information about general dependency resolution strategies, see [Dependency Resolution](#3.3). For details about the PE file analysis process, see [PE File Analysis](#3.2).

## What Are SxS Manifests?

Side-by-Side manifests are XML documents that describe the dependencies of Windows applications and components. They enable Windows to support multiple versions of the same components on a system simultaneously. Manifests can be embedded inside PE files as resources or exist as separate `.manifest` files alongside a binary.

```mermaid
flowchart TD
    subgraph "Manifest Locations"
        EmbeddedManifest["Embedded in PE Resource Section"]
        ExternalManifest["External .manifest File"]
        WinSxSManifest["WinSxS Folder Manifests"]
    end
    
    subgraph "Manifest Contents"
        AssemblyIdentity["assemblyIdentity\n(name, version, etc.)"]
        Dependencies["dependency Elements"]
        Files["file Elements"]
    end
    
    Application["Windows Application"] --> EmbeddedManifest
    Application --> ExternalManifest
    
    EmbeddedManifest --> |"contains"| AssemblyIdentity
    EmbeddedManifest --> |"contains"| Dependencies
    EmbeddedManifest --> |"contains"| Files
    
    Dependencies --> |"references"| OtherAssemblies["Other Assemblies"]
    OtherAssemblies --> |"may be in"| WinSxSManifest
```

Sources: [DependenciesLib/SxsManifest.cs:91-459]()

## Key Components

### SxS Classes

The SxS manifest processing system consists of two main classes:

1. **SxsEntry**: Represents a single assembly entry from a manifest
2. **SxsEntries**: A collection of `SxsEntry` objects

```mermaid
classDiagram
    class SxsEntry {
        +string Name
        +string Path
        +string Version
        +string Type
        +string PublicKeyToken
        +SxsEntry(string, string, string, string, string)
        +SxsEntry(SxsEntry)
        +SxsEntry(XElement, XElement, string)
    }
    
    class SxsEntries {
        +AddRange(SxsEntries)
        +Add(SxsEntry)
        +static FromSxsAssembly(XElement, XNamespace, string) SxsEntries
    }
    
    SxsEntries "1" o-- "*" SxsEntry : contains
```

Sources: [DependenciesLib/SxsManifest.cs:14-87]()

### SxsManifest Class

The `SxsManifest` class provides the main functionality for processing manifests and extracting dependencies:

```mermaid
classDiagram
    class SxsManifest {
        +static SxsEntries SxsFindTargetDll(string, string)
        +static SxsEntries ExtractDependenciesFromSxsElement(XElement, string, string, string)
        +static SxsEntries ExtractDependenciesFromSxsManifestFile(string, string, string, string)
        +static SxsEntries ExtractDependenciesFromSxsManifest(Stream, string, string, string)
        +static XDocument ParseSxsManifest(Stream)
        +static SxsEntries GetSxsEntries(PE)
    }
    
    class PE {
        +string Filepath
        +string GetManifest()
        +string GetProcessor()
    }
    
    SxsManifest ..> PE : uses
    SxsManifest ..> SxsEntries : creates and returns
```

Sources: [DependenciesLib/SxsManifest.cs:91-458](), [Dependencies/Program.cs:225-251]()

## Manifest Resolution Process

The SxS manifest resolution process follows a sophisticated search algorithm to locate and parse manifests according to Windows' Side-by-Side assembly rules.

```mermaid
flowchart TD
    Start([Start]) --> GetSxsEntries["SxsManifest.GetSxsEntries(PE)"]
    GetSxsEntries --> CheckExternalManifest{"External .manifest\nexists?"}
    
    CheckExternalManifest -->|Yes| LoadExternal["Load external manifest"]
    CheckExternalManifest -->|No| CheckEmbedded{"PE has embedded\nmanifest?"}
    
    CheckEmbedded -->|No| ReturnEmpty["Return empty SxsEntries"]
    CheckEmbedded -->|Yes| ParseEmbedded["Parse embedded manifest"]
    
    LoadExternal --> ProcessManifest["Process manifest"]
    ParseEmbedded --> ProcessManifest
    
    ProcessManifest --> ExtractAssemblies["Extract assembly elements"]
    ExtractAssemblies --> ExtractDependencies["Extract dependency elements"]
    
    ExtractAssemblies --> ForEachFile["For each <file> element"]
    ForEachFile --> CreateSxsEntry["Create SxsEntry"]
    CreateSxsEntry --> AddToResults["Add to results"]
    
    ExtractDependencies --> ForEachDependent["For each <dependentAssembly>"]
    ForEachDependent --> ResolveDependent["Resolve dependent assembly"]
    ResolveDependent --> AddDependenciesToResults["Add dependencies to results"]
    
    AddToResults --> ReturnResults["Return SxsEntries"]
    AddDependenciesToResults --> ReturnResults
    ReturnEmpty --> End([End])
    ReturnResults --> End
```

Sources: [DependenciesLib/SxsManifest.cs:422-457](), [DependenciesLib/SxsManifest.cs:337-379]()

## SxS Dependency Search Strategy

When resolving a dependent assembly referenced in a manifest, the system follows a specific search order that mirrors Windows' own search strategy:

```mermaid
flowchart TD
    Start([Assembly Name]) --> CheckWinSxS{"Has PublicKeyToken?"}
    
    CheckWinSxS -->|Yes| SearchWinSxS["Search WinSxS Folder"]
    SearchWinSxS --> MatchingManifest{"Found matching\nmanifest?"}
    MatchingManifest -->|Yes| ProcessWinSxsManifest["Process WinSxS manifest"]
    MatchingManifest -->|No| AppDirDLL["Check app dir for DLL"]
    
    CheckWinSxS -->|No| AppDirDLL
    
    AppDirDLL -->|Found| ReturnDLL["Return assembly entry"]
    AppDirDLL -->|Not Found| AppDirManifest["Check app dir for manifest"]
    
    AppDirManifest -->|Found| ProcessAppManifest["Process app manifest"]
    AppDirManifest -->|Not Found| SubDirDLL["Check assembly subdir for DLL"]
    
    SubDirDLL -->|Found| ReturnDLL
    SubDirDLL -->|Not Found| SubDirManifest["Check assembly subdir for manifest"]
    
    SubDirManifest -->|Found| ProcessSubManifest["Process subdirectory manifest"]
    SubDirManifest -->|Not Found| NotFound["Mark as not found"]
    
    ProcessWinSxsManifest --> ReturnProcessed["Return processed entries"]
    ProcessAppManifest --> ReturnProcessed
    ProcessSubManifest --> ReturnProcessed
    
    ReturnDLL --> End([End])
    ReturnProcessed --> End
    NotFound --> End
```

The search order is:

1. **WinSxS Folder**: If the assembly has a `publicKeyToken` attribute, search in the Windows SxS folder (`%WINDIR%\WinSxS\Manifests`)
2. **Application Directory**: Check for a DLL matching the assembly name in the application directory
3. **Application Directory Manifest**: Check for a manifest file matching the assembly name in the application directory
4. **Assembly Subdirectory**: Check for a DLL in a subdirectory named after the assembly
5. **Assembly Subdirectory Manifest**: Check for a manifest in a subdirectory named after the assembly

Sources: [DependenciesLib/SxsManifest.cs:94-323]()

## WinSxS Manifest Resolution

The most complex part of SxS resolution is resolving manifests in the Windows SxS folder. This process involves matching an assembly reference to the correct manifest file based on architecture, version, and other attributes.

```mermaid
flowchart LR
    subgraph "Assembly Identity"
        Name["name"]
        Version["version"]
        PubKey["publicKeyToken"]
        ProcArch["processorArchitecture"]
    end
    
    subgraph "WinSxS Search"
        GetManifests["Enumerate manifests in\nWinSxS\\Manifests"]
        RegexMatch["Create regex pattern\nfor manifest filename"]
        FindMatches["Find matching manifests"]
        SelectBest["Select highest version"]
        CheckDir["Verify corresponding\ndirectory exists"]
    end
    
    Name --> RegexMatch
    Version --> RegexMatch
    PubKey --> RegexMatch
    ProcArch --> RegexMatch
    
    GetManifests --> FindMatches
    RegexMatch --> FindMatches
    FindMatches --> SelectBest
    SelectBest --> CheckDir
    CheckDir --> |"Success"| ReturnPath["Return path to\nWinSxS component"]
```

For WinSxS resolution, the system:

1. Extracts the assembly attributes (name, version, publicKeyToken, processorArchitecture)
2. Constructs a regular expression pattern to find matching manifest files
3. Searches for the pattern in the WinSxS\Manifests directory
4. Selects the manifest with the highest version number
5. Verifies that the corresponding component directory exists
6. Processes the manifest to extract file entries

Sources: [DependenciesLib/SxsManifest.cs:145-269]()

## Manifest Parsing

SxS manifests are XML documents, but they sometimes contain special formatting or macros that require careful handling. The `ParseSxsManifest` method handles these peculiarities:

```mermaid
flowchart TD
    Start([Start]) --> OpenManifest["Read manifest content"]
    OpenManifest --> CleanupManifest["Clean up manifest XML:\n- Remove double quotes\n- Replace macros\n- Remove blank lines"]
    CleanupManifest --> SetupNamespaces["Set up XML namespaces"]
    SetupNamespaces --> ParseXml["Parse as XML document"]
    ParseXml --> Return([Return XDocument])
```

The parsing process includes:
1. Reading the manifest content
2. Cleaning up formatting issues (double quotes, macros)
3. Setting up XML namespaces
4. Parsing the content as an XML document

Sources: [DependenciesLib/SxsManifest.cs:381-419]()

## Integration with Dependency Resolution

The SxS manifest system is integrated into the broader dependency resolution process through the `BinaryCache.ResolveModule` method:

```mermaid
flowchart TD
    ResolveModule["BinaryCache.ResolveModule(PE, ModuleName)"] --> GetSxsEntries["Get SxsEntries for PE"]
    GetSxsEntries --> FindPeFromDefault["FindPe.FindPeFromDefault(...)"]
    FindPeFromDefault --> ApiSetCheck{"Is ApiSet?"}
    ApiSetCheck -->|Yes| SetApiSetStrategy["Set strategy to ApiSetSchema"]
    ApiSetCheck -->|No| UseFoundStrategy["Use found strategy"]
    SetApiSetStrategy --> LoadPe["Load resolved PE"]
    UseFoundStrategy --> LoadPe
    LoadPe --> ReturnResult["Return (Strategy, PE)"]
```

When resolving a module:
1. SxS entries are extracted from the parent PE file
2. These entries are passed to the `FindPeFromDefault` method
3. If a module is found via SxS resolution, its strategy is set to `ModuleSearchStrategy.SideBySide`
4. The resolved module is loaded and returned along with its resolution strategy

Sources: [DependenciesLib/BinaryCache.cs:84-124]()

## Command Line Interface

The SxS manifest processing system can be accessed through the Dependencies CLI tool using the `-sxsentries` option:

```
Dependencies.exe -sxsentries <FILE>
```

This command will display all SxS dependencies for the specified file.

Sources: [Dependencies/Program.cs:735-739](), [Dependencies/Program.cs:783-808]()

## Example SxS Entry Output

When displaying SxS dependencies, each entry shows:
- The assembly name
- The resolved file path
- Whether the dependency was successfully resolved (indicated by `[+]`) or not found (indicated by `[x]`)

Here's an example output format:
```
[-] sxs dependencies for executable: C:\Program Files\MyApp\MyApp.exe
  [+] Microsoft.Windows.Common-Controls : C:\Windows\WinSxS\amd64_microsoft.windows.common-controls_6595b64144ccf1df_6.0.19041.1110_none_60b5254171f9507e\comctl32.dll
  [x] Microsoft.VC80.CRT : file ???
```

Sources: [Dependencies/Program.cs:233-246]()

## Performance Considerations

SxS manifest processing can be resource-intensive, particularly when resolving dependencies in the WinSxS folder, which may contain thousands of manifest files. The system employs several optimizations:

1. Caching of SxS entries for a PE file
2. Early filtering of manifest files using regular expressions
3. Version comparison to quickly identify the highest available version

Sources: [DependenciesLib/BinaryCache.cs:79-91](), [Dependencies/Program.cs:608-688]()

## Common Issues

The SxS resolution process may fail for several reasons:

1. Missing WinSxS components
2. Incorrect manifest format
3. Malformed XML in manifests (handled by robust parsing)
4. Path issues in WoW64 scenarios (handled by filesystem redirection prevention)

The system includes error handling to gracefully handle these issues, marking dependencies as "not found" when they cannot be resolved.

Sources: [DependenciesLib/SxsManifest.cs:96-123](), [ClrPhlib/src/managed/NativeFile.cpp:19-70]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document provides an overview of the user interfaces available in the Dependencies project. Dependencies offers two main interfaces for analyzing PE (Portable Executable) file dependencies: a command-line interface (CLI) and a graphical user interface (GUI). Both interfaces leverage the same core analysis engine but present results in different ways suited to different use cases.

For information about the core analysis components, see [PE Analysis Core](#2.3). For details on the native bridge that enables PE file analysis, see [Native Bridge](#2.4).

## 1. Interface Overview

Dependencies provides two distinct user interface options:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe\nCommand-Line Interface"]
        GUI["DependenciesGui.exe\nWPF Application"]
    end
    
    subgraph "Core Functionality"
        DL["DependenciesLib\nAnalysis Engine"]
        BC["BinaryCache\nPE File Handler"]
        FR["File Resolution"]
    end
    
    CLI --> DL
    GUI --> DL
    DL --> BC
    DL --> FR
    
    subgraph "User Settings"
        S1["Tree Building Mode"]
        S2["Binary Cache Option"]
        S3["Path Display Format"]
    end
    
    S1 --> DL
    S2 --> BC
    S3 --> |"Affects display in"| CLI
    S3 --> |"Affects display in"| GUI
```

The diagram illustrates how both interfaces connect to the same core functionality while providing different user experiences.

Sources: [Dependencies/Program.cs:693-891](), [DependenciesGui/App.xaml.cs:17-170]()

## 2. Command-Line Interface

The CLI (`Dependencies.exe`) is designed for scripting, automation, and quick analysis of PE files. It offers various commands to extract specific information from binaries.

### 2.1 Command Structure and Options

```mermaid
flowchart LR
    subgraph "Dependencies.exe"
        CmdParser["Command Parser\n(NDesk.Options)"]
    end
    
    subgraph "Commands"
        K["knowndll\nList Known DLLs"]
        A["apisets\nList API Set Redirections"]
        M["manifest\nShow PE Manifest"]
        S["sxsentries\nShow SxS Dependencies"]
        I["imports\nList Module Imports"]
        E["exports\nList Module Exports"]
        AR["assemblyrefs\nShow Assembly References"]
        MR["modulerefs\nShow Module References"]
        C["chain\nFull Dependency Chain"]
        ML["modules\nList Resolved Modules"]
    end
    
    subgraph "Global Options"
        J["json\nJSON Output Format"]
        CA["cache\nUse Binary Cache"]
        D["depth\nLimit Recursion Depth"]
    end
    
    CmdParser --> K
    CmdParser --> A
    CmdParser --> M
    CmdParser --> S
    CmdParser --> I
    CmdParser --> E
    CmdParser --> AR
    CmdParser --> MR
    CmdParser --> C
    CmdParser --> ML
    
    CmdParser --> J
    CmdParser --> CA
    CmdParser --> D
```

All commands operate on a target PE file, except for `knowndll` and `apisets`, which display system-wide information.

Sources: [Dependencies/Program.cs:783-807](), [Dependencies/Program.cs:821-889]()

### 2.2 Available Commands and Examples

| Command | Description | Example |
|---------|-------------|---------|
| `-knowndll` | Lists all known DLLs registered in the system | `Dependencies.exe -knowndll` |
| `-apisets` | Lists all API set schema redirections | `Dependencies.exe -apisets` |
| `-manifest` | Shows the embedded manifest of a PE file | `Dependencies.exe -manifest sample.dll` |
| `-sxsentries` | Shows all Side-by-Side assembly dependencies | `Dependencies.exe -sxsentries app.exe` |
| `-imports` | Lists all imports of a module | `Dependencies.exe -imports kernel32.dll` |
| `-exports` | Lists all exports of a module | `Dependencies.exe -exports ntdll.dll` |
| `-chain` | Displays the full dependency chain | `Dependencies.exe -chain -depth=2 app.exe` |
| `-modules` | Lists all resolved modules | `Dependencies.exe -modules app.exe` |

Sources: [Dependencies/Program.cs:694-780]()

### 2.3 Output Formats

The CLI supports two output formats:

1. **Text Output** (default): Human-readable format with descriptive headers and formatting
2. **JSON Output** (with `-json` flag): Machine-readable JSON format suitable for parsing

```
# Text output example (simplified)
[-] Import listing for file : C:\Windows\System32\kernel32.dll
Import from module ntdll.dll :
	Function NtCreateFile
	Function NtOpenFile
	...

# JSON output would structure the same data in JSON format
```

Sources: [Dependencies/Program.cs:695-709]()

## 3. Graphical User Interface

The GUI (`DependenciesGui.exe`) provides an interactive environment for analyzing dependencies visually, with multiple synchronized views of the module information.

### 3.1 Main Window and Layout

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
    }
    
    class DependencyWindow {
        +PE Pe
        +DllTreeView TreeView
        +ModulesList ModulesView
        +ImportList ImportsView
        +ExportList ExportsView
        +ConstructDependencyTree()
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImport~ Imports
        +List~PeExport~ Exports
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" DependencyModuleList : contains as ModulesList
    DependencyWindow "1" *-- "1" DependencyImportList : contains as ImportList
    DependencyWindow "1" *-- "1" DependencyExportList : contains as ExportList
    DllTreeView "1" *-- "*" ModuleTreeViewItem : contains
    ModuleTreeViewItem "1" --> "1" DisplayModuleInfo : references
```

The GUI layout is divided into several panels:
- Tree View (left): Hierarchical view of the dependency tree
- Import/Export Lists (right top/bottom): Details of imports and exports
- Module List (bottom): Tabular view of all resolved modules

Sources: [DependenciesGui/DependencyWindow.xaml:1-226](), [DependenciesGui/DependencyWindow.xaml.cs:509-570]()

### 3.2 Dependency Tree View

The tree view displays the hierarchical structure of module dependencies, starting from the root PE file.

```mermaid
graph TD
    Root["Root Module"] --> Dep1["Dependency 1"]
    Root --> Dep2["Dependency 2"]
    Dep1 --> SubDep1["Sub-Dependency 1.1"]
    Dep1 --> SubDep2["Sub-Dependency 1.2"]
    Dep2 --> SubDep3["Sub-Dependency 2.1"]
    
    style Root fill:white,stroke:black
    style Dep1 fill:white,stroke:black
    style Dep2 fill:white,stroke:black
    style SubDep1 fill:white,stroke:black
    style SubDep2 fill:white,stroke:black
    style SubDep3 fill:white,stroke:black
```

Each node in the tree represents a module (DLL or EXE) and uses visual indicators to show:
- Module type (icon based on file type)
- Error status (red overlay for not found modules)
- Warning status (orange overlay for modules with children errors)
- Special indicators (delay-load DLLs, API sets)

Sources: [DependenciesGui/DependencyWindow.xaml.cs:226-507](), [DependenciesGui/Shell32IconExtractor.cs:134-171]()

### 3.3 Module List View

The module list provides a tabular view of all modules involved in the dependency tree.

Columns include:
- Module name/path
- CPU architecture (x86, x64, ARM)
- Module type (DLL, EXE)
- File size
- Image base
- Entry point
- Checksum information

Users can sort by any column and filter the list to find specific modules.

Sources: [DependenciesGui/DependencyModuleList.xaml:1-119](), [DependenciesGui/DependencyModuleList.xaml.cs:59-123]()

### 3.4 Import and Export Views

When a module is selected in either the tree view or module list:
- Import List: Shows all functions imported by the selected module
- Export List: Shows all functions exported by the selected module

These lists help identify specific function dependencies between modules.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:190-202]()

## 4. Shared Behavior and Configuration

Both interfaces share several configuration options that affect analysis behavior.

### 4.1 Tree Building Behavior

Controls how deeply dependencies are analyzed, configured via:
- In GUI: Settings menu
- In CLI: `-depth` parameter

```mermaid
flowchart TD
    TB["Tree Building Options"] --> CH["Child Only\nOnly direct dependencies"]
    TB --> RD["Recursive on Direct Imports\nRecursive for direct imports only"]
    TB --> RF["Recursive\nFull recursive analysis"]
    
    subgraph "Memory vs Depth Trade-off"
        CH --> |"Low Memory\nLimited Depth"| LM["👍"]
        RF --> |"High Memory\nFull Depth"| HM["👍"]
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101]()

### 4.2 Binary Cache Option

Controls how PE files are loaded to prevent file locking issues:

```mermaid
flowchart LR
    BC["Binary Cache Option"] --> YC["Yes (Default)\nCopy to temp location\nPrevents file locking"]
    BC --> NC["No\nAccess files directly\nFaster but locks files"]
```

This option is particularly important when analyzing files that might be in use by other processes.

Sources: [DependenciesLib/BinaryCache.cs:38-54](), [DependenciesGui/DependencyWindow.xaml.cs:108-159]()

### 4.3 Path Display Option

Controls how module paths are displayed throughout the UI:
- Full paths: Complete file system path
- Filenames only: Just the filename portion

This setting is applied consistently across both interfaces.

Sources: [DependenciesGui/Models/ModuleInfo.cs:204-255]()

## 5. UI Process Flow

The following diagram illustrates how user actions in the interfaces flow through to the core analysis components:

```mermaid
sequenceDiagram
    participant User
    participant UI as "CLI/GUI Interface"
    participant DL as "DependenciesLib"
    participant BC as "BinaryCache"
    participant PR as "PE Resolution"
    
    User->>UI: Open PE File
    UI->>DL: Request Analysis
    DL->>BC: Load PE File
    
    alt BinaryCache Enabled
        BC->>BC: Copy to Cache Directory
    else BinaryCache Disabled
        BC->>BC: Access File Directly
    end
    
    BC-->>DL: Return PE Object
    DL->>PR: Resolve Dependencies
    PR-->>DL: Return Resolved Modules
    
    loop For Each Dependency
        DL->>BC: Load Dependency
        BC-->>DL: Return Dependency PE
        DL->>DL: Process Recursively (Based on Tree Building Option)
    end
    
    DL-->>UI: Return Analysis Results
    UI-->>User: Display Results
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:924-990](), [DependenciesLib/BinaryCache.cs:402-457]()

## 6. User Interface Features

### 6.1 Contextual Actions

Both interfaces provide contextual actions for working with modules:

In the GUI:
- Find module in tree/list
- Open module in separate instance
- Open in external PE viewer
- Copy module path to clipboard
- View module search order

Sources: [DependenciesGui/DependencyWindow.xaml.cs:432-497](), [DependenciesGui/Models/ModuleInfo.cs:367-472]()

### 6.2 Visual Indicators

The GUI uses visual indicators to highlight issues:

- Red overlay: Module not found or has missing imports
- Orange overlay: Module has a child with errors
- Clock icon: Delay-loaded module
- Reference icon: CLR reference

These indicators help quickly identify problematic areas in the dependency tree.

Sources: [DependenciesGui/Shell32IconExtractor.cs:134-171](), [DependenciesGui/DependencyWindow.xaml:104-155]()

## 7. Error Handling and Edge Cases

Both interfaces handle various error conditions:

- Not found modules
- Invalid PE files
- Missing imports
- API set redirections
- SxS assembly resolution failures
- CLR assembly resolution issues

The interfaces provide appropriate error messages and visual indicators to help diagnose these issues.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:550-571](), [DependenciesGui/DependencyWindow.xaml.cs:675-691]()

---

# Page: Command-Line Arguments

# Command-Line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/Dependencies.csproj](Dependencies/Dependencies.csproj)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [Dependencies/packages.config](Dependencies/packages.config)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/packages.config](DependenciesGui/packages.config)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)

</details>



This document provides a comprehensive reference for the command-line arguments available in the Dependencies.exe command-line interface (CLI) tool. The CLI tool allows for scriptable analysis of PE (Portable Executable) file dependencies and offers various output formats and analysis options. For information about the graphical user interface, see [GUI Components](#4.2).

## Overview

Dependencies.exe is a command-line utility that analyzes PE files to determine their dependencies, similar to the classic Dependency Walker tool. It can display import tables, export tables, dependency chains, and other PE metadata through a scriptable interface suitable for automation and integration into other tools.

```mermaid
flowchart TD
    subgraph "Dependencies.exe Workflow"
        Start["Command Execution"]
        Init["Initialize PhLib"]
        Parse["Parse Command-Line Arguments"]
        
        Command{{"Command Type?"}}
        
        NoFileNeeded["Execute commands that don't require a file<br>(ApiSets, KnownDLLs)"]
        LoadFile["Load PE File"]
        ValidatePE{"Valid PE?"}
        ExecuteCmd["Execute Analysis Command"]
        FormatOutput["Format Output (Text/JSON)"]
        Exit["Exit"]
        
        Start --> Init
        Init --> Parse
        Parse --> Command
        
        Command -->|"Global info<br>(-apisets, -knowndll)"| NoFileNeeded
        Command -->|"File analysis<br>(all other commands)"| LoadFile
        
        LoadFile --> ValidatePE
        ValidatePE -->|"Yes"| ExecuteCmd
        ValidatePE -->|"No"| Exit
        
        ExecuteCmd --> FormatOutput
        FormatOutput --> Exit
        NoFileNeeded --> FormatOutput
    end
```

Sources: [Dependencies/Program.cs:821-891]()

## Command-Line Syntax

The basic syntax for using Dependencies.exe is:

```
Dependencies.exe [OPTIONS] <FILE>
```

Where:
- `[OPTIONS]` are the command-line arguments documented below
- `<FILE>` is the path to the PE file to analyze (required for most commands)

### Getting Help

To display the built-in help, use:

```
Dependencies.exe -h
```

or

```
Dependencies.exe -help
```

This will display a usage message with all available options.

Sources: [Dependencies/Program.cs:783-808](), [Dependencies/Program.cs:834]()

## Available Arguments

Dependencies.exe supports the following command-line arguments:

### General Options

| Argument | Description |
|----------|-------------|
| `-h` or `-help` | Display help message |
| `-json` | Export results in JSON format instead of text |
| `-cache` | Load and use binary cache to prevent DLL file locking |
| `-d=N` or `-depth=N` | Limit recursion depth to N levels when analyzing dependency chains |

### System Information Commands

These commands don't require a PE file argument:

| Argument | Description |
|----------|-------------|
| `-knowndll` | List all Windows known DLLs (both 32-bit and 64-bit) |
| `-apisets` | Display the system's ApiSet schema (API set DLL → host DLL mappings) |

### PE Analysis Commands

These commands require a PE file argument:

| Argument | Description |
|----------|-------------|
| `-apisetsdll` | Dump the ApiSet schema from the specified ApiSet schema file |
| `-manifest` | Show manifest information embedded in the PE file |
| `-sxsentries` | Dump all Side-by-Side (SxS) dependencies of the PE file |
| `-imports` | List all imported functions and DLLs |
| `-exports` | List all exported functions |
| `-assemblyrefs` | List .NET assembly references (for .NET assemblies) |
| `-modulerefs` | List .NET module references (for .NET assemblies) |
| `-chain` | Dump the entire dependency chain recursively |
| `-modules` | List all resolved modules referenced by the PE file |

Sources: [Dependencies/Program.cs:834-848](), [Dependencies/Program.cs:783-808]()

## Command Processing Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Dependencies.exe"
    participant PhLib as "PhLib (Native Bridge)"
    participant Cache as "BinaryCache"
    participant Analysis as "Analysis Methods"
    
    User->>CLI: Run with arguments
    CLI->>PhLib: InitializePhLib()
    CLI->>CLI: Parse arguments
    
    alt Global information commands
        CLI->>Analysis: Execute without PE file
    else PE analysis commands
        CLI->>CLI: Check if file exists
        CLI->>Cache: Load PE file
        CLI->>Analysis: Execute with PE file
    end
    
    Analysis->>CLI: Return results
    CLI->>User: Display formatted output
```

Sources: [Dependencies/Program.cs:821-891](), [Dependencies/Program.cs:711-782]()

## Output Formats

Dependencies.exe supports two output formats:

1. **Text Format (Default)**: Human-readable output suitable for direct viewing.
2. **JSON Format (with `-json`)**: Machine-readable output suitable for further processing.

### Text Format Example

When analyzing imports with the `-imports` argument, the text output looks like:

```
[-] Import listing for file : C:\Windows\System32\kernel32.dll
Import from module ntdll.dll :
    Function NtCreateFile
    Function NtOpenFile
    Function NtReadFile
    ...
[-] Import listing done
```

### JSON Format Example

The same analysis with `-json` added would produce structured JSON output:

```json
{
  "Imports": [
    {
      "Name": "ntdll.dll",
      "ImportList": [
        {
          "Name": "NtCreateFile",
          "Ordinal": 0,
          "ImportByOrdinal": false,
          "DelayImport": false
        },
        ...
      ]
    },
    ...
  ]
}
```

Sources: [Dependencies/Program.cs:695-709](), [Dependencies/Program.cs:165-190]()

## Advanced Features

### Binary Cache

The `-cache` option enables a binary cache mechanism that helps prevent file locking issues. When enabled:

1. The tool copies the target PE file to a cache directory in the user's AppData folder
2. It performs analysis on the cached copy instead of the original
3. This allows analyzing files that might be in use by other processes

```mermaid
flowchart TD
    Start["Load PE file"] --> CacheEnabled{"Cache Enabled?"}
    
    CacheEnabled -->|"Yes"| CopyToCache["Copy PE to AppData cache"]
    CacheEnabled -->|"No"| DirectLoad["Load PE directly"]
    
    CopyToCache --> LoadCachedPE["Analyze cached PE"]
    DirectLoad --> Analyze["Analyze PE"]
    
    LoadCachedPE --> Result["Return Results"]
    Analyze --> Result
```

Sources: [DependenciesLib/BinaryCache.cs:11-52](), [Dependencies/Program.cs:836]()

### Recursion Depth Control

The `-depth` option controls how deep the dependency analysis should go when examining nested dependencies:

- A value of 0 analyzes only the direct dependencies of the target file
- A value of 1 analyzes direct dependencies and their dependencies (two levels total)
- Higher values analyze deeper levels of dependencies
- Default is to analyze the entire dependency tree with no depth limit

This is particularly useful for large applications where a complete dependency tree might be very large.

Sources: [Dependencies/Program.cs:611-625](), [Dependencies/Program.cs:837]()

## Command Reference Table

This table provides a quick reference to all command-line options along with their corresponding implementation methods:

| Argument | Implementation Method | Description |
|----------|------------------------|-------------|
| `-knowndll` | `DumpKnownDlls()` | List all known DLLs |
| `-apisets` | `DumpApiSets()` | List ApiSet redirections |
| `-apisetsdll` | `DumpApiSets(PE)` | List ApiSet redirections from a specific file |
| `-manifest` | `DumpManifest(PE)` | Show manifest information |
| `-sxsentries` | `DumpSxsEntries(PE)` | Show SxS dependencies |
| `-imports` | `DumpImports(PE)` | List imports |
| `-exports` | `DumpExports(PE)` | List exports |
| `-assemblyrefs` | `DumpAssemblyReferences(PE)` | List .NET assembly references |
| `-modulerefs` | `DumpModuleReferences(PE)` | List .NET module references |
| `-chain` | `DumpDependencyChain(PE)` | Show dependency tree |
| `-modules` | `DumpModules(PE)` | List resolved modules |

Sources: [Dependencies/Program.cs:711-782](), [Dependencies/Program.cs:834-848]()

## Common Usage Examples

### View Direct Dependencies

To view the direct dependencies of a DLL:

```
Dependencies.exe -modules C:\Windows\System32\kernel32.dll
```

### Export Dependency Chain to JSON

To generate a JSON representation of the entire dependency chain:

```
Dependencies.exe -json -chain C:\path\to\application.exe
```

### Analyze Imports with Limited Depth

To analyze imports with a maximum recursion depth of 2:

```
Dependencies.exe -depth=2 -chain C:\path\to\application.dll
```

### View .NET Assembly References

For .NET assemblies, you can view their assembly references:

```
Dependencies.exe -assemblyrefs C:\path\to\dotnet\assembly.dll
```

### Prevent File Locking

To analyze a file that might be in use by other processes:

```
Dependencies.exe -cache -imports C:\Windows\System32\user32.dll
```

Sources: [Dependencies/Program.cs:821-891]()

## Error Handling

The command-line tool provides error messages in several scenarios:

- If the specified file doesn't exist
- If the file exists but isn't a valid PE file
- If the requested operation requires a file argument but none was provided
- If the JSON output format isn't supported for a particular command

Error messages are printed to the standard error stream and the program exits with a non-zero status code.

Sources: [Dependencies/Program.cs:874-886](), [Dependencies/Program.cs:775-776]()

## Integration with Other Tools

The JSON output format (`-json` flag) makes it easy to integrate Dependencies.exe with other tools and scripts. The structured JSON output can be parsed by other programs for further analysis, reporting, or visualization.

For example, you could use PowerShell to post-process the JSON output:

```powershell
$deps = Dependencies.exe -json -modules C:\path\to\app.exe | ConvertFrom-Json
$deps | Where-Object { $_.SearchStrategy -eq "NOT_FOUND" } | Select-Object ModuleName
```

This would list all modules that couldn't be found during dependency resolution.

Sources: [Dependencies/Program.cs:700-708]()

---

# Page: GUI Components

# GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DependenciesGui/CustomHeaderViewModel.cs](DependenciesGui/CustomHeaderViewModel.cs)
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/DragablzCustomHeader.cs](DependenciesGui/DragablzCustomHeader.cs)
- [DependenciesGui/DragablzCustomHeader.xaml](DependenciesGui/DragablzCustomHeader.xaml)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/MainWindow.xaml](DependenciesGui/MainWindow.xaml)
- [DependenciesGui/MainWindow.xaml.cs](DependenciesGui/MainWindow.xaml.cs)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/SearchFolder.xaml](DependenciesGui/SearchFolder.xaml)
- [DependenciesGui/SearchFolder.xaml.cs](DependenciesGui/SearchFolder.xaml.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)

</details>



## Purpose and Scope

This document provides a technical overview of the graphical user interface (GUI) components in the Dependencies project. The GUI enables visual inspection of PE (Portable Executable) file dependencies through an intuitive window-based interface with various specialized panels and views. This page focuses on the structure and interaction of UI elements, their implementation details, and data flow.

For information about the command-line interface, see [CLI Tool (Dependencies.exe)](#2.1). For details on the core PE analysis functionality used by both interfaces, see [PE Analysis Core (DependenciesLib)](#2.3).

## Component Architecture Overview

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
        +ObservableCollection~RecentMenuItem~ RecentsItems
        -IInterTabClient _interTabClient
        -bool _Master
    }
    
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +List~string~ CustomSearchFolders
        +InitializeView()
        -ConstructDependencyTree()
        -ProcessPe()
    }
    
    class DllTreeView {
        +Items
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
        +string GetTreeNodeHeaderName()
        +RelayCommand OpenPeviewerCommand
        +RelayCommand OpenNewAppCommand
    }
    
    class DependencyModuleList {
        +AddModule(DisplayModuleInfo)
        +RelayCommand DoFindModuleInTreeCommand
        +RelayCommand ConfigureSearchOrderCommand
    }
    
    class DependencyImportList {
        +SetImports(string, List~PeImportDll~)
    }
    
    class DependencyExportList {
        +SetExports(List~PeExport~)
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImportDll~ Imports
        +List~PeExport~ Exports
        +string Status
    }
    
    class SearchFolder {
        +ObservableCollection~SearchFolderItem~ SearchFolders
        +string WorkingDirectory
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" DependencyModuleList : contains
    DependencyWindow "1" *-- "1" DependencyImportList : contains 
    DependencyWindow "1" *-- "1" DependencyExportList : contains
    DllTreeView "1" *-- "*" ModuleTreeViewItem : contains
    ModuleTreeViewItem "1" --> "1" DisplayModuleInfo : references
    DependencyModuleList "1" --> "*" DisplayModuleInfo : displays
    SearchFolder "1" --> "1" DependencyWindow : configures
```

Sources: [DependenciesGui/MainWindow.xaml.cs:83-175](DependenciesGui/MainWindow.xaml.cs:83-175), [DependenciesGui/DependencyWindow.xaml.cs:513-520](DependenciesGui/DependencyWindow.xaml.cs:513-520), [DependenciesGui/DependencyWindow.xaml.cs:226-372](DependenciesGui/DependencyWindow.xaml.cs:226-372), [DependenciesGui/Models/ModuleInfo.cs:148-195](DependenciesGui/Models/ModuleInfo.cs:148-195), [DependenciesGui/DependencyModuleList.xaml.cs:59-112](DependenciesGui/DependencyModuleList.xaml.cs:59-112), [DependenciesGui/SearchFolder.xaml.cs:48-96](DependenciesGui/SearchFolder.xaml.cs:48-96)

## Main Window

The `MainWindow` class is the primary entry point for the GUI application. It serves as a container for one or more `DependencyWindow` instances, each analyzing a separate PE file. It utilizes the Dragablz library to provide a modern tab-based interface with docking and window management capabilities.

```mermaid
graph TD
    subgraph "MainWindow"
        MM["MainMenu"]
        TC["TabControl (Dragablz)"]
        DM["Default Message"]
        SB["Status Bar"]
    end
    
    subgraph "Tab Management"
        ITClient["DependenciesInterTabClient"]
        Layout["DockablzLayout"]
    end
    
    subgraph "Menu Items"
        FileMenu["File Menu"]
        ViewMenu["View Menu"]
        OptionsMenu["Options Menu"]
        HelpMenu["Help Menu"]
    end
    
    subgraph "User Settings"
        Settings["Dependencies.Properties.Settings"]
    end
    
    MainWindow --> MM
    MainWindow --> TC
    MainWindow --> DM
    MainWindow --> SB
    
    TC --> ITClient
    TC --> Layout
    
    MM --> FileMenu
    MM --> ViewMenu
    MM --> OptionsMenu
    MM --> HelpMenu
    
    FileMenu --> OpenFile["Open File"]
    FileMenu --> RecentFiles["Recent Files"]
    FileMenu --> Exit["Exit"]
    
    ViewMenu --> SystemInfo["System Information"]
    ViewMenu --> FullPaths["Full Paths"]
    ViewMenu --> Undecorate["Undecorate C++ Functions"]
    ViewMenu --> Refresh["Refresh"]
    ViewMenu --> StatusBar["Status Bar"]
    
    OptionsMenu --> CustomizeSearch["Customize Search Folders"]
    OptionsMenu --> Properties["Properties"]
    
    HelpMenu --> About["About"]
    
    Settings --> FullPaths
    Settings --> Undecorate
    Settings --> StatusBar
```

Sources: [DependenciesGui/MainWindow.xaml:1-208](DependenciesGui/MainWindow.xaml:1-208), [DependenciesGui/MainWindow.xaml.cs:83-175](DependenciesGui/MainWindow.xaml.cs:83-175)

Key features of the main window include:

1. **Tab Management**: Uses Dragablz to provide tabs that can be dragged, docked, and reorganized.
   - `DependenciesInterTabClient` customizes behavior for empty tabs
   - The master window remains open when all tabs are closed

2. **File Opening**: Multiple ways to open PE files:
   - File menu > Open
   - Drag and drop files
   - Recent files list

3. **Recent Files**: Tracks recently opened files using `RecentsItems` collection
   - Can be displayed with full paths or just filenames based on settings

4. **User Settings**: Global settings for display options:
   - Full path display toggle
   - C++ function name undecorating
   - Status bar visibility

5. **Search Folder Configuration**: Allows customizing folders used for DLL resolution

The main window creates a `DependencyWindow` for each PE file opened, which is displayed as a tab in the Dragablz tab control.

Sources: [DependenciesGui/MainWindow.xaml.cs:134-145](DependenciesGui/MainWindow.xaml.cs:134-145), [DependenciesGui/MainWindow.xaml.cs:182-242](DependenciesGui/MainWindow.xaml.cs:182-242), [DependenciesGui/MainWindow.xaml.cs:344-355](DependenciesGui/MainWindow.xaml.cs:344-355)

## Dependency Window

The `DependencyWindow` class represents a single PE file analysis view. It's implemented as a `TabItem` and displays the dependency tree, module information, imports, and exports for a PE file.

```mermaid
graph TD
    subgraph "DependencyWindow Layout"
        direction TB
        TV["DllTreeView<br>(Dependency Tree)"]
        IL["ImportList<br>(Selected Module Imports)"]
        EL["ExportList<br>(Selected Module Exports)"]
        ML["ModulesList<br>(All Modules)"]
    end
    
    TV -->|"GridSplitter (Horizontal)"| ImportExportGrid
    ImportExportGrid -->|"GridSplitter (Vertical)"| IL
    ImportExportGrid -->|"GridSplitter (Vertical)"| EL
    TreeImportExportGrid -->|"GridSplitter (Horizontal)"| ML
    
    subgraph "TreeImportExportGrid"
        TV
        ImportExportGrid
    end
    
    subgraph "ImportExportGrid"
        IL
        EL
    end

    DependencyWindow -->|"Contains"| TreeImportExportGrid
    DependencyWindow -->|"Contains"| ML
```

Sources: [DependenciesGui/DependencyWindow.xaml:1-226](DependenciesGui/DependencyWindow.xaml:1-226), [DependenciesGui/DependencyWindow.xaml.cs:513-520](DependenciesGui/DependencyWindow.xaml.cs:513-520)

Key components and their functions:

1. **DllTreeView**: A hierarchical tree view showing the PE file's dependency tree
   - Each node is a `ModuleTreeViewItem` representing a module
   - Visual indicators show module status (missing, delay-load, API set)
   - Context menu provides actions like expanding/collapsing, viewing in PE viewer

2. **ModulesList**: A list view showing all modules in the analysis
   - Displays details like CPU architecture, file size, image base
   - Supports sorting and filtering

3. **ImportList**: Shows imports of the selected module
   - Updated when a module is selected in the tree or module list

4. **ExportList**: Shows exports of the selected module
   - Updated when a module is selected in the tree or module list

The dependency window performs the following major operations:

1. **PE File Analysis**: When opened, it loads and analyzes the specified PE file
2. **Dependency Tree Construction**: Builds a hierarchical tree of dependencies
3. **Import/Export Extraction**: Extracts and displays imports and exports
4. **Module Information Display**: Shows detailed module information

Sources: [DependenciesGui/DependencyWindow.xaml.cs:548-606](DependenciesGui/DependencyWindow.xaml.cs:548-606), [DependenciesGui/DependencyWindow.xaml.cs:962-978](DependenciesGui/DependencyWindow.xaml.cs:962-978)

## Module Tree View

The `DllTreeView` displays the hierarchical dependency tree with custom `ModuleTreeViewItem` nodes. Each node represents a module in the dependency chain.

```mermaid
classDiagram
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
        +string ModuleFilePath
        +ModuleFlag Flags
        +RelayCommand OpenPeviewerCommand
        +RelayCommand OpenNewAppCommand
        -bool _importsVerified
        -bool _has_child_errors
    }
    
    class DependencyNodeContext {
        +WeakReference ModuleInfo
        +bool IsDummy
    }
    
    class DisplayModuleInfo {
        +string _Name
        +string ModuleName()
        +string Filepath
        +ModuleFlag Flags
        +List~PeImportDll~ Imports
        +List~PeExport~ Exports
        +string Status
    }
    
    class ApiSetModuleInfo {
        +string ModuleName()
        +DisplayModuleInfo UnderlyingModule
    }
    
    class NotFoundModuleInfo {
        +string Filepath()
    }
    
    class ApiSetNotFoundModuleInfo {
        +string ModuleName()
        -string _HostName
    }
    
    ModuleTreeViewItem --> DependencyNodeContext : contains as DataContext
    DependencyNodeContext --> DisplayModuleInfo : references
    DisplayModuleInfo <|-- ApiSetModuleInfo : extends
    DisplayModuleInfo <|-- NotFoundModuleInfo : extends
    NotFoundModuleInfo <|-- ApiSetNotFoundModuleInfo : extends
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:201-221](DependenciesGui/DependencyWindow.xaml.cs:201-221), [DependenciesGui/DependencyWindow.xaml.cs:226-507](DependenciesGui/DependencyWindow.xaml.cs:226-507), [DependenciesGui/Models/ModuleInfo.cs:148-195](DependenciesGui/Models/ModuleInfo.cs:148-195), [DependenciesGui/Models/ModuleInfo.cs:60-78](DependenciesGui/Models/ModuleInfo.cs:60-78), [DependenciesGui/Models/ModuleInfo.cs:80-104](DependenciesGui/Models/ModuleInfo.cs:80-104), [DependenciesGui/Models/ModuleInfo.cs:107-146](DependenciesGui/Models/ModuleInfo.cs:107-146)

Key aspects of the module tree view:

1. **Visual Indicators**:
   - System icons for modules extracted using `ShellIcon.GetSmallIcon()`
   - Overlay icons for module status:
     - Red overlay for modules with errors (not found or missing imports)
     - Orange overlay for modules with erroneous child modules
     - Hourglass overlay for delay-loaded modules
     - Reference overlay for CLR references

2. **Module Information**:
   - `DisplayModuleInfo` contains basic module data
   - Specialized subclasses for specific module types:
     - `ApiSetModuleInfo`: API set redirections (with arrow to target)
     - `NotFoundModuleInfo`: Modules that couldn't be found
     - `ApiSetNotFoundModuleInfo`: API sets with missing implementations

3. **Context Menu Actions**:
   - Find module in module list
   - Expand/collapse tree nodes
   - Toggle full path display
   - Open module in PE viewer
   - Open module in a new Dependencies instance

4. **Error Detection**:
   - `HasErrors`: Indicates if the module has issues (not found, missing imports)
   - `HasChildErrors`: Indicates if any child module has issues
   - Error status propagated up the tree

Sources: [DependenciesGui/DependencyWindow.xaml:42-175](DependenciesGui/DependencyWindow.xaml:42-175), [DependenciesGui/Shell32IconExtractor.cs:18-171](DependenciesGui/Shell32IconExtractor.cs:18-171)

## Module List View

The `DependencyModuleList` is a custom ListView that displays all modules in the dependency analysis. It provides a tabular view with detailed information about each module.

```mermaid
graph TD
    subgraph "DependencyModuleList"
        ModuleColumn["Module Column<br>(Name/Path)"]
        MachineColumn["Machine Column<br>(CPU Architecture)"]
        TypeColumn["Type Column<br>(DLL/EXE)"]
        FileSizeColumn["File Size Column"]
        ImageBaseColumn["Image Base Column"]
        VirtualSizeColumn["Virtual Size Column"]
        EntryPointColumn["Entry Point Column"]
        SubsystemColumn["Subsystem Column"]
        SubsysVerColumn["Subsystem Version Column"]
        ChecksumColumn["Checksum Column<br>(with validation)"]
    end
    
    subgraph "Search and Filter"
        SearchBox["Search Box"]
        FilterApplier["Filter Applier"]
    end
    
    subgraph "Context Menu"
        HighlightTree["Highlight in Tree"]
        CopyPath["Copy Path"]
        SelectAll["Select All"]
        FullPaths["Full Paths Toggle"]
        ViewSeparate["View in Separate App"]
        ViewPeviewer["View in PE Viewer"]
        SearchOrder["Module Search Order"]
    end
    
    DependencyModuleList --> ModuleColumn
    DependencyModuleList --> MachineColumn
    DependencyModuleList --> TypeColumn
    DependencyModuleList --> FileSizeColumn
    DependencyModuleList --> ImageBaseColumn
    DependencyModuleList --> VirtualSizeColumn
    DependencyModuleList --> EntryPointColumn
    DependencyModuleList --> SubsystemColumn
    DependencyModuleList --> SubsysVerColumn
    DependencyModuleList --> ChecksumColumn
    
    DependencyModuleList --> SearchBox
    SearchBox --> FilterApplier
    
    DependencyModuleList --> ContextMenu
    ContextMenu --> HighlightTree
    ContextMenu --> CopyPath
    ContextMenu --> SelectAll
    ContextMenu --> FullPaths
    ContextMenu --> ViewSeparate
    ContextMenu --> ViewPeviewer
    ContextMenu --> SearchOrder
```

Sources: [DependenciesGui/DependencyModuleList.xaml:1-119](DependenciesGui/DependencyModuleList.xaml:1-119), [DependenciesGui/DependencyModuleList.xaml.cs:59-122](DependenciesGui/DependencyModuleList.xaml.cs:59-122)

The module list view displays the following information for each module:

1. **Basic Module Information**:
   - Icon (system icon with status overlay)
   - Module name (file name or full path)
   - Machine type (CPU architecture)
   - Module type (DLL, executable)

2. **Technical Details**:
   - File size
   - Image base address
   - Virtual size
   - Entry point address
   - Subsystem
   - Subsystem version
   - Checksum (with validation status)

3. **Functionality**:
   - Sorting by any column
   - Filtering with search box
   - Selection for detailed view
   - Context menu with various actions

The module list coordinates with the tree view through commands like `DoFindModuleInTreeCommand`, which allows locating a module in the tree when selected in the list.

Sources: [DependenciesGui/Models/ModuleInfo.cs:258-284](DependenciesGui/Models/ModuleInfo.cs:258-284), [DependenciesGui/Models/ModuleInfo.cs:305-328](DependenciesGui/Models/ModuleInfo.cs:305-328)

## Import and Export Lists

The Import and Export lists provide detailed information about the imports and exports of the selected module.

```mermaid
graph TD
    subgraph "DependencyImportList"
        ImportName["Import Name Column"]
        ImportModule["Module Column"]
        ImportOrdinal["Ordinal Column"]
        ImportHint["Hint Column"]
        ImportDelayed["Delayed Column"]
    end
    
    subgraph "DependencyExportList"
        ExportName["Export Name Column"]
        ExportOrdinal["Ordinal Column"]
        ExportAddress["Virtual Address Column"]
        ExportForwarded["Forwarded Column"]
    end
    
    ImportSelection["Selected Module"] --> DependencyImportList
    ImportSelection --> DependencyExportList
    
    subgraph "Import Context Menu"
        CopyImportName["Copy Name"]
        FindImportInExports["Find in Exports"]
        UndecorateName["Undecorate C++ Function"]
    end
    
    subgraph "Export Context Menu"
        CopyExportName["Copy Name"]
        CopyExportAddress["Copy Address"]
        UndecorateName
    end
    
    DependencyImportList --> ImportName
    DependencyImportList --> ImportModule
    DependencyImportList --> ImportOrdinal
    DependencyImportList --> ImportHint
    DependencyImportList --> ImportDelayed
    
    DependencyExportList --> ExportName
    DependencyExportList --> ExportOrdinal
    DependencyExportList --> ExportAddress
    DependencyExportList --> ExportForwarded
    
    DependencyImportList --> ImportContextMenu
    ImportContextMenu --> CopyImportName
    ImportContextMenu --> FindImportInExports
    ImportContextMenu --> UndecorateName
    
    DependencyExportList --> ExportContextMenu
    ExportContextMenu --> CopyExportName
    ExportContextMenu --> CopyExportAddress
    ExportContextMenu --> UndecorateName
```

Both lists support filtering and sorting to help navigate large sets of imports and exports. The import and export data comes from the `PE` class's `GetImports()` and `GetExports()` methods, which use the native bridge to extract information from the PE file.

When a module is selected in either the tree view or module list, the `DependencyWindow` class updates the import and export lists with the selected module's data.

The `Undecorate` setting controls whether C++ function names are displayed in their mangled form or demangled for better readability.

Sources: [DependenciesGui/DependencyWindow.xaml:190-202](DependenciesGui/DependencyWindow.xaml:190-202)

## Search Folder Configuration

The `SearchFolder` dialog allows customizing the folders used for DLL resolution during dependency analysis.

```mermaid
classDiagram
    class SearchFolder {
        +ObservableCollection~SearchFolderItem~ _CustomSearchFolders
        +string WorkingDirectory
        +EnsureSearchFolderHasDummyEntry()
        +OnBinaryWorkindDirectoryChange()
        +OnCancel()
        +OnValidate()
    }
    
    class SearchFolderItem {
        +string Folder
        +bool IsEditable
        +bool Dummy
        +PropertyChanged event
    }
    
    class DependencyWindow {
        +string WorkingDirectory
        +List~string~ CustomSearchFolders
        +InitializeView()
    }
    
    SearchFolder "1" *-- "*" SearchFolderItem : contains
    SearchFolder --> DependencyWindow : configures
```

Sources: [DependenciesGui/SearchFolder.xaml:1-170](DependenciesGui/SearchFolder.xaml:1-170), [DependenciesGui/SearchFolder.xaml.cs:19-78](DependenciesGui/SearchFolder.xaml.cs:19-78), [DependenciesGui/SearchFolder.xaml.cs:122-136](DependenciesGui/SearchFolder.xaml.cs:122-136)

The search folder dialog includes:

1. **Working Directory Configuration**:
   - Text field showing current working directory
   - Browse button to select a new directory

2. **Search Folder List**:
   - List of additional search folders
   - Buttons for adding, editing, removing, and reordering folders
   - Support for drag and drop of folders

3. **Actions**:
   - Add a new search folder
   - Edit an existing folder
   - Browse for folders
   - Delete a folder
   - Move folders up/down to change priority
   - Apply changes or cancel

When changes are applied, the `DependencyWindow` is updated with the new search folders and working directory, and the view is refreshed to reflect the changes in dependency resolution.

The search folders are used during the DLL resolution process in order of priority, helping locate dependencies that might be in non-standard locations.

Sources: [DependenciesGui/SearchFolder.xaml.cs:138-177](DependenciesGui/SearchFolder.xaml.cs:138-177), [DependenciesGui/DependencyWindow.xaml.cs:627-673](DependenciesGui/DependencyWindow.xaml.cs:627-673)

## Data Flow and Tree Construction

The dependency tree construction is a key process in the GUI:

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant DW as DependencyWindow
    participant TV as DllTreeView
    participant BC as BinaryCache
    participant CP as ClrPhlib
    
    MW->>+DW: OpenNewDependencyWindow(filename)
    DW->>+CP: LoadBinary(filename)
    CP-->>-DW: Return PE object
    
    DW->>DW: InitializeView()
    DW->>+BC: ResolveModule(filename)
    BC-->>-DW: Return module info
    
    DW->>TV: Create root tree node
    
    DW->>+DW: ConstructDependencyTree()
    DW->>+DW: ProcessPe()
    
    loop For each import
        DW->>+BC: ResolveImport()
        BC-->>-DW: Return ImportContext
        DW->>DW: Check for API sets
        DW->>DW: Check for AppInit DLLs
        DW->>DW: Check for CLR imports
    end
    
    DW->>TV: Add child nodes
    
    loop For recursive imports (based on settings)
        DW->>+DW: ConstructDependencyTree(child)
    end
    
    DW-->>-DW: Tree construction complete
    DW-->>-MW: DependencyWindow ready
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:924-988](DependenciesGui/DependencyWindow.xaml.cs:924-988), [DependenciesGui/DependencyWindow.xaml.cs:613-673](DependenciesGui/DependencyWindow.xaml.cs:613-673)

The key aspects of the tree construction process:

1. **PE Loading**: The PE file is loaded through the BinaryCache to prevent file locking
   - Binary cache behavior is configurable through settings

2. **Initial Analysis**: The root PE file is analyzed to extract imports
   - Each import module is resolved through various search strategies
   - Import resolution considers API sets, SxS manifests, and search paths

3. **Tree Building Behavior**: Three configurable behaviors determine how deep to build the tree:
   - `ChildOnly`: Only direct imports are analyzed
   - `RecursiveOnlyOnDirectImports`: Recursively analyze direct imports but not delay imports
   - `Recursive`: Fully recursive analysis of all imports

4. **Special Import Types**:
   - API Sets: Windows API mapping system, resolved to actual implementation DLLs
   - AppInit DLLs: DLLs loaded by User32.dll, detected through registry
   - CLR References: For .NET assemblies, Mono.Cecil is used to detect managed references

5. **Error Detection**: During tree construction, various error conditions are detected:
   - Missing modules (modules that can't be found)
   - Missing imports (functions that can't be found in modules)
   - Propagation of errors up the tree

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101](DependenciesGui/DependencyWindow.xaml.cs:48-101), [DependenciesGui/DependencyWindow.xaml.cs:693-916](DependenciesGui/DependencyWindow.xaml.cs:693-916)

## Visual Elements and Custom Controls

The Dependencies GUI uses several custom controls and visual elements to provide a rich user experience:

1. **Custom Tab Headers**: Using Dragablz for draggable, dockable tabs
   - `DragablzCustomHeader` with middle-click close functionality
   - `CustomHeaderViewModel` for header data binding

2. **Custom Tree Node Visualization**:
   - System icons for modules
   - Overlay icons for module status
   - Error indicators

3. **Custom List Views**:
   - `DependencyCustomListView` base class with filtering capability
   - Specialized list views for modules, imports, and exports

4. **Grid Splitters**: Allowing resize of different panes

5. **Icon Extraction and Overlay**:
   - `ShellIcon` class for extracting icons from PE files
   - `ImageToHeaderConverter` for converting to WPF image sources
   - `OverlayImageToHeaderConverter` for status overlay icons

Sources: [DependenciesGui/DragablzCustomHeader.xaml:1-33](DependenciesGui/DragablzCustomHeader.xaml:1-33), [DependenciesGui/CustomHeaderViewModel.cs:1-46](DependenciesGui/CustomHeaderViewModel.cs:1-46), [DependenciesGui/Shell32IconExtractor.cs:18-171](DependenciesGui/Shell32IconExtractor.cs:18-171)

## Settings and Configuration

The GUI components are affected by several user settings:

| Setting | Description | Effect on GUI |
|---------|-------------|---------------|
| FullPath | Whether to display full paths | Controls display of module names in tree and lists |
| Undecorate | Whether to undecorate C++ symbols | Affects display of function names in import/export lists |
| ShowStatusBar | Whether to show the status bar | Controls visibility of status bar in main window |
| TreeBuildBehaviour | How to build the dependency tree | Determines recursion depth for dependency analysis |
| BinaryCacheOptionValue | Whether to use binary cache | Affects file locking behavior |
| PeViewerPath | Path to PE viewer executable | Used for "View in PE Viewer" command |

These settings are stored in the `Dependencies.Properties.Settings` class and can be modified through the UserSettings dialog.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101](DependenciesGui/DependencyWindow.xaml.cs:48-101), [DependenciesGui/DependencyWindow.xaml.cs:108-160](DependenciesGui/DependencyWindow.xaml.cs:108-160)

## Event Handling and User Interaction

The GUI components handle various events for user interaction:

1. **Selection Events**:
   - Tree view selection updates import/export lists
   - Module list selection updates import/export lists

2. **Command Bindings**:
   - Opening files
   - Refreshing the view
   - Finding modules in the tree
   - Viewing modules in PE viewer
   - Opening modules in a new window

3. **Context Menus**:
   - Tree view context menu for tree operations
   - Module list context menu for module operations
   - Import/export list context menus for copying and finding

4. **Drag and Drop**:
   - Main window accepts PE files via drag and drop
   - Search folder dialog accepts folders via drag and drop
   - Tab control supports dragging tabs between windows

Sources: [DependenciesGui/MainWindow.xaml.cs:344-361](DependenciesGui/MainWindow.xaml.cs:344-361), [DependenciesGui/DependencyWindow.xaml:54-90](DependenciesGui/DependencyWindow.xaml:54-90), [DependenciesGui/DependencyModuleList.xaml:23-60](DependenciesGui/DependencyModuleList.xaml:23-60)

## Error Handling and Visual Feedback

The GUI provides visual feedback for error conditions:

1. **Module Status Indicators**:
   - Red overlay for modules with errors
   - Orange overlay for modules with child errors
   - Tooltip with detailed error information

2. **Import Status**:
   - Missing imports are highlighted

3. **Message Boxes**:
   - Invalid PE files
   - Missing PE viewer
   - App-V containerization warning

4. **Status Bar**:
   - Shows current status and information messages

The `HasErrors` and `HasChildErrors` properties in `ModuleTreeViewItem` control the display of error indicators, and errors are propagated up the tree to show parent modules that have problematic dependencies.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:301-372](DependenciesGui/DependencyWindow.xaml.cs:301-372), [DependenciesGui/Models/ModuleInfo.cs:330-355](DependenciesGui/Models/ModuleInfo.cs:330-355)

## Summary

The Dependencies GUI provides a comprehensive interface for analyzing PE file dependencies through a system of interacting components:

1. A main window with tabbed interface for multiple analyses
2. Dependency windows displaying tree views, module lists, and import/export details
3. Custom tree nodes with visual indicators for module status
4. Detailed module information display
5. Import and export list views
6. Search folder configuration for dependency resolution
7. Settings for controlling display and behavior

These components work together to provide a powerful tool for understanding and troubleshooting PE file dependencies on Windows systems.

---

# Page: Import/Export Lists

# Import/Export Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/include/NativeFile.h](ClrPhlib/include/NativeFile.h)
- [ClrPhlib/src/managed/NativeFile.cpp](ClrPhlib/src/managed/NativeFile.cpp)
- [DependenciesGui/DependencyCustomListView.xaml.cs](DependenciesGui/DependencyCustomListView.xaml.cs)
- [DependenciesGui/DependencyExportList.xaml](DependenciesGui/DependencyExportList.xaml)
- [DependenciesGui/DependencyExportList.xaml.cs](DependenciesGui/DependencyExportList.xaml.cs)
- [DependenciesGui/DependencyImportList.xaml](DependenciesGui/DependencyImportList.xaml)
- [DependenciesGui/DependencyImportList.xaml.cs](DependenciesGui/DependencyImportList.xaml.cs)
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/GridViewSort.cs](DependenciesGui/GridViewSort.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/Models/PeExport.cs](DependenciesGui/Models/PeExport.cs)
- [DependenciesGui/Models/PeImport.cs](DependenciesGui/Models/PeImport.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)
- [DependenciesLib/SxsManifest.cs](DependenciesLib/SxsManifest.cs)

</details>



The Import/Export Lists are key components of the Dependencies GUI that display detailed information about the imported and exported functions of PE (Portable Executable) files. This page documents the structure, features, and implementation of these specialized list views that allow users to examine a module's dependencies at the function level.

## 1. Overview

The Dependencies tool provides two dedicated list views located in the main application window:

1. **Import List**: Shows functions that the selected module imports from other modules
2. **Export List**: Shows functions that the selected module makes available for other modules to use

These lists are displayed in the right panel of the Dependencies GUI window and update dynamically when a user selects different modules in the dependency tree or module list.

```mermaid
flowchart TD
    subgraph "DependencyWindow"
        TreeView["DllTreeView\n(Module Tree)"]
        ModuleView["ModulesList\n(Flat Module List)"]
        
        subgraph "Right Panel"
            ImportList["ImportList\n(Functions Imported)"]
            ExportList["ExportList\n(Functions Exported)"]
        end
    end
    
    TreeView -->|"Selection Change"| ImportList
    TreeView -->|"Selection Change"| ExportList
    ModuleView -->|"Selection Change"| ImportList
    ModuleView -->|"Selection Change"| ExportList
```

Sources:
- [DependenciesGui/DependencyWindow.xaml:175-205]()
- [DependenciesGui/DependencyWindow.xaml.cs:513-607]()

## 2. Data Flow

When a user selects a module, the system processes its imports and exports through several stages before displaying them in the lists.

```mermaid
flowchart LR
    subgraph "Input"
        PE["PE File"]
    end
    
    subgraph "Processing"
        PeImportDll["PeImportDll\n(Raw Import Info)"]
        PeExport["PeExport\n(Raw Export Info)"]
        SymPrv["PhSymbolProvider\n(Symbol Demangling)"]
    end
    
    subgraph "Display Models"
        DisplayPeImport["DisplayPeImport\n(Processed Import)"]
        DisplayPeExport["DisplayPeExport\n(Processed Export)"]
    end
    
    subgraph "UI Components"
        ImportListView["DependencyImportList"]
        ExportListView["DependencyExportList"]
    end
    
    PE -->|"GetImports()"| PeImportDll
    PE -->|"GetExports()"| PeExport
    
    PeImportDll -->|"Lookup & Resolve"| DisplayPeImport
    PeExport --> DisplayPeExport
    
    SymPrv -->|"Demangle Symbols"| DisplayPeImport
    SymPrv -->|"Demangle Symbols"| DisplayPeExport
    
    DisplayPeImport --> ImportListView
    DisplayPeExport --> ExportListView
```

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:582-583]()
- [DependenciesGui/Models/PeImport.cs:12-37]()
- [DependenciesGui/Models/PeExport.cs:12-32]()
- [DependenciesGui/DependencyImportList.xaml.cs:23-50]()
- [DependenciesGui/DependencyExportList.xaml.cs:23-31]()

## 3. Import List

The Import List displays functions that the selected module imports from other modules. It is implemented as a `DependencyImportList` class which extends the base `DependencyCustomListView`.

### 3.1 Visual Structure

The Import List view is organized as a table with the following columns:

| Column | Description |
|--------|-------------|
| PI | Icon representing import type (C, C++, ordinal) and status (found/not found) |
| Ordinal | Function ordinal number (for ordinal imports) |
| Hint | Hint value to speed up export lookup |
| Function | Function name (optionally demangled) |
| Module | Name of module providing the import |
| Delayed | Whether the import is delay-loaded |
| Demangler | Which demangler was used (for C++ functions) |

Sources:
- [DependenciesGui/DependencyImportList.xaml:50-86]()

### 3.2 Import Types

Imports are categorized into several types, visually indicated by different icons:

```mermaid
classDiagram
    class "Import Types" {
        C_Function[Found]
        C_Function[Not_Found]
        CPP_Function[Found]
        CPP_Function[Not_Found]
        Ordinal[Found]
        Ordinal[Not_Found]
    }
```

- **C Functions**: Standard C-style imports with names
- **C++ Functions**: Imports with mangled C++ names (starting with '?')
- **Ordinal Imports**: Imports referenced by number rather than name
- **Found/Not Found**: Indicates whether the import could be resolved

The determination of import type happens in the `DisplayPeImport` constructor and the `IconUri` property:

Sources:
- [DependenciesGui/Models/PeImport.cs:58-76]()
- [DependenciesGui/Models/PeImport.cs:12-37]()

### 3.3 Import Resolution Process

When displaying imports, the system performs a lookup process to determine if each imported function is actually present in the target module:

1. For each `PeImportDll` entry in the selected module
2. The system attempts to find the corresponding export in the target module
3. Creates a `DisplayPeImport` instance with status information
4. Adds this to the Import List view

Sources:
- [DependenciesGui/DependencyImportList.xaml.cs:23-50]()
- [DependencyWindow.xaml.cs:400-410]()

## 4. Export List

The Export List displays functions that the selected module exports for use by other modules. It is implemented as a `DependencyExportList` class which extends `DependencyCustomListView`.

### 4.1 Visual Structure

The Export List view is organized as a table with the following columns:

| Column | Description |
|--------|-------------|
| E | Icon representing export type (C, C++, ordinal, forwarded) |
| Ordinal | Export ordinal number |
| Hint | Hint value to speed up export lookup |
| Function | Function name (optionally demangled) |
| VirtualAddress | Memory address of function or forwarded name |
| Demangler | Which demangler was used (for C++ functions) |

Sources:
- [DependenciesGui/DependencyExportList.xaml:48-83]()

### 4.2 Export Types

Exports are categorized into several types, visually indicated by different icons:

```mermaid
classDiagram
    class "Export Types" {
        C_Function
        CPP_Function
        Ordinal
        Forwarded
    }
```

- **C Functions**: Standard C-style exports with names
- **C++ Functions**: Exports with mangled C++ names (starting with '?')
- **Ordinal Exports**: Exports referenced by number rather than name
- **Forwarded Exports**: Exports that redirect to another module

The determination of export type happens in the `DisplayPeExport` constructor and the `IconUri` property:

Sources:
- [DependenciesGui/Models/PeExport.cs:49-62]()
- [DependenciesGui/Models/PeExport.cs:12-32]()

### 4.3 Displaying Exports

The process of displaying exports is simpler than for imports since it doesn't require additional resolution:

1. For each `PeExport` entry in the selected module
2. The system creates a `DisplayPeExport` instance
3. Adds this to the Export List view

Sources:
- [DependenciesGui/DependencyExportList.xaml.cs:23-31]()

## 5. Common Features

Both the Import and Export lists share a set of common features that enhance their usability.

### 5.1 Name Demangling

C++ functions use name mangling to encode additional information like parameter types, namespaces, and class information in the function name. The Dependencies tool can display either the raw mangled names or demangle them for better readability.

The name demangling is performed by the `PhSymbolProvider` class and supports multiple demanglers:

```mermaid
flowchart TD
    RawSymbol["Mangled Symbol\n(e.g. ?func@@YAHXZ)"]
    
    RawSymbol --> SymPrv["PhSymbolProvider.UndecorateName()"]
    
    SymPrv --> MSVC["MSVC Demangler"]
    SymPrv --> Demumble["Demumble Demangler"]
    SymPrv --> LLVM["LLVM Demangler"]
    
    MSVC --> DemangledName["Demangled Name\n(e.g. int __cdecl func(void))"]
    Demumble --> DemangledName
    LLVM --> DemangledName
```

Users can toggle demangling on/off with the F10 key or through the context menu option "_Undecorate C++ Functions".

Sources:
- [DependenciesGui/Models/PeImport.cs:26-28]()
- [DependenciesGui/Models/PeExport.cs:27-29]()
- [DependenciesGui/DependencyImportList.xaml:37-39]()
- [DependenciesGui/DependencyExportList.xaml:37-38]()

### 5.2 Filtering and Searching

Both lists support filtering through a search box that can be activated with Ctrl+F. The filtering targets the specified property:

- Import List: Filters on the `FilterName` property which combines module and function name
- Export List: Filters on the `Name` property

The filtering functionality is provided by the base `DependencyCustomListView` class which handles keyboard shortcuts and displaying the search interface.

Sources:
- [DependenciesGui/DependencyImportList.xaml:13-14]()
- [DependenciesGui/DependencyExportList.xaml:13-14]()
- [DependenciesGui/DependencyCustomListView.xaml.cs:91-108]()

### 5.3 Sorting

Both lists support sorting by any column. The sorting functionality is implemented using the `GridViewSort` utility class which adds column click handlers to enable column sorting.

Clicking a column header once sorts in ascending order, and clicking again reverses the sort direction. A visual indicator shows the sort column and direction.

Sources:
- [DependenciesGui/DependencyImportList.xaml:50-86]()
- [DependenciesGui/DependencyExportList.xaml:48-83]()
- [DependenciesGui/GridViewSort.cs:177-203]()

### 5.4 Copying Values

Both lists support copying selected entries with Ctrl+C. When copying, each selected item is converted to a string representation and combined. There's also a context menu option to copy just the function name.

Sources:
- [DependenciesGui/DependencyCustomListView.xaml.cs:72-89]()
- [DependenciesGui/DependencyImportList.xaml.cs:63-85]()
- [DependenciesGui/DependencyExportList.xaml.cs:43-65]()

### 5.5 Context Menu Options

Both lists provide context menus with various options:

- **Copy**: Copy the selected entries
- **Copy [function name]**: Copy just the function name
- **Select All**: Select all entries
- **Undecorate C++ Functions**: Toggle demangling
- **Lookup function on MSDN**: Opens a browser search for the function

Sources:
- [DependenciesGui/DependencyImportList.xaml:22-46]()
- [DependenciesGui/DependencyExportList.xaml:22-44]()

## 6. Implementation Details

### 6.1 Class Structure

The import and export lists are implemented with the following class hierarchy:

```mermaid
classDiagram
    ListView <|-- DependencyCustomListView
    DependencyCustomListView <|-- DependencyImportList
    DependencyCustomListView <|-- DependencyExportList
    
    class ListView {
        Base WPF ListView control
    }
    
    class DependencyCustomListView {
        +FilterControl SearchBar
        +string SearchListFilter
        +Func<object, string> CopyHandler
        -OnListViewKeyDown()
    }
    
    class DependencyImportList {
        +SetImports()
        +SetRootImports()
        -ImportCopyHandler()
        -ImportListCopySelectedValues()
    }
    
    class DependencyExportList {
        +SetExports()
        -ExportCopyHandler()
        -ExportListCopySelectedValues()
    }
```

The `DependencyCustomListView` provides common filtering, searching, and copying functionality, while the derived classes implement specialized display and data handling for imports and exports.

Sources:
- [DependenciesGui/DependencyCustomListView.xaml.cs:16-113]()
- [DependenciesGui/DependencyImportList.xaml.cs:14-91]()
- [DependenciesGui/DependencyExportList.xaml.cs:14-71]()

### 6.2 Display Model Classes

The data displayed in the lists is wrapped in view model classes that handle display formatting and expose properties for binding:

```mermaid
classDiagram
    SettingBindingHandler <|-- DisplayPeImport
    SettingBindingHandler <|-- DisplayPeExport
    
    class SettingBindingHandler {
        Base class for property binding
    }
    
    class DisplayPeImport {
        +string IconUri
        +int Type
        +ushort? Hint
        +ushort? Ordinal
        +string Name
        +string ModuleName
        +Boolean DelayImport
        +string Demangler
    }
    
    class DisplayPeExport {
        +string IconUri
        +int Type
        +ushort? Hint
        +ushort Ordinal
        +string Name
        +string VirtualAddress
        +string Demangler
    }
```

These classes provide formatted properties and conversion logic for display in the UI, as well as command implementations for context menu actions.

Sources:
- [DependenciesGui/Models/PeImport.cs:9-207]()
- [DependenciesGui/Models/PeExport.cs:9-195]()

### 6.3 Integration with Dependency Window

The import and export lists are hosted within the `DependencyWindow` and are updated when tree view or module list selections change:

```mermaid
sequenceDiagram
    participant User
    participant TreeView as DllTreeView
    participant Window as DependencyWindow
    participant ImportList
    participant ExportList
    
    User->>TreeView: Selects module
    TreeView->>Window: OnTreeViewSelectedItemChanged
    Window->>Window: Get selected module info
    Window->>ImportList: SetImports(imports, exports)
    Window->>ExportList: SetExports(exports)
    
    ImportList-->>User: Displays imported functions
    ExportList-->>User: Displays exported functions
```

When a user selects a module, the window extracts the list of imports and exports from the PE file and passes them to the appropriate list views for display.

Sources:
- [DependenciesGui/DependencyWindow.xaml.cs:582-583]()
- [DependenciesGui/DependencyWindow.xaml:190-202]()

## 7. Conclusion

The Import/Export Lists are essential components of the Dependencies tool that provide detailed insight into a module's function-level dependencies. They enable users to:

1. See which functions a module imports from other modules
2. See which functions a module exports for other modules to use
3. Identify unresolved imports that might cause runtime errors
4. Understand C++ name mangling and symbol resolution
5. Quickly filter, sort, and copy function information

These components work in tandem with the dependency tree and module list to provide a comprehensive view of PE file dependencies at multiple levels of detail.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/App.config](Dependencies/App.config)
- [DependenciesGui/App.config](DependenciesGui/App.config)
- [DependenciesGui/DependencyCustomListView.xaml](DependenciesGui/DependencyCustomListView.xaml)
- [DependenciesGui/Properties/Settings.Designer.cs](DependenciesGui/Properties/Settings.Designer.cs)
- [DependenciesGui/Properties/Settings.settings](DependenciesGui/Properties/Settings.settings)
- [DependenciesGui/UserSettings.xaml](DependenciesGui/UserSettings.xaml)
- [DependenciesGui/UserSettings.xaml.cs](DependenciesGui/UserSettings.xaml.cs)

</details>



This page documents the user settings and configuration options available in the Dependencies tool. These settings control various aspects of application behavior, from visual appearance to dependency analysis behavior. For information about the GUI components themselves, see [GUI Components](#4.2).

## Settings Overview

The Dependencies application uses the .NET Settings framework to manage and persist user preferences across application sessions. Settings can be modified through the dedicated User Settings dialog.

```mermaid
flowchart TD
    subgraph "Settings Components"
        SD["UserSettings Dialog"]
        Props["Properties.Settings"]
        AppConfig["App.config"]
    end
    
    subgraph "Settings Consumers"
        GUI["GUI Components"]
        DLL["DependenciesLib"]
        BC["BinaryCache"]
    end
    
    SD -->|"Updates"| Props
    Props -->|"Reads from"| AppConfig
    Props -->|"Persists to"| UserConfig["User.config"]
    
    GUI -->|"Reads"| Props
    DLL -->|"Reads"| Props
    BC -->|"Controlled by"| Props
    
    classDef plain fill:#fff,stroke:#000,stroke-width:1px;
    class SD,Props,AppConfig,GUI,DLL,BC,UserConfig plain;
```

Sources: [DependenciesGui/UserSettings.xaml](), [DependenciesGui/Properties/Settings.Designer.cs](), [DependenciesGui/App.config]()

## Available Settings

The Dependencies application offers several configurable settings that affect its behavior and appearance:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| BinaryCacheOptionValue | Boolean | True | Enables or disables the binary cache |
| PeViewerPath | String | "peview.exe" | Path to external PE viewer executable |
| TreeBuildBehaviour | Enum | "ChildOnly" | Controls dependency tree building method |
| TreeDepth | Integer | 2 | Maximum depth for recursive dependency analysis |
| Font | String | "Courier New" | Font family used for displaying text |
| Undecorate | Boolean | True | Controls whether function names are demangled |
| ShowStatusBar | Boolean | True | Controls visibility of the status bar |
| FullPath | Boolean | True | Shows full file paths or just filenames |
| RecentFiles | Collection | Empty | List of recently opened files |
| RecentFilesIndex | Byte | 0 | Index tracker for recent files list |

Sources: [DependenciesGui/Properties/Settings.Designer.cs:26-156](), [DependenciesGui/App.config:12-57]()

## User Settings Dialog

Settings can be configured through a dedicated dialog implemented in `UserSettings.xaml`. The dialog provides a user-friendly interface for modifying the most important application settings.

```mermaid
classDiagram
    class UserSettings {
        +string PeviewerPath
        +FontFamily SelectedFontFamily
        +OnCancel()
        +OnValidate()
        +OnPeviewerPathSettingChange()
    }
    
    class Settings {
        +bool BinaryCacheOptionValue
        +string PeViewerPath
        +string TreeBuildBehaviour
        +int TreeDepth
        +string Font
        +static Settings Default
    }
    
    class TreeBuildingBehaviour {
        <<enum>>
        ChildOnly
        Recursive
        RecursiveDelayLoad
    }
    
    class BinaryCacheOption {
        <<enum>>
        Enabled
        Disabled
    }
    
    UserSettings --> Settings : updates
    UserSettings --> TreeBuildingBehaviour : displays options
    UserSettings --> BinaryCacheOption : displays options
```

Sources: [DependenciesGui/UserSettings.xaml:1-141](), [DependenciesGui/UserSettings.xaml.cs:176-365]()

### Key Configurable Options

#### Binary Cache

The Binary Cache setting determines whether Dependencies uses a temporary copy of PE files during analysis:

- **Enabled (True)**: Files are copied to a temporary location before analysis, preventing file locking
- **Disabled (False)**: Files are analyzed directly, which may cause file locking but can be faster

When this setting is changed, the application displays a notification that a restart is required for the change to take effect:

```
The binary caching preference has been modified, you need to restart 
Dependencies for the modifications to be actually reloaded.
```

Sources: [DependenciesGui/UserSettings.xaml:33-45](), [DependenciesGui/UserSettings.xaml.cs:229-234]()

#### Tree Building Behavior

The Tree Building Behavior setting controls how dependency trees are constructed and displayed:

```mermaid
flowchart TD
    PE[PE File] --> Analysis["Dependency Analysis"]
    
    Analysis --> Behavior{Tree Build Mode}
    
    Behavior -->|"ChildOnly"| DirectImports["Process Direct Imports Only"]
    Behavior -->|"Recursive"| AllImports["Process All Imports Recursively"]
    Behavior -->|"RecursiveDelayLoad"| NonDelayImports["Process Non-Delay Imports Recursively"]
    
    DirectImports --> Tree["Dependency Tree"]
    AllImports --> Tree
    NonDelayImports --> Tree
    
    subgraph "Depth Control"
        TreeDepth["Tree Depth Setting\n(Default: 2)"]
    end
    
    TreeDepth --> AllImports
    TreeDepth --> NonDelayImports
    
    classDef plain fill:#fff,stroke:#000,stroke-width:1px;
    class PE,Analysis,Behavior,DirectImports,AllImports,NonDelayImports,Tree,TreeDepth plain;
```

Sources: [DependenciesGui/UserSettings.xaml:76-88](), [DependenciesGui/Properties/Settings.Designer.cs:86-96]()

#### Tree Depth

The Tree Depth setting limits the maximum recursion depth when analyzing dependencies in Recursive or RecursiveDelayLoad modes. This helps prevent excessive analysis time for complex dependency trees while still providing useful information.

The dialog enforces numeric-only input for this field through the `NumericOnly` event handler.

Sources: [DependenciesGui/UserSettings.xaml:91-105](), [DependenciesGui/UserSettings.xaml.cs:353-364]()

#### PE Viewer Path

The PE Viewer Path setting specifies an external PE viewer application (like PEView) that will be launched when using the "View in PE Viewer" context menu option. The dialog provides a file picker to select the executable.

Sources: [DependenciesGui/UserSettings.xaml:48-72](), [DependenciesGui/UserSettings.xaml.cs:334-351]()

#### Font Family

The Font Family setting determines the font used throughout the application for displaying module names, imports, and exports. The dialog provides a list of all available system fonts.

The font setting affects the display in list views through the `DependencyCustomListViewItem` style.

Sources: [DependenciesGui/UserSettings.xaml:109-119](), [DependenciesGui/UserSettings.xaml.cs:286-332](), [DependenciesGui/DependencyCustomListView.xaml:18-23]()

## Settings Persistence

Settings are automatically persisted between application sessions using the .NET Settings framework. The default values are defined in `App.config` and the settings schema is defined in `Properties/Settings.settings`.

When the user clicks "OK" in the settings dialog, the new values are saved to the `Properties.Settings.Default` object and persisted to disk:

```mermaid
sequenceDiagram
    actor User
    participant SettingsDialog as UserSettings Dialog
    participant SettingsObj as Properties.Settings.Default
    participant DiskStorage as User.config File
    
    User->>SettingsDialog: Open Settings Dialog
    SettingsDialog->>SettingsObj: Load current settings
    SettingsObj->>SettingsDialog: Display values
    
    User->>SettingsDialog: Modify settings
    User->>SettingsDialog: Click "OK"
    
    SettingsDialog->>SettingsObj: Update PeViewerPath
    SettingsDialog->>SettingsObj: Update TreeDepth
    SettingsDialog->>SettingsObj: Update TreeBuildBehaviour
    SettingsDialog->>SettingsObj: Update BinaryCacheOptionValue
    SettingsDialog->>SettingsObj: Update Font
    
    SettingsObj->>DiskStorage: Save()
    SettingsDialog->>User: Close dialog
```

Sources: [DependenciesGui/UserSettings.xaml.cs:208-239](), [DependenciesGui/Properties/Settings.Designer.cs:18-156]()

## Integration with Application Components

The settings system integrates with various application components:

1. **UI Components**: Font and appearance settings are applied through WPF binding
2. **DependenciesLib**: Tree building settings control how dependency analysis works
3. **BinaryCache**: Cache settings determine whether temporary copies are used

Each component reads the relevant settings from the `Properties.Settings.Default` object, using either direct property access or data binding in XAML.

Sources: [DependenciesGui/DependencyCustomListView.xaml:18-23](), [DependenciesGui/Properties/Settings.Designer.cs:18-156]()

## Default Configuration

The default configuration is defined in `App.config` and provides sensible defaults for most users:

- Binary caching enabled to prevent file locking
- Child-only tree building to provide faster initial analysis
- Tree depth of 2 to limit recursion for complex applications
- Courier New font for consistent monospaced text display
- PEView as the default external PE viewer

These defaults balance performance, usability, and information completeness for typical use cases.

Sources: [DependenciesGui/App.config:12-57](), [DependenciesGui/Properties/Settings.settings:1-48]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dependencies.sln](Dependencies.sln)
- [Deploy-Dependencies.ps1](Deploy-Dependencies.ps1)
- [appveyor.yml](appveyor.yml)
- [nuget.config](nuget.config)
- [test/manifest-regress/DevicePairingFolder.dll](test/manifest-regress/DevicePairingFolder.dll)
- [test/manifest-regress/SystemSettings.exe](test/manifest-regress/SystemSettings.exe)
- [test/manifest-regress/Test-ManifestRegress.ps1](test/manifest-regress/Test-ManifestRegress.ps1)
- [test/manifest-regress/changepk.exe](test/manifest-regress/changepk.exe)
- [test/manifest-regress/schedsvc.dll.manifest](test/manifest-regress/schedsvc.dll.manifest)

</details>



This document provides a comprehensive overview of the build process and deployment workflow for the Dependencies project. It covers the build environment, configuration options, continuous integration setup, and deployment mechanisms used to create and distribute the application.

## Build Environment

Dependencies is built using Visual Studio on Windows, with AppVeyor serving as the continuous integration platform. The build system supports multiple configurations and targets both x86 and x64 platforms.

### Requirements

- Visual Studio 2019 (primary supported version)
- Windows SDK
- NuGet package manager for .NET dependencies
- PowerShell (for deployment scripts)

```mermaid
graph TD
    subgraph "Build Environment"
        VS["Visual Studio 2019"]
        AppVeyor["AppVeyor CI"]
        NuGet["NuGet Package Manager"]
        PS["PowerShell"]
    end
    
    subgraph "Build Process"
        Restore["Restore NuGet Packages"]
        Build["Build Solution"]
        Test["Run Tests"]
        Package["Create Packages"]
    end
    
    VS --> Build
    NuGet --> Restore
    Restore --> Build
    Build --> Test
    Test --> Package
    PS --> Package
    AppVeyor --> Restore
    AppVeyor --> Build
    AppVeyor --> Test
    AppVeyor --> Package
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef env fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class VS,AppVeyor,NuGet,PS env;
    class Restore,Build,Test,Package process;
```

Sources: [appveyor.yml:31-42](), [Dependencies.sln:1-5]()

## Solution Structure

The Dependencies solution comprises several projects that work together to provide PE file analysis functionality.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["DependenciesGui.csproj"]
        CLI["Dependencies.csproj"]
    end
    
    subgraph "Core Libraries"
        DLib["DependenciesLib.csproj"]
        CP["ClrPhlib.vcxproj"]
    end
    
    subgraph "Third Party"
        PH["phlib.vcxproj"]
        DG["Dragablz.net45.csproj"]
        DM["demumble.vcxproj"]
        LD["llvm-demangle.vcxproj"]
    end
    
    subgraph "Tests"
        DT["demangler-test.csproj"]
        BT["binarycache-test.csproj"]
    end
    
    GUI --> DLib
    CLI --> DLib
    DLib --> CP
    CP --> PH
    CP --> DM
    CP --> LD
    
    classDef project fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class GUI,CLI,DLib,CP,PH,DG,DM,LD,DT,BT project;
```

Sources: [Dependencies.sln:6-190]()

## Build Configurations

The project supports multiple build configurations targeting different environments and debugging needs.

| Configuration | Platform | Purpose | Debug Symbols | Output |
|---------------|----------|---------|--------------|--------|
| Debug         | x86      | Development and testing | Yes | bin/Debugx86 |
| Debug         | x64      | Development and testing | Yes | bin/Debugx64 |
| Release       | x86      | Distribution | No | bin/Releasex86 |
| Release       | x64      | Distribution | No | bin/Releasex64 |

Sources: [appveyor.yml:2-30](), [Dependencies.sln:45-54]()

## Continuous Integration

Dependencies uses AppVeyor for continuous integration, ensuring that every commit is built and tested automatically.

### AppVeyor CI Configuration

The CI workflow is defined in `appveyor.yml` and includes:

1. Building both Debug and Release configurations for x86 and x64 platforms
2. Different build behavior based on branch type (master vs. PR branches)
3. Deployment to GitHub Releases for tagged commits

```mermaid
flowchart TD
    Start([CI Starts]) --> Clone["Clone Repository"]
    Clone --> Restore["Restore NuGet Packages"]
    Restore --> BuildCheck{"Branch Type?"}
    BuildCheck -->|"Master Branch"| BuildAll["Build All Configurations"]
    BuildCheck -->|"PR Branch"| BuildRegular["Build Regular Configurations"]
    
    BuildAll --> Tests["Run Tests"]
    BuildRegular --> Tests
    
    Tests --> Package["Create Deployment Packages"]
    Package --> UploadArtifacts["Upload Artifacts to AppVeyor"]
    
    UploadArtifacts --> CheckTag{"Is Tagged\nCommit?"}
    CheckTag -->|"Yes"| DeployRelease["Deploy to GitHub Releases"]
    CheckTag -->|"No"| End([End])
    DeployRelease --> End
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef terminal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,End terminal;
    class BuildCheck,CheckTag decision;
    class Clone,Restore,BuildAll,BuildRegular,Tests,Package,UploadArtifacts,DeployRelease process;
```

Sources: [appveyor.yml:6-30](), [appveyor.yml:53-64]()

### Build Steps

The AppVeyor CI performs these steps during the build process:

1. **Pre-build**: 
   - Restores NuGet packages

2. **Build**:
   - Builds the Dependencies.sln solution in the specified configuration

3. **Test**:
   - Runs regression tests
   - Executes the deployment script

4. **Deployment**:
   - Creates and uploads artifacts
   - Deploys to GitHub Releases when appropriate

Sources: [appveyor.yml:77-84](), [appveyor.yml:86-93]()

## Dependency Management

Dependencies integrates multiple external components and ensures they're properly included in the final distribution.

### External Dependencies

The `Deploy-Dependencies.ps1` script is responsible for gathering external components needed for the application to function:

1. **Process Hacker binaries**:
   - Downloads PeView from Process Hacker CI builds
   - Verifies the binary with SHA256 hash

2. **System DLLs**:
   - Bundles dbghelp.dll for symbol handling

3. **Runtime files**:
   - Identifies and includes MSVC redistributable DLLs
   - Bundles Universal CRT components for Release builds

Sources: [Deploy-Dependencies.ps1:1-148]()

## Packaging Process

The deployment script `Deploy-Dependencies.ps1` creates distribution packages by:

1. Collecting all required dependencies
2. Running regression tests to ensure quality
3. Creating ZIP archives with appropriate content

```mermaid
flowchart TD
    Start([Start Packaging]) --> BuildBin["Build Dependencies Binaries"]
    BuildBin --> DownloadPeview["Download PeView Binary"]
    DownloadPeview --> CollectSysDlls["Collect System DLLs"]
    
    CollectSysDlls --> CollectRuntime["Collect Runtime DLLs"]
    CollectRuntime --> IsRelease{"Is Release\nBuild?"}
    IsRelease -->|"Yes"| AddUCRT["Add Universal CRT DLLs"]
    IsRelease -->|"No"| SkipUCRT["Skip Universal CRT"]
    
    AddUCRT --> RunTests["Run Regression Tests"]
    SkipUCRT --> RunTests
    
    RunTests --> IsDebug{"Is Debug\nBuild?"}
    IsDebug -->|"Yes"| CreateDebugZip["Create ZIP with Debug Components"]
    IsDebug -->|"No"| CreateReleaseZips["Create Release ZIPs\n(with and without PeView)"]
    
    CreateDebugZip --> End([End Packaging])
    CreateReleaseZips --> End
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef terminal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,End terminal;
    class IsRelease,IsDebug decision;
    class BuildBin,DownloadPeview,CollectSysDlls,CollectRuntime,AddUCRT,SkipUCRT,RunTests,CreateDebugZip,CreateReleaseZips process;
```

Sources: [Deploy-Dependencies.ps1:150-195]()

### Package Artifacts

The deployment script creates different ZIP packages depending on the build configuration:

| Configuration | Artifact | Contents |
|---------------|----------|----------|
| Debug (x86/x64) | Dependencies_[platform]_Debug.zip | Binaries, PDBs, DLLs, tests, PeView, dependencies |
| Release (x86/x64) | Dependencies_[platform]_Release.zip | Binaries, DLLs, PeView, dependencies |
| Release (x86/x64) | Dependencies_[platform]_Release_(without peview.exe).zip | Binaries, DLLs, dependencies (no PeView) |

Sources: [Deploy-Dependencies.ps1:188-195]()

## Testing Framework

The build process integrates testing to ensure the quality of the final product.

### Regression Tests

The `Run-RegressTests` function in `Deploy-Dependencies.ps1` performs several tests:

1. **Basic functionality tests**:
   - Known DLL listing
   - ApiSet listing
   - SxS manifest reading

2. **Manifest Regression Tests**:
   - Tests manifest parsing for various scenarios
   - Verifies correct handling of malformed manifests
   - Tests embedded manifests with resource index > 1
   - Tests manifests with special characters in attributes

Sources: [Deploy-Dependencies.ps1:150-170](), [test/manifest-regress/Test-ManifestRegress.ps1:1-75]()

## GitHub Deployment

When tagged commits are pushed to the repository, the CI automatically creates GitHub releases:

1. The appropriate ZIP artifacts are attached to the release
2. The release is named using the tag version
3. The release is published as a non-draft, non-prerelease

Sources: [appveyor.yml:54-64]()

## APPX Packaging (Disabled)

The project previously supported Windows Store APPX packaging, but this feature is currently commented out in the deployment script.

Sources: [Deploy-Dependencies.ps1:197-210]()

## Conclusion

The Dependencies project uses a well-structured build and deployment process that ensures consistency across platforms and configurations. The AppVeyor CI/CD pipeline automates building, testing, and releasing new versions, while the deployment script handles the complexity of bundling all necessary dependencies for end-user installation.

For more detailed information about specific components, please refer to:
- [CLI Tool (Dependencies.exe)](#2.1) for command-line interface details
- [GUI Tool (DependenciesGui.exe)](#2.2) for graphical interface details
- [Testing](#5.2) for more in-depth testing information
- [Deployment Scripts](#5.3) for deployment script details

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dependencies.sln](Dependencies.sln)
- [appveyor.yml](appveyor.yml)
- [nuget.config](nuget.config)

</details>



## Purpose and Scope

This document details the build process for the Dependencies project, focusing on how the project is built, packaged, and deployed. It covers the build configurations, project dependencies, continuous integration setup, and release management. For information about testing frameworks and processes, see [Testing](#5.2).

## Build Environment

### Required Tools

To build the Dependencies project, you need the following tools:

- Visual Studio 2019 (recommended) with the following workloads:
  - .NET desktop development
  - Desktop development with C++
- NuGet Package Manager

### Solution Structure

The Dependencies solution consists of several interconnected projects:

```mermaid
flowchart TD
    subgraph "Core Libraries"
        DL["DependenciesLib
        Core analysis engine"]
        BC["BinaryCache"]
        FindPe["DLL Resolver"]
        SXS["SxsManifest"]
    end
    
    subgraph "User Interface"
        GUI["DependenciesGui
        WPF application"]
        CLI["Dependencies.exe
        CLI tool"]
    end
    
    subgraph "Native Bridge"
        CP["ClrPhlib
        Managed C++ bridge"]
    end
    
    subgraph "Third Party"
        PHLIB["phlib
        PE file parsing"]
        DEMUMBLE["demumble
        C++ symbol demangling"]
        LLVM["llvm-demangle
        Alternative demangler"]
        DRAGABLZ["Dragablz
        Dockable UI components"]
    end
    
    subgraph "Tests"
        DTest["demangler-test"]
        BTest["binarycache-test"]
    end
    
    GUI --> DL
    CLI --> DL
    GUI --> DRAGABLZ
    
    DL --> BC
    DL --> FindPe
    DL --> SXS
    DL --> CP
    
    CP --> PHLIB
    CP --> DEMUMBLE
    CP --> LLVM
    
    DTest --> CP
    BTest --> BC
```

Sources: [Dependencies.sln:6-41]()

## Build Configurations

The project supports multiple build configurations to accommodate different development and deployment scenarios:

| Configuration | Purpose |
|--------------|---------|
| Debug | Includes debug symbols and additional diagnostics |
| Release | Optimized build for deployment |

Each configuration can be built for the following platforms:

| Platform | Target Architecture |
|----------|-------------------|
| x86 | 32-bit applications |
| x64 | 64-bit applications |

Sources: [Dependencies.sln:45-54](), [appveyor.yml:2-4](), [appveyor.yml:40-42]()

## Build Process Flow

The build process follows these steps to compile the project and generate the final binaries:

```mermaid
flowchart TD
    Start(["Build Start"]) --> Restore["Restore NuGet Packages"]
    Restore --> BuildOrder
    
    subgraph BuildOrder["Project Build Order"]
        ThirdParty["1. Build Third-Party Libraries
        phlib, demumble, llvm-demangle, Dragablz"]
        NativeBridge["2. Build ClrPhlib
        (Managed C++ Bridge)"]
        CoreLib["3. Build DependenciesLib"]
        Apps["4. Build Applications
        Dependencies.exe & DependenciesGui.exe"]
        Tests["5. Build Test Projects"]
    end
    
    ThirdParty --> NativeBridge
    NativeBridge --> CoreLib
    CoreLib --> Apps
    Apps --> Tests
    
    BuildOrder --> RunTests["Run Unit Tests"]
    RunTests --> Package["Package Artifacts"]
    Package --> End(["Build Complete"])
```

The build process respects the project dependencies defined in the solution file, ensuring that projects are built in the correct order.

Sources: [Dependencies.sln:7-9](), [Dependencies.sln:11-16](), [Dependencies.sln:18-21](), [Dependencies.sln:31-34]()

## Continuous Integration

The project uses AppVeyor CI for automated builds, testing, and deployment.

### AppVeyor Configuration

The AppVeyor CI pipeline is configured to build both Debug and Release configurations for both x86 and x64 platforms:

```mermaid
flowchart TD
    PR["Pull Request
    or Commit"] --> CI["AppVeyor CI"]
    
    CI --> PlatformMatrix["Build Matrix"]
    
    subgraph PlatformMatrix["Platform/Configuration Matrix"]
        X86Dbg["x86 Debug"]
        X86Rel["x86 Release"]
        X64Dbg["x64 Debug"]
        X64Rel["x64 Release"]
    end
    
    PlatformMatrix --> Tests["Run Tests"]
    Tests --> BranchCheck{"Is Master
    Branch?"}
    
    BranchCheck -->|"Yes"| TagCheck{"Has Tag?"}
    BranchCheck -->|"No"| StoreArtifacts["Store Artifacts"]
    
    TagCheck -->|"Yes"| DeployGH["Deploy to
    GitHub Releases"]
    TagCheck -->|"No"| StoreArtifacts
    
    DeployGH --> End(["CI Complete"])
    StoreArtifacts --> End
```

Sources: [appveyor.yml:2-4](), [appveyor.yml:7-29](), [appveyor.yml:40-42](), [appveyor.yml:54-65]()

### Build Steps

The AppVeyor build process follows these steps:

1. **Environment Setup**: Configures the build environment based on the branch and commit type
2. **NuGet Restore**: Restores all required NuGet packages
3. **Build Solution**: Compiles all projects in the solution
4. **Run Tests**: Executes the test projects
5. **Package**: Creates deployment packages
6. **Deployment**: Deploys to GitHub Releases for tagged commits on the master branch

Sources: [appveyor.yml:77-84](), [appveyor.yml:86-93](), [appveyor.yml:69-71]()

## Packaging and Deployment

### Artifact Generation

After a successful build, the following artifacts are generated:

| Artifact | Description | Location |
|----------|-------------|----------|
| Dependencies_*.zip | Standard package containing all binaries | output/Dependencies_*.zip |
| *.appx | Windows Store application package (when built with Appx configuration) | bin/**/*.appx |

The packaging process is handled by the `Deploy-Dependencies.ps1` PowerShell script, which is executed during the test_script phase of the AppVeyor build.

Sources: [appveyor.yml:44-52](), [appveyor.yml:92-93]()

### Deployment to GitHub Releases

When a build is triggered by a tag on the master branch, the artifacts are automatically deployed to GitHub Releases:

1. The build creates a release with the name derived from the tag
2. The Dependencies_*.zip artifact is attached to the release
3. The release is marked as a production release (not a pre-release)

This automated deployment ensures that tagged versions are easily accessible to users.

Sources: [appveyor.yml:54-65]()

## Caching

To improve build performance, the AppVeyor build caches the NuGet packages between builds:

```
cache:
  - packages -> **\packages.config
```

This caching strategy ensures that the packages are only re-downloaded when the packages.config files change.

Sources: [appveyor.yml:66-67]()

## Debugging the Build Process

When troubleshooting build issues, check the following:

1. AppVeyor build logs for compilation errors
2. NuGet package restore logs for dependency issues
3. The execution of the Deploy-Dependencies.ps1 script for packaging problems

For local builds, ensure that Visual Studio is properly set up with all required workloads and that the NuGet packages are correctly restored.

Sources: [appveyor.yml:77-84](), [.gitignore:1-19]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Deploy-Dependencies.ps1](Deploy-Dependencies.ps1)
- [test/binarycache-test/binarycache-test.csproj](test/binarycache-test/binarycache-test.csproj)
- [test/binarycache-test/packages.config](test/binarycache-test/packages.config)
- [test/demangler-test/demangler-test.csproj](test/demangler-test/demangler-test.csproj)
- [test/demangler-test/packages.config](test/demangler-test/packages.config)
- [test/manifest-regress/DevicePairingFolder.dll](test/manifest-regress/DevicePairingFolder.dll)
- [test/manifest-regress/SystemSettings.exe](test/manifest-regress/SystemSettings.exe)
- [test/manifest-regress/Test-ManifestRegress.ps1](test/manifest-regress/Test-ManifestRegress.ps1)
- [test/manifest-regress/changepk.exe](test/manifest-regress/changepk.exe)
- [test/manifest-regress/schedsvc.dll.manifest](test/manifest-regress/schedsvc.dll.manifest)

</details>



This page documents the testing framework and approaches used in the Dependencies project. It covers regression tests, component-specific tests, and the test automation infrastructure that helps maintain software quality.

For information about the build process, see [Build Process](#5.1).
For information about deployment, see [Deployment Scripts](#5.3).

## Testing Architecture

The Dependencies project employs a multi-layered testing approach that integrates various test types with the build and deployment process. The testing architecture centers around PowerShell-based test orchestration with different specialized test components.

```mermaid
graph TD
    subgraph "TestRunner"
        Deploy["Deploy-Dependencies.ps1"]
        RunRegressTests["Run-RegressTests()"]
    end
    
    subgraph "TestComponents"
        ManifestTest["Test-ManifestRegress.ps1"]
        TestExec["Test-Executable()"]
        BinaryCacheTest["binarycache-test.exe"]
        DemanglerTest["demangler-test.exe"]
    end
    
    subgraph "TestFiles"
        ChangePK["changepk.exe"]
        SysSettings["SystemSettings.exe"]
        DevPairing["DevicePairingFolder.dll"]
    end
    
    subgraph "Dependencies"
        CLI["Dependencies.exe"]
        Params["CLI Parameters"]
    end
    
    Deploy --> RunRegressTests
    RunRegressTests --> CLI
    RunRegressTests --> ManifestTest
    RunRegressTests --> BinaryCacheTest
    RunRegressTests --> DemanglerTest
    
    ManifestTest --> TestExec
    TestExec --> CLI
    TestExec --> Params
    TestExec --> ChangePK
    TestExec --> SysSettings
    TestExec --> DevPairing
```

Sources: [Deploy-Dependencies.ps1:150-170](), [test/manifest-regress/Test-ManifestRegress.ps1:2-60]()

## Test Runner

The core test orchestration happens in the `Run-RegressTests` function within the `Deploy-Dependencies.ps1` file. This function:

1. Tests basic CLI functionality using command-line parameters
2. Executes manifest regression tests via separate script
3. Contains a demangler test that's commented out as "too long"

```mermaid
flowchart TD
    Start([Start]) --> RunRegress["Run-RegressTests()"]
    RunRegress --> BasicTests["Test Basic Functionality"]
    BasicTests --> KnownDLL["Dependencies.exe -knowndll"]
    KnownDLL --> APISets["Dependencies.exe -apisets"]
    APISets --> SxSEntries["Dependencies.exe -sxsentries"]
    SxSEntries --> ManifestTests["./test/manifest-regress/Test-ManifestRegress.ps1"]
    ManifestTests --> End([End])
```

Sources: [Deploy-Dependencies.ps1:150-170]()

The function includes the following basic tests:

```powershell
# Test basic functionality
&"$($Binpath)/Dependencies.exe" -knowndll
&"$($Binpath)/Dependencies.exe" -apisets
&"$($Binpath)/Dependencies.exe" -sxsentries "$($env:windir)/System32/ctfmon.exe"

# Test manifest parsing
./test/manifest-regress/Test-ManifestRegress.ps1 $($Binpath)
```

Sources: [Deploy-Dependencies.ps1:157-164]()

## Manifest Regression Tests

The manifest regression testing framework verifies proper handling of various manifest formats and edge cases. This helps ensure that previously fixed issues don't reappear in future versions.

### Test-Executable Function

The `Test-Executable` function in `Test-ManifestRegress.ps1` provides a reusable test framework:

```powershell
function Test-Executable {
    param (
        [String] $TestName,
        [String] $TestExecutable,
        [String] $BinFolder,
        [Parameter(Mandatory=$False)][String] $StringToFound = $null,
        [Parameter(Mandatory=$False)][String] $StringNotToFound = $null,
        [String] $Command
    )
    
    # Execute Dependencies.exe with specified parameters
    $SxsDepsResult = &"$($BinFolder)/Dependencies.exe" $Command $TestExecutable 2>&1 | Out-String
    
    # Check if expected string is found or not found string is absent
    $DllFound = $False
    foreach ($line in $SxsDepsResult) {
        if ($StringToFound -and $line.ToLower().Contains($StringToFound.ToLower())) {
            $DllFound = $True
            break
        }
        
        if ($StringNotToFound -and $line.ToLower().Contains($StringNotToFound.ToLower())) {
            Write-Error "[x] $TestName test failed"
            return
        }
    }
    
    # Report test result
    if (-not $DllFound -and $StringToFound) {
        Write-Error "[x] $TestName test failed"
    } else {
        Write-Host -ForegroundColor Green "[+] $TestName test passed"
    }
}
```

Sources: [test/manifest-regress/Test-ManifestRegress.ps1:2-60]()

### Manifest Test Cases

The manifest regression suite includes specific test cases for known edge cases:

| Test Case | Test File | Command | Check Pattern | Purpose |
|-----------|-----------|---------|---------------|---------|
| Malformed manifest | changepk.exe | -manifest | Not "System.Xml.XmlException" | Tests handling of asmv3 URL redefining |
| Embedded manifest | SystemSettings.exe | -manifest | "<assembly xmlns=" | Tests resource index > 1 |
| Double quotes | DevicePairingFolder.dll | -manifest | "Microsoft.Windows.Shell.DevicePairingFolder" | Tests special character handling |

Here's how these tests are implemented in the script:

```powershell
# Malformed manifest due to asmv3 url redefining
Test-Executable -TestName "Changepk" -TestExecutable $ChangePkPath -Command "-manifest" -StringNotToFound "System.Xml.XmlException" -StringToFound '<requestedExecutionLevel level="requireAdministrator" />' -BinFolder $DependenciesDir

# Embededd Manifest resource index > 1
Test-Executable -TestName "SystemSettings" -TestExecutable $SystemSettingsPath -Command "-manifest" -StringToFound "<assembly xmlns="urn:schemas-microsoft-com:asm.v1" xmlns:asmv3="urn:schemas-microsoft-com:asm.v3" manifestVersion="1.0">" -BinFolder $DependenciesDir

# Double quotes in assemblyIdentity name attribute !
Test-Executable -TestName "DevicePairingFolder" -TestExecutable $DevicePairingFolderPath -Command "-manifest" -StringToFound '<assemblyIdentity name="Microsoft.Windows.Shell.DevicePairingFolder" processorArchitecture="amd64"' -BinFolder $DependenciesDir
```

Sources: [test/manifest-regress/Test-ManifestRegress.ps1:66-75]()

## Component Tests

The Dependencies project includes dedicated test projects for specific core components:

### Binary Cache Test

The `binarycache-test` project verifies the functionality of the `BinaryCache` class within the `DependenciesLib` library. This component is responsible for preventing file locking issues when analyzing PE files.

The test project references the core libraries and outputs test executables to a dedicated tests directory:

```xml
<ProjectReference Include="..\..\ClrPhlib\ClrPhlib.vcxproj">
  <Project>{fc5ffcaf-982f-4a95-8fa6-2a95b1f7cdc8}</Project>
  <Name>ClrPhlib</Name>
</ProjectReference>
<ProjectReference Include="..\..\DependenciesLib\DependenciesLib.csproj">
  <Project>{4a459493-14fc-4c87-9254-60e0959535da}</Project>
  <Name>DependenciesLib</Name>
</ProjectReference>
```

Sources: [test/binarycache-test/binarycache-test.csproj:100-108]()

### Demangler Test

The `demangler-test` project validates the symbol demangling functionality provided by `ClrPhlib` and its underlying native components. This test specifically targets the `PhSymbolProvider` class which handles C++ symbol demangling.

```xml
<PropertyGroup Condition="'$(Configuration)|$(Platform)' == 'Debug|x64'">
  <OutputPath>$(SolutionDir)bin\$(Configuration)$(Platform)\tests</OutputPath>
  <IntermediateOutputPath>$(SolutionDir)obj\$(ProjectName)\$(Configuration)$(Platform)</IntermediateOutputPath>
  <DefineConstants>DEBUG;TRACE</DefineConstants>
  <DebugType>full</DebugType>
  <PlatformTarget>x64</PlatformTarget>
  <ErrorReport>prompt</ErrorReport>
  <CodeAnalysisRuleSet>MinimumRecommendedRules.ruleset</CodeAnalysisRuleSet>
</PropertyGroup>
```

Sources: [test/demangler-test/demangler-test.csproj:36-45](), [test/demangler-test/demangler-test.csproj:103-107]()

## Component Relationships

The following diagram illustrates how the test components relate to the core libraries they validate:

```mermaid
graph LR
    subgraph "TestProjects"
        BCTest["binarycache-test.exe"]
        DTest["demangler-test.exe"]
        MTest["manifest-regress"]
    end
    
    subgraph "CoreLibraries"
        BC["BinaryCache"]
        DL["DependenciesLib"]
        CP["ClrPhlib"]
        PhSym["PhSymbolProvider"]
        SxS["SxsManifest"]
    end
    
    BCTest -->|tests| BC
    BCTest -->|references| DL
    BCTest -->|references| CP
    
    DTest -->|tests| PhSym
    DTest -->|references| CP
    
    MTest -->|tests| SxS
    
    BC --> DL
    SxS --> DL
    PhSym --> CP
```

Sources: [test/binarycache-test/binarycache-test.csproj:100-108](), [test/demangler-test/demangler-test.csproj:103-107]()

## Test Integration in CI/CD

Tests are automatically executed as part of the build and deployment process in AppVeyor CI. The deployment script calls the test functions after building the binaries:

```powershell
# Creating output directory
New-Item -ItemType Directory -Force -Path $DepsFolder;
New-Item -ItemType Directory -Force -Path $OutputFolder;

# Retrieve all dependencies that need to be packaged
Get-DependenciesDeps -Binpath $BINPATH -OutputFolder $DepsFolder;

# Running regress tests
Run-RegressTests -Binpath $BINPATH;
```

Sources: [Deploy-Dependencies.ps1:176-186]()

The deployment script ensures that the compiled binaries function correctly before packaging them for release. This integration prevents faulty builds from being deployed to users and serves as a continuous validation mechanism for the codebase.

## Running Tests Manually

To manually run the tests outside of the automated build process, use:

```powershell
.\Deploy-Dependencies.ps1
```

This will execute the same test suite that runs in the CI/CD pipeline, including basic functionality tests and the manifest regression suite.

For individual component tests, the test executables can be found in the `bin\$(Configuration)$(Platform)\tests` directory after building the solution.

Sources: [Deploy-Dependencies.ps1:150-170]()

---

# Page: Deployment Scripts

# Deployment Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dependencies.sln](Dependencies.sln)
- [Deploy-Dependencies.ps1](Deploy-Dependencies.ps1)
- [appveyor.yml](appveyor.yml)
- [nuget.config](nuget.config)
- [test/manifest-regress/DevicePairingFolder.dll](test/manifest-regress/DevicePairingFolder.dll)
- [test/manifest-regress/SystemSettings.exe](test/manifest-regress/SystemSettings.exe)
- [test/manifest-regress/Test-ManifestRegress.ps1](test/manifest-regress/Test-ManifestRegress.ps1)
- [test/manifest-regress/changepk.exe](test/manifest-regress/changepk.exe)
- [test/manifest-regress/schedsvc.dll.manifest](test/manifest-regress/schedsvc.dll.manifest)

</details>



## Overview

This page documents the automated deployment process for the Dependencies project, focusing on the scripts and configurations used to build, test, and package the application for distribution. These scripts handle dependency resolution, regression testing, and artifact generation for both Debug and Release builds across multiple platforms.

The deployment system primarily consists of AppVeyor CI/CD configuration and a PowerShell deployment script that works together to create distributable packages with all necessary dependencies bundled.

For information about the build process itself, see [Build Process](#5.1).

Sources: [appveyor.yml:1-94](), [Deploy-Dependencies.ps1:1-196]()

## Deployment Workflow

```mermaid
flowchart TD
    A["AppVeyor Build"]
    A --> B["Build Solution"]
    B --> C["Run Deploy-Dependencies.ps1"]
    
    subgraph "Deploy-Dependencies.ps1"
        C --> D["Get-DependenciesDeps()
                Collect Dependencies"]
        D --> E["Run-RegressTests()
                Validate Binaries"]
        E --> F["Create ZIP Packages"]
    end
    
    F --> G{{"Is Tagged
              Commit?"}}
    G -->|"Yes"| H["Deploy to
                   GitHub Releases"]
    G -->|"No"| I["Store as
                  Build Artifact"]
```

The diagram shows how the deployment process flows from building the solution to packaging and deployment. The `Deploy-Dependencies.ps1` script handles the critical steps of collecting dependencies, running regression tests, and creating deployment packages.

Sources: [appveyor.yml:54-64](), [appveyor.yml:92-94](), [Deploy-Dependencies.ps1:172-195]()

## AppVeyor CI Configuration

The AppVeyor configuration specifies build settings and deployment options:

| Configuration | Details |
|---------------|---------|
| Build Environments | Visual Studio 2019 |
| Platforms | x86, x64 |
| Configurations | Debug, Release |
| Artifacts | ZIP packages of binaries and dependencies |
| Deployment Target | GitHub Releases (for tagged commits only) |

The configuration is branch-aware, with specific settings for master branch and pull requests. Pull requests do not generate APPX packages (Windows Store package format) to save build time.

```mermaid
flowchart LR
    A["Git Repository"] --> B["AppVeyor CI"]
    B --> C["Branch Detection"]
    C -->|"master"| D["Build Debug/Release"]
    C -->|"PR"| E["Build Debug/Release
                   No APPX"]
    D --> F["Deploy if tagged"]
    E --> G["No deployment"]
```

Sources: [appveyor.yml:1-37](), [appveyor.yml:40-42](), [appveyor.yml:44-52](), [appveyor.yml:54-65]()

## Dependency Collection Process

The `Deploy-Dependencies.ps1` script includes a sophisticated dependency collection system that ensures all required DLLs are packaged with the application:

```mermaid
flowchart TD
    A["Get-DependenciesDeps()"] --> B["Download PeView Tool"]
    A --> C["Copy System DLLs"]
    A --> D["Package MSVC Runtime DLLs"]
    
    subgraph "MSVC Runtime Collection"
        D --> D1["Check ClrPhLib.dll imports"]
        D1 --> D2["Bundle VCRuntime DLLs"]
        D1 --> D3["Bundle MSVC DLLs"]
        D1 --> D4["Bundle UCRTBase DLLs"]
    end
    
    A --> E["Copy Universal CRT"]
    
    B --> F["Get from AppVeyor CI"]
    B --> G["Verify SHA256 hash"]
    
    C --> C1["Detect correct system folder"]
    C1 --> C2["Copy required DLL"]
```

The dependency collection system:
1. Downloads PeView (Process Explorer Viewer) from ProcessHacker's CI
2. Copies system DLLs like dbghelp.dll for symbol handling
3. Analyzes the project's own DLLs with its own tool to identify dependencies recursively
4. Bundles Microsoft Visual C++ runtime libraries
5. Includes the Universal C Runtime (UCRT)

Sources: [Deploy-Dependencies.ps1:1-48](), [Deploy-Dependencies.ps1:50-75](), [Deploy-Dependencies.ps1:78-90](), [Deploy-Dependencies.ps1:92-148]()

## Regression Testing

Before packaging, the script runs regression tests to verify the functionality of the built binaries:

```mermaid
flowchart TD
    A["Run-RegressTests()"] --> B["Test basic functionality"]
    B --> B1["Dependencies.exe -knowndll"]
    B --> B2["Dependencies.exe -apisets"]
    B --> B3["Dependencies.exe -sxsentries"]
    
    A --> C["Run manifest regression tests"]
    C --> C1["Test-ManifestRegress.ps1"]
    
    C1 --> D["Test Changepk"]
    C1 --> E["Test SystemSettings"]
    C1 --> F["Test DevicePairingFolder"]
    
    subgraph "Manifest Tests"
        D --> D1["Verify no XML exceptions"]
        E --> E1["Verify manifest index > 1"]
        F --> F1["Verify double quotes in name"]
    end
```

The regression testing framework verifies:
1. Basic CLI functionality (knowledge of DLLs, API sets, SxS entries)
2. Manifest parsing capabilities through a series of test cases with known problematic manifests
3. The ability to handle edge cases like embedded manifest resources and unusual XML formatting

Sources: [Deploy-Dependencies.ps1:150-170](), [test/manifest-regress/Test-ManifestRegress.ps1:1-75]()

## Artifact Generation

After successful testing, the script creates ZIP packages containing:

| Configuration | Contents |
|---------------|----------|
| Debug | Binaries (.exe, .dll), PDB files, config files, Dependencies DLLs, runtime DLLs, tests, PeView tool |
| Release | Binaries (.exe, .dll), PDB files, config files, Dependencies DLLs, runtime DLLs, PeView tool |
| Release (alternative) | Same as Release but without PeView tool |

```mermaid
flowchart LR
    A["Successful Tests"] --> B{"Debug or Release?"}
    
    B -->|"Debug"| C["Create single ZIP package
                       with test files"]
    
    B -->|"Release"| D["Create two ZIP packages"]
    D --> D1["Complete package
                with PeView"]
    D --> D2["Minimal package
                without PeView"]
```

The packaging process ensures that all required dependencies are included in the distributed ZIP files, making the application portable and not dependent on system-installed components.

Sources: [Deploy-Dependencies.ps1:189-195]()

## GitHub Release Deployment

For tagged commits on the master branch, AppVeyor is configured to automatically deploy the generated artifacts to GitHub Releases:

```mermaid
flowchart TD
    A["Build with tag"] --> B["Generate artifacts"]
    B --> C["Deploy to GitHub"]
    
    C --> D["Create GitHub Release"]
    D --> E["Upload ZIP artifacts"]
    D --> F["Set release name with version"]
```

The GitHub release deployment is configured with:
- Release title based on the Git tag
- ZIP artifacts attached to the release
- Automatic publishing (not as draft or prerelease)
- Authentication using a secure token

The deployment only triggers when a Git tag is applied to the commit, providing version-based release management.

Sources: [appveyor.yml:54-64]()

## APPX Packaging (Disabled)

The deployment script contains commented-out code for Windows Store APPX packaging, indicating this was either used in the past or planned for future use. The process would involve:

1. Creating APPX packages using the Windows 10 SDK tools
2. Signing the packages with a certificate
3. Generating separate packages for each platform/configuration

This functionality appears to be currently disabled but remains in the code for potential future use.

Sources: [Deploy-Dependencies.ps1:198-210](), [appveyor.yml:18]()

## Related Files and Structure

The deployment process interacts with the following key components of the project:

```mermaid
classDiagram
    class AppVeyorConfig {
        +Build configuration
        +Platform settings
        +Artifact definitions
        +Deployment rules
    }
    
    class DeployScript {
        +Get-PeviewBinary()
        +Copy-SystemDll()
        +Copy-UniversalCrt()
        +Get-DependenciesDeps()
        +Run-RegressTests()
        +Main execution
    }
    
    class RegressionTests {
        +Test-Executable()
        +Test manifest parsing
        +Test edge cases
    }
    
    class ProjectStructure {
        +DependenciesGui
        +DependenciesLib
        +ClrPhlib
        +Third-party libraries
        +Test projects
    }
    
    AppVeyorConfig --> DeployScript : calls
    DeployScript --> RegressionTests : executes
    DeployScript --> ProjectStructure : packages
```

This diagram shows how the deployment components interact with each other and with the project structure defined in the solution file.

Sources: [appveyor.yml:1-94](), [Deploy-Dependencies.ps1:1-210](), [Dependencies.sln:1-191]()

---

# Page: Advanced Topics

# Advanced Topics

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
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)

</details>



This page covers advanced aspects of the Dependencies project for developers who want to extend or troubleshoot the codebase. It assumes you're already familiar with the basic architecture and functionality covered in the [Architecture](#2) documentation. If you're looking for information about using the application, refer to the [Quick Start Guide](#1.2).

## Windows APIs and NT Internals

Dependencies relies heavily on several low-level Windows mechanisms to accurately analyze PE (Portable Executable) files and their dependencies.

### ApiSet Schema Resolution

The ApiSet Schema is a Windows mechanism introduced in Windows 7 that enables API virtualization by mapping API contract names (like api-ms-win-core-file-l1-1-0.dll) to their actual implementation DLLs (like kernel32.dll).

#### ApiSet Schema Evolution

```mermaid
graph TD
    subgraph "ApiSet Schema Versions"
        V2["Version 2 (Windows 7)"]
        V4["Version 4 (Windows 8/8.1)"]
        V6["Version 6 (Windows 10+)"]
    end
    
    INIT["Phlib.GetApiSetSchema()"]
    INIT --> DETECT["Detect schema version"]
    DETECT --> |"Version == 2"| V2PARSE["ParseApiSetSchemaV2()\nSimple string mapping"]
    DETECT --> |"Version == 4"| V4PARSE["ParseApiSetSchemaV4()\nwith Flags field"]
    DETECT --> |"Version == 6"| V6PARSE["ParseApiSetSchemaV6()\nwith hash buckets"]
    
    V2PARSE --> SCHEMA["ApiSetSchema object"]
    V4PARSE --> SCHEMA
    V6PARSE --> SCHEMA
    
    SCHEMA --> LOOKUP["Lookup(name)\nReturns actual DLL"]
    
    classDef version fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class V2,V4,V6 version;
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:315-338](), [ClrPhlib/include/ApiSet.h:8-114]()

Dependencies includes support for all three versions of the ApiSet Schema:

1. **Version 2 (Windows 7)**: Simple string mapping from API contract to implementation DLL
2. **Version 4 (Windows 8/8.1)**: Added flags and alias fields
3. **Version 6 (Windows 10+)**: Introduced hash-based lookup for improved performance

The schema is accessed at runtime through the PEB (Process Environment Block):

```mermaid
sequenceDiagram
    participant App as Dependencies
    participant NT as NT APIs
    participant PEB as Process Environment Block
    participant ApiSet as ApiSet Namespace
    
    App->>NT: NtQueryInformationProcess(ProcessBasicInformation)
    NT-->>App: Returns PEB address
    App->>PEB: Access ApiSetMap field
    PEB-->>App: Return ApiSetMap pointer
    App->>ApiSet: Parse ApiSet schema structure
    ApiSet-->>App: Mapping of api-*-*.dll to implementation DLLs
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:111-134]()

When Dependencies encounters an "api-ms-win-*" or "ext-ms-win-*" DLL import, it doesn't search for the actual file but instead looks up the actual implementation DLL through the ApiSet schema.

### PE File Analysis

Dependencies uses PhLib (Process Hacker Library) wrapped in ClrPhlib to analyze PE files. This involves mapping the file into memory and parsing various data structures.

```mermaid
graph TD
    PE_FILE["PE File on Disk"]
    MAP["Map File to Memory\nPH_MAPPED_IMAGE"]
    HEADER["Parse NT Headers\nMachine, Subsystem, etc"]
    IMPORT["Parse Import Directory\nImport DLLs & Functions"]
    EXPORT["Parse Export Directory\nExported Functions"]
    MANIFEST["Extract Embedded Manifest"]
    PROPS["Build PeProperties object"]
    
    PE_FILE --> |"LoadPE()"| MAP
    MAP --> HEADER
    MAP --> IMPORT
    MAP --> EXPORT
    MAP --> MANIFEST
    
    HEADER --> PROPS
    IMPORT --> |"GetImports()"| MODULES["Module Dependencies"]
    EXPORT --> |"GetExports()"| FUNCTIONS["Exported Functions"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class MAP,HEADER,IMPORT,EXPORT,MANIFEST process;
```

Sources: [ClrPhlib/src/managed/PE.cpp:32-104](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:20-46]()

The PE class handles the following operations:

- Loading the PE file into memory using PhLoadMappedImage
- Parsing PE headers to extract properties like machine type, subsystem, etc.
- Extracting the import table to identify dependencies
- Extracting the export table to show exported functions
- Retrieving embedded manifest for SxS (Side-by-Side) assemblies

## Binary Cache System

Dependencies employs a binary cache system to prevent file locking, which is important for analyzing system DLLs that may be in use.

```mermaid
flowchart TD
    START["Load Binary Request"] --> CACHE_CHECK{"In Cache?"}
    CACHE_CHECK -->|Yes| RETURN_CACHED["Return Cached PE"]
    CACHE_CHECK -->|No| COPY_CHECK{"Use Binary Cache?"}
    
    COPY_CHECK -->|Yes| COPY["Copy to Temporary Cache Folder"]
    COPY_CHECK -->|No| DIRECT["Load Directly from Source"]
    
    COPY --> ANALYZE["Parse PE File"]
    DIRECT --> ANALYZE
    
    ANALYZE --> ADD_CACHE["Add to Memory Cache"]
    ADD_CACHE --> RETURN_CACHED
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:108-160]()

The binary cache system can be configured through the application settings:

| Option | Description | Effect |
|--------|-------------|--------|
| Yes (default) | Copies files to a temp location before analyzing | Prevents file locking issues but slightly slower |
| No | Analyzes files directly | Faster but locks files until the application closes |

Users can toggle this option in the GUI, and developers can access the setting via `BinaryCacheOption.GetGlobalBehaviour()`.

## Dependency Tree Building Behaviors

Dependencies offers multiple strategies for building the dependency tree, which can be customized based on performance and thoroughness requirements.

```mermaid
graph TD
    ROOT["Root Module"] --> RESOLVE["Resolve Direct Imports"]
    
    RESOLVE --> BEHAVIOR{"Tree Building Behavior?"}
    
    BEHAVIOR -->|"ChildOnly"| CHILD["Build Only Direct Imports\nFastest, Lowest Memory"]
    
    BEHAVIOR -->|"RecursiveOnlyOnDirectImports"| DIRECT["Recursively Analyze\nDirect Imports Only\n(Skip Delay Imports)"]
    
    BEHAVIOR -->|"Recursive"| FULL["Recursively Analyze\nAll Imports\n(Including Delay)"]
    
    classDef behavior fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CHILD,DIRECT,FULL behavior;
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:47-101]()

The available tree building behaviors are:

| Behavior | Description | Use Case |
|----------|-------------|----------|
| ChildOnly | Only analyzes direct dependencies, no recursion | Quick overview, large applications |
| RecursiveOnlyOnDirectImports | Recursively analyzes direct imports but not delay-loaded DLLs | Good balance of detail and performance |
| Recursive | Recursively analyzes all imports including delay-loaded DLLs | Complete dependency analysis, may be memory intensive |

Developers can get the current behavior using `TreeBuildingBehaviour.GetGlobalBehaviour()` and extend the system by modifying the `TreeBuildingBehaviour` class.

## Advanced Dependency Analysis Features

### AppInit DLLs Detection

Dependencies can detect DLLs injected via the AppInit mechanism, which are not directly referenced by the application but loaded by User32.dll.

```mermaid
flowchart TD
    subgraph "AppInit DLL Detection"
        USER32{"Is user32.dll\nimport?"}
        USER32 -->|Yes| REG["Check Registry\nHKLM\\Software\\...\\Windows"]
        USER32 -->|No| SKIP["Skip AppInit\nDetection"]
        
        REG --> ENABLED{"LoadAppInit_DLLs\n== 1?"}
        ENABLED -->|Yes| DLLS["Parse AppInit_DLLs\nRegistry Value"]
        ENABLED -->|No| SKIP
        
        DLLS --> ADD["Add to Dependency Tree"]
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:693-766]()

The system checks the following registry key when user32.dll is imported:
- 32-bit processes on 64-bit Windows: `HKLM\SOFTWARE\Wow6432Node\Microsoft\Windows NT\CurrentVersion\Windows`
- 64-bit processes: `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows`

### CLR Assembly Analysis

For .NET applications, Dependencies can analyze CLR assemblies using Mono.Cecil to identify both managed and unmanaged dependencies.

```mermaid
flowchart TD
    subgraph "CLR Analysis"
        MSCOREE{"Is mscoree.dll\nimport?"}
        MSCOREE -->|Yes| CECIL["Parse with\nMono.Cecil"]
        MSCOREE -->|No| SKIP["Skip CLR\nAnalysis"]
        
        CECIL --> REFS["Extract Assembly\nReferences"]
        CECIL --> NATIVE["Extract Native\nModules"]
        
        REFS --> ADD_REFS["Add Managed\nReferences to Tree"]
        NATIVE --> ADD_NATIVE["Add Native\nReferences to Tree"]
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:768-916]()

When Dependencies detects an import of mscoree.dll (the CLR host), it:
1. Uses Mono.Cecil to parse the .NET assembly
2. Extracts referenced assemblies and adds them to the dependency tree
3. Extracts native modules referenced via P/Invoke and adds them to the tree

This provides a more comprehensive view of dependencies for .NET applications, which wouldn't be visible through standard PE analysis.

## Error Detection and Visualization

Dependencies provides visual indicators for various error conditions in module dependencies:

```mermaid
graph TD
    subgraph "Error Visualization System"
        MODULE["Module TreeView Item"]
        
        CHECK_FLAGS{"Check Module\nFlags"}
        CHECK_FLAGS -->|"NotFound"| ERROR["Mark as Error\nRed Indicator"]
        CHECK_FLAGS -->|"MissingImports"| ERROR
        CHECK_FLAGS -->|"No Issues"| PARENT_CHECK{"Parent\nHas Issues?"}
        
        PARENT_CHECK -->|"Yes"| CHILD_ERROR["Mark as Child Error\nOrange Indicator"]
        PARENT_CHECK -->|"No"| OK["No Error\nIndicator"]
        
        ERROR --> PROPAGATE["Propagate Error\nto Parent"]
        CHILD_ERROR --> PROPAGATE
        
        PROPAGATE --> PARENT_CHILD_ERROR["Mark Parent as\nHaving Child Errors"]
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:299-371](), [DependenciesGui/DependencyWindow.xaml:114-155]()

Error detection includes:
1. Missing DLLs (not found on disk)
2. DLLs with missing imports
3. Error propagation to parent modules

The visualization uses overlay images and semi-transparent rectangles to indicate:
- Red for direct errors on the module
- Orange for errors in child modules

## Extending Dependencies

### Adding Custom Module Search Strategies

Dependencies uses a prioritized list of search strategies for locating DLLs. You can extend this by adding a new `ModuleSearchStrategy` enum value and implementing the resolution logic.

The existing search order is:

1. ApiSet Schema
2. SxS Manifests
3. KnownDLLs
4. Application directory
5. System directories (System32/SysWOW64)
6. Windows directory
7. Working directory
8. PATH environment variable
9. Custom search folders

To add a new strategy:

1. Add a new value to the `ModuleSearchStrategy` enum
2. Modify the `ResolveModule` method in `BinaryCache` to implement your strategy
3. Update the UI to display your new strategy

### Custom Symbol Demanglers

Dependencies supports multiple symbol demangling methods for C++ exports and imports:

```mermaid
classDiagram
    class CLRPH_DEMANGLER {
        <<enumeration>>
        None
        Demumble
        LLVMItanium
        LLVMMicrosoft
        Microsoft
        Default
    }
    
    class PhSymbolProvider {
        +DemangleName(string, CLRPH_DEMANGLER) string
    }
    
    PhSymbolProvider --> CLRPH_DEMANGLER : uses
```

Sources: [ClrPhlib/include/ClrPhlib.h:17-31]()

To add a new demangler:

1. Add a new value to the `CLRPH_DEMANGLER` enum in `ClrPhlib.h`
2. Implement the demangling logic in `PhSymbolProvider`
3. Update the UI to allow selecting your demangler

## Troubleshooting

### Common Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| App-V virtualization detection | Warning about "App-V containerization" | Dependencies cannot handle all App-V virtualization aspects; results may be inaccurate |
| CLR parsing failures | Warning about "Cecil could not correctly parse" | May happen with .NET Core executables; CLR imports won't be shown |
| Missing ApiSet hosts | Dependencies marked with `ModuleFlag.ApiSetExt` | Extensions (ext-ms-*) are considered optional and won't be flagged as errors |
| Binary cache permissions | File access errors | Ensure the application has write access to its temporary directory |

Sources: [DependenciesGui/DependencyWindow.xaml.cs:675-691](), [DependenciesGui/DependencyWindow.xaml.cs:789-795]()

### Debugging Dependency Resolution

For complex dependency issues, you can:

1. Set the tree building behavior to "Recursive" for the most thorough analysis
2. Check module flags using the tooltip or context menu
3. Examine the status text which provides details about why a module failed to load
4. Look for orange indicators which show modules with problematic children
5. For ApiSet modules, check both the contract name (api-ms-win-*) and the implementation DLL

Missing imports are detected by using BinaryCache.LookupImports which attempts to find each imported function in the target module's exports.

### Developing Custom Views

The main UI components that can be extended are:

1. `ModuleTreeViewItem` - Represents a node in the dependency tree
2. `DependencyWindow` - The main window containing the tree view and details panes
3. `DisplayModuleInfo` - Contains metadata about a loaded module

When extending these components, be sure to implement the appropriate property change notifications to ensure the UI updates correctly.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:226-507](), [DependenciesGui/Models/ModuleInfo.cs:148-494]()

## PE File Structure Internals

Understanding the internal structure of PE files can help when extending or troubleshooting Dependencies:

```mermaid
graph LR
    PE["PE File"]
    DOS["DOS Header"]
    NT["NT Headers"]
    SECTIONS["Sections"]
    DIRS["Data Directories"]
    
    PE --> DOS
    DOS --> NT
    NT --> SECTIONS
    NT --> DIRS
    
    DIRS --> IMPORT["Import Directory"]
    DIRS --> EXPORT["Export Directory"]
    DIRS --> RESOURCE["Resource Directory\n(Manifests)"]
    
    IMPORT --> IMPORT_DESC["Import Descriptors"]
    IMPORT_DESC --> IMPORT_FUNCS["Import Functions"]
    
    EXPORT --> EXPORT_DIR["Export Directory"]
    EXPORT_DIR --> EXPORT_FUNCS["Export Functions"]
```

Dependencies uses PhLib to parse these structures, but understanding them can help when:

1. Debugging import/export resolution issues
2. Adding support for new PE file features
3. Understanding why certain modules are marked as erroneous

The most important structures for dependency analysis are:

- Import Directory (lists required DLLs and functions)
- Export Directory (lists provided functions)
- Resource Directory (contains embedded manifests for SxS)

Sources: [ClrPhlib/src/managed/PE.cpp:60-104](), [ClrPhlib/src/managed/PeImport.cpp:9-106](), [ClrPhlib/src/managed/PeExport.cpp:12-42]()

---

# Page: Windows APIs and NT Internals

# Windows APIs and NT Internals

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
- [third_party/phnt/include/ntexapi.h](third_party/phnt/include/ntexapi.h)
- [third_party/phnt/include/ntpebteb.h](third_party/phnt/include/ntpebteb.h)
- [third_party/phnt/include/ntpsapi.h](third_party/phnt/include/ntpsapi.h)
- [third_party/phnt/include/ntwow64.h](third_party/phnt/include/ntwow64.h)

</details>



This page documents the Windows-specific internal APIs and NT kernel structures used by the Dependencies project to accurately resolve and analyze DLL dependencies. Understanding these internal mechanisms is crucial for properly tracking how Windows locates and loads DLLs at runtime, especially for complex cases involving API sets, side-by-side assemblies, and Known DLLs.

For details on the PE file format analysis, see [PE Analysis Core](#2.3). For information about DLL dependency resolution strategies, see [Dependency Resolution](#3.3).

## Windows NT Internal Structures

The Windows NT operating system exposes various internal structures that are critical for proper DLL dependency resolution. Dependencies accesses these structures through a combination of documented and undocumented interfaces.

```mermaid
flowchart TD
    subgraph "Windows Kernel Space"
        PEB["Process Environment Block (PEB)"]
        TEB["Thread Environment Block (TEB)"]
        KnownDlls["\\KnownDlls Object Directory"]
        ApiSet["API Set Schema"]
    end
    
    subgraph "Dependencies Project"
        Resolver["Dependency Resolver"]
        ApiSetLookup["ApiSet Schema Parser"]
        KnownDllsLister["Known DLLs Lister"]
    end
    
    TEB -->|"Points to"| PEB
    PEB -->|"Contains pointer to"| ApiSet
    
    Resolver -->|"Queries"| PEB
    ApiSetLookup -->|"Extracts from"| PEB
    KnownDllsLister -->|"Enumerates"| KnownDlls
    
    ApiSetLookup -->|"Provides data to"| Resolver
    KnownDllsLister -->|"Provides data to"| Resolver
```

Sources: [third_party/phnt/include/ntpebteb.h:18-161](), [ClrPhlib/src/managed/Phlib.cpp:111-134]()

### Process Environment Block (PEB)

The Process Environment Block (PEB) is a critical data structure in Windows that contains process-specific information. The Dependencies project accesses the PEB to:

1. Obtain the API Set schema map used for resolving API set DLLs
2. Access process parameters and environment data

The PEB structure contains many fields, but the most relevant for Dependencies include:

| Field | Offset | Purpose |
|-------|--------|---------|
| `ApiSetMap` | 0x38/0x68 (32/64-bit) | Pointer to the API Set namespace |
| `Ldr` | 0x0C/0x18 (32/64-bit) | Points to the PEB_LDR_DATA with loaded modules |
| `ProcessParameters` | 0x10/0x20 (32/64-bit) | Points to process parameters |

Dependencies accesses the PEB through the NT API `NtQueryInformationProcess` with the `ProcessBasicInformation` class:

```mermaid
sequenceDiagram
    participant Dependencies as "Dependencies"
    participant NtApi as "NT API"
    participant System as "Windows Kernel"
    
    Dependencies->>NtApi: NtQueryInformationProcess(ProcessBasicInformation)
    NtApi->>System: Access process information
    System-->>NtApi: Return PROCESS_BASIC_INFORMATION
    NtApi-->>Dependencies: PebBaseAddress
    Dependencies->>Dependencies: Dereference PEB structure
    Dependencies->>Dependencies: Access ApiSetMap
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:111-134](), [third_party/phnt/include/ntpebteb.h:18-161](), [third_party/phnt/include/ntpsapi.h:262-294]()

## API Set Schema Resolution

The API Set Schema is a Windows mechanism for redirecting API calls at load time. It's primarily used to decouple the API surface from the implementation, allowing the system to reorganize DLLs without breaking applications.

Dependencies implements comprehensive API Set resolution across multiple Windows versions:

```mermaid
classDiagram
    class ApiSetSchema {
        <<interface>>
        +GetAll() List~KeyValuePair~
        +Lookup(name) ApiSetTarget
    }
    
    class EmptyApiSetSchema {
        +GetAll() List~KeyValuePair~
        +Lookup(name) ApiSetTarget
    }
    
    class V2V4ApiSetSchema {
        +List~KeyValuePair~ All
        +GetAll() List~KeyValuePair~
        +Lookup(name) ApiSetTarget
    }
    
    class V6ApiSetSchema {
        +List~KeyValuePair~ All
        +List~KeyValuePair~ HashedAll
        +GetAll() List~KeyValuePair~
        +Lookup(name) ApiSetTarget
    }
    
    ApiSetSchema <|-- EmptyApiSetSchema
    ApiSetSchema <|-- V2V4ApiSetSchema
    ApiSetSchema <|-- V6ApiSetSchema
```

Sources: [ClrPhlib/include/ApiSet.h:9-114](), [ClrPhlib/src/managed/Phlib.cpp:140-366]()

Dependencies supports three different API Set schema versions that correspond to different Windows versions:

| Version | Windows Version | Implementation |
|---------|----------------|----------------|
| v2 | Windows 7 | `GetApiSetSchemaV2()` |
| v4 | Windows 8/8.1 | `GetApiSetSchemaV4()` |
| v6 | Windows 10/11 | `GetApiSetSchemaV6()` |

The resolution process extracts the schema from the PEB and parses it according to the specific version format:

```mermaid
flowchart TD
    Start[Start API Set Resolution] --> GetPEB[Get PEB from process]
    GetPEB --> ExtractMap[Extract ApiSetMap from PEB]
    ExtractMap --> CheckVersion{Check Version}
    
    CheckVersion -->|v2| ParseV2[Parse API Set Schema v2]
    CheckVersion -->|v4| ParseV4[Parse API Set Schema v4]
    CheckVersion -->|v6| ParseV6[Parse API Set Schema v6]
    CheckVersion -->|unknown| ReturnEmpty[Return Empty Schema]
    
    ParseV2 --> CreateSchema[Create Schema Object]
    ParseV4 --> CreateSchema
    ParseV6 --> CreateSchema
    ReturnEmpty --> End[End]
    
    CreateSchema --> End
    
    subgraph "Schema Parsing"
        ParseEntry[Parse each entry]
        ExtractName[Extract API name]
        ExtractTarget[Extract target DLLs]
        BuildLookup[Build lookup tables]
    end
    
    ParseV2 --> ParseEntry
    ParseV4 --> ParseEntry
    ParseV6 --> ParseEntry
    
    ParseEntry --> ExtractName
    ExtractName --> ExtractTarget
    ExtractTarget --> BuildLookup
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:196-313](), [ClrPhlib/src/managed/Phlib.cpp:339-358]()

The core implementation for extracting the API set namespace from the PEB is in `GetApiSetNamespace()`:

```cpp
PAPI_SET_NAMESPACE GetApiSetNamespace()
{
    ULONG ReturnLength;
    PROCESS_BASIC_INFORMATION ProcessInformation;
    PAPI_SET_NAMESPACE apiSetMap = NULL;

    // Retrieve PEB address
    if (!NT_SUCCESS(NtQueryInformationProcess(
        GetCurrentProcess(),
        ProcessBasicInformation,
        &ProcessInformation,
        sizeof(PROCESS_BASIC_INFORMATION),
        &ReturnLength
    )))
    {
        return NULL;
    }

    // Parsing PEB structure and locating api set map
    PPEB peb = static_cast<PPEB>(ProcessInformation.PebBaseAddress);
    apiSetMap = static_cast<PAPI_SET_NAMESPACE>(peb->ApiSetMap);

    return apiSetMap;
}
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:111-134]()

## Known DLLs Resolution

Windows maintains a list of "Known DLLs" that are loaded once and shared between processes for efficiency. Dependencies accesses this list through the `\KnownDlls` and `\KnownDlls32` object directories to correctly resolve system DLLs.

```mermaid
flowchart TD
    Start["GetKnownDlls()"] --> OpenDir["Open object directory\n\\KnownDlls or \\KnownDlls32"]
    OpenDir -->|Success| EnumDir["Enumerate directory objects"]
    OpenDir -->|Failure| Return["Return empty list"]
    
    EnumDir --> FilterSections["Filter for Section objects"]
    FilterSections --> BuildList["Build list of known DLLs"]
    BuildList --> SortList["Sort alphabetically"]
    SortList --> Return
    
    subgraph "NT Native API"
        NtOpenDirectoryObject
        NtQueryDirectoryObject
        PhEnumDirectoryObjects
    end
    
    OpenDir --> NtOpenDirectoryObject
    EnumDir --> PhEnumDirectoryObjects
    PhEnumDirectoryObjects --> NtQueryDirectoryObject
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:33-105]()

The implementation uses a callback-based enumeration pattern:

```cpp
BOOLEAN NTAPI PhEnumDirectoryObjectsCallback(
    _In_ PPH_STRINGREF Name,
    _In_ PPH_STRINGREF TypeName,
    _In_opt_ PVOID Context
)
{
    static PH_STRINGREF SectionTypeName = PH_STRINGREF_INIT(L"Section");
    List<String^>^ ReturnList = ((List<String^>^*) Context)[0];

    if (!PhCompareStringRef(&SectionTypeName, TypeName, TRUE)) {
        ReturnList->Add(gcnew String(Name->Buffer));
    }

    return TRUE;
}
```

Sources: [ClrPhlib/src/managed/Phlib.cpp:33-47]()

## PE File Loading and Analysis

Dependencies implements PE file loading mechanisms that mirror Windows' own loader but without actually executing code or locking files. This allows for precise analysis without affecting the system.

```mermaid
sequenceDiagram
    participant App as "Dependencies"
    participant PE as "PE Class"
    participant PvMappedImage as "PH_MAPPED_IMAGE"
    participant FileSystem as "File System"
    
    App->>PE: Load(filepath)
    PE->>FileSystem: Open file
    FileSystem-->>PE: File handle
    PE->>PvMappedImage: PhLoadMappedImage(filepath)
    PvMappedImage->>PvMappedImage: Map file into memory
    PvMappedImage-->>PE: Success/Failure
    PE->>PE: InitProperties()
    PE->>App: Return success/failure
```

Sources: [ClrPhlib/src/managed/PE.cpp:32-52](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:20-37]()

The PE loading process involves:

1. Opening the target file
2. Memory-mapping the file (without locking it)
3. Parsing PE headers and directories
4. Extracting import and export information

## Import and Export Retrieval

Dependencies extracts both standard and delay-loaded imports from PE files:

```mermaid
flowchart TD
    GetImports[GetImports()] --> CheckCache{Already\ninitialized?}
    CheckCache -->|Yes| ReturnCache[Return cached imports]
    CheckCache -->|No| CreateList[Create new import list]
    
    CreateList --> CheckLoad{PE loaded\nsuccessfully?}
    CheckLoad -->|No| ReturnEmpty[Return empty list]
    CheckLoad -->|Yes| GetStdImports[Get standard imports]
    
    GetStdImports --> EnumDlls[For each imported DLL]
    EnumDlls --> CreateImportDll[Create PeImportDll for DLL]
    CreateImportDll --> AddToList[Add to import list]
    
    AddToList --> GetDelayImports[Get delay-loaded imports]
    GetDelayImports --> EnumDelayDlls[For each delay-loaded DLL]
    EnumDelayDlls --> CreateDelayImportDll[Create PeImportDll for DLL]
    CreateDelayImportDll --> AddToDelayList[Add to import list]
    
    AddToDelayList --> CacheList[Cache import list]
    CacheList --> ReturnList[Return import list]
    
    ReturnCache --> End[End]
    ReturnEmpty --> End
    ReturnList --> End
```

Sources: [ClrPhlib/src/managed/PE.cpp:134-165](), [ClrPhlib/src/managed/PeImport.cpp:46-100]()

The project also retrieves export information for analyzing DLL interfaces:

```cpp
Collections::Generic::List<PeExport^> ^ PE::GetExports()
{
    if (m_ExportsInit)
        return m_Exports;

    m_ExportsInit = true;
    m_Exports = gcnew Collections::Generic::List<PeExport^>();

    if (!LoadSuccessful)
        return m_Exports;

    if (NT_SUCCESS(PhGetMappedImageExports(&m_Impl->m_PvExports, &m_Impl->m_PvMappedImage)))
    {
        for (size_t Index = 0; Index < m_Impl->m_PvExports.NumberOfEntries; Index++)
        {
            PeExport^ exp = PeExport::FromMapimg(*m_Impl, Index);
            if (exp)
            {
                m_Exports->Add(exp);
            }
        }
    }

    return m_Exports;
}
```

Sources: [ClrPhlib/src/managed/PE.cpp:106-132](), [ClrPhlib/src/managed/PeExport.cpp:12-42]()

## Embedded Manifest Extraction

Dependencies can extract embedded manifest files from PE resources, which is important for resolving Side-by-Side (SxS) dependencies:

```mermaid
flowchart TD
    Start[GetManifest()] --> CheckLoad{PE Loaded?}
    CheckLoad -->|No| ReturnEmpty[Return empty string]
    CheckLoad -->|Yes| GetResources[Get PE resources]
    
    GetResources -->|Success| FindManifest[Find RT_MANIFEST resource]
    GetResources -->|Failure| ReturnEmpty
    
    FindManifest -->|Found| ExtractData[Extract manifest data]
    FindManifest -->|Not Found| ReturnEmpty
    
    ExtractData --> ConvertUtf8[Convert UTF-8 to string]
    ConvertUtf8 --> Return[Return manifest string]
    
    Return --> End[End]
    ReturnEmpty --> End
```

Sources: [ClrPhlib/src/managed/PE.cpp:169-192](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:49-88]()

## Processor Architecture Detection

Dependencies has methods to detect the architecture of PE files:

```cpp
bool PE::IsWow64Dll() 
{
    return ((Properties->Machine & 0xffff ) == IMAGE_FILE_MACHINE_I386);
}

bool PE::IsArm32Dll()
{
    return ((Properties->Machine & 0xffff) == IMAGE_FILE_MACHINE_ARMNT);
}

String^ PE::GetProcessor()
{
  if ((Properties->Machine & 0xffff) == IMAGE_FILE_MACHINE_I386)
    return gcnew String("x86");
  if ((Properties->Machine & 0xffff) == IMAGE_FILE_MACHINE_ARMNT)
    return gcnew String("arm");
  if ((Properties->Machine & 0xffff) == IMAGE_FILE_MACHINE_ARM64)
    return gcnew String("arm64");

  return gcnew String("unknown");
}
```

Sources: [ClrPhlib/src/managed/PE.cpp:194-214]()

## Summary of NT-Specific Functionality

The following table summarizes the key Windows NT specific functionality used by Dependencies:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| PEB Access | Extract API set schema and process information | `GetApiSetNamespace()` |
| API Set Schema | Resolve api-ms-win-*.dll to actual implementation | `GetApiSetSchema()`, multiple version handlers |
| Known DLLs | Identify system DLLs loaded by Windows loader | `GetKnownDlls()` with NT object directory access |
| PE Mapping | Load PE files without execution | `LoadPE()` using memory mapping |
| Import/Export Analysis | Extract dependency information | `GetImports()`, `GetExports()` |
| Manifest Extraction | Support SxS resolution | `GetManifest()` from resources |

Sources: [ClrPhlib/include/ClrPhlib.h:45-66](), [ClrPhlib/src/managed/Phlib.cpp:18-366]()

---

# Page: Extending Dependencies

# Extending Dependencies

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



This page provides guidance for developers who want to extend the Dependencies tool with custom functionality. It covers the main extension points in the architecture and provides examples of how to implement extensions. For information about general usage or architecture, see [Architecture](#2) and for troubleshooting, see [Troubleshooting](#6.3).

## Extension Points Overview

Dependencies is designed with several extension points that allow developers to customize and enhance its functionality. The following diagram shows the main extension points in the architecture:

```mermaid
classDiagram
    class "Extension Points" {
        <<interface>>
    }
    
    class "Custom PE Analysis" {
        +Implement specialized PE parsers
        +Add support for new PE features
    }
    
    class "Custom DLL Resolution Strategies" {
        +Add new search locations
        +Implement custom resolution logic
    }
    
    class "UI Extensions" {
        +Add custom views
        +Create specialized visualizations
    }
    
    class "Binary Cache Implementations" {
        +Implement custom caching strategies
        +Optimize for specific scenarios
    }
    
    class "CLI Extensions" {
        +Add new commands
        +Create custom output formats
    }

    "Extension Points" <|-- "Custom PE Analysis"
    "Extension Points" <|-- "Custom DLL Resolution Strategies"
    "Extension Points" <|-- "UI Extensions"
    "Extension Points" <|-- "Binary Cache Implementations"
    "Extension Points" <|-- "CLI Extensions"
```

Sources: [DependencyWindow.xaml.cs:43-101](), [BinaryCache.cs:10-37](), [Program.cs:693-809]()

## Extending Binary Cache

The Binary Cache is a key component that handles loading and caching PE files to prevent file locking. You can extend it by creating a custom implementation of the `BinaryCache` abstract class.

### Binary Cache Architecture

```mermaid
classDiagram
    class BinaryCache {
        <<abstract>>
        +static BinaryCache Instance
        +static PE LoadPe(string PePath)
        +static Tuple~ModuleSearchStrategy, PE~ ResolveModule(...)
        +abstract PE GetBinary(string PePath)
        +abstract void Load()
        +abstract void Unload()
    }
    
    class BinaryCacheImpl {
        -Dictionary~string, PE~ BinaryDatabase
        -Dictionary~string, PE~ FilepathDatabase
        -string BinaryCacheFolderPath
        -int MaxBinaryCount
        +PE GetBinary(string PePath)
        +void Load()
        +void Unload()
    }
    
    class BinaryNoCacheImpl {
        +PE GetBinary(string PePath)
        +void Load()
        +void Unload()
    }
    
    class "Custom Cache Implementation" {
        +PE GetBinary(string PePath)
        +void Load()
        +void Unload()
    }
    
    BinaryCache <|-- BinaryCacheImpl
    BinaryCache <|-- BinaryNoCacheImpl
    BinaryCache <|-- "Custom Cache Implementation"
```

Sources: [BinaryCache.cs:17-58](), [BinaryCache.cs:291-512](), [BinaryCache.cs:491-512]()

To implement your own caching strategy:

1. Create a class that inherits from `BinaryCache`
2. Implement the required methods:
   - `PE GetBinary(string PePath)`: Load a PE file with your custom caching logic
   - `void Load()`: Initialize your cache
   - `void Unload()`: Clean up resources

Example use case:

```csharp
// Custom implementation with network-based caching
public class NetworkBinaryCacheImpl : BinaryCache
{
    private Dictionary<string, PE> cache = new Dictionary<string, PE>();
    private NetworkCache networkCache;

    public override PE GetBinary(string PePath)
    {
        // Check local cache first
        // If not found, check network cache
        // If still not found, load from disk and update both caches
    }

    public override void Load()
    {
        // Connect to network cache
    }

    public override void Unload()
    {
        // Disconnect from network cache
    }
}
```

To register your custom implementation, call `BinaryCache.Instance = new YourCustomImplementation()` before using Dependencies functionality.

Sources: [BinaryCache.cs:38-54](), [App.xaml.cs:78-79]()

## Custom DLL Resolution Strategies

Dependencies resolves DLL dependencies through a series of strategies implemented in the `FindPe` class. You can extend this by adding new resolution strategies.

### DLL Resolution Flow

```mermaid
flowchart TD
    subgraph "Custom Resolution Strategies"
        CustomStrategy1["Custom Strategy 1"]
        CustomStrategy2["Custom Strategy 2"]
    end
    
    subgraph "Built-in Resolution Strategies"
        ApiSet["ApiSet Resolution"]
        SxS["SxS Manifest"]
        KnownDLL["Known DLLs"]
        AppDir["Application Directory"]
        SysDir["System Directories"]
        WinDir["Windows Directory"]
        Path["PATH Environment"]
    end
    
    Module["Module Name"] --> CheckCustom{"Check Custom\nStrategies"}
    CheckCustom -->|Yes| CustomStrategy1
    CheckCustom -->|Yes| CustomStrategy2
    
    CustomStrategy1 --> Found1{"Found?"}
    CustomStrategy2 --> Found2{"Found?"}
    
    Found1 -->|Yes| Return["Return Resolved Path"]
    Found2 -->|Yes| Return
    
    Found1 -->|No| ApiSet
    Found2 -->|No| ApiSet
    
    ApiSet --> FoundApiSet{"Found?"}
    FoundApiSet -->|Yes| Return
    FoundApiSet -->|No| SxS
    
    SxS --> FoundSxS{"Found?"}
    FoundSxS -->|Yes| Return
    FoundSxS -->|No| KnownDLL
    
    KnownDLL --> FoundKnownDLL{"Found?"}
    FoundKnownDLL -->|Yes| Return
    FoundKnownDLL -->|No| AppDir
    
    AppDir --> FoundAppDir{"Found?"}
    FoundAppDir -->|Yes| Return
    FoundAppDir -->|No| SysDir
    
    SysDir --> FoundSysDir{"Found?"}
    FoundSysDir -->|Yes| Return
    FoundSysDir -->|No| WinDir
    
    WinDir --> FoundWinDir{"Found?"}
    FoundWinDir -->|Yes| Return
    FoundWinDir -->|No| Path
    
    Path --> FoundPath{"Found?"}
    FoundPath -->|Yes| Return
    FoundPath -->|No| NotFound["Mark as Not Found"]
    
    NotFound --> Return
```

Sources: [BinaryCache.cs:74-124](), [DependencyWindow.xaml.cs:610-673]()

To add a custom resolution strategy:

1. Extend the `ModuleSearchStrategy` enum with your custom strategy
2. Modify the `FindPe.FindPeFromDefault` method to include your strategy
3. Implement your resolution logic

Example implementation:

```csharp
// Add to ModuleSearchStrategy enum
public enum ModuleSearchStrategy
{
    // Existing strategies...
    NOT_FOUND,
    ROOT,
    AppInit,
    KnownDlls,
    ApplicationDirectory,
    // ...
    
    // Your custom strategy
    CustomNetworkRepository
}

// Then implement your resolution logic in FindPe class
public static Tuple<ModuleSearchStrategy, string> FindCustomNetworkRepository(string moduleName)
{
    // Your custom logic to find the module in a network repository
    // Return ModuleSearchStrategy.CustomNetworkRepository and the path if found
    // Otherwise return ModuleSearchStrategy.NOT_FOUND and null
}
```

Then integrate it into the resolution chain in `FindPeFromDefault`.

Sources: [DependencyWindow.xaml.cs:610-673](), [BinaryCache.cs:94-124]()

## Extending Tree Building Behavior

The Dependencies tool allows customizing how the dependency tree is built through the `TreeBuildingBehaviour` class. You can extend this to implement custom tree building strategies.

```mermaid
classDiagram
    class TreeBuildingBehaviour {
        +enum DependencyTreeBehaviour
        +static DependencyTreeBehaviour GetGlobalBehaviour()
        +object Convert(object value, Type targetType, object parameter, CultureInfo culture)
        +object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
    }
    
    class "DependencyTreeBehaviour" {
        <<enumeration>>
        ChildOnly
        RecursiveOnlyOnDirectImports
        Recursive
        CustomBehavior
    }
    
    TreeBuildingBehaviour --> "DependencyTreeBehaviour" : uses
```

Sources: [DependencyWindow.xaml.cs:48-101]()

To add a custom tree building behavior:

1. Extend the `DependencyTreeBehaviour` enum with your custom behavior
2. Modify the `Convert` and `ConvertBack` methods in `TreeBuildingBehaviour` to handle your new enum value
3. Update the `ConstructDependencyTree` method in `DependencyWindow` to implement your custom behavior

Example:

```csharp
// Add to DependencyTreeBehaviour enum
public enum DependencyTreeBehaviour
{
    ChildOnly,
    RecursiveOnlyOnDirectImports,
    Recursive,
    CustomBehavior // Your custom behavior
}

// Update Convert method
public object Convert(object value, Type targetType, object parameter, System.Globalization.CultureInfo culture)
{
    string StrBehaviour = (string)value;

    switch (StrBehaviour)
    {
        // Existing cases...
        case "CustomBehavior":
            return DependencyTreeBehaviour.CustomBehavior;
        default:
            return DependencyTreeBehaviour.ChildOnly;
    }
}

// Update ConvertBack method similarly
```

Then implement the custom behavior in the dependency tree construction logic.

Sources: [DependencyWindow.xaml.cs:48-101](), [DependencyWindow.xaml.cs:962-1001]()

## Extending PE Analysis

Dependencies uses a native bridge (`ClrPhlib`) to analyze PE files. You can extend this by implementing additional analysis capabilities.

### PE Analysis Extension Architecture

```mermaid
classDiagram
    class PE {
        +String^ Filepath
        +Boolean LoadSuccessful
        +PeProperties^ Properties
        +bool Load()
        +void Unload()
        +bool IsWow64Dll()
        +List<PeExport^>^ GetExports()
        +List<PeImportDll^>^ GetImports()
        +String^ GetManifest()
    }
    
    class UnmanagedPE {
        +PH_MAPPED_IMAGE m_PvMappedImage
        +PH_MAPPED_IMAGE_EXPORTS m_PvExports
        +PH_MAPPED_IMAGE_IMPORTS m_PvImports
        +bool LoadPE(LPWSTR Filepath)
        +void UnloadPE()
        +bool GetPeManifest(BYTE** manifest, INT* manifestLen)
    }
    
    class "Custom PE Analyzer" {
        +AnalyzeCustomProperties()
        +ExtractSpecialData()
    }
    
    PE --> UnmanagedPE : uses
    PE <-- "Custom PE Analyzer" : extends
```

Sources: [ClrPhlib/include/ClrPhlib.h:144-205](), [ClrPhlib/src/managed/PE.cpp:9-215](), [ClrPhlib/include/UnmanagedPh.h:10-46]()

To extend PE analysis capabilities:

1. Create a class that extends the `PE` class or wraps it with additional functionality
2. Implement custom analysis methods
3. If needed, extend the `UnmanagedPE` class to add native analysis capabilities

Example:

```csharp
// Example of a class that extends PE analysis
public class EnhancedPE
{
    private PE _basePe;
    
    public EnhancedPE(PE basePe)
    {
        _basePe = basePe;
    }
    
    // Basic PE properties pass-through
    public string Filepath => _basePe.Filepath;
    public bool LoadSuccessful => _basePe.LoadSuccessful;
    
    // Extended analysis
    public List<string> AnalyzeStrings()
    {
        // Custom logic to extract strings from the PE
    }
    
    public bool HasDigitalSignature()
    {
        // Custom logic to check for digital signatures
    }
    
    // Other custom analysis methods
}
```

Sources: [ClrPhlib/src/managed/PE.cpp:9-215](), [ClrPhlib/src/unmanaged/UnmanagedPE.cpp:9-88]()

## Extending the Command Line Interface

The CLI (`Dependencies.exe`) can be extended to support additional commands and output formats.

### CLI Extension Architecture

```mermaid
classDiagram
    class Program {
        +static void Main(string[] args)
        +static void DumpKnownDlls(Action<IPrettyPrintable> Printer)
        +static void DumpApiSets(Action<IPrettyPrintable> Printer)
        +static void DumpManifest(PE Application, Action<IPrettyPrintable> Printer)
        +static void DumpExports(PE Pe, Action<IPrettyPrintable> Printer)
        +static void DumpImports(PE Pe, Action<IPrettyPrintable> Printer)
        +static void DumpDependencyChain(PE Pe, Action<IPrettyPrintable> Printer)
    }
    
    class IPrettyPrintable {
        <<interface>>
        +void PrettyPrint()
    }
    
    class "Custom Analysis Command" {
        +static void YourCustomCommand(PE Pe, Action<IPrettyPrintable> Printer)
    }
    
    class "Custom Output Format" {
        +static void YourCustomPrinter(IPrettyPrintable obj)
    }
    
    Program --> IPrettyPrintable : uses
    Program <-- "Custom Analysis Command" : extends
    Program <-- "Custom Output Format" : extends
```

Sources: [Program.cs:693-809](), [Program.cs:16-19]()

To add a custom command to the CLI:

1. Create a class that implements the `IPrettyPrintable` interface for your custom analysis
2. Add a static method to the `Program` class that performs your analysis and outputs results
3. Update the command-line argument parsing in `Main` to include your command

Example:

```csharp
// Implement IPrettyPrintable for your custom analysis
public class CustomSecurityAnalysis : IPrettyPrintable
{
    private PE _pe;
    
    public CustomSecurityAnalysis(PE pe)
    {
        _pe = pe;
    }
    
    public void PrettyPrint()
    {
        // Output your custom security analysis
        Console.WriteLine("[-] Security analysis for file: {0}", _pe.Filepath);
        // ... your analysis logic and output
    }
}

// Add a static method to Program class
public static void DumpSecurityAnalysis(PE Pe, Action<IPrettyPrintable> Printer, int recursion_depth = 0)
{
    CustomSecurityAnalysis securityAnalysis = new CustomSecurityAnalysis(Pe);
    Printer(securityAnalysis);
}

// Then update the OptionSet in Main method to include your command
opts.Add("security", "perform security analysis on <FILE>", v => command = DumpSecurityAnalysis);
```

To add a custom output format, implement a new printer method similar to `PrettyPrinter` or `JsonPrinter`.

Sources: [Program.cs:695-709](), [Program.cs:833-848]()

## Extending UI Components

The Dependencies GUI can be extended by creating custom UI components and views.

### UI Extension Architecture

```mermaid
classDiagram
    class DependencyWindow {
        +PE Pe
        +string RootFolder
        +DllTreeView TreeView
        +ModulesList ModulesView
        +ImportList ImportsView
        +ExportList ExportsView
        +ConstructDependencyTree()
        +ProcessPe()
    }
    
    class DependencyModuleList {
        +SetModules(List<DisplayModuleInfo>)
        +AddModule(DisplayModuleInfo)
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List<PeImport> Imports
        +List<PeExport> Exports
    }
    
    class "Custom Module View" {
        +CustomProperties
        +CustomMethods()
    }
    
    class "Custom Module Info" {
        +AdditionalProperties
        +CustomAnalysisMethods()
    }
    
    DependencyWindow --> DependencyModuleList : contains
    DependencyModuleList --> DisplayModuleInfo : displays
    DependencyModuleList <|-- "Custom Module View" : extends
    DisplayModuleInfo <|-- "Custom Module Info" : extends
```

Sources: [DependencyWindow.xaml.cs:513-525](), [DependencyModuleList.xaml.cs:56-123](), [DependenciesGui/Models/ModuleInfo.cs:148-494]()

To create a custom UI component:

1. Create a class that extends existing UI components like `DependencyModuleList`
2. Create a custom module info class by extending `DisplayModuleInfo`
3. Integrate your component into the main UI by updating XAML files or dynamically adding it through code

Example of a custom module info class:

```csharp
public class SecurityModuleInfo : DisplayModuleInfo
{
    public SecurityModuleInfo(string ModuleName, PE Pe, ModuleSearchStrategy Location)
        : base(ModuleName, Pe, Location)
    {
        AnalyzeSecurity();
    }
    
    // Custom properties
    public bool HasSignature { get; private set; }
    public bool HasSafeSeH { get; private set; }
    public bool HasCFG { get; private set; }
    
    private void AnalyzeSecurity()
    {
        // Analyze security properties of the PE
        HasSignature = /* check for digital signature */;
        HasSafeSeH = (_Info.DllCharacteristics & 0x0400) != 0; // IMAGE_DLLCHARACTERISTICS_NO_SEH
        HasCFG = (_Info.DllCharacteristics & 0x4000) != 0; // IMAGE_DLLCHARACTERISTICS_GUARD_CF
    }
    
    // Override display methods as needed
    public override string Status
    {
        get
        {
            if (!HasSignature)
                return base.Status + " (Unsigned)";
            return base.Status;
        }
    }
}
```

Sources: [DependenciesGui/Models/ModuleInfo.cs:148-494](), [DependenciesGui/Models/ModuleInfo.cs:107-147]()

## Best Practices for Extending Dependencies

When extending the Dependencies tool, follow these best practices:

### 1. Use the Existing Architecture

Take advantage of the existing architecture and extension points instead of creating parallel implementations. This ensures your extensions will work correctly with future updates.

### 2. Maintain Backward Compatibility

Ensure your extensions don't break existing functionality or change the behavior of core components in unexpected ways.

### 3. Follow the Single Responsibility Principle

Keep your extensions focused on a single aspect of functionality. This makes them easier to maintain and less likely to interfere with other parts of the system.

### 4. Use Dependency Injection

When possible, use dependency injection to provide custom implementations of interfaces and abstract classes, rather than modifying existing code.

### 5. Document Your Extensions

Provide clear documentation for your extensions, including:
- Purpose and functionality
- Integration points with the core system
- Configuration options
- Example usage

### 6. Handle Errors Gracefully

Ensure your extensions handle errors gracefully and don't crash the application when encountering unexpected conditions.

## Example: Complete Extension Workflow

Here's a complete example of extending Dependencies with a custom analysis capability:

```mermaid
flowchart TD
    subgraph "1. Define Extension Point"
        EP["Identify Extension Point:\nCustom Module Analysis"]
    end
    
    subgraph "2. Create Custom Classes"
        CC1["Create SecurityModuleInfo class\nextending DisplayModuleInfo"]
        CC2["Create SecurityAnalyzer class\nfor analysis logic"]
    end
    
    subgraph "3. Integrate with UI"
        UI1["Create custom UI view\nfor security properties"]
        UI2["Add menu items to access\ncustom analysis"]
    end
    
    subgraph "4. Extend CLI"
        CLI["Add command-line option\nfor security analysis"]
    end
    
    EP --> CC1
    EP --> CC2
    CC1 --> UI1
    CC2 --> UI1
    CC1 --> CLI
    CC2 --> CLI
    UI1 --> UI2
```

Sources: [DependencyWindow.xaml.cs:513-525](), [Program.cs:833-848](), [DependenciesGui/Models/ModuleInfo.cs:148-494]()

This workflow demonstrates how to add a comprehensive security analysis feature to Dependencies, including both UI and CLI components.

## Conclusion

By leveraging the extension points described in this guide, you can customize and enhance the Dependencies tool to meet your specific needs. Whether you're adding new analysis capabilities, custom DLL resolution strategies, or enhancing the user interface, the flexible architecture of Dependencies makes it straightforward to implement your extensions.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClrPhlib/AssemblyInfo.cpp](ClrPhlib/AssemblyInfo.cpp)
- [ClrPhlib/ClrPhlib.manifest](ClrPhlib/ClrPhlib.manifest)
- [Dependencies/Program.cs](Dependencies/Program.cs)
- [Dependencies/Properties/AssemblyInfo.cs](Dependencies/Properties/AssemblyInfo.cs)
- [DependenciesGui/About.xaml](DependenciesGui/About.xaml)
- [DependenciesGui/About.xaml.cs](DependenciesGui/About.xaml.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/Properties/AssemblyInfo.cs](DependenciesGui/Properties/AssemblyInfo.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)
- [DependenciesLib/Properties/AssemblyInfo.cs](DependenciesLib/Properties/AssemblyInfo.cs)
- [README.md](README.md)
- [screenshots/RamEater.PNG](screenshots/RamEater.PNG)
- [screenshots/UsageExemple.gif](screenshots/UsageExemple.gif)
- [screenshots/UserOptions.png](screenshots/UserOptions.png)

</details>



This document covers common issues, error messages, and troubleshooting steps for the Dependencies project. It focuses on runtime issues that users and developers might encounter when using the tool's CLI and GUI interfaces. For information about extending the tool's functionality, see [Extending Dependencies](#6.2).

## 1. Common Error Messages

Below are the most frequently encountered error messages in Dependencies, their causes, and potential solutions.

### 1.1 File Loading Errors

```mermaid
flowchart TD
    A["Error Occurs"] --> B{"Error Type"}
    B -->|"File not present"| C["File not found on the filesystem"]
    B -->|"PE loading failure"| D["Loading PE file failed"]
    B -->|"Invalid PE format"| E["Could not load file as a PE"]
    B -->|"Memory error"| F["Unhandled exception: Out of memory"]
    
    C --> C1["Check file path\nVerify permissions\nTry full path"]
    D --> D1["Verify file exists\nCheck file permissions\nFile may be locked"]
    E --> E1["File is not a valid PE\nVerify file is not corrupted\nCheck with alternate tools"]
    F --> F1["Reduce recursion depth\nClose other applications\nCheck 'Tree build behaviour' setting"]
```

| Error Message | Possible Causes | Solutions |
|---------------|-----------------|-----------|
| "File not present on the filesystem" | File doesn't exist, wrong path, insufficient permissions | Check if file exists, provide full path, verify read permissions |
| "Loading module X failed" | File exists but can't be accessed, locked file | Ensure file is not locked by another process, use cache option |
| "Could not load file as a PE" | File is not a valid PE, file is corrupted | Verify the file is actually a PE file, check for corruption |
| "Unhandled exception occurred while processing" | Various causes including memory issues, parsing errors | Check stack trace, reduce recursion depth, ensure sufficient memory |

Sources: [DependenciesGui/App.xaml.cs:52-68](), [Dependencies/Program.cs:873-879]()

### 1.2 Analysis Errors

```mermaid
flowchart TD
    A["Analysis Error"] --> B{"Error Type"}
    B -->|"Manifest Error"| C["Malformed PE manifest"]
    B -->|"Import Resolution"| D["Import could not be resolved"]
    B -->|"SxS Error"| E["SxS dependency not found"]
    B -->|"Recursion Error"| F["Stack overflow during analysis"]
    
    C --> C1["Manifest is invalid XML\nCheck original binary"]
    D --> D1["DLL not in search paths\nCheck custom search folders"]
    E --> E1["Assembly not found\nCheck WinSxS folder"]
    F --> F1["Reduce recursion depth\nUse 'ChildOnly' tree build mode"]
```

| Error Message | Possible Causes | Solutions |
|---------------|-----------------|-----------|
| "Malformed pe manifest" | PE contains invalid XML manifest | None (indicates a problem with the binary itself) |
| "Could not find dependency X" | DLL not found in search paths | Add custom search folders, check PATH environment variable |
| "????" in SxS dependencies | SxS assembly not found | Check if assembly is present in WinSxS folder |
| "Stack overflow" or app crash | Excessive recursion depth | Reduce recursion depth, use "ChildOnly" tree build mode |

Sources: [Dependencies/Program.cs:118-143](), [Dependencies/Program.cs:234-259]()

## 2. Common Issues and Solutions

### 2.1 Binary Cache Issues

The binary cache mechanism is used to prevent file locking by copying PE files to a cache directory before analysis.

#### Symptoms
- Files remain locked after analysis
- "File is locked by another process" errors
- Performance degradation with repeated analysis of the same files

#### Solutions

1. **Enable Binary Cache**

   The cache can be enabled in the CLI with the `-cache` option:
   ```
   Dependencies.exe -cache -chain your_binary.dll
   ```

   In the GUI, go to Options -> Properties and ensure Binary Cache is set to "Yes".

2. **Cache Location Issues**

   Binary cache is stored in `%LOCALAPPDATA%\Dependencies\BinaryCache\[platform]`. If you encounter permission issues:
   - Ensure you have write access to this location
   - Try running Dependencies as administrator

3. **Clear the Cache**

   If the cache becomes corrupted:
   - Close all instances of Dependencies
   - Delete the contents of `%LOCALAPPDATA%\Dependencies\BinaryCache\[platform]`
   - Restart Dependencies

Sources: [DependenciesLib/BinaryCache.cs:16-57](), [DependenciesGui/App.xaml.cs:78-79]()

### 2.2 High Memory Consumption

Dependencies can consume large amounts of memory, especially with recursive dependency analysis.

#### Symptoms
- Application becomes slow or unresponsive
- "Out of memory" exceptions
- Windows shows high memory usage for Dependencies process

#### Solutions

```mermaid
flowchart LR
    A["High Memory Usage"] --> B["Change Tree Build Mode"]
    B --> C["Options → Properties → Tree build behaviour"]
    C --> D1["ChildOnly (Default)"]
    C --> D2["RecursiveOnlyOnDirectImports"]
    C --> D3["Recursive"]
    
    A --> E["Limit CLI Recursion"]
    E --> F["Use -depth parameter"]
    F --> G["Dependencies.exe -depth 2 -chain file.dll"]
    
    style D1 stroke-width:2px
    style D3 stroke-dasharray: 5 5
```

1. **Adjust Tree Build Mode**
   
   The "Tree build behaviour" setting controls how deeply Dependencies analyzes dependencies:
   - **ChildOnly** (default): Only processes immediate dependencies (recommended)
   - **RecursiveOnlyOnDirectImports**: Recursively processes direct imports but not delay-loaded DLLs
   - **Recursive**: Full recursive analysis (very memory-intensive)

2. **Limit Recursion Depth**
   
   In the CLI, use the `-depth` parameter:
   ```
   Dependencies.exe -depth 2 -chain your_binary.dll
   ```

3. **Close and Restart**
   
   If memory usage builds up, close and restart the application.

Sources: [README.md:52-66](), [Dependencies/Program.cs:827](), [Dependencies/Program.cs:472-489]()

### 2.3 Dependency Resolution Issues

When Dependencies cannot locate a required DLL, it marks it as not found in the tree view.

#### Symptoms
- Red entries in the dependency tree
- "NOT_FOUND" status for some DLLs
- Missing entries in dependency paths

#### Solutions

```mermaid
flowchart TD
    A["DLL Not Found"] --> B{"Resolution Strategy"}
    
    B --> C["Check ApiSet Schema"]
    C --> C1["api-*.dll or ext-*.dll"]
    
    B --> D["Check SxS Manifest"]
    D --> D1["Look in WinSxS folder"]
    
    B --> E["Check KnownDLLs"]
    E --> E1["System Registry Key"]
    
    B --> F["Search Paths"]
    F --> F1["Application Directory"]
    F --> F2["System32/SysWOW64"]
    F --> F3["Windows Directory"]
    F --> F4["Working Directory"]
    F --> F5["PATH Environment"]
    F --> F6["Custom Search Folders"]
    
    F6 --> G["Add Custom Search Paths"]
    G --> G1["GUI: Options → Properties → Custom search paths"]
    G --> G2["CLI: Not directly supported"]
```

1. **Add Custom Search Folders**
   
   In the GUI, go to Options -> Properties -> Custom search paths to add directories that Dependencies should search.

2. **Check Working Directory**
   
   Dependencies uses the binary's directory as the working directory. Ensure dependent DLLs are in the same directory or in the system path.

3. **ApiSet Virtualization**

   Dependencies resolves ApiSet virtualized DLLs (like api-ms-win-*.dll). If these are not resolving:
   - Check that the binary is being analyzed on a compatible Windows version
   - Verify the ApiSet schema on your system with: `Dependencies.exe -apisets`

4. **SxS Manifest Issues**
   
   For SxS dependencies:
   - Check the binary's manifest with: `Dependencies.exe -manifest binary.exe`
   - Verify SxS entries with: `Dependencies.exe -sxsentries binary.exe`
   - Ensure required assemblies are present in the WinSxS folder

Sources: [DependenciesLib/BinaryCache.cs:93-124](), [Dependencies/Program.cs:227-246]()

### 2.4 GUI-Specific Issues

#### 2.4.1 UI Freezing During Analysis

**Symptoms:**
- UI becomes unresponsive when opening large binaries
- Long delay when expanding nodes in the dependency tree

**Solutions:**
- Enable the binary cache option for better performance
- Use a lower tree build behavior setting
- For very large binaries, consider using the CLI version instead

#### 2.4.2 Drag and Drop Issues

**Symptoms:**
- Unable to drag and drop files into the application
- Dropped files not loading

**Solutions:**
- Ensure you're dragging valid PE files
- Verify file permissions
- Try using "File -> Open" menu instead

Sources: [DependenciesGui/App.xaml.cs:49-70]()

## 3. Version Compatibility Issues

Dependencies has different versions and builds that may exhibit different behaviors or compatibility issues.

### 3.1 Current Version Information

The current version of Dependencies can be checked in the "About" dialog or by examining the assembly version information.

| Component | Current Version |
|-----------|----------------|
| Dependencies.exe (CLI) | 1.10.0.0 |
| DependenciesGui.exe | 1.11.1.0 |
| ClrPhlib | 1.10.* |

Sources: [Dependencies/Properties/AssemblyInfo.cs:35](), [DependenciesGui/Properties/AssemblyInfo.cs:54](), [ClrPhlib/AssemblyInfo.cpp:32]()

### 3.2 Visual C++ Redistributable Requirement

Due to limitations of /clr compilation, Dependencies requires the Visual C++ Redistributable to be installed.

**Symptoms:**
- Application crashes immediately upon launch
- Error messages about missing DLLs (msvcp140.dll, vcruntime140.dll)

**Solution:**
- Install the [Visual C++ Redistributable](https://support.microsoft.com/en-us/help/2977003/the-latest-supported-visual-c-downloads)

Sources: [README.md:8]()

### 3.3 Antivirus Issues

Some antivirus software may flag Dependencies, particularly the PEView component.

**Symptoms:**
- Application blocked by antivirus
- Missing functionality when run

**Solution:**
- Use the alternative build without PEView: Download the "without.peview.exe" version mentioned in the README
- Add Dependencies to antivirus exclusions

Sources: [README.md:6]()

## 4. Advanced Troubleshooting

### 4.1 Diagnostic Information Collection

When reporting issues, collect the following information:

1. **Version Information**
   - Get version from Help -> About or check the file properties

2. **Log Windows API Set Schema**
   ```
   Dependencies.exe -apisets > apisets.txt
   ```

3. **Log Known DLLs**
   ```
   Dependencies.exe -knowndll > knowndlls.txt
   ```

4. **Capture Problematic Binary Information**
   ```
   Dependencies.exe -manifest problem.dll > manifest.txt
   Dependencies.exe -imports problem.dll > imports.txt
   Dependencies.exe -exports problem.dll > exports.txt
   Dependencies.exe -sxsentries problem.dll > sxs.txt
   ```

### 4.2 Common Exception Patterns

```mermaid
flowchart TD
    A["Exception in Dependencies"] --> B{"Exception Type"}
    
    B -->|"SafeExecutor"| C["Wrapped Exception"]
    C --> C1["Check Console for:\n'Unhandled exception occurred\nwhile processing...'"]
    
    B -->|"RethrownException"| D["Previously Handled"]
    D --> D1["Check Inner Exception\nfor root cause"]
    
    B -->|"Other Exceptions"| E["Unexpected Error"]
    E --> E1["Report to Developers\nwith stack trace"]
    
    C1 --> F["Review Stack Trace"]
    D1 --> F
    F --> G["Determine Source Component"]
    G --> H["Apply Relevant Solution\nfrom Previous Sections"]
```

Dependencies uses a custom exception handling pattern with `SafeExecutor` and `RethrownException` to provide more context about errors. When examining error messages:

1. Look for the source file and line in stack traces
2. Check for inner exceptions that may provide more details
3. Note the operation being performed when the error occurred

Sources: [Dependencies/Program.cs:255-264](), [Dependencies/Program.cs:533-563]()

### 4.3 Debugging Binary Cache Issues

The binary cache creates a hash of each PE file and stores copies in the cache directory. If experiencing caching issues:

1. **Verify Cache Contents**
   - Check `%LOCALAPPDATA%\Dependencies\BinaryCache\[platform]` for file existence
   - Hash values should match current PEs

2. **Cache Initialization**
   - Binary cache is initialized during application startup
   - CLI requires `-cache` flag

3. **Cache Cleanup**
   - Cache is cleared using LRU (Least Recently Used) algorithm
   - Maximum size is controlled internally (200 files by default)

Sources: [DependenciesLib/BinaryCache.cs:291-488]()

## 5. Reporting Issues

If you encounter an issue that cannot be resolved using the steps in this guide:

1. Check existing issues on the GitHub repository first
2. Report new issues at https://github.com/lucasg/Dependencies/issues
3. Include:
   - Dependencies version
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Collected diagnostic information
   - Screenshots (if applicable)

Sources: [DependenciesGui/About.xaml:30-34]()