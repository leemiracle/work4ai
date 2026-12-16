<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 3 Core Components · fetched 2026-11-16 -->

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

