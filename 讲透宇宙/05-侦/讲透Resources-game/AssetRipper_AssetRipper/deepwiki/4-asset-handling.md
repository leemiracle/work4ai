<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 4 Asset Handling · fetched 2026-11-16 -->

# Asset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AnimatorControllers/AnimatorControllerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs](Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Terrains/TerrainYamlExportCollection.cs)
- [Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs](Source/AssetRipper.GUI.Web/Pages/Assets/VideoTab.cs)
- [Source/AssetRipper.Processing/MainAssetProcessor.cs](Source/AssetRipper.Processing/MainAssetProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/VideoClipExtensions.cs)

</details>



This page provides a high-level overview of how AssetRipper processes different Unity asset types throughout the complete pipeline—from binary file import, through specialized processing transformations, to final export in various formats. For configuration settings related to asset processing, see [Configuration System](#5). For import mechanics, see [Import System](#2.2), and for export orchestration, see [Export System](#2.4).

## Asset Processing Pipeline Overview

AssetRipper handles Unity assets through an organized multi-stage pipeline where specific asset types undergo targeted preparation. The processing system utilizes dedicated classes like `MainAssetProcessor` [Source/AssetRipper.Processing/MainAssetProcessor.cs:12-48]() to pair primary assets with their dependencies, such as font materials and terrain textures.

Title: "Asset Processing and Code Entities"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawBinary["Raw Game Files"]
        ProcessedProject["Exported Unity Project"]
    end

    subgraph "CodeEntitySpace"
        MainAssetProcessor["MainAssetProcessor<br/>Process(GameData gameData)"]
        AudioMixerExportCollection["AudioMixerExportCollection<br/>Asset Collection & Patching"]
        YamlShaderExportCollection["YamlShaderExportCollection<br/>Shader Registration"]
    end

    RawBinary --> MainAssetProcessor
    MainAssetProcessor --> AudioMixerExportCollection
    MainAssetProcessor --> YamlShaderExportCollection
    YamlShaderExportCollection --> ProcessedProject
```
**Sources:**
- [Source/AssetRipper.Processing/MainAssetProcessor.cs:12-48]()
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs:9-22]()
- [Source/AssetRipper.Export.UnityProjects/Shaders/YamlShaderExportCollection.cs:7-13]()

## Asset Type Classification System

AssetRipper groups Unity assets into distinct categories to apply correct serialization rules, helper extensions via `AssetRipper.SourceGenerated.Extensions`, and exporter modules.

For a comprehensive catalog of supported ClassIDs and their respective extension helpers, see [Supported Asset Types](#4.1). For version compatibility rules, see [Unity Version Compatibility](#4.2).

**Sources:**
- [Source/AssetRipper.SourceGenerated.Extensions/FontExtensions.cs:11-39]()

## Specialized Asset Processors

Complex Unity asset types require specialized processing to reconstruct data structures that are not directly stored in a standard exportable format. 

Title: "Specialized Asset Processing Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AudioAsset["Audio Mixer Data"]
        VideoAsset["Video Clip Data"]
        FontAsset["Font Asset Data"]
    end

    subgraph "CodeEntitySpace"
        AudioMixerExportCollection["AudioMixerExportCollection<br/>AudioMixerExportCollection(...)"]
        VideoClipExporter["VideoClipExporter<br/>TryCreateCollection(...)"]
        FontAssetExportCollection["FontAssetExportCollection<br/>CreateImporter(...)"]
    end

    AudioAsset --> AudioMixerExportCollection
    VideoAsset --> VideoClipExporter
    FontAsset --> FontAssetExportCollection
```
**Sources:**
- [Source/AssetRipper.Export.UnityProjects/AudioMixers/AudioMixerExportCollection.cs:9-22]()
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/VideoClipExporter.cs:7-21]()
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/FontAssetExportCollection.cs:15-32]()

### Animation Processing
Animations, animators, and states require dedicated collection builders and state machine evaluation. For details on how controllers, clips, and blend trees are reconstructed, see [Animation Processing](#4.4.1).

### Lighting Data Processing
Lighting data assets, lightmaps, and probes require specialized collection handling. For details, see [Lighting Data Processing](#4.4.2).

### Script and Assembly Processing
MonoBehaviours and scripts involve complex script type resolution and assembly mapping. For details, see [Script and Assembly Processing](#4.4.3).

### Texture Processing
Textures undergo decoding, format conversion, and importer generation. For details, see [Texture Processing](#4.4.4).

### Audio Processing
Audio mixers, clips, and sample banks are decoded or restructured with appropriate editor postprocessors. For details, see [Audio Processing](#4.4.5).

## Child Pages

- [Supported Asset Types](#4.1) — Unity ClassIDs AssetRipper can process, organized by category, and the SourceGenerated.Extensions helpers for each.
- [Unity Version Compatibility](#4.2) — Supported Unity version range, version-specific serialization via type trees, UnityVersion struct usage, version changing, known compatibility issues.
- [Export Formats](#4.3) — Reference of export format options per asset type: audio, images, scripts, shaders, meshes/GLB, terrains, sprites.
- [Special Asset Processors](#4.4) — Overview of complex asset types requiring reconstruction. Links to grandchild pages for animations, lighting, scripts, textures, and audio.

---

