<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 6 Export System · fetched 2026-11-16 -->

# Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudioFBXNative/api.cpp](AssetStudioFBXNative/api.cpp)
- [AssetStudioFBXNative/api.h](AssetStudioFBXNative/api.h)
- [AssetStudioFBXNative/asfbx_anim_context.cpp](AssetStudioFBXNative/asfbx_anim_context.cpp)
- [AssetStudioFBXNative/asfbx_anim_context.h](AssetStudioFBXNative/asfbx_anim_context.h)
- [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs](AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs)
- [AssetStudioFBXWrapper/FbxExporterContext.cs](AssetStudioFBXWrapper/FbxExporterContext.cs)
- [AssetStudioGUI/ExportOptions.Designer.cs](AssetStudioGUI/ExportOptions.Designer.cs)
- [AssetStudioGUI/ExportOptions.cs](AssetStudioGUI/ExportOptions.cs)
- [AssetStudioGUI/Exporter.cs](AssetStudioGUI/Exporter.cs)
- [AssetStudioGUI/Properties/Settings.Designer.cs](AssetStudioGUI/Properties/Settings.Designer.cs)
- [AssetStudioGUI/Properties/Settings.settings](AssetStudioGUI/Properties/Settings.settings)
- [AssetStudioUtility/ModelExporter.cs](AssetStudioUtility/ModelExporter.cs)

</details>



The Export System in AssetStudio is responsible for converting Unity's internal asset formats into standard file formats that can be used by external applications. This system handles the conversion and export of various asset types including textures, audio clips, 3D models, shaders, and more.

For information about export options and settings, see [Export Options](#6.1).
For specific details about FBX export functionality, see [FBX Export](#6.2).

## System Architecture

The Export System is centered around the `Exporter` static class in the AssetStudioGUI namespace, which provides specialized methods for exporting different types of assets.

```mermaid
graph TD
    subgraph "Export System Overview"
        User["User"] -->|"Selects assets"| AssetList["Asset List"]
        AssetList -->|"Invokes"| ExportMethod["ExportConvertFile()"]
        ExportMethod -->|"Determines type"| ExportHandler["Type-Specific Export Handler"]
        ExportOptions["Export Options"] -->|"Configures"| ExportHandler
        ExportHandler -->|"Writes"| Files["Exported Files"]
    end
```

Sources: [AssetStudioGUI/Exporter.cs:346-377]()

The system follows a type-based dispatch pattern where the main method `ExportConvertFile` determines the asset type and calls the appropriate specialized export method.

## Asset Type Support and Export Handlers

The Export System supports various asset types, each with specialized handling:

| Asset Type | Export Handler | Output Format |
|------------|---------------|---------------|
| Texture2D | `ExportTexture2D` | PNG, JPEG, BMP, TGA, or raw texture (.tex) |
| AudioClip | `ExportAudioClip` | WAV or original format |
| Shader | `ExportShader` | .shader text file |
| TextAsset | `ExportTextAsset` | Text file with original extension if available |
| MonoBehaviour | `ExportMonoBehaviour` | JSON |
| Font | `ExportFont` | TTF or OTF |
| Mesh | `ExportMesh` | OBJ |
| VideoClip | `ExportVideoClip` | Original format |
| MovieTexture | `ExportMovieTexture` | OGV |
| Sprite | `ExportSprite` | PNG, JPEG, BMP, or TGA |
| Animator | `ExportAnimator` | FBX |

Sources: [AssetStudioGUI/Exporter.cs:12-249]()

## Type-Specific Export Workflows

The export process varies by asset type but follows a general pattern:

```mermaid
flowchart TD
    Start["Export Request"] --> TypeCheck{"Determine Asset Type"}
    TypeCheck --> |"Texture2D"| TextureExport["ExportTexture2D"]
    TypeCheck --> |"AudioClip"| AudioExport["ExportAudioClip"]
    TypeCheck --> |"Mesh"| MeshExport["ExportMesh"]
    TypeCheck --> |"Animator"| AnimatorExport["ExportAnimator"]
    TypeCheck --> |"Other Types"| OtherExport["Other Export Handlers"]
    
    subgraph "Common Export Flow"
        PrepareExport["Get Export Path"] --> 
        ConvertAsset["Convert Asset (if needed)"] -->
        WriteFile["Write to File"] -->
        ReturnResult["Return Success/Failure"]
    end
    
    TextureExport --> PrepareExport
    AudioExport --> PrepareExport
    MeshExport --> PrepareExport
    AnimatorExport --> PrepareExport
    OtherExport --> PrepareExport
```

Sources: [AssetStudioGUI/Exporter.cs:346-377]()

### Texture Export Workflow

For textures, the export process depends on conversion settings:

```mermaid
flowchart TD
    Start["ExportTexture2D"] --> ConversionCheck{"convertTexture enabled?"}
    ConversionCheck -->|"Yes"| GetPath1["Get path with image extension"]
    ConversionCheck -->|"No"| GetPath2["Get path with .tex extension"]
    
    GetPath1 --> Convert["Convert to image"]
    Convert --> Success{"Conversion successful?"}
    Success -->|"No"| Failure["Return false"]
    Success -->|"Yes"| WriteImage["Write converted image"]
    
    GetPath2 --> WriteRaw["Write raw texture data"]
    
    WriteImage --> ReturnTrue["Return true"]
    WriteRaw --> ReturnTrue
    Failure --> End["End"]
    ReturnTrue --> End
```

Sources: [AssetStudioGUI/Exporter.cs:12-39]()

### Audio Export Workflow

For audio, the system can convert to WAV or keep the original format:

```mermaid
flowchart TD
    Start["ExportAudioClip"] --> DataCheck{"Has audio data?"}
    DataCheck -->|"No"| Failure["Return false"]
    DataCheck -->|"Yes"| ConversionCheck{"Convert to WAV?"}
    
    ConversionCheck -->|"Yes & Supported"| WAVPath["Get path with .wav extension"]
    ConversionCheck -->|"No or Not Supported"| OrigPath["Get path with original extension"]
    
    WAVPath --> ConvertWAV["Convert to WAV"]
    ConvertWAV --> WriteWAV["Write WAV data"]
    
    OrigPath --> WriteOrig["Write original audio data"]
    
    WriteWAV --> ReturnTrue["Return true"]
    WriteOrig --> ReturnTrue
    Failure --> End["End"]
    ReturnTrue --> End
```

Sources: [AssetStudioGUI/Exporter.cs:41-64]()

### 3D Model Export Workflows

3D models and animations use a more complex export chain, especially for FBX:

```mermaid
flowchart TD
    Start["Export 3D Asset"] --> ExportType{"Asset Type"}
    
    ExportType -->|"Mesh"| MeshExport["ExportMesh to OBJ"]
    MeshExport --> BuildOBJ["Build OBJ text content"] --> WriteOBJ["Write OBJ file"]
    
    ExportType -->|"Animator/GameObject"| FBXExport["Export to FBX"]
    FBXExport --> ModelConverter["Create ModelConverter"]
    ModelConverter --> ExportFbx["Call ModelExporter.ExportFbx"]
    ExportFbx --> FbxContext["Initialize FbxExporterContext"]
    FbxContext --> ExportComplete["Export Complete"]
    
    WriteOBJ --> ReturnResult["Return Result"]
    ExportComplete --> ReturnResult
```

Sources: [AssetStudioGUI/Exporter.cs:127-207](), [AssetStudioGUI/Exporter.cs:277-308]()

## Export Path Handling

The Export System uses `TryExportFile` to determine appropriate export paths, handling file naming conflicts:

1. First attempts to use the asset name with the appropriate extension
2. If that file exists, adds the asset's unique ID to the filename
3. Returns false if even that fails (extremely rare)

Sources: [AssetStudioGUI/Exporter.cs:259-275]()

## Export Configuration

The export process is configured through settings that control:

- Texture conversion (enabled/disabled and format)
- Audio conversion (to WAV)
- Extension name restoration for TextAssets
- FBX export options (format, version, filtering, etc.)

These settings are managed via the `ExportOptions` dialog and stored in application settings.

```mermaid
flowchart TD
    ExportOptions["ExportOptions Dialog"] -->|"User configures"| AppSettings["Application Settings"]
    AppSettings -->|"Stored in"| Settings["Properties.Settings.Default"]
    Settings -->|"Read by"| Exporter["Exporter methods"]
    
    subgraph "Configuration Categories"
        General["General Options"]
        Texture["Texture Options"]
        Audio["Audio Options"]
        FBX["FBX Options"]
    end
    
    ExportOptions --- General
    ExportOptions --- Texture
    ExportOptions --- Audio
    ExportOptions --- FBX
```

Sources: [AssetStudioGUI/ExportOptions.cs:1-80](), [AssetStudioGUI/Properties/Settings.Designer.cs:1-278]()

## FBX Export Pipeline

For 3D models and animations, the FBX export pipeline is more complex and involves multiple components:

```mermaid
flowchart TD
    ExportRequest["Export Request"] --> Exporter["Exporter.ExportAnimator/GameObject"]
    Exporter --> ModelConverter["Create ModelConverter"]
    Exporter --> ModelExporter["Call ModelExporter.ExportFbx"]
    
    ModelExporter --> FbxContext["Create FbxExporterContext"]
    FbxContext --> Initialize["Initialize FBX SDK"]
    Initialize --> ExportFrames["Export Frames/Hierarchy"]
    ExportFrames --> SetupJoints["Setup Joints/Bones"]
    SetupJoints --> ExportMeshes["Export Meshes"]
    ExportMeshes --> ExportMaterials["Export Materials/Textures"]
    ExportMaterials --> ExportAnims["Export Animations"]
    ExportAnims --> ExportBlendShapes["Export Blend Shapes"]
    ExportBlendShapes --> WriteFile["Write FBX File"]
```

The FBX export uses a wrapper around the Autodesk FBX SDK via P/Invoke interfaces to native code.

Sources: [AssetStudioGUI/Exporter.cs:277-326](), [AssetStudioFBXWrapper/FbxExporterContext.cs:9-640](), [AssetStudioUtility/ModelExporter.cs:1-11]()

## Integration With Other Systems

The Export System integrates with other AssetStudio systems:

```mermaid
flowchart TD
    GUI["GUI System"] -->|"Provides UI"| UserSelection["User Selects Assets"]
    UserSelection -->|"Triggers"| ExportSystem["Export System"]
    
    AssetLoading["Asset Loading System"] -->|"Provides"| AssetObjects["Asset Objects"]
    AssetObjects -->|"Used by"| ExportSystem
    
    ExportSystem -->|"Converts via"| Converters["Asset Conversion System"]
    ExportSystem -->|"Writes"| Files["Exported Files"]
    
    Config["Export Configuration"] -->|"Configures"| ExportSystem
```

The Export System is the final step in the AssetStudio workflow, transforming internal Unity assets into standard formats that can be used in other applications.

Sources: [AssetStudioGUI/Exporter.cs:1-386]()

## Code Structure

The Export System is primarily implemented in the following files:

- `AssetStudioGUI/Exporter.cs`: Main export functionality
- `AssetStudioGUI/ExportOptions.cs`: Export settings UI
- `AssetStudioGUI/Properties/Settings.Designer.cs`: Settings storage
- `AssetStudioFBXWrapper/FbxExporterContext.cs`: FBX export wrapper
- `AssetStudioUtility/ModelExporter.cs`: High-level FBX export interface
- `AssetStudioFBXNative/` files: Native FBX SDK interface

The `Exporter` class contains specialized export methods for each asset type, which are dispatched by `ExportConvertFile` based on the asset's type.

---

