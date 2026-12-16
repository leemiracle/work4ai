<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Distribution Packaging · fetched 2026-11-16 -->

# Distribution Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj](Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj)
- [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj](Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj)
- [build/DistributionTarget.cs](build/DistributionTarget.cs)
- [build/Program.cs](build/Program.cs)

</details>



## Purpose and Scope

This document explains how the distribution packages are created and structured during the BepInEx build process. It covers the package layout, platform-specific file organization, and the automated packaging system that creates release artifacts. For information about the build system architecture that orchestrates this process, see [Build System Architecture](#6.1.1). For details on how external dependencies are downloaded and cached, see [Dependency Management](#6.1.2).

The distribution packaging system is implemented in the `MakeDistTask` and `PublishTask` classes within the Cake Frosting build script (`build/Program.cs`).

Sources: [build/Program.cs:209-363]()

## Distribution Matrix

BepInEx generates distinct distribution packages to support all combinations of runtime environments, operating systems, architectures, and framework targets. The `BuildContext.Distributions` array defines these targets [build/Program.cs:42-57]().

| Engine | Runtime | OS | Architecture | Framework | Target Name |
|--------|---------|-------|--------------|-----------|-------------|
| Unity | Mono | Windows | x86 | - | Unity.Mono-win-x86 |
| Unity | Mono | Windows | x64 | - | Unity.Mono-win-x64 |
| Unity | Mono | Linux | x86 | - | Unity.Mono-linux-x86 |
| Unity | Mono | Linux | x64 | - | Unity.Mono-linux-x64 |
| Unity | Mono | macOS | x64 | - | Unity.Mono-macos-x64 |
| Unity | IL2CPP | Windows | x86 | - | Unity.IL2CPP-win-x86 |
| Unity | IL2CPP | Windows | x64 | - | Unity.IL2CPP-win-x64 |
| Unity | IL2CPP | Linux | x64 | - | Unity.IL2CPP-linux-x64 |
| Unity | IL2CPP | macOS | x64 | - | Unity.IL2CPP-macos-x64 |
| NET | Framework | Windows | x86 | net40 | NET.Framework-win-x86-net40 |
| NET | Framework | Windows | x86 | net452 | NET.Framework-win-x86-net452 |
| NET | CoreCLR | Windows | x64 | netcoreapp3.1 | NET.CoreCLR-win-x64-netcoreapp3.1 |
| NET | CoreCLR | Windows | x64 | net6.0 | NET.CoreCLR-win-x64-net6.0 |

Sources: [build/Program.cs:42-57]()

### Distribution Target Definition

The `DistributionTarget` struct encapsulates the properties of each distribution initialized within `BuildContext` [build/Program.cs:42-57](), [build/DistributionTarget.cs:3-57]().

```mermaid
graph TB
    BuildContext["BuildContext"] --> Distributions["Distributions<br/>array"]
    Distributions --> DistTarget["DistributionTarget struct<br/>(build/DistributionTarget.cs:3)"]
    DistTarget --> DistributionIdentifier["DistributionIdentifier<br/>e.g., 'Unity.Mono', 'NET.Framework'"]
    DistTarget --> RuntimeIdentifier["RuntimeIdentifier<br/>e.g., 'win-x86', 'linux-x64'"]
    DistTarget --> FrameworkTarget["FrameworkTarget<br/>(optional)<br/>e.g., 'net40', 'net6.0'"]
    
    DistributionIdentifier --> Engine["Engine<br/>'Unity' or 'NET'"]
    DistributionIdentifier --> Runtime["Runtime<br/>'Mono', 'IL2CPP',<br/>'Framework', 'CoreCLR'"]
    RuntimeIdentifier --> Os["Os<br/>'win', 'linux', 'macos'"]
    RuntimeIdentifier --> Arch["Arch<br/>'x86', 'x64'"]
    
    DistTarget --> Computed["Computed Properties"]
    Computed --> DllExtension["DllExtension<br/>ClearOsName / DllExtension"]
    Computed --> DllPrefix["DllPrefix"]
    Computed --> Target["Target<br/>Full package name"]
```

Sources: [build/Program.cs:42-57](), [build/DistributionTarget.cs:3-57]()

## Package Directory Structure

Each distribution package follows a standardized directory structure, with platform-specific variations:

### Base Structure (All Distributions)

```
<Target>/
├── BepInEx/
│   ├── core/           # Core BepInEx assemblies
│   ├── plugins/        # User plugin directory (empty)
│   └── patchers/       # Patcher plugin directory (empty)
└── changelog.txt       # Auto-generated changelog
```

### Unity Mono Distribution Structure

```
Unity.Mono-<os>-<arch>/
├── libdoorstop.so/dylib OR doorstop_*.dll   # Doorstop native library
├── .doorstop_version                        # Doorstop version marker
├── doorstop_config.ini OR run_bepinex.sh    # Platform-specific launcher
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Unity.Mono.Preloader.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.Unity.Common.dll
│   │   ├── 0Harmony.dll
│   │   ├── MonoMod.*.dll
│   │   └── [other dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### Unity IL2CPP Distribution Structure

```
Unity.IL2CPP-<os>-<arch>/
├── libdoorstop.so/dylib OR doorstop_*.dll
├── .doorstop_version
├── doorstop_config.ini OR run_bepinex.sh
├── dotnet/                                   # Bundled .NET 6.0 runtime
│   ├── coreclr.dll/so/dylib
│   ├── System.*.dll
│   └── [CoreCLR libraries]
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Unity.IL2CPP.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.Unity.Common.dll
│   │   ├── libdobby.so/dylib OR dobby.dll  # Native hooking library
│   │   ├── Il2CppInterop.*.dll
│   │   ├── Cpp2IL.Core.dll
│   │   └── [other dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### .NET Framework Distribution Structure

```
NET.Framework-win-x86-<framework>/
├── BepInEx.NET.Framework.Launcher.exe       # Entry point executable
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.NET.Framework.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.NET.Common.dll
│   │   └── [dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### .NET CoreCLR Distribution Structure

```
NET.CoreCLR-win-x64-<framework>/
├── BepInEx.NET.CoreCLR.dll                  # Entry point library
├── BepInEx.NET.CoreCLR.runtimeconfig.json
├── BepInEx.NET.CoreCLR.deps.json
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.NET.Common.dll
│   │   └── [dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

Sources: [build/Program.cs:238-296]()

## Distribution Creation Pipeline

The distribution packaging process consists of several stages orchestrated by Cake Frosting build tasks:

```mermaid
graph LR
    CompileTask["CompileTask<br/>(build/Program.cs:131)"]
    DownloadDependenciesTask["DownloadDependenciesTask<br/>(build/Program.cs:158)"]
    MakeDistTask["MakeDistTask<br/>(build/Program.cs:209)"]
    PublishTask["PublishTask<br/>(build/Program.cs:319)"]
    
    CompileTask --> MakeDistTask
    DownloadDependenciesTask --> MakeDistTask
    MakeDistTask --> PublishTask
```

Sources: [build/Program.cs:130-363]()

### MakeDistTask Implementation

The `MakeDistTask` orchestrates the creation of all distribution packages [build/Program.cs:209-298](). The task executes the following steps for each distribution:

#### Step 1: Directory Initialization

```mermaid
graph TB
    MakeDistTask["MakeDistTask.Run<br/>(build/Program.cs:209)"] --> CreateDist["Create DistributionDirectory<br/>(ctx.DistributionDirectory)"]
    CreateDist --> CleanDist["Clean existing content<br/>(ctx.CleanDirectory)"]
    CleanDist --> GenChangelog["Generate changelog from Git<br/>(ctx.GitLogTip, ctx.GitLog)"]
    
    GenChangelog --> LoopStart["For each DistributionTarget in ctx.Distributions"]
    LoopStart --> CreateTarget["Create target directory<br/>(ctx.CreateDirectory)"]
    CreateTarget --> CreateBepInEx["Create BepInEx/ structure<br/>(ctx.CreateDirectory)"]
    CreateBepInEx --> CreateCore["Create BepInEx/core/<br/>(ctx.CreateDirectory)"]
    CreateCore --> CreatePlugins["Create BepInEx/plugins/<br/>(ctx.CreateDirectory)"]
    CreatePlugins --> CreatePatchers["Create BepInEx/patchers/<br/>(ctx.CreateDirectory)"]
    CreatePatchers --> WriteChangelog["Write changelog.txt<br/>(ctx.FileWriteText)"]
```

The changelog is generated by querying Git for commits since the last tag:
- Commit count: `git rev-list --count <lastTag>..HEAD`
- Commit log: `git log --no-merges --pretty="format:* (%h) [%an] %s" <lastTag>..HEAD`

Sources: [build/Program.cs:216-243]()

#### Step 2: Core Assembly Copying

```mermaid
graph TB
    FindSource["Locate source directory<br/>(ctx.OutputDirectory.Combine(dist.DistributionIdentifier))"]
    CheckFramework{"Framework<br/>target?<br/>(dist.FrameworkTarget != null)"}
    AppendFramework["Append framework subdirectory<br/>(sourceDir.Combine(dist.FrameworkTarget))"]
    CopyCore["Copy all files to BepInEx/core/<br/>(ctx.CopyFiles)"]
    
    FindSource --> CheckFramework
    CheckFramework -->|Yes| AppendFramework
    CheckFramework -->|No| CopyCore
    AppendFramework --> CopyCore
```

The source directory structure:
- `bin/Unity.Mono/` → Unity Mono assemblies
- `bin/Unity.IL2CPP/` → Unity IL2CPP assemblies
- `bin/NET.Framework/net40/` → .NET Framework 4.0 assemblies
- `bin/NET.Framework/net452/` → .NET Framework 4.5.2 assemblies
- `bin/NET.CoreCLR/netcoreapp3.1/` → .NET Core 3.1 assemblies
- `bin/NET.CoreCLR/net6.0/` → .NET 6.0 assemblies

Sources: [build/Program.cs:247-252]()

#### Step 3: Platform-Specific File Handling

The distribution packaging diverges based on the engine type (Unity vs .NET) and runtime (Mono vs IL2CPP, Framework vs CoreCLR):

```mermaid
graph TB
    CheckEngine{"Engine<br/>type?<br/>(dist.Engine)"}
    
    UnityBlock["Unity Distribution"]
    NETBlock[".NET Distribution"]
    
    CheckEngine -->|Unity| UnityBlock
    CheckEngine -->|.NET| NETBlock
    
    UnityBlock --> CopyDoorstop["Copy Doorstop files<br/>from cache/doorstop/<br/>(ctx.CopyFile, ctx.CopyFiles)"]
    CopyDoorstop --> CopyDoorstopLib["Copy libdoorstop.*<br/>to target root"]
    CopyDoorstopLib --> CopyVersion["Copy .doorstop_version<br/>(ctx.FileWriteText)"]
    CopyVersion --> CheckOS{"OS?<br/>(dist.Os)"}
    
    CheckOS -->|Windows| CopyIni["Copy doorstop_config_*.ini<br/>as doorstop_config.ini<br/>(ctx.CopyFile)"]
    CheckOS -->|Linux/macOS| CopyScript["Copy run_bepinex_*.sh<br/>as run_bepinex.sh<br/>(ctx.CopyFile)"]
    
    CopyIni --> CheckRuntime{"Runtime?<br/>(dist.Runtime)"}
    CopyScript --> CheckRuntime
    
    CheckRuntime -->|IL2CPP| CopyDobby["Copy Dobby<br/>native library<br/>(ctx.CopyFile)"]
    CheckRuntime -->|Mono| Done1["Done"]
    CopyDobby --> CopyDotnet["Copy dotnet runtime<br/>to target/dotnet/<br/>(ctx.CopyDirectory)"]
    CopyDotnet --> Done1
    
    NETBlock --> CheckNETRuntime{"Runtime?<br/>(dist.Runtime)"}
    CheckNETRuntime -->|Framework| DelConfig["Delete Launcher.exe.config<br/>(ctx.DeleteFile)"]
    CheckNETRuntime -->|CoreCLR| MoveCoreFiles["Move CoreCLR files<br/>to target root<br/>(ctx.MoveFile)"]
    DelConfig --> MoveLauncher["Move Launcher.exe<br/>to target root<br/>(ctx.MoveFile)"]
    MoveLauncher --> Done2["Done"]
    MoveCoreFiles --> Done2
```

Sources: [build/Program.cs:254-296]()

##### Unity Platform Handling

For Unity distributions, Doorstop files are copied from the dependency cache:

**Doorstop Library Location:**
- Source: `cache/doorstop/doorstop_<os>/<arch>/libdoorstop.*`
- Destination: `<target>/libdoorstop.so` or `doorstop_<version>.dll`

**Doorstop Configuration:**
- Windows Mono: `Runtimes/Unity/Doorstop/doorstop_config_mono.ini`
- Windows IL2CPP: `Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini`
- Linux/macOS Mono: `Runtimes/Unity/Doorstop/run_bepinex_mono.sh`
- Linux/macOS IL2CPP: `Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh`

Key configuration differences:
- **Mono**: `target_assembly = BepInEx\core\BepInEx.Unity.Mono.Preloader.dll`
- **Mono**: `dll_search_path_override = BepInEx\core`
- **IL2CPP**: `target_assembly = BepInEx\core\BepInEx.Unity.IL2CPP.dll`
- **IL2CPP**: `coreclr_path = dotnet\coreclr.dll` (or `dotnet/libcoreclr` on Unix)
- **IL2CPP**: `corlib_dir = dotnet`

Sources: [build/Program.cs:256-280]()

##### Unity IL2CPP Additional Files

IL2CPP distributions require two additional components:

1. **Dobby Native Hooking Library:**
   - Source: `cache/dobby/dobby_<os>/<libdobby_<arch>.*>`
   - Destination: `BepInEx/core/<lib>dobby.<ext>`
   - Provides ARM/ARM64 native function hooking

2. **.NET 6.0 Runtime:**
   - Source: `cache/dotnet/<runtime_identifier>/`
   - Destination: `<target>/dotnet/`
   - Complete CoreCLR runtime

Sources: [build/Program.cs:274-280]()

##### .NET Platform Handling

**.NET Framework distributions** move the launcher executable to the package root and delete the unused config file:
- `BepInEx.NET.Framework.Launcher.exe` → root directory
- Delete `BepInEx.NET.Framework.Launcher.exe.config`

**.NET CoreCLR distributions** move the entry point and runtime configuration files to the root, as defined in projects like `BepInEx.NET.CoreCLR.csproj`:
- `BepInEx.NET.CoreCLR.dll` [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17]()
- `BepInEx.NET.CoreCLR.runtimeconfig.json`
- `BepInEx.NET.CoreCLR.deps.json`

Sources: [build/Program.cs:282-295](), [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17]()

## Package Finalization

### PublishTask Implementation

The `PublishTask` performs final packaging and metadata generation [build/Program.cs:319-363]().

#### Zip Archive Creation

Each distribution directory is compressed into a versioned ZIP file:

**Naming Convention:**
```
BepInEx-<Target>-<Version>.zip
```

**Examples:**
- `BepInEx-Unity.Mono-win-x86-6.0.0-pre.1+abcd123.zip`
- `BepInEx-Unity.IL2CPP-linux-x64-6.0.0-be.42+abcd123.zip`
- `BepInEx-NET.Framework-win-x86-net452-6.0.0.zip`

**Version Format:**
- **Release**: `<VersionPrefix>` (e.g., `6.0.0`)
- **Development**: `<VersionPrefix>-dev+<CommitSha>` (e.g., `6.0.0-dev+abcd123`)
- **BleedingEdge**: `<VersionPrefix>-be.<BuildId>+<CommitSha>` (e.g., `6.0.0-be.42+abcd123`)

Sources: [build/Program.cs:101-106](), [build/Program.cs:328-335]()

#### Build Metadata Generation

The task generates an `info.json` file containing build metadata and artifact information:

```json
{
  "id": "42",
  "date": "2024-01-15T10:30:00.000Z",
  "changelog": "<ul><li>(<code>abcd123</code>) [Author] Commit message</li>...</ul>",
  "hash": "abcd123456789...",
  "short_hash": "abcd123",
  "artifacts": [
    {
      "file": "BepInEx-Unity.Mono-win-x86-6.0.0-be.42+abcd123.zip",
      "description": "BepInEx Unity (Mono) for Windows (x86) games"
    }
  ]
}
```

Sources: [build/Program.cs:338-362]()

## Distribution Output Structure

After the `PublishTask` completes, the `bin/dist/` directory contains all generated `.zip` packages and metadata files [build/Program.cs:209-363]().

Sources: [build/Program.cs:209-363]()

---

