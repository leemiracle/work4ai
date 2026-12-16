<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 1 Dependencies: A Modern Dependency Walker · fetched 2026-11-16 -->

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

