<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · extra page Lighting Data Processing · fetched 2026-11-16 -->

# Lighting Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs)
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs](Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs)
- [Source/AssetRipper.Processing/LightingDataProcessor.cs](Source/AssetRipper.Processing/LightingDataProcessor.cs)
- [Source/AssetRipper.Processing/OriginalPathHelper.cs](Source/AssetRipper.Processing/OriginalPathHelper.cs)
- [Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs](Source/AssetRipper.Processing/Scenes/OriginalPathProcessor.cs)
- [Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs](Source/AssetRipper.Processing/Scenes/SceneDefinitionProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateMachineConstantExtensions.cs)

</details>



This page documents the `LightingDataProcessor` system, which reconstructs Unity's baked lighting data from extracted game assets. This processor generates `ILightingDataAsset` objects that contain lightmaps, light probes, and renderer lightmap data for scenes with baked lighting.

For information about other asset reconstruction systems, see [Animation Processing](4.4.1), [Script and Assembly Processing](4.4.3), [Texture Processing](4.4.4), and [Audio Processing](4.4.5). For general processing pipeline information, see [2.3 Processing System]().

## Overview

The lighting data processor operates on a scene-by-scene basis, identifying scenes that contain baked lighting information and reconstructing the associated `ILightingDataAsset` objects. Unlike simpler asset types that can be directly exported, lighting data must be synthesized from multiple sources scattered throughout the scene:

- `ILightmapSettings`: Contains lightmap texture references and configuration [Source/AssetRipper.Processing/LightingDataProcessor.cs:46-50]().
- `IRenderSettings`: Contains ambient probe data and skybox reflections [Source/AssetRipper.Processing/LightingDataProcessor.cs:52-57]().
- `IRenderer` and `ITerrain` components: Contain lightmap UV coordinates and indices [Source/AssetRipper.Processing/LightingDataProcessor.cs:99-104]().
- `ILight` components: Contain baking output metadata [Source/AssetRipper.Processing/LightingDataProcessor.cs:105-107]().

The processor creates new `ILightingDataAsset` objects in a `ProcessedAssetCollection` and populates them with aggregated data from these sources [Source/AssetRipper.Processing/LightingDataProcessor.cs:37-38]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:1-110]()`

## Processing Architecture

### System Flow Diagram
This diagram illustrates the data flow from scene components into the generated `ILightingDataAsset`, linking natural language concepts to concrete code entities in `LightingDataProcessor`.

```mermaid
graph TB
    subgraph Input["SceneAssets"]
        LightmapSettings["ILightmapSettings<br/>(ClassID 157)"]
        RenderSettings["IRenderSettings<br/>(ClassID 104)"]
        SceneRenderers["IRendererComponents<br/>(ClassID 25)"]
        SceneTerrains["ITerrainComponents<br/>(ClassID 218)"]
        SceneLights["ILightComponents<br/>(ClassID 108)"]
    end
    
    subgraph Processor["LightingDataProcessor"]
        Process["Process(GameData gameData)<br/>LightingDataProcessor.cs"]
        CreateLDA["CreateLightingDataAsset()<br/>ProcessedAssetCollection"]
        SetEnlightenMapping["SetEnlightenSceneMapping()"]
        SetAmbient["SetBakedAmbientProbes()"]
        AddSkybox["AddSkyboxReflection()"]
        SetLightmaps["SetLightmaps()"]
        AddRenderer["AddRenderer(ILightingDataAsset, IRenderer)"]
        AddTerrain["AddTerrain(ILightingDataAsset, ITerrain)"]
        AddLight["AddLight(ILightingDataAsset, ILight)"]
        CreateEnlighten["CreateEnlightenData(UnityVersion)"]
    end
    
    subgraph Output["GeneratedAssets"]
        LightingDataAsset["ILightingDataAsset<br/>(ClassID 1120)"]
        ProcessedCollection["ProcessedAssetCollection<br/>Generated Lighting Data Assets"]
        SceneAsset["ISceneAsset<br/>(ClassID 1032)"]
    end
    
    Process --> CreateLDA
    LightmapSettings --> Process
    RenderSettings --> Process
    
    CreateLDA --> LightingDataAsset
    LightingDataAsset --> ProcessedCollection
    
    SetEnlightenMapping --> LightingDataAsset
    SetAmbient --> LightingDataAsset
    AddSkybox --> LightingDataAsset
    SetLightmaps --> LightingDataAsset
    CreateEnlighten --> LightingDataAsset
    
    SceneRenderers --> AddRenderer
    SceneTerrains --> AddTerrain
    SceneLights --> AddLight
    
    AddRenderer --> LightingDataAsset
    AddTerrain --> LightingDataAsset
    AddLight --> LightingDataAsset
    
    LightingDataAsset --> SceneAsset
```

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:34-128](), [Source/AssetRipper.Processing/LightingDataProcessor.cs:130-201]()`

## Core Components

### LightingDataProcessor Class

The `LightingDataProcessor` implements the `IAssetProcessor` interface and serves as the main orchestrator for lighting data reconstruction [Source/AssetRipper.Processing/LightingDataProcessor.cs:27-34](). It processes all scenes in the game data sequentially and in parallel where appropriate.

| Component | Type | Purpose |
|-----------|------|---------|
| `Process(GameData)` | Method | Main entry point that iterates through all scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:34-110](). |
| `lightmapSettingsDictionary` | `Dictionary<ILightmapSettings, SceneDefinition>` | Maps lightmap settings to their parent scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:39](). |
| `lightProbeDictionary` | `Dictionary<ILightProbes, SceneDefinition?>` | Tracks light probe sharing between scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:40](). |
| `lightingSettingsDictionary` | `Dictionary<ILightingSettings, SceneDefinition?>` | Tracks lighting settings sharing between scenes [Source/AssetRipper.Processing/LightingDataProcessor.cs:41](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:27-128]()`

### Asset Types

The processor interacts with multiple Unity asset types defined in source generation:

| Asset Type | ClassID | Role |
|------------|---------|------|
| `ILightmapSettings` | 157 | Container for lightmap configuration and texture references [Source/AssetRipper.Processing/LightingDataProcessor.cs:13](). |
| `IRenderSettings` | 104 | Contains ambient lighting and skybox data [Source/AssetRipper.Processing/LightingDataProcessor.cs:11](). |
| `ILightingDataAsset` | 1120 | Output asset containing all baked lighting data [Source/AssetRipper.Processing/LightingDataProcessor.cs:12](). |
| `IRenderer` | 25 | Provides lightmap UV coordinates and indices [Source/AssetRipper.Processing/LightingDataProcessor.cs:15](). |
| `ITerrain` | 218 | Provides terrain-specific lightmap data [Source/AssetRipper.Processing/LightingDataProcessor.cs:14](). |
| `ILight` | 108 | Provides light baking metadata [Source/AssetRipper.Processing/LightingDataProcessor.cs:11](). |
| `ILightProbes` | 258 | Contains light probe positions and coefficients [Source/AssetRipper.Processing/LightingDataProcessor.cs:16](). |
| `ILightingSettings` | 850595691 | Contains lighting workflow settings [Source/AssetRipper.Processing/LightingDataProcessor.cs:19](). |
| `ISceneAsset` | 1032 | Reference to the parent scene [Source/AssetRipper.Processing/LightingDataProcessor.cs:8](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:8-23]()`

## Processing Pipeline

### Sequence of Operations
The following sequence diagram details the invocation flow within `LightingDataProcessor.Process`.

```mermaid
sequenceDiagram
    participant GD as GameData
    participant LP as LightingDataProcessor
    participant PC as ProcessedAssetCollection
    participant Scene as SceneDefinition
    participant LDA as ILightingDataAsset
    
    GD->>LP: Process(GameData gameData)
    
    loop For each scene in gameBundle.Scenes
        LP->>Scene: Get ILightmapSettings
        alt Scene has lightmap settings
            LP->>Scene: Get IRenderSettings
            LP->>PC: CreateLightingDataAsset()
            PC-->>LDA: New ILightingDataAsset
            
            LP->>LDA: Set LightmapsMode
            LP->>LDA: CreateEnlightenData()
            LP->>LDA: SetEnlightenSceneMapping()
            LP->>LDA: SetBakedAmbientProbes()
            LP->>LDA: AddSkyboxReflection()
            LP->>LDA: SetLightmaps()
            LP->>LDA: SetScene()
            LP->>LDA: SetLightProbes()
            LP->>LDA: SetEnlightenDataVersion()
            
            loop For each renderer in scene.Assets
                LP->>LDA: AddRenderer(lightingDataAsset, renderer)
            end
            
            loop For each terrain in scene.Assets
                LP->>LDA: AddTerrain(lightingDataAsset, terrain)
            end
            
            loop For each light in scene.Assets
                LP->>LDA: AddLight(lightingDataAsset, light)
            end
        end
    end
```

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:34-128]()`

### Scene Identification

The processor identifies all scenes containing baked lighting by searching for `ILightmapSettings` assets within `gameData.GameBundle.Scenes` [Source/AssetRipper.Processing/LightingDataProcessor.cs:43-46](). Only scenes can contain these assets, as established during asset collection structuring.

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:43-57]()`

### Asset Creation and Data Population

For each valid scene, the processor creates a new `ILightingDataAsset` in a `ProcessedAssetCollection` named "Generated Lighting Data Assets" [Source/AssetRipper.Processing/LightingDataProcessor.cs:37-38]().

| Step | Method | Data Source | Purpose |
|------|--------|-------------|---------|
| 1 | `LightmapsMode` assignment | `ILightmapSettings.LightmapsMode` | Sets directional/non-directional mode [Source/AssetRipper.Processing/LightingDataProcessor.cs:84](). |
| 2 | `CreateEnlightenData()` | Synthetic | Generates empty Enlighten bundle data [Source/AssetRipper.Processing/LightingDataProcessor.cs:85](). |
| 3 | `SetEnlightenSceneMapping()` | `ILightmapSettings.EnlightenSceneMapping` | Maps renderers to Enlighten systems [Source/AssetRipper.Processing/LightingDataProcessor.cs:87](). |
| 4 | `SetBakedAmbientProbes()` | `IRenderSettings.AmbientProbe*` | Sets global ambient lighting [Source/AssetRipper.Processing/LightingDataProcessor.cs:88](). |
| 5 | `AddSkyboxReflection()` | `IRenderSettings.GeneratedSkyboxReflection` | Adds skybox cubemap reference [Source/AssetRipper.Processing/LightingDataProcessor.cs:89](). |
| 6 | `SetLightmaps()` | `ILightmapSettings.Lightmaps` | Copies lightmap texture references [Source/AssetRipper.Processing/LightingDataProcessor.cs:90](). |
| 7 | `SetScene()` | `SceneDefinition` | Creates scene asset reference [Source/AssetRipper.Processing/LightingDataProcessor.cs:91](). |
| 8 | `SetLightProbes()` | `ILightmapSettings.LightProbes` | Links light probe data [Source/AssetRipper.Processing/LightingDataProcessor.cs:92](). |
| 9 | `SetEnlightenDataVersion()` | Constant | Sets version to `112` [Source/AssetRipper.Processing/LightingDataProcessor.cs:93](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:78-94]()`

## Renderer and Terrain Data Collection

### Renderer Processing

The processor extracts lightmap indices and UV coordinates from `IRenderer` components via `AddRenderer` [Source/AssetRipper.Processing/LightingDataProcessor.cs:130-156](). The lightmap index is retrieved using `renderer.GetLightmapIndex()` [Source/AssetRipper.Processing/LightingDataProcessor.cs:133]().

**Important Note:** The `LightmapIndexDynamic` field is explicitly set to `ushort.MaxValue` (`-1`) because non-negative dynamic indices have been observed to cause Unity Editor crashes [Source/AssetRipper.Processing/LightingDataProcessor.cs:146-147]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:130-156]()`

### Terrain Processing

Terrain components follow a similar pattern in `AddTerrain` but include additional terrain-specific UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:158-186]().

| Field | Source | Purpose |
|-------|--------|---------|
| `LightmapIndex` | `ITerrain.LightmapIndex` | Index into lightmap array [Source/AssetRipper.Processing/LightingDataProcessor.cs:169](). |
| `LightmapST` | `ITerrain.LightmapTilingOffset` | UV tiling and offset [Source/AssetRipper.Processing/LightingDataProcessor.cs:175](). |
| `TerrainDynamicUVST` | `ITerrain.DynamicUVST` | Terrain-specific UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:176](). |
| `TerrainChunkDynamicUVST` | `ITerrain.ChunkDynamicUVST` | Per-chunk UV data [Source/AssetRipper.Processing/LightingDataProcessor.cs:177](). |

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:158-186]()`

## EnlightenData Generation

Unity's Enlighten middleware stores precomputed data in a proprietary format. Since this data is not easily reconstructed from binary raw streams, AssetRipper generates a synthetic, empty bundle file structure [Source/AssetRipper.Processing/LightingDataProcessor.cs:85]().

Sources: `[Source/AssetRipper.Processing/LightingDataProcessor.cs:85]()`

## Editor Format Conversion

During processing, lighting-related assets are updated by editor processors and extension methods to include fields expected by the Unity Editor that are missing from compiled release builds.

- `ILightingSettings` are populated with default baking parameters using `ConvertToEditorFormat()` [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:85-143]().
- `ILightmapEditorSettings` are reset to defaults to ensure project compatibility [Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:13-83]().
- `ILightmapSettings` get their `GIWorkflowMode` configured properly [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs:8-19]().

Sources: `[Source/AssetRipper.SourceGenerated.Extensions/LightmapEditorSettingsExtensions.cs:13-143](), [Source/AssetRipper.SourceGenerated.Extensions/LightmapSettingsExtensions.cs:8-19]()`

---

