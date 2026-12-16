<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 6 Advanced Topics · fetched 2026-11-16 -->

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

