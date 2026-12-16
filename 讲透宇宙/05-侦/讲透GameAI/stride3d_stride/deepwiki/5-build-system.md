<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 5 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/Directory.Build.props
- sources/Directory.Packages.props
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Serialization/Serialization/AttachedReferenceManager.cs
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/core/Stride.Core/PlatformFolders.cs
- sources/core/Stride.Core/Reflection/ModuleRuntimeHelpers.cs
- sources/core/Stride.Core/Reflection/ObjectFactoryRegistry.cs
- sources/core/Stride.Core/build/Stride.Core.NativeLibraries.targets
- sources/engine/Stride.Assets.Tests/TestSceneUpgrader.cs
- sources/engine/Stride.Assets/Stride.Assets.csproj
- sources/engine/Stride.Engine/Engine/SceneInstance.cs
- sources/engine/Stride.Graphics/SilkNetResolverFix.cs
- sources/engine/Stride.Graphics/build/Stride.Graphics.targets
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Dependencies.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Frameworks.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.props
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.Graphics.targets
- sources/sdk/Stride.Build.Sdk/Sdk/Stride.GraphicsApi.InnerBuild.targets
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



This document describes the high-level architecture of the Stride build system, explaining how MSBuild integration, platform-specific configurations, and compilation pipelines operate across the engine repository. For deep technical details on specific subsystems, refer to the child pages listed below.

## Build System Architecture

The Stride build system extends MSBuild with custom SDKs, tasks, and targets designed to handle cross-platform compilation of both managed C# assemblies and native dependencies. 

### SDK-Based Architecture

Stride uses a modern MSBuild SDK approach where projects import custom SDK definitions located in `sources/sdk/` [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-36]().

```mermaid
graph TD
    subgraph "Code Entity Space: sources/sdk/Stride.Build.Sdk/Sdk/"
        SdkProps["Sdk.props"]
        SdkTargets["Sdk.targets"]
        GraphicsTargets["Stride.Graphics.targets"]
        AssProcTargets["Stride.AssemblyProcessor.targets"]
    end
    
    subgraph "Specialized SDKs"
        EditorSdk["Stride.Build.Sdk.Editor"]
        TestsSdk["Stride.Build.Sdk.Tests"]
    end

    SdkProps --> SdkTargets
    SdkTargets --> GraphicsTargets
    SdkTargets --> AssProcTargets
```
Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-36]()
- [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:1-6]()

## Multi-API Build Dispatching

A core capability of the Stride build system is building the same project for multiple graphics APIs (such as `Direct3D11`, `Direct3D12`, or `Vulkan`) within a single Target Framework Moniker (TFM) [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.GraphicsApi.InnerBuild.targets:1-25]().

```mermaid
sequenceDiagram
    participant Outer as "MSBuild Outer Build"
    participant SGA as "Sdk.GraphicsApi.InnerBuild.targets"
    participant Inner as "InnerBuild Dispatcher"

    Outer->>SGA: "_ComputeTargetFrameworkItems"
    SGA->>SGA: "_StrideQueryGraphicsApis"
    Note over SGA: "Queries StrideGraphicsApi matrix"
    SGA->>Inner: "Dispatch Build (StrideGraphicsApi=Direct3D11)"
    SGA->>Inner: "Dispatch Build (StrideGraphicsApi=Vulkan)"
```
Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.GraphicsApi.InnerBuild.targets:1-60]()
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:96]()

## Assembly Processor Integration

Post-compilation processing is managed by `Stride.Core.AssemblyProcessor`, which performs IL weaving to enable serialization metadata generation and automatic module initializations [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:5-15](). Projects opt into this behavior via MSBuild properties defined in their project files [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:23-26]().

Sources:
- [sources/sdk/Stride.Build.Sdk/Sdk/Stride.AssemblyProcessor.targets:1-29]()
- [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:34]()

## Sub-Topic Overviews

The build system is further detailed in the following child pages:

- **[Build Configuration and Targets](#5.1)** — Covers `Stride.Build.Sdk` properties and targets, assembly processor configuration, platform and graphics API selection, and NuGet resolver bootstrapping [sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets:31-34]().
- **[Build Orchestration and Packaging](#5.2)** — Details high-level orchestration, versioning via `SharedAssemblyInfo`, worktree suffixes, release workflows, native code compilation, and dependency packages.
- **[Testing Infrastructure](#5.3)** — Explains unit test projects, `xunit.runner.stride`, GPU regression tests, image comparison workflows, and `GameTestBase` [sources/sdk/Stride.Build.Sdk.Tests/Sdk/Sdk.props:10-46]().
- **[Continuous Integration Workflows](#5.4)** — Documents GitHub Actions build/test pipelines across target platforms, Lavapipe software rendering integration, crash dump handling, and PR automation gates.

---

