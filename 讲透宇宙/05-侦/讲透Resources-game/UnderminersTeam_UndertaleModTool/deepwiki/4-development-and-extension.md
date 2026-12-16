<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · page 4 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_artifacts.yml](.github/workflows/pr_artifacts.yml)
- [.github/workflows/publish_cli.yml](.github/workflows/publish_cli.yml)
- [.github/workflows/publish_gui.yml](.github/workflows/publish_gui.yml)
- [.github/workflows/publish_gui_nightly.yml](.github/workflows/publish_gui_nightly.yml)
- [.github/workflows/publish_gui_release.yml](.github/workflows/publish_gui_release.yml)
- [.github/workflows/publish_pr.yml](.github/workflows/publish_pr.yml)
- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModLib/GameSpecificData/README.txt](UndertaleModLib/GameSpecificData/README.txt)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



This section covers the infrastructure and mechanisms that enable developers to extend, configure, and work with the UndertaleModTool system. It documents the C# scripting framework, the configuration management system, game-specific data definitions, and the testing and build pipelines that support the project's evolution.

For details on the scripting framework, see [Scripting System](#4.1). For information on user preferences and game definitions, see [Settings and Configuration](#4.2). For the validation framework, see [Testing Infrastructure](#4.3). For the CI/CD pipeline, see [Build System and Distribution](#4.4).

## System Overview

The development and extension capabilities are built around several key subsystems that work together to provide a flexible platform for both end-user customization and developer contribution:

```mermaid
graph TB
    subgraph "Extension Infrastructure"
        [ScriptingSystem] -- "IScriptInterface" --> [RoslynCsx]
        [SettingsSystem] -- "JSON" --> [UserPrefs]
        [GameDataDefs] -- "JSON" --> [GameSpecificData]
    end
    
    subgraph "Core Library"
        [UndertaleModLib] -- "Models" --> [UndertaleData]
        [UndertaleModLib] -- "Extensions" --> [UndertaleDataExtensionMethods]
    end
    
    subgraph "Application Hosts"
        [UndertaleModToolGUI] -- "WPF" --> [SettingsWindow]
        [UndertaleModCli] -- "Console" --> [ScriptExecution]
    end
    
    subgraph "Quality & Distribution"
        [TestingFramework] -- "xUnit/MSTest" --> [Validation]
        [GitHubActions] -- "Workflows" --> [BuildArtifacts]
    end

    [ScriptingSystem] --> [UndertaleData]
    [UndertaleDataExtensionMethods] --> [UndertaleData]
    [SettingsSystem] --> [UndertaleModToolGUI]
    [GameSpecificData] --> [UndertaleModLib]
    [TestingFramework] --> [UndertaleModLib]
    [GitHubActions] --> [UndertaleModToolGUI]
```

Sources: [UndertaleModTool/UndertaleModTool.csproj:39-40](), [UndertaleModLib/UndertaleModLib.csproj:85-86](), [README.md:82-86]()

## Scripting System

The scripting framework allows users to automate complex operations using C# scripts (`.csx` files). These scripts are executed via Roslyn and interact with the game data through the `IScriptInterface` contract.

*   **Capabilities**: Scripts can export/import assets, modify GML code, and perform batch updates.
*   **Categories**: The tool bundles numerous scripts including Resource Exporters, Importers, Technical Scripts, and Utility Scripts.
*   **Notable Scripts**: `ImportGML.csx` for code injection and `NewTextureRepacker.csx` for texture optimization.

For details, see [Scripting System](#4.1).

Sources: [UndertaleModTool/UndertaleModTool.csproj:78-80](), [SCRIPTS.md:6-54](), [README.md:67-68]()

## Settings and Configuration

UndertaleModTool provides a robust configuration system for both the application behavior and the GML decompiler.

*   **Application Settings**: Managed via the `Settings` class and `SettingsWindow`, covering UI themes, file associations, and experimental features.
*   **Decompiler Settings**: The `GMLSettingsWindow` allows fine-tuning of code output, including indentation and formatting.
*   **Game-Specific Data**: JSON files located in `GameSpecificData` provide definitions for Undertale, Deltarune, and generic GameMaker games to improve the modding experience.

For details, see [Settings and Configuration](#4.2).

Sources: [UndertaleModLib/UndertaleModLib.csproj:38-45](), [UndertaleModLib/GameSpecificData/README.txt:1-6]()

## Testing Infrastructure

To ensure stability across various GameMaker versions, the project employs a multi-tiered testing strategy.

*   **UndertaleModLibTests**: Unit tests for the core models, including QOI converter tests and local game list validation.
*   **UndertaleModTests**: Integration tests that execute scripts against game data to verify modding workflows.
*   **Validation Tools**: Scripts like `CheckDecompiler.csx` are used to verify the accuracy of the GML deconstruction process.

For details, see [Testing Infrastructure](#4.3).

Sources: [UndertaleModLib/UndertaleModLib.csproj:88-90](), [SCRIPTS.md:129-130]()

## Build System and Distribution

The project uses GitHub Actions to automate the build and distribution process for Windows, Linux, and macOS.

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        [SourceCode] -- "Push/PR" --> [GitHubActions]
        [GitHubActions] -- "dotnet build" --> [BuildJobs]
        [BuildJobs] -- "dotnet publish" --> [Artifacts]
    end

    subgraph "Distribution Formats"
        [Artifacts] --> [GUISingleFile]
        [Artifacts] --> [GUINonSingleFile]
        [Artifacts] --> [CLICrossPlatform]
        [Artifacts] --> [NightlyLink]
    end

    [Artifacts] -- "Release" --> [Stable/Nightly]
```

*   **Build Matrix**: Workflows build for `win-x64`, `linux-x64`, and `osx-x64`.
*   **Publishing Modes**: Supports both `SingleFile` (embedded dependencies) and framework-dependent distributions.
*   **Nightly Releases**: Bleeding-edge builds are automatically published to the `nightly` tag.

For details, see [Build System and Distribution](#4.4).

Sources: [.github/workflows/publish_gui_nightly.yml:17-21](), [.github/workflows/publish_gui_nightly.yml:58-72](), [README.md:38-44]()

---

