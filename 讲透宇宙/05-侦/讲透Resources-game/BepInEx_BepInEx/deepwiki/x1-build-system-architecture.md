<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Build System Architecture · fetched 2026-11-16 -->

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/GitTasks.cs](build/GitTasks.cs)
- [build/Program.cs](build/Program.cs)

</details>



This document details the structure and organization of BepInEx's build system, which uses Cake Frosting (C#-based build automation). The build system orchestrates compilation, dependency downloads, distribution packaging, and publishing across multiple platforms and runtime targets.

For information about how external dependencies are managed, see [Dependency Management](#6.1.2). For details on distribution package creation, see [Distribution Packaging](#6.1.3). For the overall CI/CD workflows, see [CI/CD Pipeline](#6.2).

Sources: [build/Program.cs:23-25](), [build/Program.cs:93-100]()

## Overview

BepInEx uses **Cake Frosting**, a .NET-based build automation system that allows build scripts to be written in C# rather than traditional scripting languages. The build system is contained in a self-executing project and can be invoked through platform-specific wrapper scripts.

The build system supports three build types defined in `BuildContext.ProjectBuildType`:
- **Release**: Stable versioned builds without version suffixes
- **Development**: Local development builds with `-dev` suffix
- **BleedingEdge**: Automated CI builds with `-be.{BuildId}` suffix

Sources: [build/Program.cs:23-34](), [build/Program.cs:93-100]()

## Entry Point Architecture

The build system uses a two-tier entry mechanism: platform-specific shell scripts invoke a .NET Core project that contains the actual Cake build logic (`build/Program.cs`).

```mermaid
flowchart LR
    subgraph "Platform Entry Points"
        BuildSh["build.sh"]
        BuildPs1["build.ps1"]
    end
    
    subgraph "Cake Frosting Project"
        ProgramCs["build/Program.cs"]
    end
    
    subgraph "Cake Framework"
        CakeHost["CakeHost"]
        FrostingContext["FrostingContext"]
    end
    
    BuildSh -->|"dotnet run --project"| ProgramCs
    BuildPs1 -->|"dotnet run --project"| ProgramCs
    ProgramCs -->|"new CakeHost()"| CakeHost
    CakeHost -->|"UseContext<BuildContext>()"| FrostingContext
    CakeHost -->|"Run(args)"| TaskExecution["Task Execution"]
```

Sources: [build/Program.cs:23-25]()

### Shell Scripts

The entry points are minimal wrappers that invoke the build project with `dotnet run`:

- `build.sh`: `dotnet run --project ./build/Build.csproj -- "$@"`
- `build.ps1`: `dotnet run --project build/Build.csproj -- $args`

These scripts forward all command-line arguments to the Cake build system, allowing users to specify tasks and parameters.

Sources: [build/Program.cs:23-25]()

### Cake Host Initialization

The `build/Program.cs` file serves as the entry point for the Cake application [build/Program.cs:23-25](). It creates a `CakeHost` that uses `BuildContext` and runs with the provided arguments:

```csharp
return new CakeHost()
       .UseContext<BuildContext>()
       .Run(args);
```

Sources: [build/Program.cs:23-25]()

## BuildContext Class

The `BuildContext` class extends `FrostingContext` and serves as the central configuration store for the entire build process [BuildContext] [build/Program.cs:27-114](). It contains version information, build configuration, directory paths, and distribution target definitions.

### Key Properties and Fields

| Property/Field | Type | Purpose | Code Reference |
|---|---|---|---|
| `BuildType` | `ProjectBuildType` enum | Controls build variant (Release/Development/BleedingEdge) | [build/Program.cs:73]() |
| `BuildId` | `int` | Numeric identifier for BleedingEdge builds | [build/Program.cs:74]() |
| `LastBuildCommit` | `string` | Previous commit hash for changelog generation | [build/Program.cs:75]() |
| `NugetApiKey` | `string` | Authentication key for NuGet publishing | [build/Program.cs:76]() |
| `NugetSource` | `string` | NuGet feed URL | [build/Program.cs:77]() |
| `RootDirectory` | `DirectoryPath` | Repository root directory | [build/Program.cs:64]() |
| `OutputDirectory` | `DirectoryPath` | Build output directory (`bin`) | [build/Program.cs:65]() |
| `CacheDirectory` | `DirectoryPath` | Dependency cache directory (`bin/.dep_cache`) | [build/Program.cs:66]() |
| `DistributionDirectory` | `DirectoryPath` | Final distributions directory (`bin/dist`) | [build/Program.cs:67]() |
| `VersionPrefix` | `string` | Base version from Directory.Build.props | [build/Program.cs:70]() |
| `CurrentCommit` | `GitCommit` | Current Git commit information | [build/Program.cs:71]() |
| `Distributions` | `DistributionTarget[]` | Array of target platform configurations | [build/Program.cs:43-58]() |

Sources: [build/Program.cs:27-92]()

### Version Suffix Generation

The `VersionSuffix` property generates the appropriate version suffix based on build type [build/Program.cs:94-100]():

```csharp
ProjectBuildType.Release      => ""
ProjectBuildType.Development  => "dev"
ProjectBuildType.BleedingEdge => $"be.{BuildId}"
```

The final `BuildPackageVersion` combines the prefix with the suffix and commit hash for non-release builds [build/Program.cs:102-107]().

Sources: [build/Program.cs:94-107]()

### Distribution Target Definitions

The `Distributions` array defines all distribution configurations covering platform and runtime combinations [build/Program.cs:43-58]():

```csharp
new("Unity.Mono", "win-x86"),
new("Unity.Mono", "win-x64"),
new("Unity.Mono", "linux-x86"),
new("Unity.Mono", "linux-x64"),
new("Unity.Mono", "macos-x64"),
new("Unity.IL2CPP", "win-x86"),
new("Unity.IL2CPP", "win-x64"),
new("Unity.IL2CPP", "linux-x64"),
new("Unity.IL2CPP", "macos-x64"),
new("NET.Framework", "win-x86", "net40"),
new("NET.Framework", "win-x86", "net452"),
new("NET.CoreCLR", "win-x64", "netcoreapp3.1"),
new("NET.CoreCLR", "win-x64", "net6.0")
```

Sources: [build/Program.cs:43-58]()

### External Dependency Versions

The `BuildContext` also defines version constants for external dependencies [build/Program.cs:36-38]():

| Constant | Version | Purpose | Code Reference |
|---|---|---|---|
| `DoorstopVersion` | 4.6.0 | UnityDoorstop native injector | [build/Program.cs:36]() |
| `DotnetRuntimeVersion` | 6.0.7 | .NET CoreCLR runtime for IL2CPP | [build/Program.cs:37]() |
| `DobbyVersion` | 1.0.5 | Native hooking library for IL2CPP | [build/Program.cs:38]() |

Sources: [build/Program.cs:36-38]()

## Task Dependency Graph

The build system is organized as a directed acyclic graph (DAG) of tasks with explicit dependencies declared using the `[IsDependentOn]` attribute (e.g., `CompileTask` depends on `CleanTask`) [build/Program.cs:116-133]().

```mermaid
flowchart TD
    CleanTask["CleanTask"]
    CompileTask["CompileTask"]
    DownloadDependenciesTask["DownloadDependenciesTask"]
    
    CompileTask -->|"IsDependentOn"| CleanTask
```

Sources: [build/Program.cs:116-156]()

### Task Execution Order

When a task is invoked, Cake automatically resolves and executes its dependencies in topological order. For example, running `Compile` executes `Clean` first [build/Program.cs:131-133]().

Sources: [build/Program.cs:116-156]()

## Build Tasks

### CleanTask

**Class**: `CleanTask` [build/Program.cs:117]()  
**Task Name**: `Clean` [build/Program.cs:116]()  
**Dependencies**: None [build/Program.cs:117]()

Removes previous build artifacts while preserving the dependency cache [build/Program.cs:119-128]():

1. Creates and cleans the output directory (`bin`) [build/Program.cs:121-122]()
2. Excludes `.dep_cache` subdirectory from cleaning [build/Program.cs:123]()
3. Recursively cleans all `bin` and `obj` directories in BepInEx projects [build/Program.cs:126-127]()

```csharp
ctx.CleanDirectory(ctx.OutputDirectory,
                   f => !f.Path.FullPath.Contains(".dep_cache"));
```

Sources: [build/Program.cs:116-129]()

### CompileTask

**Class**: `CompileTask` [build/Program.cs:133]()  
**Task Name**: `Compile` [build/Program.cs:131]()  
**Dependencies**: `CleanTask` [build/Program.cs:132]()

Compiles the entire BepInEx solution using `dotnet build` [build/Program.cs:135-155]():

1. Configures build settings for Release configuration [build/Program.cs:137-140]()
2. For non-Release builds, adds MSBuild properties (`VersionSuffix`, `SourceRevisionId`, `RepositoryBranch`) [build/Program.cs:141-152]()
3. Executes `DotNetBuild` on the root directory [build/Program.cs:154]()

Sources: [build/Program.cs:131-156]()

### DownloadDependenciesTask

**Class**: `DownloadDependenciesTask` [build/Program.cs:159]()  
**Task Name**: `DownloadDependencies` [build/Program.cs:158]()  
**Dependencies**: None [build/Program.cs:159]()

Downloads and caches external dependencies [build/Program.cs:159-182](). This task is independent of compilation and can run in parallel. See [Dependency Management](#6.1.2) for detailed information about the dependency caching mechanism.

Sources: [build/Program.cs:158-182]()

## Build Configuration Parameters

The build system accepts several command-line arguments that modify its behavior [BuildContext] [build/Program.cs:61-78]():

| Argument | Type | Default | Purpose |
|---|---|---|---|
| `--build-type` | `ProjectBuildType` | `Development` | Sets build variant |
| `--build-id` | `int` | `-1` | Build number for BleedingEdge versions |
| `--last-build-commit` | `string` | `""` | Previous commit for changelog generation |
| `--nuget-api-key` | `string` | `""` | API key for NuGet publishing |
| `--nuget-source` | `string` | `https://nuget.bepinex.dev/v3/index.json` | Target NuGet feed |

Sources: [build/Program.cs:61-78]()

## Build System Integration

```mermaid
flowchart TB
    subgraph "Local Development"
        DevCmd["build.sh / build.ps1"]
    end
    
    subgraph "Cake Build System"
        BuildCsproj2["Build.csproj"]
        BuildContext["BuildContext"]
        CleanTask["CleanTask"]
        CompileTask["CompileTask"]
    end
    
    subgraph "Outputs"
        BinDir["bin/"]
    end
    
    DevCmd -->|"dotnet run"| BuildCsproj2
    BuildCsproj2 --> BuildContext
    BuildContext --> CleanTask
    CleanTask --> CompileTask
    CompileTask --> BinDir
```

The build system integrates with both local development workflows and CI/CD automation through shell entry points invoking `Build.csproj` and `BuildContext` [build/Program.cs:23-78]().

Sources: [build/Program.cs:23-78](), [build/GitTasks.cs:4-12]()

---

