<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analysis.yml](.github/workflows/analysis.yml)
- [.github/workflows/docfx_build.yml](.github/workflows/docfx_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AssetRipper.slnx](AssetRipper.slnx)
- [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj](Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj)
- [Source/Directory.Build.props](Source/Directory.Build.props)
- [docs/docfx.json](docs/docfx.json)
- [nuget.config](nuget.config)

</details>



This section provides resources and guides for developers who want to build, modify, test, or contribute to AssetRipper. It covers the development environment setup, build system configuration, CI/CD infrastructure, testing frameworks, localization workflows, source code generation, and contribution guidelines.

For detailed build instructions, see [Building from Source](#6.1). For information about the solution structure and project organization, see [Project Structure](#6.2). For user-facing documentation, see [Overview](#1).

---

## Development Environment Requirements

AssetRipper development requires the following software:

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 10.0.x | Build and compilation [Source/Directory.Build.props:3]() |
| C# Language | Latest | Language features [Source/Directory.Build.props:5]() |
| IDE | Visual Studio 2026, VS Code, or Rider | Code editing |
| Git | Latest | Version control |

The project targets `net10.0` as specified in `Source/Directory.Build.props` [Source/Directory.Build.props:3](). All projects share common build properties including nullability enabled [Source/Directory.Build.props:4](), the latest language version [Source/Directory.Build.props:5](), and NativeAOT compatibility [Source/Directory.Build.props:6]().

Sources: [Source/Directory.Build.props:1-24]()

---

## Development Workflow Overview

The following diagram bridges the natural language concepts of the development lifecycle to the actual GitHub Actions workflows and project files in the codebase.

Title: Development Lifecycle and Code Entities
```mermaid
graph TB
    subgraph "LocalDevelopment"["Local Development"]
        Clone["git clone"] --> LocalBuild["dotnet build"]
        LocalBuild --> LocalTest["dotnet test"]
        LocalTest --> Commit["Git Commit"]
    end
    
    subgraph "Workflows"["CI/CD Workflows"]
        PublishWorkflow[".github/workflows/publish.yml"]
        TestWorkflow[".github/workflows/test.yml"]
        DocFXWorkflow[".github/workflows/docfx_build.yml"]
        AnalysisWorkflow[".github/workflows/analysis.yml"]
    end
    
    subgraph "Artifacts"["Build Artifacts"]
        Binaries["AssetRipper.GUI.Free Native Binaries"]
        Docs["docs/_site GitHub Pages"]
        AnalysisFiles[".mstat & .dgml.xml Files"]
    end
    
    Commit --> PublishWorkflow
    Commit --> TestWorkflow
    PublishWorkflow --> Binaries
    TestWorkflow --> Binaries
    DocFXWorkflow --> Docs
    AnalysisWorkflow --> AnalysisFiles
```

Sources: [.github/workflows/publish.yml:1-54](), [.github/workflows/test.yml:1-24](), [.github/workflows/docfx_build.yml:1-82](), [.github/workflows/analysis.yml:1-46]()

---

## Build System Architecture

AssetRipper uses a centralized build configuration system through MSBuild `Directory.Build.props` and project files.

Title: Build System Configuration and Code Entities
```mermaid
graph TB
    subgraph "BuildConfiguration"["Build Configuration"]
        DirBuildProps["Source/Directory.Build.props"]
    end
    
    subgraph "GlobalProperties"["Global MSBuild Properties"]
        TargetFW["TargetFramework: net10.0"]
        Nullable["Nullable: enable"]
        LangVer["LangVersion: latest"]
        AotCompat["IsAotCompatible: true"]
        OverflowCheck["CheckForOverflowUnderflow: true"]
    end
    
    subgraph "ProjectEntities"["Code Entities"]
        GUIFree["AssetRipper.GUI.Free.csproj"]
        WebGUI["AssetRipper.GUI.Web.csproj"]
        Solution["AssetRipper.slnx"]
    end
    
    DirBuildProps --> TargetFW
    DirBuildProps --> Nullable
    DirBuildProps --> LangVer
    DirBuildProps --> AotCompat
    DirBuildProps --> OverflowCheck
    
    DirBuildProps -. "imported by" .-> GUIFree
    DirBuildProps -. "imported by" .-> WebGUI
    Solution --> GUIFree
    Solution --> WebGUI
```

The `Directory.Build.props` file [Source/Directory.Build.props:1-24]() is automatically imported by all projects in the solution, ensuring consistent build settings. Key properties include:

- **NativeAOT Compatibility**: `IsAotCompatible: true` [Source/Directory.Build.props:6]() enables ahead-of-time compilation for self-contained executables.
- **Overflow Checking**: `CheckForOverflowUnderflow: true` [Source/Directory.Build.props:8]() prevents silent integer overflow bugs.
- **Global Usings**: Seven common namespaces are automatically imported [Source/Directory.Build.props:16-24]() in all files.
- **Output Paths**: The GUI project redirects output to `..\0Bins\AssetRipper.GUI.Free\$(Configuration)\` [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:9]().

Sources: [Source/Directory.Build.props:1-24](), [Source/AssetRipper.GUI.Free/AssetRipper.GUI.Free.csproj:1-32](), [AssetRipper.slnx:1-108]()

---

## CI/CD Pipeline Structure

AssetRipper employs several GitHub Actions workflows for automation:

- **Test Workflow**: The `test.yml` workflow [.github/workflows/test.yml:1-24]() runs on every push and pull request to the master branch. It performs `dotnet build` [.github/workflows/test.yml:21]() followed by `dotnet test` [.github/workflows/test.yml:24]() to verify code quality across the solution.
- **Publish Workflow**: The `publish.yml` workflow [.github/workflows/publish.yml:1-68]() builds six platform-specific NativeAOT executables in parallel using a matrix strategy [.github/workflows/publish.yml:15-22](). Each build runs `dotnet publish -c Release -r [runtime]` [.github/workflows/publish.yml:32](), targeting the `AssetRipper.GUI.Free` project [.github/workflows/publish.yml:33]().
- **Analysis Workflow**: The `analysis.yml` workflow [.github/workflows/analysis.yml:1-46]() runs weekly or on manual dispatch. It generates NativeAOT diagnostics by publishing with specialized MSBuild properties [.github/workflows/analysis.yml:32](), producing `.mstat` and `.dgml.xml` files [.github/workflows/analysis.yml:44-45]().
- **Documentation Workflow**: The `docfx_build.yml` workflow [.github/workflows/docfx_build.yml:1-82]() builds and deploys documentation to GitHub Pages using DocFX [.github/workflows/docfx_build.yml:50]().

Sources: [.github/workflows/test.yml:1-24](), [.github/workflows/publish.yml:1-68](), [.github/workflows/analysis.yml:1-46](), [.github/workflows/docfx_build.yml:1-82]()

---

## Testing Infrastructure

AssetRipper includes dedicated test projects executed via the `test.yml` workflow [.github/workflows/test.yml:24](). These projects are defined in the solution file [AssetRipper.slnx:1-108]():

| Test Project | Targeted Subsystem | Project File Reference |
|--------------|--------------------|------------------------|
| `AssetRipper.Assets.Tests` | Core Asset Model | [AssetRipper.slnx:71]() |
| `AssetRipper.IO.Files.Tests` | File I/O & Compression | [AssetRipper.slnx:92]() |
| `AssetRipper.SerializationLogic.Tests` | Type Resolution | [AssetRipper.slnx:98]() |
| `AssetRipper.GUI.Web.Tests` | Web Interface Logic | [AssetRipper.slnx:88]() |
| `AssetRipper.AssemblyDumper.Tests` | Assembly Generation | [AssetRipper.slnx:68]() |
| `AssetRipper.Tests` | Integration & Primary Export | [AssetRipper.slnx:102]() |

For detailed testing documentation, see [Testing](#6.4).

Sources: [AssetRipper.slnx:68-108]()

---

## Source Code Generation

AssetRipper heavily utilizes C# source generators to reduce boilerplate and improve performance. These generators are separate projects within the solution:

- **GUI.SourceGenerator**: Automates settings page generation [AssetRipper.slnx:87]().
- **IO.Files.SourceGenerator**: Provides file system abstractions [AssetRipper.slnx:91]().
- **Localizations.SourceGenerator**: Generates type-safe localization keys from JSON files [AssetRipper.slnx:85]().
- **Processing.SourceGenerator**: Handles processing logic generation [AssetRipper.slnx:96]().
- **SourceGenerated.Extensions.SourceGenerator**: Extends functionality for generated code [AssetRipper.slnx:100]().

For implementation details, see [Source Generators](#6.6).

Sources: [AssetRipper.slnx:1-108]()

---

## Contribution Workflow

Contributors must sign a Contributor License Agreement (CLA). The `cla.yml` workflow enforces this by checking signature status.

For complete contribution guidelines, see [Contributing Guidelines](#6.7).

Sources: [AssetRipper.slnx:1-108]()

---

## Next Steps

- **Building the solution**: See [Building from Source](#6.1).
- **Understanding the codebase**: See [Project Structure](#6.2).
- **CI/CD details**: See [CI/CD Pipeline](#6.3).
- **Contributing translations**: See [Localization](#6.5).
- **Submitting changes**: See [Contributing Guidelines](#6.7).

---

