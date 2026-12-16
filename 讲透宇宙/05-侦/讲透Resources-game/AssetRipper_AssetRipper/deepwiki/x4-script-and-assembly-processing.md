<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · extra page Script and Assembly Processing · fetched 2026-11-16 -->

# Script and Assembly Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.AssemblyDumper.Recompiler/AssetRipper.AssemblyDumper.Recompiler.csproj](Source/AssetRipper.AssemblyDumper.Recompiler/AssetRipper.AssemblyDumper.Recompiler.csproj)
- [Source/AssetRipper.Assets/Collections/AssetCollection.cs](Source/AssetRipper.Assets/Collections/AssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/ProcessedAssetCollection.cs](Source/AssetRipper.Assets/Collections/ProcessedAssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/SerializedAssetCollection.cs](Source/AssetRipper.Assets/Collections/SerializedAssetCollection.cs)
- [Source/AssetRipper.Assets/Collections/VirtualAssetCollection.cs](Source/AssetRipper.Assets/Collections/VirtualAssetCollection.cs)
- [Source/AssetRipper.Assets/IDeepCloneable.cs](Source/AssetRipper.Assets/IDeepCloneable.cs)
- [Source/AssetRipper.Assets/NullObject.cs](Source/AssetRipper.Assets/NullObject.cs)
- [Source/AssetRipper.Assets/Traversal/AssetWalker.cs](Source/AssetRipper.Assets/Traversal/AssetWalker.cs)
- [Source/AssetRipper.Export.PrimaryContent/EmptyExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/EmptyExportCollection.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ProjectFileWriter.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ProjectFileWriter.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Scripts/ScriptExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsFactory.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/EngineAssetsFactory.cs)
- [Source/AssetRipper.Export.UnityProjects/EngineAssets/PredefinedAssetCache.cs](Source/AssetRipper.Export.UnityProjects/EngineAssets/PredefinedAssetCache.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectGroupExporter.cs](Source/AssetRipper.Export.UnityProjects/Project/ScriptableObjectGroupExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/ProjectAssetContainer.cs](Source/AssetRipper.Export.UnityProjects/ProjectAssetContainer.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyData.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyData.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataFile.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataFile.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataSerializerContext.cs](Source/AssetRipper.Export.UnityProjects/Scripts/AssemblyDataSerializerContext.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScript.cs](Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScript.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScriptExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Scripts/EmptyScriptExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/MonoScriptInfo.cs](Source/AssetRipper.Export.UnityProjects/Scripts/MonoScriptInfo.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptDecompiler.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptDecompiler.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollectionBase.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExportCollectionBase.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptHashing.cs](Source/AssetRipper.Export.UnityProjects/Scripts/ScriptHashing.cs)
- [Source/AssetRipper.Export.UnityProjects/SingleRedirectExportCollection.cs](Source/AssetRipper.Export.UnityProjects/SingleRedirectExportCollection.cs)
- [Source/AssetRipper.Export/AssetRipper.Export.csproj](Source/AssetRipper.Export/AssetRipper.Export.csproj)
- [Source/AssetRipper.Export/Scripts/ILSpyAssemblyResolver.cs](Source/AssetRipper.Export/Scripts/ILSpyAssemblyResolver.cs)
- [Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs](Source/AssetRipper.Export/Scripts/ILSpyWholeProjectDecompiler.cs)
- [Source/AssetRipper.Export/Scripts/NullAssemblyReferenceClassifier.cs](Source/AssetRipper.Export/Scripts/NullAssemblyReferenceClassifier.cs)
- [Source/AssetRipper.Export/Scripts/NullProjectFileWriter.cs](Source/AssetRipper.Export/Scripts/NullProjectFileWriter.cs)
- [Source/AssetRipper.Import/Structure/Assembly/MonoScriptExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/MonoScriptExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/EndianSpanReaderExtensions.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/EndianSpanReaderExtensions.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializablePair.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializablePair.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs)
- [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs](Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs)
- [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs](Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs)
- [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/TypeTreeNodeStruct.cs](Source/AssetRipper.Import/Structure/Assembly/TypeTrees/TypeTreeNodeStruct.cs)
- [Source/AssetRipper.Import/Structure/GameInitializer.EngineResourceInjector.cs](Source/AssetRipper.Import/Structure/GameInitializer.EngineResourceInjector.cs)
- [Source/AssetRipper.Processing/DeletedAssetsInformation.cs](Source/AssetRipper.Processing/DeletedAssetsInformation.cs)
- [Source/AssetRipper.Processing/Scenes/SceneHelpers.cs](Source/AssetRipper.Processing/Scenes/SceneHelpers.cs)
- [Source/AssetRipper.SerializationLogic/MonoType.cs](Source/AssetRipper.SerializationLogic/MonoType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MonoBehaviourExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MonoBehaviourExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MonoScriptExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/MonoScriptExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PPtrExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PPtrExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/PluginImporterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/PluginImporterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/UnityVersionExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/UnityVersionExtensions.cs)
- [Source/AssetRipper.Tests/TpkTests.cs](Source/AssetRipper.Tests/TpkTests.cs)
- [Source/AssetRipper.Tests/TypeTreeNodeStructTests.cs](Source/AssetRipper.Tests/TypeTreeNodeStructTests.cs)
- [Source/AssetRipper.Tools.MonoBehaviourTester/Program.cs](Source/AssetRipper.Tools.MonoBehaviourTester/Program.cs)
- [Source/AssetRipper.Tools.SystemTester/AssetRipper.Tools.SystemTester.csproj](Source/AssetRipper.Tools.SystemTester/AssetRipper.Tools.SystemTester.csproj)

</details>



Script and Assembly Processing in AssetRipper encompasses the complete pipeline for handling Unity scripts and compiled assemblies, from deserialization of `MonoBehaviour` binary data through export as either decompiled source code or native DLL files. This system bridges Unity's asset serialization format with .NET assemblies, handling both Mono and IL2Cpp scripting backends while applying Unity-specific serialization rules via the `FieldSerializer`.

## MonoBehaviour Deserialization Overview

MonoBehaviour assets contain serialized field data that must be matched to their corresponding script type definitions. AssetRipper implements a lazy loading system using `UnloadedStructure` to handle dependencies between MonoBehaviour assets and their referenced `IMonoScript` definitions.

### Diagram: MonoBehaviour Deserialization Pipeline

```mermaid
flowchart TD
    BinaryAsset["IMonoBehaviour Binary Data"]
    ReadBase["Read Base MonoBehaviour Fields<br/>(GameObject, Enabled, Script PPtr)"]
    CheckTypeTree["Type Tree Available?"]
    UseTypeTree["Create SerializableStructure<br/>from SerializableTreeType"]
    CreateUnloaded["Create UnloadedStructure<br/>(lazy loading placeholder)"]
    TryReadStructure["SerializableStructure.TryRead()"]
    Success["MonoBehaviour.Structure = SerializableStructure"]
    Failure["MonoBehaviour.Structure = null"]
    
    BinaryAsset --> ReadBase
    ReadBase --> CheckTypeTree
    CheckTypeTree -->|Yes| UseTypeTree
    CheckTypeTree -->|No| CreateUnloaded
    UseTypeTree --> TryReadStructure
    TryReadStructure -->|Success| Success
    TryReadStructure -->|Failure| Failure
    CreateUnloaded --> Success
```
Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:136-153](), [Source/AssetRipper.Import/Structure/Assembly/TypeTrees/SerializableTreeType.cs:18-36]()

### SerializableStructure Implementation

The `SerializableStructure` class represents the deserialized data of a `MonoBehaviour` or a complex serializable field [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:14-19](). It uses a `SerializableType` to define its layout and an array of `SerializableValue` instances to store the actual field values [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:20-25]().

| Method/Property | Description | Code Reference |
|------|-------------|----------------|
| `Read` | Iterates through fields and reads values from an `EndianSpanReader`. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:32-54]() |
| `Write` | Writes field values to an `AssetWriter`. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:56-66]() |
| `WalkEditor` | Traverses the structure using an `AssetWalker` for YAML export. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:70-97]() |
| `IsAvailable` | Determines if a field should be serialized based on its depth and type. | [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:119-134]() |

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableStructure.cs:14-215](), [Source/AssetRipper.Import/Structure/Assembly/Serializable/SerializableValue.cs:15-20]()

## UnloadedStructure: Lazy Loading System

`UnloadedStructure` is a placeholder asset that defers MonoBehaviour structure deserialization until after all assets have been loaded [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:14-17](). This solves the circular dependency problem where MonoBehaviours reference MonoScripts that may not yet be loaded or resolved [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:14-17]().

### Diagram: UnloadedStructure Lifecycle

```mermaid
flowchart LR
    Create["UnloadedStructure Created<br/>in GameAssetFactory"]
    Store["Stores:<br/>- IMonoBehaviour<br/>- IAssemblyManager<br/>- ReadOnlyArraySegment<byte> StructureData"]
    FirstAccess["First Access to Structure<br/>(WalkEditor, WriteEditor, etc.)"]
    LoadStructure["UnloadedStructure.LoadStructure()"]
    ResolveScript["IMonoScript.GetBehaviourType()"]
    CreateSerializable["Create SerializableStructure"]
    TryRead["SerializableStructure.TryRead()"]
    Replace["Replace UnloadedStructure with<br/>SerializableStructure"]
    
    Create --> Store
    Store --> FirstAccess
    FirstAccess --> LoadStructure
    LoadStructure --> ResolveScript
    ResolveScript --> CreateSerializable
    CreateSerializable --> TryRead
    TryRead --> Replace
```
Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:42-87]()

### UnloadedStructure Implementation

The `UnloadedStructure` class implements `IDeepCloneable` and forwards all `UnityAssetBase` operations to the actual structure by calling `LoadStructure()` on demand [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:18-152]().

- `LoadStructure()`: Resolves the behavior type via the `AssemblyManager`, creates a `SerializableStructure`, and attempts to read the binary data using `SerializableStructure.TryRead` [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:66-87]().
- `FetchDependencies()`: Lazily loads the structure to return field-level `PPtr` references [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:119-122]().

Sources: [Source/AssetRipper.Import/Structure/Assembly/Serializable/UnloadedStructure.cs:18-152]()

## Mono vs IL2Cpp Backend Handling

AssetRipper supports both Unity scripting backends. The `IAssemblyManager` provides the interface for retrieving assembly definitions and streams across both Mono and IL2Cpp compiled environments.

### Diagram: Assembly Management & Script Export Code Space Bridge

```mermaid
flowchart TD
    subgraph "Assembly Management Code Space"
        IManager["IAssemblyManager"]
        MonoMgr["MonoManager"]
    end
    
    subgraph "Export Code Space"
        Exporter["ScriptExporter"]
        Decompiler["ScriptDecompiler"]
        Coll["ScriptExportCollection"]
    end
    
    IManager -->|Resolved By| Exporter
    MonoMgr -.->|Implements| IManager
    Exporter -->|Configures| Decompiler
    Exporter -->|Instantiates| Coll
```
Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-23](), [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs]()

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-23](), [Source/AssetRipper.Import/Structure/Assembly/Managers/MonoManager.cs]()

## FieldSerializer and Unity Serialization Rules

`FieldSerializer` determines which fields in a class are serialized by Unity. It applies version-specific logic to match the target Unity version's behavior via `WillUnitySerialize` [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-43]().

### Serialization Logic Rules
- **Accessibility**: Fields must be public, have `[SerializeField]`, or have `[SerializeReference]` attributes [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:57-63]().
- **Exclusions**: `static`, `const`, `[NonSerialized]`, and `readonly` (`IsInitOnly`) fields are skipped [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:51-54]().
- **Version Boundaries**: 
    - Structs: Supported since Unity 4.5.0 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:12]().
    - Int16/UInt32: Supported since Unity 5.0.0 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:20-21]().
    - Int64: Supported since Unity 2017 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:29]().
    - Generics: Broad support started with Unity 2020 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:33]().
    - Stable Reference IDs: Stable IDs for `[SerializeReference]` introduced in 2021.2.0a19 [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:41]().

Sources: [Source/AssetRipper.SerializationLogic/FieldSerializer.Logic.cs:7-116]()

## Script Export Modes

AssetRipper supports multiple export modes for scripts, managed via `ScriptExporter` and `ScriptExportCollection` [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-109]().

| Export Mode | Description | Code Reference |
|-------------|-------------|----------------|
| **Decompiled** | Uses `ScriptDecompiler` to generate `.cs` files via decompilation. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:86-88]() |
| **DLL (Save)** | Writes the compiled assembly DLL directly to the project export. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:96-98]() |
| **Hybrid** | Decompiles predefined assemblies (`Assembly-CSharp`, etc.) while saving others as DLLs. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:90-95]() |
| **Skip** | Used for framework reference assemblies that should not be exported. | [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:78-81]() |

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:76-100]()

### ScriptDecompiler Configuration
The `ScriptDecompiler` configures decompilation options, language versions, and script content levels, while integrating reference assemblies from `ReferenceAssemblies` [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:15-23](), [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs:6-59]().

Sources: [Source/AssetRipper.Export.UnityProjects/Scripts/ScriptExporter.cs:10-109](), [Source/AssetRipper.Export.UnityProjects/Scripts/ReferenceAssemblies.cs:6-59]()

## Assembly Transformation Processors

During the processing phase, AssetRipper runs specialized processors to repair or prepare assemblies for the Unity Editor [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-28]().

| Processor | Role | File Reference |
|-----------|------|----------------|
| **ObfuscationRepairProcessor** | Fixes property/method naming inconsistencies and compiler-generated attributes on speakable types. | [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:16-48]() |
| **UnmanagedConstraintRecoveryProcessor** | Recovers `unmanaged` generic constraints lost during binary processing. | [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs]() |
| **NullRefReturnProcessor** | Repairs methods that return null references incorrectly. | [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs]() |
| **MonoExplicitPropertyRepairProcessor** | Fixes explicit property implementation issues in Mono assemblies. | [Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs]() |

Sources: [Source/AssetRipper.Processing/Assemblies/ObfuscationRepairProcessor.cs:13-48](), [Source/AssetRipper.Processing/Assemblies/UnmanagedConstraintRecoveryProcessor.cs](), [Source/AssetRipper.Processing/Assemblies/NullRefReturnProcessor.cs](), [Source/AssetRipper.Processing/Assemblies/MonoExplicitPropertyRepairProcessor.cs]()

---

