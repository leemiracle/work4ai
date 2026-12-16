<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · extra page Audio Processing · fetched 2026-11-16 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs](Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs)
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs](Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs)
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs](Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/AudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Audio/NativeAudioExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs](Source/AssetRipper.Export.UnityProjects/DeletedAssets/DeletedAssetsExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Miscellaneous/TextAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Shaders/ShaderExportCollection.cs)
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



## Purpose and Scope

This document covers AssetRipper's audio processing subsystem, which handles two distinct operations: (1) reconstruction of `AudioMixer` assets from serialized constant data during the processing phase via `AudioMixerProcessor`, and (2) decoding and conversion of `AudioClip` assets into standard formats (WAV, OGG, FSB) during the export phase via `AudioClipDecoder` and associated exporter classes.

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-32]()
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-17]()

## Audio Processing Pipeline Overview

Audio processing in AssetRipper consists of two independent pipelines that execute at different stages of the extraction workflow.

Title: "Audio Processing Pipeline Architecture"
```mermaid
graph TB
    subgraph "Processing_Phase"
        RawMixer["IAudioMixer"] --> MixerProcessor["AudioMixerProcessor.Process"]
        MixerProcessor --> ReconstructedMixer["IAudioMixer"]
        MixerProcessor --> Groups["IAudioMixerGroupController[]"]
        MixerProcessor --> Effects["IAudioMixerEffectController[]"]
        MixerProcessor --> Snapshots["IAudioMixerSnapshot[]"]
    end
    
    subgraph "Export_Phase"
        RawClip["IAudioClip"] --> ClipDecoder["AudioClipDecoder.TryDecode"]
        ClipDecoder --> DecodedData["byte[] + fileExtension"]
        
        DecodedData --> ClipExporter["AudioClipExporter"]
        ClipExporter --> ClipCollection["AudioClipExportCollection"]
        DecodedData --> PrimaryExtractor["AudioContentExtractor"]
    end
```

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-54]()
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:12-34]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-25]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]()

## AudioMixer Reconstruction

The `AudioMixerProcessor` transforms serialized `AudioMixerConstant` data into editable Unity assets [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:26-54](). This reconstruction is necessary because Unity stores mixer data in a compact constant format at build time, which must be expanded back into the object graph structure expected by the Unity Editor.

### Reconstruction Architecture

Title: "AudioMixerProcessor Subroutine Flow"
```mermaid
graph TB
    Mixer["IAudioMixer"] --> Constant["IAudioMixerConstant"]
    Constant --> IndexTable["GuidIndexTable"]
    
    Constant --> GroupProcessor["ProcessAudioMixerGroups"]
    Constant --> EffectProcessor["ProcessAudioMixerEffects"]
    Constant --> SnapshotProcessor["ProcessAudioMixerSnapshots"]
    
    GroupProcessor --> IndexTable
    EffectProcessor --> IndexTable
    SnapshotProcessor --> IndexTable
    
    GroupProcessor --> Groups["IAudioMixerGroupController[]"]
    EffectProcessor --> Effects["IAudioMixerEffectController[]"]
    SnapshotProcessor --> Snapshots["IAudioMixerSnapshot[]"]
    
    Groups --> MixerFinalizer["ProcessAudioMixer"]
    Effects --> MixerFinalizer
    Snapshots --> MixerFinalizer
```

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:56-71]()

### AudioMixer Groups and Effects

Group reconstruction maps `GroupConstant` data to `IAudioMixerGroupController` instances. The processor populates volume, pitch, and send parameters by linking indices to GUIDs through a `GuidIndexTable` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:73-101]().

Effect reconstruction involves:
1. **Creation**: Instantiating `IAudioMixerEffectController` objects marked with `HideFlags.HideInHierarchy` and `HideFlags.HideInInspector` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-120]().
2. **Naming**: Built-in effects use `AudioEffectDefinitions.EffectTypeToName`, while plugin effects are parsed from `PluginEffectNameBuffer` [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:135-147]().
3. **Attenuation Injection**: The processor manually appends an `Attenuation` effect if one is missing, as Unity often strips these during build-time serialization [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:171-177]().

Sources:
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:73-101]()
- [Source/AssetRipper.Processing/AudioMixers/AudioMixerProcessor.cs:115-177]()

## AudioClip Decoding and Conversion

The `AudioClipDecoder` is the primary utility class for extracting raw audio data from `IAudioClip` assets [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:10-17](). It handles multiple legacy and modern Unity audio formats, including FSB5 sound banks.

### Decoding Logic

Title: "AudioClipDecoder Magic Byte Routing"
```mermaid
graph TD
    Input["IAudioClip"] --> RawData["AudioClipDecoder.GetAudioData"]
    RawData --> MagicCheck{"CheckMagic"}
    
    MagicCheck -->|FSB5| FSB5["FsbLoader.TryLoadFsbFromByteArray"]
    MagicCheck -->|IMPM| IMPM["FmodSoundType.It"]
    MagicCheck -->|Extended Module:| XM["FmodSoundType.Xm"]
    MagicCheck -->|SCRM| S3M["FmodSoundType.S3m"]
    MagicCheck -->|M.K. / 4CHN| MOD["FmodSoundType.Mod"]
    
    FSB5 --> Rebuild["RebuildAsStandardFileFormat"]
    IMPM --> RawExport["Return Raw Data"]
    XM --> RawExport
    S3M --> RawExport
    MOD --> RawExport
```

Sources:
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:12-111]()

### Audio Format Handling Table

| Format | Magic Bytes | Extension | Decoding Method |
|--------|-------------|-----------|-----------------|
| **FSB5** | `FSB5` | Varies | `FsbLoader.TryLoadFsbFromByteArray` [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:35-40]() |
| **IT** | `IMPM` | `.it` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:65-71]() |
| **XM** | `Extended Module:` | `.xm` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:72-78]() |
| **S3M** | `SCRM` (at offset 156) | `.s3m` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:80-86]() |
| **MOD** | `M.K.` / `4CHN` | `.mod` | Raw extraction [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:88-101]() |

Sources:
- [Source/AssetRipper.Export.Modules.Audio/AudioClipDecoder.cs:35-101]()

## Export Integration

Audio assets are exported via specialized `ExportCollection` implementations depending on whether the target is a full Unity project or primary asset content.

### Unity Project Export
1. **AudioClipExporter**: Orchestrates audio clip export by calling `AudioClipDecoder.TryDecode` and evaluating `AudioExportFormat.PreferWav` configurations [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-45]().
2. **AudioClipExportCollection**: Manages file writing and OGG-to-WAV conversion when `PreferWav` is enabled [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:8-44]().

### Primary Content Export
1. **AudioContentExtractor**: Facilitates direct content extraction without Unity metadata [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]().
2. **AudioExportCollection**: Validates non-empty audio payloads and writes raw byte streams to disk [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs:7-53]().

Sources:
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExporter.cs:9-55]()
- [Source/AssetRipper.Export.UnityProjects/Audio/AudioClipExportCollection.cs:8-50]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioExportCollection.cs:7-53]()
- [Source/AssetRipper.Export.PrimaryContent/Audio/AudioContentExtractor.cs:5-13]()

---

