<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 8 Project Architecture · fetched 2026-11-16 -->

# Project Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj](AssetStudio.PInvoke/AssetStudio.PInvoke.csproj)
- [AssetStudio.sln](AssetStudio.sln)
- [AssetStudio/AssetStudio.csproj](AssetStudio/AssetStudio.csproj)
- [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj](AssetStudioFBXNative/AssetStudioFBXNative.vcxproj)
- [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj](AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj)
- [AssetStudioGUI/AssetStudioGUI.csproj](AssetStudioGUI/AssetStudioGUI.csproj)
- [AssetStudioGUI/Libraries/OpenTK.WinForms.dll](AssetStudioGUI/Libraries/OpenTK.WinForms.dll)
- [AssetStudioUtility/AssetStudioUtility.csproj](AssetStudioUtility/AssetStudioUtility.csproj)
- [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj](Texture2DDecoderNative/Texture2DDecoderNative.vcxproj)
- [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj](Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj)

</details>



This document provides a comprehensive overview of the AssetStudio project architecture, detailing how the various components are organized and interact with each other. For information about specific native integration details, see [Native Integration](#8.1).

## Solution Structure

AssetStudio is organized as a multi-project solution with clearly defined responsibilities:

```mermaid
graph TD
    subgraph "Core Libraries"
        AssetStudio["AssetStudio - Core Asset Handling"]
        AssetStudioPInvoke["AssetStudio.PInvoke - Native Interop"]
    end
    
    subgraph "Native Integration"
        Texture2DWrapper["Texture2DDecoderWrapper - Decoder C# API"]
        FBXWrapper["AssetStudioFBXWrapper - FBX C# API"]
        Texture2DNative["Texture2DDecoderNative - C++ Decoder"]
        FBXNative["AssetStudioFBXNative - C++ FBX SDK"]
    end
    
    subgraph "Utility and Application"
        AssetStudioUtility["AssetStudioUtility - Common Utilities"]
        AssetStudioGUI["AssetStudioGUI - UI Application"]
    end
    
    AssetStudioGUI -->|"References"| AssetStudioUtility
    AssetStudioGUI -->|"References"| AssetStudio
    AssetStudioUtility -->|"References"| AssetStudio
    AssetStudioUtility -->|"References"| Texture2DWrapper
    AssetStudioUtility -->|"References"| FBXWrapper
    AssetStudioUtility -->|"References"| AssetStudioPInvoke
    Texture2DWrapper -->|"References"| AssetStudioPInvoke
    FBXWrapper -->|"References"| AssetStudioPInvoke
    FBXWrapper -->|"References"| AssetStudio
    Texture2DWrapper -.->|"P/Invoke Calls"| Texture2DNative
    FBXWrapper -.->|"P/Invoke Calls"| FBXNative
```

Sources: [AssetStudio.sln:1-141](), [AssetStudio/AssetStudio.csproj:1-22](), [AssetStudioGUI/AssetStudioGUI.csproj:1-84](), [AssetStudioUtility/AssetStudioUtility.csproj:1-24](), [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj:1-13]()

### Project Roles and Responsibilities

| Project | Description | Primary Responsibilities |
|---------|-------------|---------------------|
| AssetStudio | Core asset handling library | Asset data structures, file parsing, serialization |
| AssetStudio.PInvoke | Platform invoke utilities | Safe native interop with C++ libraries |
| AssetStudioFBXWrapper | FBX SDK C# wrapper | C# API for FBX model export functionality |
| AssetStudioUtility | Utility functions | Asset conversion, export helpers, image processing |
| AssetStudioGUI | Windows Forms application | User interface, interactive preview, asset export |
| Texture2DDecoderWrapper | Texture decoder C# wrapper | C# API for texture format conversion |
| AssetStudioFBXNative | Native FBX integration | C++ implementation of FBX export using Autodesk SDK |
| Texture2DDecoderNative | Native texture decoding | C++ implementation of texture format decoders |

Sources: [AssetStudio/AssetStudio.csproj:1-22](), [AssetStudioGUI/AssetStudioGUI.csproj:1-84](), [AssetStudioUtility/AssetStudioUtility.csproj:1-24](), [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj:1-202](), [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:1-207]()

## Core Components and Classes

The main classes in AssetStudio and their relationships:

```mermaid
graph TD
    subgraph "GUI Layer"
        ASGF["AssetStudioGUIForm - Main UI"]
        Studio["Studio - Orchestration"]
    end
    
    subgraph "Asset Loading"
        AM["AssetsManager - Load Management"]
        SF["SerializedFile - Asset Parser"]
        BF["BundleFile - Bundle Parser"]
        FR["FileReader - Binary Reading"]
        IH["ImportHelper - Utility Methods"]
    end
    
    subgraph "Asset Types"
        BaseObj["Object - Base Asset Class"]
        T2D["Texture2D"]
        Mesh["Mesh"]
        AC["AnimationClip"]
        MB["MonoBehaviour"]
        Shader["Shader"]
        Sprite["Sprite"]
    end
    
    subgraph "Conversion/Export"
        Exporter["Exporter - Export Management"]
        ModelExp["ModelExporter - 3D Export"]
        TextureExp["TextureExporter - Image Export"]
        MC["ModelConverter - FBX Conversion"]
        TTH["TypeTreeHelper - Type Handling"]
        SH["SpriteHelper - Sprite Processing"]
    end
    
    ASGF -->|"Uses"| Studio
    Studio -->|"Uses"| AM
    AM -->|"Loads"| SF
    AM -->|"Loads"| BF
    AM -->|"Uses"| IH
    SF -->|"Uses"| FR
    BF -->|"Uses"| FR
    SF -->|"Creates"| BaseObj
    BaseObj -->|"Inherits"| T2D
    BaseObj -->|"Inherits"| Mesh
    BaseObj -->|"Inherits"| AC
    BaseObj -->|"Inherits"| MB
    BaseObj -->|"Inherits"| Shader
    BaseObj -->|"Inherits"| Sprite
    Studio -->|"Uses"| Exporter
    Exporter -->|"Uses"| ModelExp
    MC -->|"Processes"| Mesh
    SH -->|"Processes"| Sprite
    TTH -->|"Processes"| MB
```

Sources: Key Systems and Class Relationships diagram from the problem description

### Asset Loading Pipeline

The asset loading process follows these steps:

```mermaid
flowchart TD
    Start(["File Selection"]) --> LoadMethod{"Load Method"}
    LoadMethod -->|"LoadFiles"| Files["Files Path Array"]
    LoadMethod -->|"LoadFolder"| Folder["Directory Path"]
    
    Files --> ProcessSplit["ProcessingSplitFiles"]
    Folder --> MergeSplit["MergeSplitAssets"]
    
    ProcessSplit --> Load["Load"]
    MergeSplit --> Load
    
    Load --> ForEach["For Each File"]
    ForEach --> LoadFile["LoadFile"]
    LoadFile --> DetectFileType{"Detect File Type"}
    
    DetectFileType -->|"AssetsFile"| LoadAssetsFile
    DetectFileType -->|"BundleFile"| LoadBundleFile
    DetectFileType -->|"WebFile"| LoadWebFile
    DetectFileType -->|"GZipFile"| DecompressGZip
    DetectFileType -->|"BrotliFile"| DecompressBrotli
    DetectFileType -->|"ZipFile"| LoadZipFile
    
    LoadAssetsFile --> ReadAssets
    LoadBundleFile --> ReadAssets
    LoadWebFile --> ReadAssets
    DecompressGZip --> LoadFile
    DecompressBrotli --> LoadFile
    LoadZipFile --> LoadFile
    
    ReadAssets["ReadAssets"] --> ProcessAssets["ProcessAssets"]
    ProcessAssets --> End(["Loaded Assets"])
```

Sources: Asset Loading Pipeline diagram from the problem description

## Asset Extraction and Conversion

The asset extraction and conversion workflow:

```mermaid
graph LR
    subgraph "User Interface"
        AssetListView["Asset List View"]
        PreviewPanel["Preview Panel"]
        ExportButton["Export Button"]
    end
    
    subgraph "Business Logic Layer"
        PreviewAsset["PreviewAsset Method"]
        ExportConvertFile["ExportConvertFile Method"]
        ConvertToType{"Asset Type Conversion"}
    end
    
    subgraph "Asset-Specific Handlers"
        PreviewTexture["PreviewTexture2D"]
        PreviewMesh["PreviewMesh"]
        PreviewAudio["PreviewAudioClip"]
        PreviewShader["PreviewShader"]
        
        ExportTexture["ExportTexture2D"]
        ExportMesh["ExportMesh"]
        ExportAudio["ExportAudioClip"]
        ExportShader["ExportShader"]
        ExportAnimator["ExportAnimator"]
    end
    
    subgraph "Conversion Tools"
        T2DConverter["Texture2DConverter"]
        ModelConverter["ModelConverter"]
        AudioConverter["AudioClipConverter"]
        ShaderConverter["ShaderConverter"]
    end
    
    subgraph "Native Integration"
        FbxExporter["FbxExporterContext"]
        TextureDecoder["Texture2DDecoderNative"]
    end
    
    AssetListView -->|"Select Asset"| PreviewPanel
    PreviewPanel -->|"Display Asset"| PreviewAsset
    ExportButton -->|"Export Asset"| ExportConvertFile
    
    PreviewAsset -->|"By Type"| ConvertToType
    ExportConvertFile -->|"By Type"| ConvertToType
    
    ConvertToType -->|"Texture2D"| PreviewTexture
    ConvertToType -->|"Mesh"| PreviewMesh
    ConvertToType -->|"AudioClip"| PreviewAudio
    ConvertToType -->|"Shader"| PreviewShader
    
    ConvertToType -->|"Texture2D"| ExportTexture
    ConvertToType -->|"Mesh"| ExportMesh
    ConvertToType -->|"AudioClip"| ExportAudio
    ConvertToType -->|"Shader"| ExportShader
    ConvertToType -->|"Animator"| ExportAnimator
    
    PreviewTexture -->|"Uses"| T2DConverter
    ExportTexture -->|"Uses"| T2DConverter
    PreviewMesh -->|"Uses"| ModelConverter
    ExportMesh -->|"Uses"| ModelConverter
    ExportAnimator -->|"Uses"| ModelConverter
    PreviewAudio -->|"Uses"| AudioConverter
    ExportAudio -->|"Uses"| AudioConverter
    PreviewShader -->|"Uses"| ShaderConverter
    ExportShader -->|"Uses"| ShaderConverter
    
    T2DConverter -->|"Native Calls"| TextureDecoder
    ModelConverter -->|"Native Calls"| FbxExporter
```

Sources: Asset Extraction and Conversion Workflow diagram from the problem description

## Cross-Platform Support

AssetStudio supports multiple target frameworks for broad compatibility:

```mermaid
graph TD
    subgraph "Target Frameworks"
        NF472["NET Framework 4.7.2"]
        NS20["NET Standard 2.0"]
        NET5["NET 5.0"]
        NET6["NET 6.0-windows"]
    end
    
    subgraph "Core and Utility Projects"
        AS["AssetStudio.csproj"]
        ASPI["AssetStudio.PInvoke.csproj"]
        ASFBXW["AssetStudioFBXWrapper.csproj"]
        ASU["AssetStudioUtility.csproj"]
        T2DW["Texture2DDecoderWrapper.csproj"]
    end
    
    subgraph "GUI Project"
        ASGUI["AssetStudioGUI.csproj"]
    end
    
    AS -->|"Targets"| NF472
    AS -->|"Targets"| NS20
    AS -->|"Targets"| NET5
    AS -->|"Targets"| NET6
    
    ASPI -->|"Targets"| NF472
    ASPI -->|"Targets"| NS20
    ASPI -->|"Targets"| NET5
    ASPI -->|"Targets"| NET6
    
    ASFBXW -->|"Targets"| NF472
    ASFBXW -->|"Targets"| NS20
    ASFBXW -->|"Targets"| NET5
    ASFBXW -->|"Targets"| NET6
    
    ASU -->|"Targets"| NF472
    ASU -->|"Targets"| NS20
    ASU -->|"Targets"| NET5
    ASU -->|"Targets"| NET6
    
    T2DW -->|"Targets"| NF472
    T2DW -->|"Targets"| NS20
    T2DW -->|"Targets"| NET5
    T2DW -->|"Targets"| NET6
    
    ASGUI -->|"Targets"| NF472
    ASGUI -->|"Targets"| NET5
    ASGUI -->|"Targets"| NET6
```

Sources: [AssetStudio/AssetStudio.csproj:4](), [AssetStudioGUI/AssetStudioGUI.csproj:5](), [AssetStudioUtility/AssetStudioUtility.csproj:4](), [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj:4](), [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj:4](), [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj:4]()

## External Dependencies

AssetStudio relies on several external libraries:

| Library | Purpose | Used By Project |
|---------|---------|---------|
| K4os.Compression.LZ4 | LZ4 compression/decompression | AssetStudio |
| System.Memory | Memory operations (.NET Framework) | AssetStudio |
| Mono.Cecil | .NET assembly inspection | AssetStudioUtility |
| SixLabors.ImageSharp.Drawing | Image processing | AssetStudioUtility |
| Newtonsoft.Json | JSON serialization | AssetStudioGUI |
| OpenTK | 3D rendering (>= .NET 5.0) | AssetStudioGUI |
| OpenTK.GLControl | 3D rendering (.NET Framework) | AssetStudioGUI |
| Autodesk FBX SDK | FBX file format support | AssetStudioFBXNative |
| FMOD | Audio playback | AssetStudioGUI |

Sources: [AssetStudio/AssetStudio.csproj:12-19](), [AssetStudioGUI/AssetStudioGUI.csproj:56-68](), [AssetStudioUtility/AssetStudioUtility.csproj:13-14](), [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj:103-111]()

## Build and Deployment Process

The build process handles platform-specific concerns:

```mermaid
graph TD
    Build["Build Process"] --> CSBuild["C# Project Build"]
    Build --> CPPBuild["C++ Project Build"]
    
    CSBuild --> MultiFwk["Multi-Framework Build"]
    MultiFwk --> NF472["Build .NET Framework 4.7.2"]
    MultiFwk --> NET5["Build .NET 5.0"]
    MultiFwk --> NET6["Build .NET 6.0-windows"]
    
    CPPBuild --> X86["Build x86 Architecture"]
    CPPBuild --> X64["Build x64 Architecture"]
    
    NF472 --> PostBuild["Post-Build Events"]
    NET5 --> PostBuild
    NET6 --> PostBuild
    X86 --> CopyNative["Copy Native DLLs to Output"]
    X64 --> CopyNative
    
    PostBuild --> CopyDependencies["Copy Dependencies"]
    CopyDependencies --> CopyNative
    
    CopyNative --> OutputDir["Final Output Directory"]
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:71-83](), [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj:199-201](), [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:204-206]()

The build includes these key steps:
1. Building all C# projects for multiple target frameworks
2. Building native C++ projects for both x86 and x64 architectures
3. Executing post-build events to copy native DLLs to the output directory:
   - AssetStudioFBXNative.dll (x86/x64)
   - Texture2DDecoderNative.dll (x86/x64)
   - fmod.dll (x86/x64)

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:45-53](), [AssetStudioGUI/AssetStudioGUI.csproj:71-83]()

## Architecture Benefits

The modular architecture of AssetStudio provides several advantages:

1. **Separation of Concerns**: Core asset handling is separated from UI code
2. **Reusability**: Core libraries can be used in different applications
3. **Native Performance**: Performance-critical operations use native C++ code
4. **Cross-Platform Support**: Multiple target frameworks supported
5. **Maintainability**: Clear component boundaries and responsibilities

This architecture enables AssetStudio to efficiently handle various Unity asset formats while maintaining a clean, maintainable codebase structure.

For more details on native integration and external libraries, see [Native Integration](#8.1) and [External Libraries and Dependencies](#8.2).

---

