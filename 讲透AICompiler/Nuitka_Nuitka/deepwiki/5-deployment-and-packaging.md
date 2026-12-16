<!-- source: DeepWiki mcp.deepwiki.com · repo Nuitka/Nuitka · page 5 Deployment and Packaging · fetched 2026-11-17 -->

# Deployment and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/OutputDirectories.py](nuitka/OutputDirectories.py)
- [nuitka/PostProcessing.py](nuitka/PostProcessing.py)
- [nuitka/PythonFlavors.py](nuitka/PythonFlavors.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/IncludedDataFiles.py](nuitka/freezer/IncludedDataFiles.py)
- [nuitka/freezer/IncludedEntryPoints.py](nuitka/freezer/IncludedEntryPoints.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/freezer/Standalone.py](nuitka/freezer/Standalone.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/tools/scanning/DisplayPackageDLLs.py](nuitka/tools/scanning/DisplayPackageDLLs.py)
- [nuitka/tools/scanning/DisplayPackageData.py](nuitka/tools/scanning/DisplayPackageData.py)
- [nuitka/tree/ReformulationMultidist.py](nuitka/tree/ReformulationMultidist.py)
- [nuitka/utils/Execution.py](nuitka/utils/Execution.py)
- [nuitka/utils/FileOperations.py](nuitka/utils/FileOperations.py)
- [nuitka/utils/Images.py](nuitka/utils/Images.py)
- [nuitka/utils/MacOSApp.py](nuitka/utils/MacOSApp.py)
- [nuitka/utils/SharedLibraries.py](nuitka/utils/SharedLibraries.py)
- [nuitka/utils/Signing.py](nuitka/utils/Signing.py)
- [nuitka/utils/StaticLibraries.py](nuitka/utils/StaticLibraries.py)
- [nuitka/utils/Utils.py](nuitka/utils/Utils.py)
- [nuitka/utils/WindowsResources.py](nuitka/utils/WindowsResources.py)

</details>



This section covers Nuitka's deployment and packaging systems that transform compiled Python applications into distributable formats. The material focuses on the two primary deployment modes: standalone applications that bundle all dependencies, and onefile executables that package everything into a single binary. For information about the core compilation pipeline that precedes deployment, see [Core Compilation Pipeline](#2). For details about the runtime implementation that executes the packaged applications, see [Runtime Implementation](#6).

## Deployment Architecture Overview

Nuitka's deployment system operates through a multi-stage process that detects dependencies, copies required files, and packages the final distribution:

```mermaid
flowchart TB
    subgraph "Input Sources"
        MainExe["Main Executable<br/>getResultFullpath()"]
        SourceDir["Source Directory<br/>getSourceDirectoryPath()"]
        DataFiles["Data Files<br/>IncludedDataFiles"]
    end
    
    subgraph "Dependency Detection"
        DLLDetect["DLL Detection<br/>detectUsedDLLs()"]
        BinaryAnalysis["Binary Analysis<br/>_detectBinaryDLLs()"]
        PlatformTools["Platform Tools<br/>ldd, depends.exe, otool"]
    end
    
    subgraph "File Processing"
        DLLCopy["DLL Copying<br/>copyDllsUsed()"]
        DataCopy["Data File Copy<br/>addIncludedDataFile()"]
        PermFix["Permission Fixing<br/>addFileExecutablePermission()"]
    end
    
    subgraph "Distribution Creation"
        StandaloneDir["Standalone Directory<br/>getStandaloneDirectoryPath()"]
        OnefileBootstrap["Onefile Bootstrap<br/>OnefileBootstrap.c"]
        AppBundle["macOS App Bundle<br/>shallCreateAppBundle()"]
    end
    
    subgraph "Post-Processing"
        ResourceAdd["Resource Addition<br/>executePostProcessingResources()"]
        CodeSign["Code Signing<br/>signDistributionMacOS()"]
        ScriptGen["Script Generation<br/>createScriptFileForExecution()"]
    end
    
    MainExe --> DLLDetect
    SourceDir --> DataCopy
    DataFiles --> DataCopy
    
    DLLDetect --> BinaryAnalysis
    BinaryAnalysis --> PlatformTools
    BinaryAnalysis --> DLLCopy
    
    DLLCopy --> StandaloneDir
    DataCopy --> StandaloneDir
    DataCopy --> OnefileBootstrap
    
    StandaloneDir --> ResourceAdd
    OnefileBootstrap --> ResourceAdd
    StandaloneDir --> AppBundle
    
    ResourceAdd --> CodeSign
    ResourceAdd --> ScriptGen
    
    PermFix --> StandaloneDir
    PermFix --> OnefileBootstrap
```

Sources: [nuitka/freezer/Standalone.py:182-510](), [nuitka/OutputDirectories.py:93-123](), [nuitka/PostProcessing.py:313-377]()

## Core Components

### Output Directory Management

The `OutputDirectories` module manages the various paths and directories used during packaging:

| Function | Purpose | Output Location |
|----------|---------|-----------------|
| `getSourceDirectoryPath()` | Build directory for compilation artifacts | `{output}.build/` or `{output}.onefile-build/` |
| `getStandaloneDirectoryPath()` | Standalone distribution folder | `{output}.dist/` or `{output}.app/Contents/MacOS/` |
| `getResultFullpath()` | Final executable path | Platform-specific with appropriate extensions |

The system automatically handles platform-specific naming conventions and creates appropriate directory structures for different deployment modes.

Sources: [nuitka/OutputDirectories.py:61-82](), [nuitka/OutputDirectories.py:93-123](), [nuitka/OutputDirectories.py:144-183]()

### Dependency Detection System

Nuitka's dependency detection operates through platform-specific analysis tools to identify required shared libraries:

```mermaid
flowchart LR
    subgraph "Binary Analysis Entry Point"
        DetectDLLs["_detectBinaryDLLs()"]
    end
    
    subgraph "Platform Detection"
        PlatformCheck{"Platform Check"}
    end
    
    subgraph "Linux/POSIX Tools"
        LDD["ldd command"]
        PosixParser["detectBinaryPathDLLsPosix()"]
    end
    
    subgraph "Windows Tools"
        DependsExe["depends.exe"]
        Win32Parser["detectBinaryPathDLLsWin32()"]
    end
    
    subgraph "macOS Tools"
        OTool["otool command"]
        MacOSParser["detectBinaryPathDLLsMacOS()"]
    end
    
    subgraph "Dependency Filtering"
        PluginFilter["Plugins.removeDllDependencies()"]
        PythonPathFilter["_reduceToPythonPath()"]
        EntryPointGen["makeDllEntryPoint()"]
    end
    
    DetectDLLs --> PlatformCheck
    PlatformCheck -->|"Linux/BSD/AIX"| LDD
    PlatformCheck -->|"Windows"| DependsExe  
    PlatformCheck -->|"macOS"| OTool
    
    LDD --> PosixParser
    DependsExe --> Win32Parser
    OTool --> MacOSParser
    
    PosixParser --> PluginFilter
    Win32Parser --> PluginFilter
    MacOSParser --> PluginFilter
    
    PluginFilter --> PythonPathFilter
    PythonPathFilter --> EntryPointGen
```

The system uses different tools based on the target platform: `ldd` for Linux/POSIX systems, `depends.exe` for Windows, and `otool` for macOS. Each tool's output is parsed to extract dependency information.

Sources: [nuitka/freezer/Standalone.py:124-180](), [nuitka/freezer/DllDependenciesPosix.py](), [nuitka/freezer/DllDependenciesWin32.py](), [nuitka/freezer/DllDependenciesMacOS.py]()

### File Inclusion and Packaging

The data file inclusion system manages non-executable resources that need to be bundled with the application:

```mermaid
flowchart TB
    subgraph "Data Sources"
        UserFiles["User Data Files<br/>getShallIncludeDataFiles()"]
        PackageData["Package Data<br/>getShallIncludePackageData()"]
        PluginFiles["Plugin Data<br/>Plugins.considerDataFiles()"]
    end
    
    subgraph "Processing Pipeline"
        IncludedDataFile["IncludedDataFile<br/>makeIncludedDataFile()"]
        TagSystem["Tag System<br/>getDataFileTags()"]
        FilterSystem["Filter System<br/>getShallNotIncludeDataFilePatterns()"]
    end
    
    subgraph "Output Processing"
        CopyDecision{"needsCopy()"}
        EmbedDecision{"embed-* tags"}
        ExternalDecision{"external tag"}
    end
    
    subgraph "Final Destinations"
        DistCopy["Distribution Copy"]
        EmbeddedData["Embedded in Binary"]
        ExternalFiles["External Files"]
    end
    
    UserFiles --> IncludedDataFile
    PackageData --> IncludedDataFile  
    PluginFiles --> IncludedDataFile
    
    IncludedDataFile --> TagSystem
    TagSystem --> FilterSystem
    FilterSystem --> CopyDecision
    
    CopyDecision -->|"copy tag"| DistCopy
    CopyDecision --> EmbedDecision
    CopyDecision --> ExternalDecision
    
    EmbedDecision -->|"embed-*"| EmbeddedData
    ExternalDecision -->|"external"| ExternalFiles
```

The `IncludedDataFile` class represents each file with metadata including source path, destination path, reason for inclusion, and processing tags that control how the file is handled.

Sources: [nuitka/freezer/IncludedDataFiles.py:90-155](), [nuitka/freezer/IncludedDataFiles.py:305-348](), [nuitka/freezer/IncludedDataFiles.py:517-526]()

## Platform-Specific Deployment Features

### Windows Resource Management

Windows binaries require special handling for resources like icons, manifests, and version information:

```mermaid
flowchart LR
    subgraph "Resource Types"
        Icons["Icons<br/>RT_ICON, RT_GROUP_ICON"]
        Manifests["Manifests<br/>RT_MANIFEST"]
        VersionInfo["Version Info<br/>RT_VERSION"]
        CustomData["Custom Data<br/>RT_RCDATA"]
    end
    
    subgraph "Processing Functions"  
        IconProc["_addWindowsIconFromIcons()"]
        ManifestProc["executePostProcessingResources()"]
        VersionProc["addVersionInfoResource()"]
        ResourceAPI["addResourceToFile()"]
    end
    
    subgraph "Win32 APIs"
        BeginUpdate["BeginUpdateResource()"]
        UpdateResource["UpdateResource()"] 
        EndUpdate["EndUpdateResource()"]
    end
    
    Icons --> IconProc
    Manifests --> ManifestProc
    VersionInfo --> VersionProc
    CustomData --> ResourceAPI
    
    IconProc --> BeginUpdate
    ManifestProc --> BeginUpdate
    VersionProc --> BeginUpdate
    ResourceAPI --> BeginUpdate
    
    BeginUpdate --> UpdateResource
    UpdateResource --> EndUpdate
```

The system handles UAC manifests, version information, and icon resources through direct Win32 API calls rather than external tools.

Sources: [nuitka/PostProcessing.py:103-213](), [nuitka/utils/WindowsResources.py:252-266](), [nuitka/utils/WindowsResources.py:314-372]()

### macOS App Bundle Creation

For macOS deployments, Nuitka can create proper application bundles with the required directory structure and metadata:

| Component | Location | Purpose |
|-----------|----------|---------|
| Executable | `Contents/MacOS/` | Main application binary |
| Info.plist | `Contents/` | Bundle metadata and configuration |
| Resources | `Contents/Resources/` | Application resources and assets |
| Frameworks | `Contents/Frameworks/` | Bundled frameworks and libraries |

The system automatically handles code signing requirements and manages library dependencies through `install_name_tool` modifications.

Sources: [nuitka/OutputDirectories.py:119-121](), [nuitka/freezer/Standalone.py:243-315](), [nuitka/utils/SharedLibraries.py:562-607]()

### Shared Library Management

Cross-platform shared library handling involves platform-specific tools and techniques:

```mermaid
flowchart TB
    subgraph "Library Operations"
        RPATHGet["getSharedLibraryRPATHs()"]
        RPATHSet["setSharedLibraryRPATH()"] 
        LibCopy["copyDllFile()"]
        ArchThin["makeMacOSThinBinary()"]
    end
    
    subgraph "Platform Tools"
        PatchElf["patchelf<br/>(Linux)"]
        InstallNameTool["install_name_tool<br/>(macOS)"] 
        WindowsDLL["Win32 APIs<br/>(Windows)"]
    end
    
    subgraph "Library Analysis"
        ElfAnalysis["readelf -d<br/>(Linux)"]
        OtoolAnalysis["otool -l<br/>(macOS)"]
        DumpAnalysis["dump -H<br/>(AIX)"]
    end
    
    RPATHGet --> ElfAnalysis
    RPATHGet --> OtoolAnalysis  
    RPATHGet --> DumpAnalysis
    
    RPATHSet --> PatchElf
    RPATHSet --> InstallNameTool
    
    LibCopy --> ArchThin
    LibCopy --> RPATHSet
    
    ArchThin --> InstallNameTool
```

The system ensures that shared libraries can find their dependencies at runtime by setting appropriate RPATH values and library search paths.

Sources: [nuitka/utils/SharedLibraries.py:434-447](), [nuitka/utils/SharedLibraries.py:540-560](), [nuitka/utils/SharedLibraries.py:783-844]()

## Deployment Mode Selection

The packaging system supports multiple deployment strategies based on user requirements:

| Mode | Description | Use Case | Key Functions |
|------|-------------|----------|---------------|
| **Standalone** | Directory with all dependencies | Development, debugging | `getStandaloneDirectoryPath()` |
| **Onefile** | Single executable file | Distribution, portability | `getResultFullpath(onefile=True)` |
| **Module** | Importable extension module | Library integration | `shallMakeModule()` |
| **Accelerated** | Enhanced Python execution | Performance optimization | `isAcceleratedMode()` |

Each mode involves different post-processing steps and file organization strategies to meet specific deployment requirements.

Sources: [nuitka/Options.py](), [nuitka/OutputDirectories.py:125-183](), [nuitka/PostProcessing.py:457-570]()

---

