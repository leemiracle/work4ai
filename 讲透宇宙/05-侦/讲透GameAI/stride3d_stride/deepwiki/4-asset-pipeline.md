<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 4 Asset Pipeline · fetched 2026-11-12 -->

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs
- sources/assets/Stride.AssetCompiler/PackageBuilderOptions.cs
- sources/assets/Stride.AssetCompiler/Tasks/PackAssets.cs
- sources/assets/Stride.AssetCompiler/build/Stride.AssetCompiler.targets
- sources/assets/Stride.Core.Assets.Tests/Compilers/TestUnloadableAssetCompile.cs
- sources/assets/Stride.Core.Assets.Tests/TestBuildManifestSession.cs
- sources/assets/Stride.Core.Assets.Tests/TestCompanionDependencies.cs
- sources/assets/Stride.Core.Assets/AssetBuildManifest.cs
- sources/assets/Stride.Core.Assets/CompanionPackage.cs
- sources/assets/Stride.Core.Assets/Compiler/AssetDependenciesCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/ItemListCompiler.cs
- sources/assets/Stride.Core.Assets/Compiler/PackageCompiler.cs
- sources/assets/Stride.Core.Assets/Package.cs
- sources/assets/Stride.Core.Assets/PackageLoadParameters.cs
- sources/assets/Stride.Core.Assets/PackageSession.BuildManifest.cs
- sources/assets/Stride.Core.Assets/PackageSession.CompanionPackages.cs
- sources/assets/Stride.Core.Assets/PackageSession.Dependencies.cs
- sources/assets/Stride.Core.Assets/PackageSession.cs
- sources/core/Stride.Core.Tasks/Program.cs
- sources/core/Stride.Core/build/Stride.AssetBuildManifest.targets
- sources/editor/Stride.Core.Assets.Editor.Tests/TestFixupAssetContextUndoRedo.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/FixupAssetContext.cs
- sources/editor/Stride.Core.Assets.Editor.Wpf/ViewModel/SessionViewModel.cs
- sources/sdk/Stride.Build.Sdk/Sdk/Sdk.targets

</details>



The Asset Pipeline in Stride transforms raw game assets (models, textures, shaders, etc.) into optimized, platform-specific formats for runtime use. It bridges development assets and runtime-ready engine data.

## Purpose and Scope

The Asset Pipeline manages asset representation, dependency tracking, incremental compilation, and content conversion. For broader build system details, see [Build System](#5).

Key responsibilities include:
- Managing packages, sessions, and solutions via `PackageSession` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]().
- Defining assets, metadata, and serialization formats through `Package` [sources/assets/Stride.Core.Assets/Package.cs:48-55]().
- Generating derived asset build manifests (`.sdbuild`) via `AssetBuildManifest` [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]().
- Orchestrating multi-platform compilation via `PackageBuilderApp` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]().

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## Asset Pipeline Architecture

```mermaid
graph TD
    subgraph "Asset Sources"
        CSPROJ["Project.csproj"]
        SDPKG["Package.sdpkg"]
        Assets["AssetFiles"]
    end
    
    subgraph "Core Management"
        PackageSession["PackageSession"]
        PackageContainer["PackageContainer"]
        Package["Package"]
    end
    
    subgraph "Compilation & Build"
        AssetBuildManifest["AssetBuildManifest"]
        PackageBuilderApp["PackageBuilderApp"]
        PackageCompiler["PackageCompiler"]
    end
    
    CSPROJ --> PackageSession
    SDPKG --> PackageSession
    Assets --> PackageSession
    
    PackageSession --> PackageContainer
    PackageContainer --> Package
    PackageSession --> AssetBuildManifest
    AssetBuildManifest --> PackageBuilderApp
    PackageBuilderApp --> PackageCompiler
```

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Session Management | `PackageSession` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]() | Manages loaded packages, dependencies, and build manifests. |
| Package Container | `PackageContainer` [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]() | Associates packages with solutions or projects. |
| Package Definition | `Package` [sources/assets/Stride.Core.Assets/Package.cs:48-55]() | Defines asset collections, bundles, and metadata. |
| Build Manifest | `AssetBuildManifest` [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]() | Describes project assets, host assemblies, and compiler requirements. |
| Build Application | `PackageBuilderApp` [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]() | Executes packaging, building, and asset upgrading commands. |

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## Asset Compilation Process

```mermaid
sequenceDiagram
    participant MSBuild as "MSBuild"
    participant Manifest as "AssetBuildManifest"
    participant BuilderApp as "PackageBuilderApp"
    participant Compiler as "PackageCompiler"
    
    MSBuild->>Manifest: "Generate .sdbuild manifest"
    Manifest->>BuilderApp: "LoadManifestAndPackages"
    BuilderApp->>Compiler: "PrepareBuildSteps"
    Compiler-->>BuilderApp: "ReturnBuildSteps"
    BuilderApp-->>MSBuild: "CompileAssets"
```

Sources:
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## 4.1 Package and Session Management

Stride manages packages and dependency sessions through `PackageSession` and `Package`. Packages define asset namespaces, local folders, root assets, and dependent libraries, serialized via YAML configuration.

For detailed information, see [Package and Session Management](#4.1).

Sources:
- [sources/assets/Stride.Core.Assets/PackageSession.cs:26-38]()
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()

## 4.2 Asset Compilation Pipeline

The asset compilation pipeline processes build manifests (`.sdbuild`) and coordinates `PackageBuilder` to generate optimized bundles and cache outputs.

For detailed information, see [Asset Compilation Pipeline](#4.2).

Sources:
- [sources/assets/Stride.Core.Assets/AssetBuildManifest.cs:14-16]()
- [sources/assets/Stride.AssetCompiler/PackageBuilderApp.cs:31-40]()

## 4.3 Content Importers and Converters

Stride provides importer toolchains for 3D meshes (via Assimp/MeshConverter), textures, fonts, and shaders, turning raw source files into runtime-ready binary formats.

For detailed information, see [Content Importers and Converters](#4.3).

Sources:
- [sources/assets/Stride.Core.Assets/Package.cs:48-55]()

---

