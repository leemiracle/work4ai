<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 8 Building and Contributing · fetched 2026-11-16 -->

# Building and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Directory.Build.props](Directory.Build.props)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



This page describes how to build SteamKit2 from source and how to contribute to its development. It covers the development environment setup, build process, testing, and contribution workflow. For information about using SteamKit2 in your project, see [Overview](#1).

## Prerequisites

### Required Software

To build and develop SteamKit2, you need:

- [.NET 10.0 SDK](https://dot.net/) or higher (specified in `global.json`)
- Git
- Visual Studio 2022 or another compatible IDE (optional, but recommended)

For NetHook2 development (Windows only):
- Visual Studio 2022 with C++ development workload
- vcpkg package manager (configured automatically via `SetupDependencies.ps1`)

Sources: [readme.md:37-41](), [global.json:1-7](), [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [.github/workflows/steamkit2-build.yaml:125-152]()

### Development Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/SteamRE/SteamKit.git
   git submodule update --init --recursive
   ```

2. Open the solution in Visual Studio or use the dotnet CLI to build.

## Building SteamKit

SteamKit2 uses the .NET SDK tooling for building and packaging. The project structure follows standard .NET conventions.

```mermaid
graph TD
    subgraph "Build Process"
        Clone["Clone Repository"] --> Build["Build SteamKit2"]
        Build --> Test["Run Tests"]
        Test --> Package["Create NuGet Package"]
    end
```

### Building the Core Library

To build the SteamKit2 core library:

```bash
dotnet build --configuration Release SteamKit2/SteamKit2/SteamKit2.csproj
```

This will compile the library targeting both `.net8.0` and `.net10.0` (multi-targeted) and produce the binary outputs in the `bin` directory. The build also generates XML documentation files for API documentation.

Sources: [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [SteamKit2/SteamKit2/SteamKit2.csproj:21](), [.github/workflows/steamkit2-build.yaml:33-34]()

### Building the Tools

SteamKit includes several supporting tools:

- **SteamLanguageParser**: Generates code from Steam protocol definitions (`.steamd`)
- **ProtobufGen**: Generates C# code from protobuf definitions (`.proto`)
- **ProtobufDumper**: Extracts protobuf definitions from the Steam client
- **NetHookAnalyzer2**: Analyzes network traffic captured from the Steam client

To build these tools:

```bash
dotnet build Resources/SteamLanguageParser/SteamLanguageParser.csproj
dotnet build Resources/ProtobufGen/ProtobufGen.sln
dotnet build Resources/ProtobufDumper/ProtobufDumper.sln
dotnet build Resources/NetHookAnalyzer2/NetHookAnalyzer2.sln
```

Sources: [.github/workflows/steamkit2-build.yaml:36-43](), [.github/workflows/steamkit2-build.yaml:104-105]()

### Building NetHook2

**NetHook2 Build Architecture**

NetHook2 is a native C++ DLL that hooks into the Steam client to capture network traffic. It supports both 32-bit and 64-bit builds.

```mermaid
graph TB
    subgraph "Build Environment"
        VS["Visual Studio 2022"]
        MSBuild["MSBuild"]
        VCPKG["vcpkg<br/>Package Manager"]
    end
    
    subgraph "Dependencies Setup"
        SetupScript["SetupDependencies.ps1"]
        VCPKGCache["vcpkg-cache/<br/>Cached binaries"]
        VCPKGJson["vcpkg.json<br/>Dependency manifest"]
    end
    
    subgraph "Build Process"
        NH2Sln["NetHook2.sln"]
        Win32Build["Platform: Win32<br/>Configuration: Debug/Release"]
        x64Build["Platform: x64<br/>Configuration: Debug/Release"]
    end
    
    subgraph "Output Artifacts"
        Win32DLL["Win32/Release/NetHook2.dll"]
        x64DLL["x64/Release/NetHook2.dll"]
    end
    
    VS --> MSBuild
    VCPKG --> VCPKGCache
    VCPKGJson --> SetupScript
    SetupScript --> VCPKG
    
    MSBuild --> NH2Sln
    NH2Sln --> Win32Build --> Win32DLL
    NH2Sln --> x64Build --> x64DLL
```

**Build Steps**

1. Configure vcpkg dependencies:
   ```powershell
   pwsh -File Resources/NetHook2/SetupDependencies.ps1
   ```

2. Build for specific platform:
   ```bash
   msbuild /p:Configuration=Release /p:Platform=Win32 Resources/NetHook2/NetHook2.sln
   msbuild /p:Configuration=Release /p:Platform=x64 Resources/NetHook2/NetHook2.sln
   ```

The CI pipeline caches vcpkg binaries to improve build performance, keyed by platform and `vcpkg.json` hash.

Sources: [.github/workflows/steamkit2-build.yaml:116-160](), [.github/workflows/steamkit2-build.yaml:127-143](), [.github/workflows/steamkit2-build.yaml:148-152]()

### Running Tests

**Test Project Structure**

SteamKit2 uses `xunit.v3` for testing. The test project is configured as:

```
TargetFramework: net10.0
OutputType: Exe
IsTestProject: true
```

**Running Tests Locally**

To run the tests:

```bash
dotnet test SteamKit2/Tests/Tests.csproj
```

**Generating Test Coverage**

For test coverage reporting with `coverlet.msbuild`:

```bash
dotnet test SteamKit2/Tests/Tests.csproj \
  /p:CollectCoverage=true \
  /p:CoverletOutputFormat=lcov \
  /p:CoverletOutput='./Coverage/lcov.info' \
  /p:Include="[SteamKit2]SteamKit*" \
  /p:Exclude="[SteamKit2]SteamKit2*Internal*"
```

This excludes internal generated code from coverage metrics.

**Test Resources**

The test project includes:
- Embedded resources: `Files/*` (test data files)
- Binary packets: `Packets/*.bin` (copied to output for network message tests)

Sources: [SteamKit2/Tests/Tests.csproj:3-7](), [SteamKit2/Tests/Tests.csproj:24](), [SteamKit2/Tests/Tests.csproj:28-31](), [.github/workflows/steamkit2-build.yaml:48-58]()

## Project Structure

**Project Component Architecture**

The SteamKit repository contains the core library, test projects, and supporting tools:

```mermaid
graph TB
    subgraph "Core Projects"
        SK2["SteamKit2.csproj<br/>TargetFrameworks: net8.0;net10.0"]
        Tests["Tests.csproj<br/>TargetFramework: net10.0<br/>xunit.v3"]
        SK2 --> Tests
    end

    subgraph "Code Generation Tools"
        SLP["SteamLanguageParser.csproj<br/>Parses .steamd files"]
        PBG["ProtobufGen.csproj<br/>protobuf-net.Reflection"]
        PBD["ProtobufDumper<br/>Extracts schemas from binaries"]
        
        SLP --> SteamD[".steamd files"] --> GenCode["Generated/EMsg.cs<br/>Generated/Messages.cs"]
        PBG --> ProtoFiles[".proto files"] --> ProtoCSharp["Generated protobuf classes"]
        PBD --> ProtoFiles
        
        GenCode --> SK2
        ProtoCSharp --> SK2
    end

    subgraph "Analysis Tools"
        NH2["NetHook2.dll<br/>Native C++ DLL"]
        NHA2["NetHookAnalyzer2.exe<br/>WinForms GUI"]
        
        NH2 --> BinFiles[".bin packet dumps"]
        BinFiles --> NHA2
    end
    
    subgraph "Build Outputs"
        SK2 --> NuPkg["SteamKit2.{version}.nupkg<br/>NuGet Package"]
        Tests --> Coverage["lcov.info<br/>Test Coverage"]
        NH2 --> NH2Dll["NetHook2.dll<br/>Win32/x64"]
        NHA2 --> NHA2Exe["NetHookAnalyzer2.exe"]
    end
```

Sources: [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [SteamKit2/Tests/Tests.csproj:4-6](), [Resources/SteamLanguageParser/SteamLanguageParser.csproj:4-5](), [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj:4-5](), [.github/workflows/steamkit2-build.yaml:33-46]()

## Contributing to SteamKit

### Contribution Workflow

```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHub
    participant M as Maintainer
    
    C->>C: Fork Repository
    C->>C: Create Branch
    C->>C: Make Changes
    C->>C: Run Tests
    C->>G: Create Pull Request
    G->>M: Notify of PR
    M->>G: Review Code
    alt Changes Needed
        M->>G: Request Changes
        G->>C: Notify of Requested Changes
        C->>C: Make Updates
        C->>G: Update PR
        G->>M: Notify of Updates
        M->>G: Re-review
    else Approved
        M->>G: Approve and Merge
        G->>C: Notify of Merge
    end
```

Sources: [.github/workflows/steamkit2-build.yaml]()

### Pull Request Process

**Contribution Checklist**

1. **Fork the Repository**: Create your own fork of the SteamKit repository.
2. **Create a Branch**: Create a feature branch for your changes.
3. **Make Changes**: 
   - Implement your changes following the existing coding style.
   - Update XML documentation comments for public APIs.
   - Ensure `Nullable` reference type annotations are correct [SteamKit2/SteamKit2/SteamKit2.csproj:16]().
4. **Test Your Changes**: 
   - Run `dotnet test` to ensure all tests pass.
   - Add new tests if adding functionality.
5. **Build Verification**:
   - Build succeeds on all target frameworks (`net8.0`, `net10.0`).
   - No new compiler warnings introduced (CI treats warnings as errors).
6. **Create a Pull Request**: Provide a clear description and reference any related issues.

**Quality Gates**

The CI pipeline enforces:
- Multi-platform builds (Windows, macOS Intel/ARM, Ubuntu x64/ARM).
- Both `Debug` and `Release` configurations must build.
- All tests must pass.
- `TreatWarningsAsErrors=true` in CI environment [Directory.Build.props:35]().
- Strong name signing validation [SteamKit2/SteamKit2/SteamKit2.csproj:5]().

Sources: [.github/workflows/steamkit2-build.yaml:15-68](), [Directory.Build.props:31-36](), [SteamKit2/SteamKit2/SteamKit2.csproj:5-16]()

### Continuous Integration and CD Pipeline

**CI/CD Workflow: `steamkit2-build.yaml`**

SteamKit uses GitHub Actions for continuous integration. For details, see [CI/CD Pipeline](#8.1).

**Sample Programs**

The repository includes a variety of sample programs in the `Samples/` directory to demonstrate library usage. For details, see [Sample Programs](#8.2).

## Release Process and Versioning

**Version Management**

SteamKit follows semantic versioning. Version information is centralized in `Directory.Build.props`:

| Property | Value | Description |
|----------|-------|-------------|
| `SteamKitBaseVersion` | `3.4.0` | Base semantic version |
| `SteamKitVersion` | `{base}-Alpha.{run}` or `{base}` | Full version with CI suffix |
| `AssemblyVersion` | `{base}` | Assembly version |
| `FileVersion` | `{base}` | File version |

The version is automatically suffixed with the `GITHUB_RUN_NUMBER` for CI builds.

Sources: [Directory.Build.props:3-13]()

**Release Workflow: `steamkit2-release.yaml`**

When a GitHub release is published, the automated workflow executes:

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant GH as GitHub Release
    participant CI as GitHub Actions
    participant NG as NuGet.org
    participant GP as GitHub Packages
    
    M->>GH: Create Release (tag)
    GH->>CI: Trigger workflow
    CI->>CI: dotnet pack /p:Version={tag}
    CI->>GH: Upload as Release Asset
    CI->>NG: dotnet nuget push (NuGet Gallery)
    CI->>GP: dotnet nuget push (GitHub Packages)
```

Sources: [.github/workflows/steamkit2-release.yaml:1-46](), [SteamKit2/SteamKit2/SteamKit2.csproj:7-13]()

## Protocol Update Pipeline

**Automated Protobuf Updates**

SteamKit uses an automated workflow `update-protobufs.yaml` to pull the latest protocol definitions.

```mermaid
graph TB
    subgraph "Automation"
        Cron["Weekly Schedule"] --> UpdateScript["Resources/ProtobufGen/update.ps1"]
        UpdateScript --> Diff["Check for Changes"]
        Diff --> PR["Create Pull Request"]
        PR --> TriggerCI["Trigger Build Workflow"]
    end
```

Sources: [.github/workflows/update-protobufs.yaml:1-55]()

## Additional Resources

- **GitHub Repository**: [https://github.com/SteamRE/SteamKit](https://github.com/SteamRE/SteamKit)
- **Documentation**: XML documentation and the [wiki](https://github.com/SteamRE/SteamKit/wiki).
- **Discussions**: [GitHub Discussions](https://github.com/SteamRE/SteamKit/discussions) or IRC (#steamre on Libera.Chat).

Sources: [readme.md:25-27](), [readme.md:43-48]()

---

