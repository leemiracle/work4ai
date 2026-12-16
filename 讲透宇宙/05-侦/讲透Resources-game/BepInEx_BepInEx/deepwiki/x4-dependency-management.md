<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Dependency Management · fetched 2026-11-16 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/DependencyCache.cs](build/DependencyCache.cs)
- [build/DownloadTasks.cs](build/DownloadTasks.cs)
- [build/Program.cs](build/Program.cs)

</details>



## Purpose and Scope

This document explains how the BepInEx build system manages external dependencies that are bundled with BepInEx distributions. These dependencies include native libraries (`UnityDoorstop`, `Dobby`) and the `.NET Runtime` required for IL2CPP support. The dependency management system ensures these external components are downloaded, cached, and included in distribution packages without requiring manual intervention or committing large binary files to the repository.

For information about how runtime dependencies are resolved during plugin loading, see [Dependency Resolution](#3.2.2). For information about how the complete distribution packages are assembled, see [Distribution Packaging](#6.1.3).

Sources: [build/Program.cs:36-114]()

## Overview

The BepInEx build system downloads three categories of external dependencies managed by `BuildContext` and `DownloadDependenciesTask`:

| Dependency | Purpose | Target Platforms | Version Constant |
|------------|---------|------------------|------------------|
| UnityDoorstop | Native code injection for Unity games | Unity Mono, Unity IL2CPP | `BuildContext.DoorstopVersion` |
| Dobby | Native hooking library for ARM/ARM64 | Unity IL2CPP | `BuildContext.DobbyVersion` |
| .NET Runtime (CoreCLR) | Managed runtime for IL2CPP | Unity IL2CPP | `BuildContext.DotnetRuntimeVersion` |

These dependencies are platform-specific, with separate binaries for Windows, Linux, and macOS across different architectures.

Sources: [build/Program.cs:36-58]()

## Dependency Version Management

### Version Constants

All dependency versions are defined as constants in the `BuildContext` class (`build/Program.cs`), ensuring consistency across the build pipeline and enabling easy version updates.

```csharp
public const string DoorstopVersion = "4.6.0";
public const string DotnetRuntimeVersion = "6.0.7";
public const string DobbyVersion = "1.0.5";
```

These constants are used throughout the build system to construct download URLs via `BuildContext.DoorstopZipUrl()` and `BuildContext.DobbyZipUrl()`, and validate cached dependencies via `DependencyCache`.

Sources: [build/Program.cs:36-39](), [build/Program.cs:109-113]()

### Download URL Generation

Each dependency has an associated method or constant in `BuildContext` that generates the appropriate download URL based on the required architecture:

- **Doorstop URLs**: Platform-specific releases from `NeighTools/UnityDoorstop` repository (`BuildContext.DoorstopZipUrl`)
- **Dobby URLs**: Platform-specific releases from `BepInEx/Dobby` fork (`BuildContext.DobbyZipUrl`)
- **.NET Runtime URL**: Single bundled CoreCLR release (`BuildContext.DotnetRuntimeZipUrl`)

Sources: [build/Program.cs:40-42](), [build/Program.cs:109-113]()

## Dependency Download Pipeline

### Cache Directory Structure

The build system uses a dedicated cache directory (`CacheDirectory`, pointing to `bin/.dep_cache/`) managed by `DependencyCache` to store downloaded dependencies and avoid redundant network traffic.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BuildContext["BuildContext<br/>(build/Program.cs)"]
        CacheDirectory["CacheDirectory<br/>(bin/.dep_cache/)"]
        CacheJson["cache.json<br/>(DependencyCache)"]
        DoorstopDir["doorstop/<br/>(UnityDoorstop binaries)"]
        DobbyDir["dobby/<br/>(Dobby binaries)"]
        DotnetDir["dotnet/<br/>(CoreCLR runtime)"]
    end

    BuildContext -->|Defines paths| CacheDirectory
    CacheDirectory --> CacheJson
    CacheDirectory --> DoorstopDir
    CacheDirectory --> DobbyDir
    CacheDirectory --> DotnetDir
    
    DoorstopDir --> WinDoorstop["doorstop_win/"]
    DoorstopDir --> LinuxDoorstop["doorstop_linux/"]
    DoorstopDir --> MacosDoorstop["doorstop_macos/"]
    
    DobbyDir --> WinDobby["dobby_win/"]
    DobbyDir --> LinuxDobby["dobby_linux/"]
    DobbyDir --> MacosDobby["dobby_macos/"]

    subgraph "Natural Language Space"
        OutputDir["Output Directory (bin/)"]
    end

    OutputDir --> CacheDirectory
```
*Figure 1: Code-to-Directory mapping for dependency caching in `BuildContext`.*

Sources: [build/Program.cs:64-67](), [build/Program.cs:164-166]()

### DownloadDependenciesTask and Caching Flow

The `DownloadDependenciesTask` class orchestrates the download and caching of all external dependencies. It interacts closely with `DependencyCache` (`build/DependencyCache.cs`) and `DownloadTasks` (`build/DownloadTasks.cs`).

```mermaid
sequenceDiagram
    participant BuildContext as BuildContext
    participant Task as DownloadDependenciesTask
    participant Cache as DependencyCache
    participant HttpClient as DownloadTasks.DownloadFile
    participant Unzip as DownloadTasks.UnzipFile
    
    BuildContext->>Task: Run(BuildContext ctx)
    Task->>Cache: new DependencyCache(ctx, cacheFile)
    Task->>Cache: Refresh("NeighTools/UnityDoorstop", DoorstopVersion, action)
    Cache->>Cache: TryGetValue(name, out curKey)
    alt Version mismatch or missing
        Cache->>Task: execute Action process()
        Task->>HttpClient: DownloadZipFiles(DoorstopVersion, versions)
        HttpClient-->>Unzip: Stream zip content
        Unzip-->>Task: Extract to doorstopDir
        Cache->>Cache: cache[name] = key
    end
    Task->>Cache: Save()
```
*Figure 2: Sequence of operations in `DownloadDependenciesTask` and `DependencyCache`.*

Sources: [build/Program.cs:158-181](), [build/DependencyCache.cs:7-22](), [build/DownloadTasks.cs:26-40]()

### Download and Extraction Logic

The extraction and network communication are handled as asynchronous tasks inside `DownloadTasks`:
1. `DownloadTasks.DownloadFiles()` and `DownloadTasks.DownloadZipFiles()` invoke `DownloadFile` using `HttpClient` with progress bars provided by `Spectre.Console` [build/DownloadTasks.cs:14-39]().
2. `DownloadTasks.UnzipFile()` opens the archive using `ZipFile.OpenRead` and extracts entries while preserving path structures [build/DownloadTasks.cs:61-88]().
3. `DependencyCache.Refresh()` verifies whether the cached key matches the target version string before triggering downloads [build/DependencyCache.cs:14-19]().

Sources: [build/DependencyCache.cs:7-22](), [build/DownloadTasks.cs:1-89]()

## Dependency Usage in Distributions

### Integration into Build Pipeline

The build system integrates dependencies into final distributions via tasks like `MakeDistTask`, which declares dependencies on `DownloadDependenciesTask` to guarantee that all assets reside in `CacheDirectory` prior to packaging.

```mermaid
graph TD
    subgraph "Classes & Tasks in build/Program.cs"
        CleanTask["CleanTask"]
        CompileTask["CompileTask"]
        DownloadDependenciesTask["DownloadDependenciesTask"]
        MakeDistTask["MakeDistTask"]
    end

    CleanTask --> CompileTask
    CompileTask --> MakeDistTask
    DownloadDependenciesTask -->|Provides binary cache| MakeDistTask
```
*Figure 3: Task dependencies involving `DownloadDependenciesTask`.*

Sources: [build/Program.cs:116-128](), [build/Program.cs:131-156](), [build/Program.cs:158-181]()

## Runtime Configuration

Downloaded binaries are bundled with configuration files specifying entry points, search paths, and coreCLR initialization properties:
- **Mono Configuration**: Configures `target_assembly` to point to `BepInEx\core\BepInEx.Unity.Mono.Preloader.dll` and sets `dll_search_path_override`.
- **IL2CPP Configuration**: Configures `target_assembly` to point to `BepInEx\core\BepInEx.Unity.IL2CPP.dll`, alongside `coreclr_path` and `corlib_dir`.

Sources: [build/Program.cs:167-203]()

## Platform-Specific Considerations

The build system populates distinct assets per platform architecture:
- **Windows**: Downloads x86 and x64 distributions for Unity Mono and .NET Framework; x64 for IL2CPP and CoreCLR.
- **Linux / macOS**: Supports x64/ARM configurations via specific RID mappings defined in `BuildContext.Distributions`.

Sources: [build/Program.cs:43-58]()

---

