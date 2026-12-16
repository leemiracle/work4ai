<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj](AssetStudio.PInvoke/AssetStudio.PInvoke.csproj)
- [AssetStudio.sln](AssetStudio.sln)
- [AssetStudio/AssetStudio.csproj](AssetStudio/AssetStudio.csproj)
- [AssetStudio/Logger.cs](AssetStudio/Logger.cs)
- [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj](AssetStudioFBXNative/AssetStudioFBXNative.vcxproj)
- [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj](AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj)
- [AssetStudioGUI/AssetStudioGUI.csproj](AssetStudioGUI/AssetStudioGUI.csproj)
- [AssetStudioGUI/AssetStudioGUIForm.Designer.cs](AssetStudioGUI/AssetStudioGUIForm.Designer.cs)
- [AssetStudioGUI/AssetStudioGUIForm.cs](AssetStudioGUI/AssetStudioGUIForm.cs)
- [AssetStudioGUI/AssetStudioGUIForm.resx](AssetStudioGUI/AssetStudioGUIForm.resx)
- [AssetStudioGUI/GUILogger.cs](AssetStudioGUI/GUILogger.cs)
- [AssetStudioGUI/Libraries/OpenTK.WinForms.dll](AssetStudioGUI/Libraries/OpenTK.WinForms.dll)
- [AssetStudioGUI/Studio.cs](AssetStudioGUI/Studio.cs)
- [AssetStudioUtility/AssetStudioUtility.csproj](AssetStudioUtility/AssetStudioUtility.csproj)
- [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj](Texture2DDecoderNative/Texture2DDecoderNative.vcxproj)
- [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj](Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj)

</details>



AssetStudio is an open-source tool for extracting and examining assets from Unity games and applications. It allows users to explore Unity asset files, preview various asset types (textures, models, audio, etc.), and export them to standard formats for viewing or modification.

This page provides a high-level overview of AssetStudio's architecture, core components, and primary workflows. For more detailed information about specific aspects of the system, refer to the other pages in this wiki.

## System Architecture

AssetStudio follows a layered architecture pattern that separates the user interface, asset loading, asset representation, and export functionality.

```mermaid
graph TD
    subgraph "User Interface Layer"
        ASGF["AssetStudioGUIForm"]
        S["Studio"]
    end
    
    subgraph "Asset Loading Layer"
        AM["AssetsManager"]
        SF["SerializedFile"]
        BF["BundleFile"]
        FR["FileReader"]
        IH["ImportHelper"]
    end
    
    subgraph "Asset Object Layer"
        BO["Object"]
        T2D["Texture2D"]
        M["Mesh"]
        AC["AnimationClip"]
        SH["Shader"]
        MB["MonoBehaviour"]
        S["Sprite"]
    end
    
    subgraph "Conversion Layer"
        MC["ModelConverter"]
        T2DC["Texture2DConverter"]
        SC["ShaderConverter"]
        TTH["TypeTreeHelper"]
    end
    
    subgraph "Export Layer"
        E["Exporter"]
        EO["ExportOptions"]
        ME["ModelExporter"]
        FE["FbxExporterContext"]
    end
    
    subgraph "Native Integration"
        FBN["AssetStudioFBXNative"]
        T2DN["Texture2DDecoderNative"]
    end
    
    ASGF --> S
    S --> AM
    AM --> SF
    AM --> BF
    AM --> IH
    FR --> SF
    FR --> BF
    
    SF --> BO
    BO --> T2D
    BO --> M
    BO --> AC
    BO --> SH
    BO --> MB
    BO --> S
    
    T2D --> T2DC
    M --> MC
    SH --> SC
    MB --> TTH
    
    T2DC --> E
    MC --> E
    SC --> E
    
    E --> EO
    E --> ME
    ME --> FE
    
    FE --> FBN
    T2DC --> T2DN
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs](), [AssetStudioGUI/Studio.cs](), [AssetStudio.sln]()

## Core Components

The system is organized into several key components that handle different aspects of asset processing:

| Component | Description | Primary Responsibility |
|-----------|-------------|------------------------|
| AssetStudioGUIForm | Main UI class | Provides user interface, asset selection, preview, and export options |
| Studio | Static orchestration class | Manages asset loading, structure building, and export operations |
| AssetsManager | Asset loading manager | Orchestrates loading of Unity asset files and bundles |
| SerializedFile | Unity serialized file parser | Reads and deserializes Unity asset files |
| BundleFile | Unity bundle file parser | Reads and extracts Unity asset bundles |
| Object | Base asset class | Parent class for all Unity asset types |
| ModelConverter | 3D model conversion utility | Converts Unity meshes to standard formats (FBX) |
| FbxExporterContext | FBX export handler | Interface to native FBX SDK for model export |
| Texture2DDecoderNative | Texture decoding library | Native implementations of texture decoders |

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs](), [AssetStudioGUI/Studio.cs](), [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj](), [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj]()

## Project Structure

AssetStudio consists of multiple interconnected projects:

```mermaid
graph LR
    ASGUI["AssetStudioGUI"]
    ASU["AssetStudioUtility"]
    AS["AssetStudio"]
    ASFBXW["AssetStudioFBXWrapper"]
    T2DW["Texture2DDecoderWrapper"]
    ASPI["AssetStudio.PInvoke"]
    ASFBXN["AssetStudioFBXNative"]
    T2DN["Texture2DDecoderNative"]
    
    ASGUI --> ASU
    ASGUI --> AS
    ASU --> AS
    ASU --> ASFBXW
    ASU --> T2DW
    ASU --> ASPI
    ASFBXW --> AS
    ASFBXW --> ASPI
    ASFBXW --> ASFBXN
    T2DW --> ASPI
    T2DW --> T2DN
```

Sources: [AssetStudio.sln](), [AssetStudioGUI/AssetStudioGUI.csproj](), [AssetStudioUtility/AssetStudioUtility.csproj](), [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj](), [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj](), [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj]()

## Asset Loading Workflow

The asset loading process follows a pipeline that handles various Unity file formats:

```mermaid
flowchart TD
    Start([User selects files/folder]) --> LoadMethod{Load Method}
    LoadMethod -->|LoadFiles| Files["Process file paths"]
    LoadMethod -->|LoadFolder| Folder["Process directory"]
    
    Files --> ProcessSplitFiles["ProcessingSplitFiles"]
    Folder --> MergeSplitAssets["MergeSplitAssets"]
    
    ProcessSplitFiles --> ForEach["For each file"]
    MergeSplitAssets --> ForEach
    
    ForEach --> LoadFile["LoadFile"]
    LoadFile --> FileType{File Type}
    
    FileType -->|AssetsFile| LoadAssetsFile["Load Assets File"]
    FileType -->|BundleFile| LoadBundleFile["Load Bundle File"]
    FileType -->|WebFile| LoadWebFile["Load Web File"]
    FileType -->|GZip| DecompressGZip["Decompress GZip"]
    FileType -->|Brotli| DecompressBrotli["Decompress Brotli"]
    FileType -->|Zip| LoadZipFile["Extract Zip"]
    
    LoadAssetsFile --> ReadAssets["ReadAssets"]
    LoadBundleFile --> ReadAssets
    LoadWebFile --> ReadAssets
    DecompressGZip --> LoadFile
    DecompressBrotli --> LoadFile
    LoadZipFile --> LoadFile
    
    ReadAssets --> ProcessAssets["ProcessAssets"]
    ProcessAssets --> BuildStructures["BuildAssetStructures"]
    BuildStructures --> End([Assets Ready])
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:121-166](), [AssetStudioGUI/Studio.cs:43-133]()

## Asset Objects and Class Hierarchy

AssetStudio uses a class hierarchy that mirrors Unity's asset system:

```mermaid
classDiagram
    Object <|-- NamedObject
    Object <|-- GameObject
    Object <|-- MonoBehaviour
    Object <|-- Animator
    NamedObject <|-- Texture2D
    NamedObject <|-- Mesh
    NamedObject <|-- AudioClip
    NamedObject <|-- Shader
    NamedObject <|-- TextAsset
    NamedObject <|-- Font
    NamedObject <|-- Sprite
    
    class Object {
        +long m_PathID
        +SerializedFile SourceFile
        +ClassIDType Type
        +Dump()
    }
    
    class NamedObject {
        +string m_Name
    }
    
    class Texture2D {
        +int m_Width
        +int m_Height
        +TextureFormat m_TextureFormat
        +ConvertToImage()
    }
    
    class Mesh {
        +Vector3[] m_Vertices
        +Vector3[] m_Normals
        +Vector2[] m_UV
    }
    
    class GameObject {
        +PPtr~Component~[] m_Components
        +string m_Name
        +PPtr~Transform~ m_Transform
    }
    
    class MonoBehaviour {
        +string m_Name
        +PPtr~MonoScript~ m_Script
        +ToType()
    }
```

Sources: [AssetStudioGUI/Studio.cs:146-231]()

## Preview and Export Process

After loading, assets can be previewed and exported based on their type:

```mermaid
graph TD
    subgraph "User Selection"
        ALV["Asset List View"] -->|"Select Asset"| PA["PreviewAsset"]
        ALV -->|"Export"| EA["ExportAssets"]
    end
    
    subgraph "Preview Pipeline"
        PA -->|"Texture2D"| PT2D["PreviewTexture2D"]
        PA -->|"Mesh"| PM["PreviewMesh"]
        PA -->|"AudioClip"| PAC["PreviewAudioClip"]
        PA -->|"Shader"| PS["PreviewShader"]
        PA -->|"TextAsset"| PTA["PreviewTextAsset"]
        PA -->|"MonoBehaviour"| PMB["PreviewMonoBehaviour"]
        PA -->|"Font"| PF["PreviewFont"]
        PA -->|"Sprite"| PSP["PreviewSprite"]
    end
    
    subgraph "Export Pipeline"
        EA -->|"Type: Convert"| EC["ExportConvertFile"]
        EA -->|"Type: Raw"| ER["ExportRawFile"]
        EA -->|"Type: Dump"| ED["ExportDumpFile"]
        
        EC -->|"Texture2D"| T2DC["Texture2D export (.png)"]
        EC -->|"Mesh"| MC["Mesh export (.fbx)"]
        EC -->|"AudioClip"| AC["AudioClip export (.wav, .mp3)"]
        EC -->|"Shader"| SC["Shader export (.txt)"]
        
        ER --> RE["Raw Data Export"]
        ED --> DE["Text Dump Export"]
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:695-751](), [AssetStudioGUI/Studio.cs:374-464]()

## Supported Asset Types

AssetStudio can handle a wide variety of Unity asset types:

| Asset Type | Preview Support | Export Support | Primary Class |
|------------|----------------|----------------|---------------|
| Textures | Yes | PNG, TGA, etc. | Texture2D |
| 3D Models | Yes | FBX | Mesh |
| Audio | Yes | WAV, MP3, OGG | AudioClip |
| Shaders | Yes (text) | Text | Shader |
| Text Assets | Yes | Text | TextAsset |
| Fonts | Yes | TTF | Font |
| Animations | With models | FBX | AnimationClip |
| Scripts | Text preview | JSON | MonoBehaviour |
| Sprites | Yes | PNG | Sprite |
| GameObjects | Hierarchy view | FBX (with models) | GameObject |

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:695-751](), [AssetStudioGUI/Studio.cs:146-231]()

## File Format Support

AssetStudio can process several Unity-related file formats:

| File Type | Description | Handling Method |
|-----------|-------------|----------------|
| .assets | Unity serialized assets file | Direct loading |
| .unity3d, .bundle | Unity asset bundle | Bundle extraction |
| .unitypackage | Unity asset package | Package extraction |
| .resS, .resource | Unity resource file | Resource extraction |
| Web files | Unity web asset bundles | Web bundle extraction |
| Compressed files | GZip, Brotli, Zip | Automatic decompression |

Sources: [AssetStudioGUI/Studio.cs:43-133]()

## Additional Information

For more detailed information on specific aspects of AssetStudio, refer to the following pages:

- [GUI Application](#2) - User interface details and features
- [Asset Loading System](#3) - In-depth look at the asset loading process
- [Asset Classes](#4) - Details on supported asset types and their structures
- [Asset Conversion System](#5) - How assets are converted to standard formats
- [Export System](#6) - Asset export options and processes
- [Type System and Serialization](#7) - Type structures and deserialization

---

