<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 2 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/AssetRipper.AssemblyDumper.NativeEnumExtractor.csproj)
- [Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs](Source/AssetRipper.AssemblyDumper.NativeEnumExtractor/Program.cs)
- [Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj](Source/AssetRipper.AssemblyDumper/AssetRipper.AssemblyDumper.csproj)
- [Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs](Source/AssetRipper.AssemblyDumper/Passes/Pass998_SaveAssembly.cs)
- [Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj](Source/AssetRipper.DocExtraction/AssetRipper.DocExtraction.csproj)
- [Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj](Source/AssetRipper.Export.Modules.Audio/AssetRipper.Export.Modules.Audio.csproj)
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs](Source/AssetRipper.Export.UnityProjects/ExportHandler.cs)
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs](Source/AssetRipper.GUI.Web/GameFileLoader.cs)
- [Source/AssetRipper.Import/AssetRipper.Import.csproj](Source/AssetRipper.Import/AssetRipper.Import.csproj)
- [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs](Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs)
- [Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs](Source/AssetRipper.Processing/Assemblies/EmbeddedAssembly.cs)
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs](Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs)
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj](Source/AssetRipper.Processing/AssetRipper.Processing.csproj)
- [Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs](Source/AssetRipper.Processing/AudioMixers/GuidIndexTable.cs)
- [Source/AssetRipper.Processing/Notes.md](Source/AssetRipper.Processing/Notes.md)
- [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj](Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj)
- [Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj](Source/AssetRipper.Tools.DependenceGrapher/AssetRipper.Tools.DependenceGrapher.csproj)
- [Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj](Source/AssetRipper.Tools.RawTextureExtractor/AssetRipper.Tools.RawTextureExtractor.csproj)
- [docs/articles/CommonIssues.md](docs/articles/CommonIssues.md)

</details>



## Purpose and Scope

This document describes AssetRipper's fundamental three-tier architecture: **Import → Process → Export**. These core systems form the backbone of the application, responsible for loading Unity game files, transforming assets into a normalized representation, and generating exportable Unity projects or standalone content. AssetRipper supports Unity versions from `3.5.0` to `6000.5.X`.

For detailed information about specific subsystems, refer to the child pages:
- Internal asset representation and data structures: see [Asset Model](#2.1)
- File loading and deserialization: see [Import System](#2.2)
- Asset transformation pipeline: see [Processing System](#2.3)
- Unity project generation: see [Export System](#2.4)
- Script type resolution and assembly handling: see [Assembly Management](#2.5)

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-165]()

## Architectural Overview

AssetRipper follows a classic three-tier pipeline architecture where each tier has distinct responsibilities and operates on well-defined data structures. The system processes Unity game files through successive transformations until they can be exported as editable Unity projects.

The high-level orchestration is managed by the `ExportHandler` class [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-25](), which coordinates the pipeline through its core methods: `Load` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-45](), `Process` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:47-55](), and `Export` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:95-126](). Additionally, the web GUI layer utilizes `GameFileLoader` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:13-33]() to interface between API requests and the underlying `ExportHandler`.

### System Component Map

```mermaid
graph TB
    subgraph "ImportTier"
        Import["AssetRipper.Import"]
        GameStructure["GameStructure"]
    end
    
    subgraph "CoreDataModel"
        GameData["GameData"]
        GameBundle["GameBundle"]
        AssetCollection["AssetCollection"]
    end
    
    subgraph "ProcessingTier"
        Processing["AssetRipper.Processing"]
        IAssetProcessor["IAssetProcessor"]
        MethodStubbingProcessor["MethodStubbingProcessor"]
    end
    
    subgraph "ExportTier"
        ExportUnityProjects["AssetRipper.Export.UnityProjects"]
        ExportHandler["ExportHandler"]
        ProjectExporter["ProjectExporter"]
    end
    
    Import --> GameStructure
    GameStructure --> GameData
    GameData --> GameBundle
    GameBundle --> AssetCollection
    
    GameData --> Processing
    Processing --> IAssetProcessor
    IAssetProcessor --> MethodStubbingProcessor
    
    GameData --> ExportUnityProjects
    ExportUnityProjects --> ExportHandler
    ExportHandler --> ProjectExporter
```

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-126]()
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18]()
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35]()

### Three-Tier Pipeline Workflow

```mermaid
graph LR
    subgraph "ImportPhase"
        Paths["IReadOnlyList<string> paths"] --> Load["ExportHandler.Load"]
        Load --> GameStructure["GameStructure.Load"]
        GameStructure --> GameData["GameData.FromGameStructure"]
    end
    
    subgraph "ProcessingPhase"
        GameData --> Process["ExportHandler.Process"]
        Process --> GetProcessors["ExportHandler.GetProcessors"]
        GetProcessors --> ProcLoop["IAssetProcessor.Process"]
    end
    
    subgraph "ExportPhase"
        ProcLoop --> Export["ExportHandler.Export"]
        Export --> ProjExp["ProjectExporter.Export"]
        ProjExp --> PostExp["IPostExporter.DoPostExport"]
    end
```

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:30-140]()
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs:52-75]()

---

## 2.1. Asset Model

The core data model centers around `UnityObjectBase` and `IUnityObjectBase`, representing individual Unity assets. Assets are grouped into collections (`AssetCollection`) and bundles (`GameBundle`), forming a hierarchical container structure managed globally by `GameData`. References between assets are tracked using `PPtr<TAsset>` pointers, and complex types utilize `SerializableStructure` and `SerializableValue`.

For detailed information, see [Asset Model](#2.1).

Sources:
- [Source/AssetRipper.Assets/UnityObjectBase.cs:12-30]()

---

## 2.2. Import System

The Import System handles raw file I/O, compression/decompression (supporting LZ4, LZMA, Zstandard, Brotli, and GZip), type tree parsing, and serialized file parsing. The `GameStructure` loader detects platform-specific game layouts, instantiating `SmartStream` and bundle block readers to ingest files into memory.

For detailed information, see [Import System](#2.2).

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:1-27]()
- [Source/AssetRipper.IO.Files/AssetRipper.IO.Files.csproj:1-17]()

---

## 2.3. Processing System

The Processing System applies semantic transformations to imported game data via a pipeline of `IAssetProcessor` implementations [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18](). Processors reconstruct complex or optimized-away data structures such as lighting data, animators, audio mixers, prefab outlines, and static meshes. For example, `MethodStubbingProcessor` replaces method bodies with minimal implementations during assembly processing [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35](), and `AttributePolyfillGenerator` injects polyfills into managed assemblies [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs:17-49]().

For detailed information, see [Processing System](#2.3).

Sources:
- [Source/AssetRipper.Processing/AssetRipper.Processing.csproj:1-18]()
- [Source/AssetRipper.Processing/Assemblies/MethodStubbingProcessor.cs:11-35]()
- [Source/AssetRipper.Processing/Assemblies/AttributePolyfillGenerator.cs:17-49]()

---

## 2.4. Export System

The Export System orchestrates project generation and content extraction through `ExportHandler` and `ProjectExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-126](). It supports dual export modes: full Unity project reconstruction (with YAML walkers and `.meta` file generation) and primary content extraction via `PrimaryContentExporter` [Source/AssetRipper.GUI.Web/GameFileLoader.cs:78-98](). A post-export pipeline finalizes the generated workspace using implementations of `IPostExporter` [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:112-140]().

For detailed information, see [Export System](#2.4).

Sources:
- [Source/AssetRipper.Export.UnityProjects/ExportHandler.cs:21-140]()
- [Source/AssetRipper.GUI.Web/GameFileLoader.cs:78-98]()

---

## 2.5. Assembly Management

Assembly Management handles script type resolution and assembly loading across Mono and IL2Cpp scripting backends. Using `AsmResolver.DotNet` [Source/AssetRipper.Import/AssetRipper.Import.csproj:10-10]() and `AssetRipper.Cpp2IL.Core` [Source/AssetRipper.Import/AssetRipper.Import.csproj:12-12](), the `IAssemblyManager` architecture resolves managed types, processes serialization rules via `AssetRipper.SerializationLogic` [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:1-13](), and executes assembly dumper passes.

For detailed information, see [Assembly Management](#2.5).

Sources:
- [Source/AssetRipper.Import/AssetRipper.Import.csproj:9-17]()
- [Source/AssetRipper.SerializationLogic/AssetRipper.SerializationLogic.csproj:1-13]()

---

