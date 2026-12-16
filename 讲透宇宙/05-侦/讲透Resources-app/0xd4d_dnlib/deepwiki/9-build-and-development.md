<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 9 Build and Development · fetched 2026-11-16 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [build.ps1](build.ps1)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



This page provides guidance for developers who want to build dnlib from source, understand its project configuration, or contribute to the project. It covers the project structure, build requirements, build scripts, and the CI/CD pipeline.

**Note**: This documentation is for developers working on dnlib itself. For information about using dnlib as a library in your applications, see [Getting Started](#2).

---

## Overview

dnlib is a single-project solution with the following key components:

- **`src/dnlib.csproj`**: Main library project
- **`Examples/Examples.csproj`**: Example applications demonstrating dnlib usage
- **`build.ps1`**: PowerShell build script that handles platform-specific build requirements
- **`.github/workflows/build.yml`**: GitHub Actions CI/CD configuration

The build system supports multiple target frameworks and handles special considerations for .NET Framework 3.5, which cannot be built using the `dotnet` CLI.

**Sources**: [src/dnlib.csproj:1-71](), [build.ps1:1-37](), [.github/workflows/build.yml:1-79]()

---

## Project Structure

### Target Frameworks

dnlib targets four different frameworks to maximize compatibility:

| Framework | Description | Availability |
|-----------|-------------|--------------|
| `net35` | .NET Framework 3.5 | Windows only, requires MSBuild |
| `net45` | .NET Framework 4.5 | Windows, Linux (with Mono) |
| `net6.0` | .NET 6.0 | Cross-platform |
| `netstandard2.0` | .NET Standard 2.0 | Maximum compatibility |

The `net35` target framework presents a special challenge: it cannot be built using `dotnet build` due to MSBuild limitations ([src/dnlib.csproj:9-10]()). This is handled automatically by the build script.

**Sources**: [src/dnlib.csproj:8-12]()

### Conditional Compilation

The project uses conditional compilation symbols for feature flags:

- **`THREAD_SAFE`**: Enabled by default unless `DnlibThreadSafe` is set to `false`. This adds thread-safety mechanisms throughout the library, resulting in a thread-safe build variant ([src/dnlib.csproj:7]()).
- **Custom symbols**: Additional symbols can be provided via `MoreDefineConstants` property ([src/dnlib.csproj:6]()).

The assembly name remains `dnlib` but the `AssemblyTitle` is modified to indicate thread-safety: `dnlib (thread safe)` ([src/dnlib.csproj:18]()).

**Sources**: [src/dnlib.csproj:6-7,18]()

### Dependencies

dnlib has minimal external dependencies:

```mermaid
graph TB
    dnlib["dnlib.csproj"]
    
    subgraph "Build-Time Dependencies"
        RefAsm["Microsoft.NETFramework.ReferenceAssemblies<br/>v1.0.3<br/>PrivateAssets"]
        SourceLink["Microsoft.SourceLink.GitHub<br/>v1.1.1<br/>PrivateAssets"]
    end
    
    subgraph "Runtime Dependencies (netstandard2.0 only)"
        ReflectionEmit["System.Reflection.Emit<br/>v4.7.0"]
        ReflectionEmitLW["System.Reflection.Emit.Lightweight<br/>v4.7.0"]
    end
    
    dnlib --> RefAsm
    dnlib --> SourceLink
    dnlib --> ReflectionEmit
    dnlib --> ReflectionEmitLW
```

**Diagram: dnlib Dependency Graph**

- **`Microsoft.NETFramework.ReferenceAssemblies`**: Provides reference assemblies for building against older .NET Framework versions on non-Windows platforms ([src/dnlib.csproj:62]()).
- **`Microsoft.SourceLink.GitHub`**: Enables Source Link support for debugging into dnlib source code from NuGet packages ([src/dnlib.csproj:63]()).
- **`System.Reflection.Emit` packages**: Required only for `netstandard2.0` target to provide reflection emit functionality ([src/dnlib.csproj:66-69]()).

All dependencies use `PrivateAssets="All"` to avoid propagating them to consuming projects.

**Sources**: [src/dnlib.csproj:61-69]()

### Assembly Signing and NuGet Configuration

dnlib assemblies are strong-named signed using `dnlib.snk` ([src/dnlib.csproj:45-46]()):

```xml
<AssemblyOriginatorKeyFile>..\dnlib.snk</AssemblyOriginatorKeyFile>
<SignAssembly>true</SignAssembly>
```

The NuGet package configuration includes:

- **Package ID**: `dnlib` ([src/dnlib.csproj:20]())
- **Version**: `4.5.0` ([src/dnlib.csproj:22]())
- **License**: MIT ([src/dnlib.csproj:26]())
- **Symbol Package**: `.snupkg` format with embedded source for debugging ([src/dnlib.csproj:35]())
- **Deterministic Build**: Enabled for reproducible builds ([src/dnlib.csproj:36]())

The package includes both `LICENSE.txt` and `README.md` files ([src/dnlib.csproj:57-58]()).

**Sources**: [src/dnlib.csproj:20-46,57-58]()

### Project Structure Diagram

```mermaid
graph TB
    Solution["dnlib Solution"]
    
    subgraph "Main Project"
        DnlibProj["src/dnlib.csproj<br/>Multi-target library"]
        DnlibCommon["DnlibCommon.props<br/>(optional shared settings)"]
        SnkFile["dnlib.snk<br/>(strong name key)"]
        
        DnlibProj -.imports.-> DnlibCommon
        DnlibProj -.uses.-> SnkFile
    end
    
    subgraph "Build Outputs"
        Net35["bin/Release/net35/dnlib.dll"]
        Net45["bin/Release/net45/dnlib.dll"]
        Net60["bin/Release/net6.0/dnlib.dll"]
        NetStd20["bin/Release/netstandard2.0/dnlib.dll"]
        Nupkg["bin/Release/dnlib.4.5.0.nupkg"]
        Snupkg["bin/Release/dnlib.4.5.0.snupkg"]
        
        DnlibProj --> Net35
        DnlibProj --> Net45
        DnlibProj --> Net60
        DnlibProj --> NetStd20
        DnlibProj --> Nupkg
        DnlibProj --> Snupkg
    end
    
    subgraph "Examples"
        ExamplesProj["Examples/Examples.csproj<br/>net6.0, net45"]
        ExamplesProj -.references.-> DnlibProj
    end
    
    Solution --> DnlibProj
    Solution --> ExamplesProj
```

**Diagram: dnlib Project Structure**

**Sources**: [src/dnlib.csproj:1-71](), [Examples/Examples.csproj:1-18]()

---

## Building from Source

### Prerequisites

To build dnlib, you need one of the following:

**Option A: MSBuild (Windows) - Full Support**
- Visual Studio 2019 or later, OR
- MSBuild 16.0 or later with .NET SDK
- Supports all target frameworks including `net35`

**Option B: .NET CLI (Cross-platform) - Limited Support**
- .NET SDK 6.0.100 or later
- Does NOT support `net35` target framework

The CI/CD pipeline uses .NET SDK version `6.0.100` ([.github/workflows/build.yml:22]()).

**Sources**: [build.ps1:13-16](), [.github/workflows/build.yml:22]()

### Build Script (build.ps1)

The `build.ps1` script automatically selects the appropriate build tool based on the platform:

```mermaid
flowchart TD
    Start["build.ps1 invoked"]
    
    CheckNoMsbuild{"NoMsbuild<br/>parameter?"}
    Start --> CheckNoMsbuild
    
    CheckWindows{"Running on<br/>Windows?"}
    CheckNoMsbuild -->|No| CheckWindows
    
    SetMsbuildTrue["useMsbuild = true"]
    SetMsbuildFalse["useMsbuild = false"]
    
    CheckWindows -->|Yes| SetMsbuildTrue
    CheckWindows -->|No| SetMsbuildFalse
    CheckNoMsbuild -->|Yes| SetMsbuildFalse
    
    CheckUseMsbuild{"useMsbuild<br/>== true?"}
    SetMsbuildTrue --> CheckUseMsbuild
    SetMsbuildFalse --> CheckUseMsbuild
    
    DisableNet35["Set NoTargetFrameworkNet35='true'"]
    EnableNet35["Set NoTargetFrameworkNet35=''"]
    
    CheckUseMsbuild -->|No| DisableNet35
    CheckUseMsbuild -->|Yes| EnableNet35
    
    MsbuildPath["MSBuild Build Path:<br/>1. msbuild -restore -t:Build<br/>2. msbuild -t:Pack"]
    DotnetPath["dotnet CLI Build Path:<br/>1. dotnet build<br/>2. dotnet pack"]
    
    EnableNet35 --> MsbuildPath
    DisableNet35 --> DotnetPath
    
    Success["Build Complete"]
    MsbuildPath --> Success
    DotnetPath --> Success
```

**Diagram: build.ps1 Execution Flow**

The script logic ([build.ps1:11-34]()):

1. **Determine build tool**: Uses MSBuild on Windows unless `-NoMsbuild` is specified ([build.ps1:13-16]())
2. **Configure net35**: Sets `NoTargetFrameworkNet35='true'` when using dotnet CLI ([build.ps1:18-21]())
3. **Build**: Runs `msbuild` or `dotnet build` with `Release` configuration ([build.ps1:24-31]())
4. **Pack**: Creates NuGet package using `msbuild -t:Pack` or `dotnet pack` ([build.ps1:26-33]())

**Sources**: [build.ps1:1-37]()

### Building Manually

**Using MSBuild (Windows)**:
```powershell
# Build all target frameworks including net35
msbuild -restore -t:Build -p:Configuration=Release

# Create NuGet package
msbuild -t:Pack -p:Configuration=Release src/dnlib.csproj
```

**Using .NET CLI (Cross-platform)**:
```powershell
# Build (excludes net35)
dotnet build -c Release

# Create NuGet package
dotnet pack -c Release src/dnlib.csproj
```

To explicitly exclude `net35` when using MSBuild:
```powershell
$env:NoTargetFrameworkNet35 = 'true'
msbuild -restore -t:Build -p:Configuration=Release
```

**Sources**: [build.ps1:24-33](), [src/dnlib.csproj:11-12]()

### Build Outputs

After a successful build, the following artifacts are generated:

- **Assemblies**: `src/bin/Release/{framework}/dnlib.dll`
- **NuGet Package**: `src/bin/Release/dnlib.{version}.nupkg`
- **Symbol Package**: `src/bin/Release/dnlib.{version}.snupkg`
- **XML Documentation**: `src/bin/Release/{framework}/dnlib.xml`

The symbol package (`.snupkg`) includes embedded source for debugging support ([src/dnlib.csproj:32-35]()).

**Sources**: [src/dnlib.csproj:31-35]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The CI/CD pipeline is defined in `.github/workflows/build.yml` and triggers on:

- **Push to master**: When code changes are pushed to the master branch
- **Pull requests**: When PRs target the master branch
- **Releases**: When a new release is published

The workflow excludes markdown files from triggering builds ([.github/workflows/build.yml:8,15]()).

**Sources**: [.github/workflows/build.yml:2-19]()

### Build Matrix

```mermaid
graph TB
    Trigger["Trigger: Push/PR/Release"]
    
    subgraph "Parallel Jobs"
        WindowsJob["build-windows<br/>runs-on: windows-latest"]
        UbuntuJob["build-ubuntu<br/>runs-on: ubuntu-latest"]
    end
    
    subgraph "Windows Build Steps"
        Win1["1. Checkout code"]
        Win2["2. Setup .NET SDK 6.0.100"]
        Win3["3. Find MSBuild using vswhere.exe"]
        Win4["4. Run build.ps1 (uses MSBuild)"]
        Win5["5. Copy *.nupkg to nuget_files/"]
        Win6["6. Upload artifact 'nupkg'"]
        Win7["7. Publish to nuget.org (if release)"]
        
        Win1 --> Win2 --> Win3 --> Win4 --> Win5 --> Win6 --> Win7
    end
    
    subgraph "Ubuntu Build Steps"
        Ubuntu1["1. Checkout code"]
        Ubuntu2["2. Setup .NET SDK 6.0.100"]
        Ubuntu3["3. Run build.ps1 (uses dotnet CLI)"]
        
        Ubuntu1 --> Ubuntu2 --> Ubuntu3
    end
    
    Trigger --> WindowsJob
    Trigger --> UbuntuJob
    
    WindowsJob --> Win1
    UbuntuJob --> Ubuntu1
```

**Diagram: GitHub Actions Build Pipeline**

The pipeline runs two parallel jobs:

#### build-windows Job

This is the primary build that produces NuGet packages ([.github/workflows/build.yml:25-62]()):

1. **Checkout**: Uses `actions/checkout@v3` ([.github/workflows/build.yml:30]())
2. **Setup .NET**: Installs .NET SDK 6.0.100 ([.github/workflows/build.yml:32-34]())
3. **Find MSBuild**: Uses `vswhere.exe` to locate MSBuild path and adds it to PATH ([.github/workflows/build.yml:36-41]())
4. **Build**: Executes `build.ps1` which uses MSBuild to build all target frameworks ([.github/workflows/build.yml:41]())
5. **Prepare Artifacts**: Copies `.nupkg` and `.snupkg` files to `nuget_files/` directory ([.github/workflows/build.yml:43-48]())
6. **Upload Artifacts**: Uploads NuGet packages as workflow artifacts (only on master or tags) ([.github/workflows/build.yml:50-55]())
7. **Publish to NuGet**: Publishes packages to nuget.org (only on release tags) ([.github/workflows/build.yml:57-62]())

#### build-ubuntu Job

This job verifies cross-platform compatibility ([.github/workflows/build.yml:65-78]()):

1. **Checkout**: Uses `actions/checkout@v3` ([.github/workflows/build.yml:70]())
2. **Setup .NET**: Installs .NET SDK 6.0.100 ([.github/workflows/build.yml:72-74]())
3. **Build**: Executes `build.ps1` which automatically uses dotnet CLI (excludes net35) ([.github/workflows/build.yml:76-78]())

This job does not produce artifacts but ensures the library builds correctly on Linux.

**Sources**: [.github/workflows/build.yml:25-78]()

### NuGet Publishing Process

The NuGet publishing step ([.github/workflows/build.yml:57-62]()) only executes when:

- A git tag starting with `refs/tags/` is pushed (typically version tags like `v4.5.0`)
- The condition `startsWith(github.ref, 'refs/tags/')` is true ([.github/workflows/build.yml:58]())

The process:

1. Downloads `nuget.exe` from the official distribution ([.github/workflows/build.yml:61]())
2. Pushes all `.nupkg` files from `src/bin/Release/` to nuget.org ([.github/workflows/build.yml:62]())
3. Uses the `NUGET_APIKEY` secret for authentication ([.github/workflows/build.yml:62]())

**Sources**: [.github/workflows/build.yml:57-62]()

### Deterministic Builds

dnlib supports deterministic builds for reproducible artifacts ([src/dnlib.csproj:36,52-54]()):

- **`Deterministic=true`**: Enables deterministic compilation ([src/dnlib.csproj:36]())
- **`ContinuousIntegrationBuild=true`**: Set automatically when `GITHUB_ACTIONS=true` ([src/dnlib.csproj:52-54]())
- **SourceLink**: Embeds git commit information and source links ([src/dnlib.csproj:32-33]())

This ensures that the same source code produces byte-identical outputs, which is important for security and verification.

**Sources**: [src/dnlib.csproj:32-36,52-54]()

---

## Development Environment Setup

### Recommended Setup

For dnlib development, the recommended setup is:

1. **Visual Studio 2019 or later** on Windows for full framework support
2. **Visual Studio Code** with C# extension for cross-platform development (limited to net45, net6.0, netstandard2.0)
3. **.NET SDK 6.0.100 or later** installed

### Running Examples

The `Examples` project demonstrates dnlib usage ([Examples/Examples.csproj:1-18]()):

```powershell
# Build examples
dotnet build Examples/Examples.csproj

# Run examples (net6.0)
dotnet run --project Examples/Examples.csproj --framework net6.0
```

The Examples project references dnlib via project reference ([Examples/Examples.csproj:11]()).

**Sources**: [Examples/Examples.csproj:1-18]()

### Testing Thread-Safe Build

To build the thread-safe variant locally:

```powershell
# Thread-safe is enabled by default
msbuild -p:Configuration=Release

# Or explicitly disable it
msbuild -p:Configuration=Release -p:DnlibThreadSafe=false
```

The `THREAD_SAFE` symbol is added automatically unless disabled ([src/dnlib.csproj:7]()).

**Sources**: [src/dnlib.csproj:7,18]()

---

## Summary

The dnlib build system is designed for flexibility across platforms while maintaining support for legacy frameworks:

- **Multi-target**: Supports net35, net45, net6.0, and netstandard2.0
- **Platform-aware**: Automatically selects MSBuild (Windows) or dotnet CLI (cross-platform)
- **CI/CD**: Automated builds on Windows and Ubuntu with NuGet publishing
- **Deterministic**: Reproducible builds with SourceLink support
- **Thread-safe variant**: Conditional compilation for thread-safe builds

For contribution guidelines and code structure, see the individual subsystem documentation in sections 3-8.

**Sources**: [src/dnlib.csproj:1-71](), [build.ps1:1-37](), [.github/workflows/build.yml:1-79]()

---

