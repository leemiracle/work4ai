# Page: Overview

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

# Page: GUI Application

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Logger.cs](AssetStudio/Logger.cs)
- [AssetStudioGUI/AssetStudioGUIForm.Designer.cs](AssetStudioGUI/AssetStudioGUIForm.Designer.cs)
- [AssetStudioGUI/AssetStudioGUIForm.cs](AssetStudioGUI/AssetStudioGUIForm.cs)
- [AssetStudioGUI/AssetStudioGUIForm.resx](AssetStudioGUI/AssetStudioGUIForm.resx)
- [AssetStudioGUI/Components/GameObjectTreeNode.cs](AssetStudioGUI/Components/GameObjectTreeNode.cs)
- [AssetStudioGUI/Components/OpenFolderDialog.cs](AssetStudioGUI/Components/OpenFolderDialog.cs)
- [AssetStudioGUI/GUILogger.cs](AssetStudioGUI/GUILogger.cs)
- [AssetStudioGUI/Studio.cs](AssetStudioGUI/Studio.cs)

</details>



The AssetStudio GUI Application is the primary interface that allows users to interact with Unity asset files. It provides functionality for loading, viewing, previewing, and exporting Unity assets from various file formats. This document covers the main components of the GUI, how they're structured, and how to use them.

For details about the underlying asset loading system, see [Asset Loading System](#3). For information about the export system, see [Export System](#6).

## Overview

The GUI application is built as a Windows Forms application, with the main form (`AssetStudioGUIForm`) serving as the central component that coordinates all user interactions and provides access to the core AssetStudio functionality.

```mermaid
graph TD
    subgraph "User Input"
        DF["Drag & Drop Files"]
        LF["Load File/Folder"]
        SF["Search/Filter"]
        EA["Export Assets"]
    end

    subgraph "GUI Components"
        MF["Main Form\n(AssetStudioGUIForm)"]
        AL["Asset List View"]
        SH["Scene Hierarchy"]
        PV["Preview Panel"]
        EO["Export Options"]
    end

    subgraph "Core Systems"
        AS["Asset Loading"]
        PS["Preview System"]
        ES["Export System"]
    end

    DF --> MF
    LF --> MF
    SF --> |Filters| AL
    EA --> |Triggers| ES

    MF --> AL
    MF --> SH
    MF --> PV
    MF --> EO

    MF --> AS
    MF --> PS
    MF --> ES

    AS --> |Populates| AL
    AS --> |Builds| SH
    PS --> |Renders in| PV
    ES --> |Configures| EO
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:32-112](), [AssetStudioGUI/Studio.cs:35-41]()

## Main Form Layout

The main form is divided into several key areas:

1. **Menu Bar** - Contains options for file operations, display settings, and export controls
2. **Asset Browser** - Tabbed view with Scene Hierarchy and Asset List views
3. **Preview Panel** - Displays visual previews of selected assets
4. **Status Bar** - Shows information about current operations

```mermaid
graph TD
    subgraph "AssetStudioGUIForm"
        MB["Menu Bar"]
        
        subgraph "Split Container"
            subgraph "Left Panel"
                TC1["Tab Control"]
                STV["Scene Tree View Tab"]
                ALV["Asset List View Tab"]
                CLV["Classes List View Tab"]
            end
            
            subgraph "Right Panel"
                TC2["Tab Control"]
                PP["Preview Panel"]
                DP["Dump Panel"]
            end
        end
        
        SB["Status Bar"]
    end
    
    MB --> TC1
    MB --> TC2
    TC1 --> STV
    TC1 --> ALV
    TC1 --> CLV
    TC2 --> PP
    TC2 --> DP
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.Designer.cs:29-148]()

## Loading Assets

The GUI application provides multiple ways to load assets:

1. **Load File** - Opens a file dialog to select specific Unity asset files
2. **Load Folder** - Opens a folder dialog to load all Unity assets in a directory
3. **Drag and Drop** - Allows dropping files or folders onto the application window

After loading assets, the application processes them, extracts information, and displays them in the asset list and scene hierarchy views.

```mermaid
sequenceDiagram
    participant User
    participant GUI as AssetStudioGUIForm
    participant AM as AssetsManager
    participant SF as SerializedFile
    participant AL as AssetListView
    participant ST as SceneTreeView

    User->>GUI: Select "Load File" or "Load Folder"
    alt Load File
        GUI->>GUI: openFileDialog1.ShowDialog()
    else Load Folder
        GUI->>GUI: openFolderDialog.ShowDialog()
    end
    
    GUI->>AM: LoadFiles() or LoadFolder()
    AM->>SF: LoadAssetsFile()
    AM->>GUI: Return loaded assets
    
    GUI->>GUI: BuildAssetStructures()
    GUI->>+Studio: BuildAssetData()
    Studio->>-GUI: Return (productName, treeNodes)
    
    GUI->>AL: Update with visibleAssets
    GUI->>ST: Add treeNodeCollection
    GUI->>GUI: Update window title with productName
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:114-140](), [AssetStudioGUI/AssetStudioGUIForm.cs:141-166](), [AssetStudioGUI/Studio.cs:135-336]()

## Asset Browser

### Scene Hierarchy View

The Scene Hierarchy displays GameObjects in a tree structure that represents their parent-child relationships. Each node represents a GameObject with its components. You can:

- Expand/collapse nodes to explore the hierarchy
- Check boxes to select objects for export
- Search for specific GameObjects using the search box
- Right-click for context menu options

### Asset List View

The Asset List displays all loaded assets in a tabular format with columns for:

- Name
- Container (path within bundle)
- Type (asset class type)
- Path ID (unique identifier)
- Size (file size)

Features include:

- Sorting by clicking column headers
- Filtering using the search box
- Type filtering via the "Filter Type" menu
- Right-click context menu for additional operations
- Virtual list for efficient memory usage with large asset sets

```mermaid
graph TD
    subgraph "Asset Browser System"
        ALV["Asset List View"]
        STV["Scene Tree View"]
        FS["Filter System"]
        SS["Search System"]
        
        EAL["exportableAssets\nList<AssetItem>"]
        VAL["visibleAssets\nList<AssetItem>"]
        TNL["treeNodeCollection\nList<TreeNode>"]
    end
    
    AM["AssetsManager"] --> EAL
    
    EAL --> |"Filtered by Type/Text"| VAL
    EAL --> |"BuildAssetData()"| TNL
    
    FS --> |"Updates"| VAL
    SS --> |"Filters"| VAL
    SS --> |"Searches"| STV
    
    VAL --> |"Populates"| ALV
    TNL --> |"Populates"| STV
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:463-590](), [AssetStudioGUI/Studio.cs:135-336]()

## Asset Preview

When an asset is selected in the asset list or scene hierarchy, the preview panel displays a visual representation of the asset if possible. The preview system supports multiple asset types:

- **Texture2D/Sprite** - Displays the image
- **Mesh** - Shows a 3D preview using OpenGL
- **Text Assets** - Displays the text content
- **AudioClip** - Provides an audio player with playback controls
- **Font** - Shows a text sample using the font
- **Shader** - Displays the shader code
- **MonoBehaviour** - Shows a JSON representation of the data

The preview can be toggled on/off using the "Enable preview" option in the Options menu.

```mermaid
graph TD
    subgraph "Preview System"
        PS["PreviewAsset(assetItem)"]
        
        subgraph "Asset Type Handlers"
            PT["PreviewTexture2D"]
            PM["PreviewMesh"]
            PA["PreviewAudioClip"]
            PS1["PreviewShader"]
            PTA["PreviewTextAsset"]
            PMB["PreviewMonoBehaviour"]
            PF["PreviewFont"]
            PSP["PreviewSprite"]
        end
        
        subgraph "Display Elements"
            PP["previewPanel"]
            GL["glControl1"]
            TPB["textPreviewBox"]
            FPB["fontPreviewBox"]
            FMOD["FMODpanel"]
        end
    end
    
    AI["AssetItem"] --> |"selectAsset()"| PS
    
    PS --> |"if Texture2D"| PT
    PS --> |"if Mesh"| PM
    PS --> |"if AudioClip"| PA
    PS --> |"if Shader"| PS1
    PS --> |"if TextAsset"| PTA
    PS --> |"if MonoBehaviour"| PMB
    PS --> |"if Font"| PF
    PS --> |"if Sprite"| PSP
    
    PT --> PP
    PM --> GL
    PA --> FMOD
    PS1 --> TPB
    PTA --> TPB
    PMB --> TPB
    PF --> FPB
    PSP --> PP
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:635-950]()

## Exporting Assets

The GUI provides several export options for assets:

### Asset Export Types

- **Convert** - Exports assets to standard formats (default)
- **Raw** - Exports the raw binary data of assets
- **Dump** - Exports text representations of asset data

### Asset Export Scopes

- **All Assets** - Exports all loadable assets
- **Selected Assets** - Exports assets selected in the asset list
- **Filtered Assets** - Exports assets matching the current filter

### Model Export Options

- **Export objects (split)** - Exports each GameObject as a separate file
- **Export objects (merge)** - Combines selected objects into a single file
- **Export with AnimationClips** - Includes selected animation clips with models

```mermaid
flowchart TD
    subgraph "Export Workflow"
        EA["Export Assets Menu Option"]
        ET["Select Export Type"]
        ES["Select Export Scope"]
        SD["Select Destination"]
        EP["Export Process"]
        RF["Result Files"]
    end

    EA --> ET
    ET --> |"Convert/Raw/Dump"| ES
    ES --> |"All/Selected/Filtered"| SD
    SD --> EP
    EP --> RF

    EP --> |"Uses"| ExCF["ExportConvertFile()"]
    EP --> |"Uses"| ExRF["ExportRawFile()"]
    EP --> |"Uses"| ExDF["ExportDumpFile()"]
    
    ExCF --> TC["Type Converter"]
    TC --> |"Texture2D"| T2D["Texture2DConverter"]
    TC --> |"AudioClip"| AC["AudioClipConverter"]
    TC --> |"Mesh"| MC["ModelConverter"]
    TC --> |"AnimationClip"| ACC["AnimationClipConverter"]
```

Sources: [AssetStudioGUI/Studio.cs:374-508](), [AssetStudioGUI/AssetStudioGUIForm.cs:374-445]()

## Options and Settings

The AssetStudio GUI provides several options to customize behavior:

1. **Display Options**
   - **Display all assets** - Shows all asset types, not just extractable ones
   - **Enable preview** - Toggles asset preview functionality
   - **Display asset information** - Shows details about the selected asset

2. **Unity Version**
   - Allows specifying a Unity version for better compatibility

3. **Export Options**
   - Opens a dialog to configure export settings

```mermaid
graph TD
    subgraph "Options System"
        OM["Options Menu"]
        DA["Display All Assets"]
        EP["Enable Preview"]
        DAI["Display Asset Info"]
        SUV["Specify Unity Version"]
        EO["Export Options"]
    end
    
    OM --> DA
    OM --> EP
    OM --> DAI
    OM --> SUV
    OM --> EO
    
    DA --> |"Sets"| DA_Prop["Properties.Settings.Default.displayAll"]
    EP --> |"Sets"| EP_Prop["Properties.Settings.Default.enablePreview"]
    DAI --> |"Sets"| DAI_Prop["Properties.Settings.Default.displayInfo"]
    SUV --> |"Sets"| UV_Prop["assetsManager.SpecifyUnityVersion"]
    EO --> |"Opens"| EOD["ExportOptions Dialog"]
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:222-276](), [AssetStudioGUI/AssetStudioGUIForm.cs:375-455]()

## Error Handling and Logging

The GUI Application includes a logging system that provides feedback to users through:

1. **Status Strip** - Shows ongoing operations and results
2. **Message Boxes** - Displays errors and important alerts
3. **Progress Bar** - Indicates progress for long-running operations

The application uses a custom logger implementation (`GUILogger`) that integrates with the status strip for normal messages and shows message boxes for errors.

```mermaid
graph TD
    subgraph "Logging System"
        ILogger["Interface: ILogger"]
        GUILogger["GUILogger"]
        DummyLogger["DummyLogger"]
        Logger["Static Logger Class"]
    end
    
    ILogger --> |"Implemented by"| GUILogger
    ILogger --> |"Implemented by"| DummyLogger
    
    Logger --> |"Uses"| LoggerImpl["Logger.Default"]
    LoggerImpl --> |"Set to"| GUILogger
    
    GUILogger --> |"Normal Message"| SSU["StatusStripUpdate()"]
    GUILogger --> |"Error"| MB["MessageBox.Show()"]
    
    Form["AssetStudioGUIForm"] --> |"Creates"| GUILogger
    Form --> |"Sets"| SSU
```

Sources: [AssetStudioGUI/GUILogger.cs:1-34](), [AssetStudioGUI/AssetStudioGUIForm.cs:91-111]()

## GUI Application Initialization

The application startup process initializes the main form, sets up the logger, and establishes connections to core systems.

```mermaid
sequenceDiagram
    participant App as Application
    participant Form as AssetStudioGUIForm
    participant AM as AssetsManager
    participant Logger as Logger
    participant Progress as Progress
    
    App->>Form: Start Application
    Form->>Form: InitializeComponent()
    Form->>Form: Set culture to en-US
    
    Form->>Form: Load user settings
    Form->>Form: FMODinit()
    
    Form->>Logger: Create GUILogger
    Form->>Logger: Set Logger.Default
    
    Form->>Progress: Set Progress.Default
    Form->>Studio: Set StatusStripUpdate
    
    Form->>AM: Create AssetsManager
    
    Note over Form,AM: Application ready for user interaction
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:96-112]()

## Key Components and Their Relationships

The GUI application consists of several key components that work together to provide the full functionality:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| `AssetStudioGUIForm` | Main form that provides the UI | [AssetStudioGUI/AssetStudioGUIForm.cs]() |
| `Studio` | Static class with core functionality | [AssetStudioGUI/Studio.cs]() |
| `AssetsManager` | Manages asset loading and processing | [AssetStudio/AssetsManager.cs]() |
| `AssetItem` | Represents an individual asset in the GUI | [AssetStudioGUI/AssetStudioGUIForm.cs]() |
| `GameObjectTreeNode` | Tree node for GameObject hierarchy | [AssetStudioGUI/Components/GameObjectTreeNode.cs]() |
| `OpenFolderDialog` | Custom folder selection dialog | [AssetStudioGUI/Components/OpenFolderDialog.cs]() |
| `GUILogger` | Logging implementation for the GUI | [AssetStudioGUI/GUILogger.cs]() |

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:32-50](), [AssetStudioGUI/Studio.cs:35-41](), [AssetStudioGUI/Components/GameObjectTreeNode.cs:1-16]()

## Working with the GUI

### Loading Assets

1. Start by clicking "File" > "Load file" or "Load folder"
2. Alternatively, drag and drop files or folders onto the application window
3. Assets will be processed and displayed in the Asset List and Scene Hierarchy

### Previewing Assets

1. Select an asset in the Asset List or Scene Hierarchy
2. The preview will appear in the right panel
3. For textures, use Ctrl+R/G/B/A to toggle individual color channels
4. For 3D models, use Ctrl+W to toggle wireframe mode, Ctrl+S for shading mode

### Exporting Assets

1. Select assets for export in the Asset List
2. Go to "Export" menu and choose the appropriate export option
3. Select a destination folder
4. Configure export options if needed
5. The application will export the assets and show progress

### Filtering and Searching

1. Use the search box above the Asset List to filter by name
2. Use the "Filter Type" menu to filter by asset type
3. In the Scene Hierarchy, use the search box and press Enter to find GameObjects

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:114-165](), [AssetStudioGUI/AssetStudioGUIForm.cs:285-345](), [AssetStudioGUI/AssetStudioGUIForm.cs:374-445](), [AssetStudioGUI/AssetStudioGUIForm.cs:550-590]()

## Conclusion

The AssetStudio GUI Application provides a comprehensive interface for working with Unity assets. It enables users to load, view, preview, and export assets from various Unity file formats. The application is designed to be intuitive and user-friendly while providing powerful functionality for working with game assets.

For more detailed information about specific subsystems, refer to the following pages:
- [User Interface Components](#2.1)
- [Preview System](#2.2)
- [Asset Loading System](#3)
- [Export System](#6)

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Logger.cs](AssetStudio/Logger.cs)
- [AssetStudioGUI/AssetStudioGUIForm.Designer.cs](AssetStudioGUI/AssetStudioGUIForm.Designer.cs)
- [AssetStudioGUI/AssetStudioGUIForm.cs](AssetStudioGUI/AssetStudioGUIForm.cs)
- [AssetStudioGUI/AssetStudioGUIForm.resx](AssetStudioGUI/AssetStudioGUIForm.resx)
- [AssetStudioGUI/Components/GameObjectTreeNode.cs](AssetStudioGUI/Components/GameObjectTreeNode.cs)
- [AssetStudioGUI/Components/OpenFolderDialog.cs](AssetStudioGUI/Components/OpenFolderDialog.cs)
- [AssetStudioGUI/GUILogger.cs](AssetStudioGUI/GUILogger.cs)
- [AssetStudioGUI/Studio.cs](AssetStudioGUI/Studio.cs)

</details>



This document provides a detailed overview of the user interface components present in AssetStudio's GUI application. It covers the main window layout, navigation panels, preview system, and control elements that allow users to interact with Unity assets. For information about asset preview functionality specifically, see [Preview System](#2.2).

## Main Window Layout

The AssetStudio GUI consists of a split-panel interface with navigation panels on the left side and preview/information panels on the right side.

```mermaid
graph TD
    subgraph "Main Window"
        Menu["Menu Bar"]
        Split["Split Container"]
        Status["Status Strip"]
        
        Menu --> Split
        Split --> Status
        
        subgraph "Left Panel (Navigation)"
            TabControl1["Tab Control"]
            TabControl1 --> SceneTab["Scene Hierarchy Tab"]
            TabControl1 --> AssetTab["Asset List Tab"]
            TabControl1 --> ClassesTab["Classes Tab"]
            
            SceneTab --> SceneTree["Scene Tree View"]
            SceneTab --> TreeSearch["Tree Search Box"]
            
            AssetTab --> AssetList["Asset List View"]
            AssetTab --> ListSearch["List Search/Filter"]
            
            ClassesTab --> ClassesList["Classes List View"]
        end
        
        subgraph "Right Panel (Preview)"
            TabControl2["Tab Control"]
            TabControl2 --> PreviewTab["Preview Tab"]
            TabControl2 --> DumpTab["Dump Tab"]
            
            PreviewTab --> PreviewPanel["Preview Panel"]
            PreviewTab --> AssetInfo["Asset Info Label"]
            PreviewTab --> GLControl["OpenGL Control"]
            PreviewTab --> TextPreview["Text Preview Box"]
            PreviewTab --> FontPreview["Font Preview Box"]
            PreviewTab --> FMODPanel["Audio Control Panel"]
            
            DumpTab --> DumpText["Dump Text Box"]
        end
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.Designer.cs:29-152](). [AssetStudioGUI/AssetStudioGUIForm.cs:32-152]()

## Navigation Components

The left panel of the interface provides three different views for navigating loaded assets, accessible through tabs:

### Scene Hierarchy View

The Scene Hierarchy tab displays the hierarchical structure of GameObjects within Unity scenes.

- **Scene Tree View**: Shows the hierarchy of game objects as a tree
- **Tree Search Box**: Allows searching within the hierarchy
- **Checkbox Selection**: Enables selection of multiple objects for export operations

```mermaid
graph TD
    subgraph "Scene Hierarchy"
        TreeView["Scene Tree View (sceneTreeView)"]
        Search["Search Box (treeSearch)"]
        
        Search --> |"Filter nodes"| TreeView
        TreeView --> |"Contains"| GONodes["GameObject Tree Nodes"]
        TreeView --> |"AfterCheck event"| Selection["Selection Logic"]
        
        GONodes --> |"References"| GameObject["Unity GameObject"]
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:528-548](). [AssetStudioGUI/Components/GameObjectTreeNode.cs:1-17]()

### Asset List View

The Asset List tab provides a flat list view of all loaded assets.

- **Asset List**: Displays assets with columns for Name, Container, Type, PathID, and Size
- **Filter Box**: Filters assets by name in real-time
- **Sorting**: Allows sorting by clicking column headers
- **Type Filtering**: Enables filtering by asset type through the Filter menu

```mermaid
flowchart TD
    subgraph "Asset List System"
        ListView["assetListView (ListView)"]
        Filter["listSearch (TextBox)"]
        TypeFilter["filterTypeToolStripMenuItem"]
        
        Filter --> |"Delayed filtering\nvia timer"| FilterLogic["Filter Logic"]
        TypeFilter --> |"Type selection"| FilterLogic
        
        FilterLogic --> |"Updates"| VisibleAssets["visibleAssets collection"]
        VisibleAssets --> |"Populates"| ListView
        
        ListView --> |"Column click"| SortLogic["Sort Logic"]
        SortLogic --> |"Reorders"| VisibleAssets
        
        ListView --> |"Selection changed"| PreviewTrigger["Preview Asset Trigger"]
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:463-633](). [AssetStudioGUI/Studio.cs:40]()

### Classes View

The Classes tab displays a list of all class structures extracted from Unity files.

- **Classes List**: Shows class names and their structure
- **Class Details**: Displays detailed type information when selected

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:670-684](). [AssetStudioGUI/Studio.cs:338-372]()

## Preview Components

The right panel contains components for previewing different types of assets.

### Preview Panel

The main preview panel adapts to display different content based on the selected asset type:

- **Image Preview**: For Texture2D and Sprite assets
- **3D Model Preview**: Using OpenGL for Mesh objects
- **Text Preview**: For Shader, TextAsset, and MonoBehaviour assets
- **Font Preview**: For Font assets
- **Audio Controls**: For AudioClip assets

```mermaid
flowchart TD
    subgraph "Preview System"
        PreviewPanel["previewPanel"]
        AssetInfo["assetInfoLabel"]
        
        subgraph "Specialized Preview Components"
            TextPreview["textPreviewBox"]
            GLControl["glControl1 (OpenGL)"]
            FontPreview["fontPreviewBox"]
            FMODPanel["FMODpanel (Audio)"]
        end
        
        AssetItem["Selected AssetItem"] --> |"PreviewAsset()"| TypeSwitch{"Asset Type?"}
        
        TypeSwitch -->|"Texture2D/Sprite"| PreviewTexture["PreviewTexture2D()/PreviewSprite()"]
        TypeSwitch -->|"Mesh"| PreviewMesh["PreviewMesh()"]
        TypeSwitch -->|"AudioClip"| PreviewAudio["PreviewAudioClip()"]
        TypeSwitch -->|"Shader/TextAsset"| PreviewText["PreviewShader()/PreviewTextAsset()"]
        TypeSwitch -->|"MonoBehaviour"| PreviewMonoBehaviour["PreviewMonoBehaviour()"]
        TypeSwitch -->|"Font"| PreviewFont["PreviewFont()"]
        
        PreviewTexture --> PreviewPanel
        PreviewMesh --> GLControl
        PreviewAudio --> FMODPanel
        PreviewText --> TextPreview
        PreviewMonoBehaviour --> TextPreview
        PreviewFont --> FontPreview
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:695-751](). [AssetStudioGUI/AssetStudioGUIForm.cs:752-809]()

### Asset Information Display

An information label displays details about the selected asset:
- For textures: dimensions, format, filter mode, etc.
- For audio: compression format, frequency
- For other assets: type-specific information

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:640-668]()

## Control Components

### Menu Bar

The menu bar provides access to various application features:

| Menu | Key Functions |
|------|---------------|
| File | Load files/folders, Extract bundle files |
| Options | Display settings, Preview toggles, Export options |
| Model | Export 3D models with various options |
| Export | Export assets in different formats |
| Filter Type | Filter assets by type |
| Debug | Developer functions |

Sources: [AssetStudioGUI/AssetStudioGUIForm.Designer.cs:152-158]()

### Context Menu

Right-clicking on assets in the asset list displays a context menu with options:
- Copy asset information
- Export selected assets
- Export animator with animation clips
- Go to scene hierarchy
- Show original file

Sources: [AssetStudioGUI/AssetStudioGUIForm.Designer.cs:123-128]()

### Status Bar and Progress Indicators

The application provides feedback through:
- Status strip for displaying operation messages
- Progress bar for tracking long operations

```mermaid
flowchart TD
    subgraph "Status and Progress System"
        StatusStripLabel["toolStripStatusLabel1"]
        ProgressBar["progressBar1"]
        
        Action["Long-running operation"] --> Progress["Progress class"]
        Action --> StatusUpdate["StatusStripUpdate()"]
        
        Progress --> |"Report(value, max)"| ProgressBar
        StatusUpdate --> StatusStripLabel
        
        Logger["Logger System"] --> |"GUILogger"| StatusUpdate
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:91-111](). [AssetStudioGUI/GUILogger.cs:1-34](). [AssetStudio/Logger.cs:1-27]()

## Dialog Components

### File/Folder Dialog

AssetStudio uses various dialogs for file operations:
- **OpenFileDialog**: For selecting asset files to load
- **OpenFolderDialog**: Custom component for selecting folders
- **SaveFileDialog**: For selecting export destinations

The OpenFolderDialog implements native Windows folder selection on newer Windows versions with a fallback to the standard FolderBrowserDialog.

Sources: [AssetStudioGUI/Components/OpenFolderDialog.cs:1-231]()

### Export Options Dialog

A separate dialog allows configuring export settings:
- Asset grouping options
- Conversion settings
- Path configuration
- Format-specific options

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:457-461]()

## User Interaction Flow

The following diagram illustrates how user interactions with UI components trigger actions in the system:

```mermaid
sequenceDiagram
    participant User
    participant UI as UI Components
    participant Studio as Studio Class
    participant AM as AssetsManager
    participant Export as Export System
    
    User->>UI: Load File/Folder
    UI->>Studio: Call LoadFiles/LoadFolder
    Studio->>AM: Process Assets
    AM-->>Studio: Return loaded assets
    Studio-->>UI: BuildAssetStructures()
    UI->>UI: Update UI with assets
    
    User->>UI: Select Asset
    UI->>UI: PreviewAsset()
    
    User->>UI: Export Asset(s)
    UI->>Studio: ExportAssets()
    Studio->>Export: Process Asset(s)
    Export-->>UI: Update progress and status
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:122-165](). [AssetStudioGUI/Studio.cs:374-463]()

## Component Integration

This diagram shows how the UI components integrate with the core functionality:

```mermaid
graph TD
    subgraph "UI Layer"
        ASGF["AssetStudioGUIForm"]
        MenuItems["Menu Items"]
        ListView["Asset ListView"]
        TreeView["Scene TreeView"]
        PreviewComponents["Preview Components"]
    end
    
    subgraph "Application Logic"
        Studio["Studio Class"]
        Logger["Logger"]
        Progress["Progress"]
    end
    
    subgraph "Core Systems"
        AM["AssetsManager"]
        Exporters["Exporters"]
        Converters["Asset Converters"]
    end
    
    ASGF --> MenuItems
    ASGF --> ListView
    ASGF --> TreeView
    ASGF --> PreviewComponents
    
    MenuItems --> |"Triggers operations"| Studio
    ListView --> |"Asset selection"| Studio
    TreeView --> |"GameObject selection"| Studio
    
    Studio --> AM
    Studio --> Exporters
    Studio --> Converters
    
    Studio --> |"StatusStripUpdate"| ASGF
    Progress --> |"Report progress"| ASGF
    Logger --> |"Log messages"| ASGF
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:97-112](). [AssetStudioGUI/Studio.cs:35-42]()

---

# Page: Preview System

# Preview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/AudioClip.cs](AssetStudio/Classes/AudioClip.cs)
- [AssetStudio/Classes/Texture2D.cs](AssetStudio/Classes/Texture2D.cs)
- [AssetStudio/Classes/VideoClip.cs](AssetStudio/Classes/VideoClip.cs)
- [AssetStudio/Logger.cs](AssetStudio/Logger.cs)
- [AssetStudio/ResourceReader.cs](AssetStudio/ResourceReader.cs)
- [AssetStudioGUI/AssetStudioGUIForm.Designer.cs](AssetStudioGUI/AssetStudioGUIForm.Designer.cs)
- [AssetStudioGUI/AssetStudioGUIForm.cs](AssetStudioGUI/AssetStudioGUIForm.cs)
- [AssetStudioGUI/AssetStudioGUIForm.resx](AssetStudioGUI/AssetStudioGUIForm.resx)
- [AssetStudioGUI/GUILogger.cs](AssetStudioGUI/GUILogger.cs)
- [AssetStudioGUI/Studio.cs](AssetStudioGUI/Studio.cs)
- [AssetStudioUtility/AudioClipConverter.cs](AssetStudioUtility/AudioClipConverter.cs)

</details>



The Preview System in AssetStudio provides functionality for displaying visual representations of various Unity asset types in the user interface. This system is responsible for converting raw asset data into formats that can be displayed to users, allowing them to inspect assets before exporting.

## Overview

```mermaid
graph TB
    subgraph "Preview System Components"
        PreviewAsset["PreviewAsset()"]
        AssetSpecific["Asset-Specific Previews"]
        UIComponents["UI Display Components"]
        InteractiveControls["Interactive Controls"]
    end

    User["User"] -->|"Selects Asset"| AssetSelection["Asset Selection"]
    AssetSelection -->|"Triggers"| PreviewAsset
    PreviewAsset -->|"Calls appropriate"| AssetSpecific
    AssetSpecific -->|"Updates"| UIComponents
    InteractiveControls -->|"Modifies"| UIComponents

    subgraph "Asset-Specific Previews"
        PreviewTexture2D["PreviewTexture2D()"]
        PreviewMesh["PreviewMesh()"]
        PreviewAudioClip["PreviewAudioClip()"]
        PreviewShader["PreviewShader()"]
        PreviewTextAsset["PreviewTextAsset()"]
        PreviewMonoBehaviour["PreviewMonoBehaviour()"]
        PreviewFont["PreviewFont()"]
        PreviewSprite["PreviewSprite()"]
    end

    subgraph "UI Display Components"
        TexturePanel["previewPanel (Textures)"]
        GLControl["glControl1 (3D Models)"]
        TextPreview["textPreviewBox (Text)"]
        AudioPanel["FMODpanel (Audio)"]
        FontPreview["fontPreviewBox (Fonts)"]
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:696-751]()

## Supported Asset Types

The Preview System supports a variety of Unity asset types:

| Asset Type | Preview Component | Interactive Features |
|------------|-------------------|----------------------|
| Texture2D | Image panel | Channel toggling (RGBA) |
| Sprite | Image panel | Channel toggling (RGBA) |
| Mesh | OpenGL control | Wireframe, shading, rotation |
| AudioClip | FMOD panel | Play, pause, loop, volume |
| TextAsset | Text box | Scrolling |
| Shader | Text box | Code display |
| MonoBehaviour | Text box | JSON representation |
| Font | RichTextBox | Sample text rendering |
| VideoClip | Status message | Export only |

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:696-751]()

## Preview System Flow

```mermaid
sequenceDiagram
    participant User
    participant AssetListView as "Asset List View"
    participant PreviewSystem as "Preview System"
    participant AssetPreview as "Asset-Specific Preview"
    participant UIDisplay as "UI Components"
    
    User->>AssetListView: Selects asset
    AssetListView->>PreviewSystem: selectAsset() event
    PreviewSystem->>PreviewSystem: Clear previous preview
    PreviewSystem->>PreviewSystem: Store lastSelectedItem
    
    alt Preview Enabled
        PreviewSystem->>AssetPreview: PreviewAsset(lastSelectedItem)
        AssetPreview->>AssetPreview: Process asset data
        AssetPreview->>UIDisplay: Update display
        
        alt Asset has InfoText
            AssetPreview->>UIDisplay: Display assetInfoLabel
        end
    end
```

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:635-668]()

## Main Preview Handler

The central method in the Preview System is `PreviewAsset()`, which acts as the entry point for all asset previews:

```csharp
private void PreviewAsset(AssetItem assetItem)
{
    if (assetItem == null)
        return;
    switch (assetItem.Asset)
    {
        case Texture2D m_Texture2D:
            PreviewTexture2D(assetItem, m_Texture2D);
            break;
        case AudioClip m_AudioClip:
            PreviewAudioClip(assetItem, m_AudioClip);
            break;
        // Additional asset types...
    }
}
```

This method examines the type of the selected asset and delegates to the appropriate type-specific preview handler.

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:696-751]()

## Asset Type-Specific Preview Handlers

### Texture and Sprite Preview

```mermaid
graph TD
    subgraph "Texture/Sprite Preview"
        Texture["Texture2D/Sprite Asset"] -->|"ConvertToImage()"| Image["Image Data"]
        Image -->|"Create"| DirectBitmap["DirectBitmap"]
        DirectBitmap -->|"Apply Channel Settings"| ProcessedBitmap["Processed Bitmap"]
        ProcessedBitmap -->|"Assign to"| PreviewPanel["previewPanel.BackgroundImage"]
    end
    
    subgraph "Channel Controls"
        ChannelToggles["RGBA Channel Toggles"] -->|"Ctrl+R/G/B/A"| ChannelState["Channel State"]
        ChannelState -->|"Affects"| ProcessedBitmap
    end
    
    subgraph "Asset Info"
        TextureProperties["Texture Properties"] -->|"Format to String"| InfoText["InfoText"]
        InfoText -->|"Display in"| InfoLabel["assetInfoLabel"]
    end
```

The texture preview converts the texture data to a bitmap and displays it in the preview panel. It also provides RGBA channel toggling functionality and displays detailed texture information.

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:753-809]()

### Audio Preview

Audio previews use FMOD to play audio clips. The system:

1. Loads audio data from the asset
2. Creates an FMOD sound object
3. Displays a custom audio player interface with:
   - Play/Pause/Stop controls
   - Progress bar
   - Volume control
   - Loop toggle

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:810-938](), [AssetStudioUtility/AudioClipConverter.cs:10-70]()

### 3D Model Preview

```mermaid
graph TD
    subgraph "Mesh Preview System"
        Mesh["Mesh Asset"] -->|"Extract"| MeshData["Vertex/Normal/Index Data"]
        MeshData -->|"Create VAO"| OpenGLObjects["OpenGL Objects"]
        OpenGLObjects -->|"Render with"| Shaders["OpenGL Shaders"]
        Shaders -->|"Display in"| GLControl["GLControl"]
    end
    
    subgraph "User Controls"
        MouseInput["Mouse Input"] -->|"Control"| CameraRotation["Camera Rotation"]
        KeyboardInput["Keyboard Input"] -->|"Toggle"| RenderModes["Render Modes"]
        CameraRotation -->|"Updates"| ViewMatrix["View Matrix"]
        RenderModes -->|"Affects"| ShaderParams["Shader Parameters"]
        ViewMatrix -->|"Used by"| OpenGLObjects
        ShaderParams -->|"Applied to"| Shaders
    end
```

The mesh preview uses OpenGL (via OpenTK) to render 3D models. It provides interactive controls for rotating models and toggling different render modes (wireframe, shading).

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:1021-1070](), [AssetStudioGUI/AssetStudioGUIForm.cs:285-308]()

### Text-Based Asset Previews

Text-based assets (Shaders, TextAssets, MonoBehaviours) are displayed in the `textPreviewBox`. Each type has specialized handling:

- **Shaders**: Converted to readable shader code using `ShaderConverter`
- **TextAssets**: UTF-8 encoded content with newline normalization
- **MonoBehaviours**: Converted to JSON representation for readability

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:937-960]()

### Font Preview

Font previews load the embedded font data and display a sample text using that font in the `fontPreviewBox` control.

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:962-1020]()

## Preview System Integration

```mermaid
graph TB
    subgraph "AssetStudio Components"
        AssetLoading["Asset Loading System"]
        AssetItem["AssetItem Objects"]
        PreviewSystem["Preview System"]
        UISystem["UI System"]
    end
    
    AssetLoading -->|"Creates"| AssetItem
    AssetItem -->|"Selected in"| UISystem
    UISystem -->|"Requests preview for"| PreviewSystem
    PreviewSystem -->|"References"| AssetItem
    AssetItem -->|"Contains"| AssetData["Raw Asset Data"]
    PreviewSystem -->|"Processes"| AssetData
    PreviewSystem -->|"Updates"| UISystem
```

The Preview System integrates with the rest of AssetStudio through these key interactions:

1. It receives `AssetItem` objects from the selection system
2. It accesses the raw asset data contained in these objects
3. It processes the data into visual representations
4. It updates UI components to display the previews

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:635-668](), [Studio.cs:135-258]()

## Interactive Controls

The Preview System provides various interactive controls based on the asset type:

### Texture Controls

- **Ctrl+R/G/B/A**: Toggle Red/Green/Blue/Alpha channels
- The system updates the displayed texture by modifying pixel data based on channel settings

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:312-337]()

### 3D Model Controls

- **Mouse Drag**: Rotate model
- **Ctrl+W**: Toggle wireframe mode
- **Ctrl+S**: Toggle shading mode
- **Ctrl+N**: Toggle normal display mode

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:285-308]()

### Audio Controls

- **Play/Pause/Stop buttons**: Control audio playback
- **Loop checkbox**: Toggle looping
- **Progress bar**: Show playback position (also seekable)
- **Volume slider**: Adjust playback volume

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:810-938]()

## User Interface Components

The Preview System uses several UI components to display assets:

1. **previewPanel**: Main panel for displaying images (textures/sprites)
2. **glControl1**: OpenGL control for 3D model rendering
3. **textPreviewBox**: Textbox for text-based assets
4. **fontPreviewBox**: RichTextBox for font previews
5. **FMODpanel**: Custom panel with audio controls
6. **assetInfoLabel**: Label for displaying asset metadata

The visibility of these components is managed based on the selected asset type.

Sources: [AssetStudioGUI/AssetStudioGUIForm.Designer.cs:98-116]()

## Preview System Options

The user can control the Preview System through several options:

1. **Enable preview**: Toggles whether previews are generated at all
2. **Display asset information**: Shows/hides asset metadata
3. **Display all assets**: Controls whether non-previewable assets are shown

These options are accessed through the Options menu in the GUI.

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:382-455]()

## Resource Management

The Preview System handles resource loading through the `ResourceReader` class, which provides mechanisms to:

1. Load resources from embedded data
2. Load resources from external files 
3. Manage resource paths and offsets

This ensures that assets with external resource dependencies (like some textures and audio clips) can still be previewed correctly.

Sources: [AssetStudio/ResourceReader.cs:6-89]()

## Error Handling

When preview generation fails, the system:

1. Catches exceptions in the `PreviewAsset` method
2. Displays an error message with details about the failure
3. Maintains the UI in a usable state

This prevents preview errors from crashing the application.

Sources: [AssetStudioGUI/AssetStudioGUIForm.cs:746-750]()

---

# Page: Asset Loading System

# Asset Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/AssetsManager.cs](AssetStudio/AssetsManager.cs)
- [AssetStudio/BuildTarget.cs](AssetStudio/BuildTarget.cs)
- [AssetStudio/BundleFile.cs](AssetStudio/BundleFile.cs)
- [AssetStudio/Classes/PPtr.cs](AssetStudio/Classes/PPtr.cs)
- [AssetStudio/EndianBinaryReader.cs](AssetStudio/EndianBinaryReader.cs)
- [AssetStudio/EndianType.cs](AssetStudio/EndianType.cs)
- [AssetStudio/FileReader.cs](AssetStudio/FileReader.cs)
- [AssetStudio/FileType.cs](AssetStudio/FileType.cs)
- [AssetStudio/ImportHelper.cs](AssetStudio/ImportHelper.cs)
- [AssetStudio/ObjectInfo.cs](AssetStudio/ObjectInfo.cs)
- [AssetStudio/ObjectReader.cs](AssetStudio/ObjectReader.cs)
- [AssetStudio/SerializedFile.cs](AssetStudio/SerializedFile.cs)
- [AssetStudio/SerializedFileFormatVersion.cs](AssetStudio/SerializedFileFormatVersion.cs)
- [AssetStudio/SerializedFileHeader.cs](AssetStudio/SerializedFileHeader.cs)
- [AssetStudio/SerializedType.cs](AssetStudio/SerializedType.cs)
- [AssetStudio/StreamFile.cs](AssetStudio/StreamFile.cs)
- [AssetStudio/WebFile.cs](AssetStudio/WebFile.cs)

</details>



The Asset Loading System is responsible for loading, parsing, and deserializing Unity asset files into memory objects that can be processed by AssetStudio. This system handles various Unity file formats including raw assets files, bundle files, web files, and compressed archives.

For information about how these assets are previewed once loaded, see [Preview System](#2.2). For information about how to export the loaded assets, see [Export System](#6).

## Overview of the Asset Loading System

The Asset Loading System in AssetStudio is designed to handle the complexities of Unity's asset storage formats. It supports loading individual files, multiple files, or entire directories, and can process various Unity file formats including:

- Standard Unity serialized assets files (`.assets`)
- Unity bundle files (`.unity3d`, `.bundle`)
- Unity web files (`.unityweb`)
- Split files (`.split0`, `.split1`, etc.)
- Compressed files (GZip, Brotli, Zip archives)

The system decompresses files when necessary, detects file types, parses their headers and metadata, deserializes the binary data into C# objects, and resolves references between different assets.

Sources: [AssetStudio/AssetsManager.cs:1-566](), [AssetStudio/FileReader.cs:1-103](), [AssetStudio/ImportHelper.cs:1-82]()

## Core Components

The Asset Loading System consists of several key components that work together to load and process assets:

```mermaid
classDiagram
    class AssetsManager {
        +List~SerializedFile~ assetsFileList
        +Dictionary~string,int~ assetsFileIndexCache
        +Dictionary~string,BinaryReader~ resourceFileReaders
        +LoadFiles(string[] files)
        +LoadFolder(string path)
        -Load(string[] files)
        -LoadFile(string fullName)
        -ReadAssets()
        -ProcessAssets()
    }
    
    class FileReader {
        +string FullPath
        +string FileName
        +FileType FileType
        -CheckFileType()
        -IsSerializedFile()
    }
    
    class SerializedFile {
        +AssetsManager assetsManager
        +FileReader reader
        +List~Object~ Objects
        +Dictionary~long,Object~ ObjectsDic
        +SerializedFileHeader header
        +List~ObjectInfo~ m_Objects
        +List~FileIdentifier~ m_Externals
        +SerializedFile(FileReader reader, AssetsManager assetsManager)
        +AddObject(Object obj)
    }
    
    class BundleFile {
        +Header m_Header
        +StreamFile[] fileList
        +BundleFile(FileReader reader)
        -ReadHeader(EndianBinaryReader reader)
        -ReadBlocksInfoAndDirectory(EndianBinaryReader reader)
    }
    
    class WebFile {
        +StreamFile[] fileList
        +WebFile(EndianBinaryReader reader)
    }
    
    class ObjectReader {
        +SerializedFile assetsFile
        +long m_PathID
        +ClassIDType type
        +SerializedType serializedType
        +ObjectReader(EndianBinaryReader reader, SerializedFile assetsFile, ObjectInfo objectInfo)
    }
    
    class ImportHelper {
        +MergeSplitAssets(string path, bool allDirectories)
        +ProcessingSplitFiles(List~string~ selectFile)
        +DecompressGZip(FileReader reader)
        +DecompressBrotli(FileReader reader)
    }
    
    AssetsManager --> SerializedFile : manages
    AssetsManager --> FileReader : uses
    AssetsManager --> ImportHelper : uses
    FileReader --> SerializedFile : creates
    FileReader --> BundleFile : creates
    FileReader --> WebFile : creates
    SerializedFile --> ObjectReader : creates
    BundleFile --> StreamFile : contains
    WebFile --> StreamFile : contains
```

### AssetsManager

The `AssetsManager` class is the central coordinator of the Asset Loading System. It manages the loading process and maintains collections of loaded assets.

Key responsibilities:
- Loading files or folders from disk
- Detecting and handling split files
- Processing different file types (Assets, Bundle, Web, GZip, Brotli, Zip)
- Reading and deserializing asset data
- Resolving references between assets

Sources: [AssetStudio/AssetsManager.cs:11-565]()

### FileReader

The `FileReader` extends `EndianBinaryReader` and provides functionality for reading files and detecting their type. It determines whether a file is a Unity assets file, bundle file, web file, or compressed archive.

Sources: [AssetStudio/FileReader.cs:6-102]()

### SerializedFile

The `SerializedFile` class represents a Unity serialized assets file. It reads and parses the file header, metadata, type information, and object data.

Sources: [AssetStudio/SerializedFile.cs:9-380]()

### BundleFile

The `BundleFile` class handles Unity bundle files, which can contain multiple assets files. It extracts compressed data and creates `StreamFile` objects for each contained file.

Sources: [AssetStudio/BundleFile.cs:34-358]()

### ObjectReader

The `ObjectReader` class is used to read specific objects from serialized files. It extends `EndianBinaryReader` and provides methods for reading Unity object data.

Sources: [AssetStudio/ObjectReader.cs:9-47]()

## Asset Loading Process

The asset loading process follows a specific flow from file selection to loaded assets:

```mermaid
flowchart TD
    Start["User Initiates Loading"] --> LoadChoice{"Load Files or Folder?"}
    
    LoadChoice -->|"Files"| LoadFiles["LoadFiles(string[] files)"]
    LoadChoice -->|"Folder"| LoadFolder["LoadFolder(string path)"]
    
    LoadFiles --> MergeSplit1["MergeSplitAssets(path)"]
    LoadFolder --> MergeSplit2["MergeSplitAssets(path, true)"]
    
    MergeSplit1 --> ProcessSplit1["ProcessingSplitFiles(files)"]
    MergeSplit2 --> ProcessSplit2["ProcessingSplitFiles(files)"]
    
    ProcessSplit1 --> LoadMethod["Load(files)"]
    ProcessSplit2 --> LoadMethod
    
    LoadMethod --> IterateFiles["For each file"]
    
    IterateFiles --> LoadFile["LoadFile(file)"]
    LoadFile --> DetectType{"Detect File Type"}
    
    DetectType -->|"AssetsFile"| LoadAssets["LoadAssetsFile(reader)"]
    DetectType -->|"BundleFile"| LoadBundle["LoadBundleFile(reader)"]
    DetectType -->|"WebFile"| LoadWeb["LoadWebFile(reader)"]
    DetectType -->|"GZipFile"| DecompressGZ["DecompressGZip(reader)"]
    DetectType -->|"BrotliFile"| DecompressBR["DecompressBrotli(reader)"]
    DetectType -->|"ZipFile"| LoadZip["LoadZipFile(reader)"]
    
    DecompressGZ --> LoadFile
    DecompressBR --> LoadFile
    
    LoadAssets --> CheckNext{"More Files?"}
    LoadBundle --> CheckNext
    LoadWeb --> CheckNext
    LoadZip --> CheckNext
    
    CheckNext -->|"Yes"| IterateFiles
    CheckNext -->|"No"| ReadAssets["ReadAssets()"]
    
    ReadAssets --> ProcessAssets["ProcessAssets()"]
    ProcessAssets --> End["Loaded Assets Ready"]
```

The loading process can be broken down into several phases:

1. **Initialization Phase**: The user initiates loading through either `LoadFiles()` or `LoadFolder()`.

2. **File Preparation Phase**: 
   - Merge split assets using `MergeSplitAssets()`
   - Process split files with `ProcessingSplitFiles()`

3. **File Loading Phase**: For each file, `LoadFile()` is called to:
   - Detect the file type
   - Handle the file according to its type (assets, bundle, web, compressed)
   - For compressed files, decompress and reload

4. **Asset Reading Phase**: After all files are loaded, `ReadAssets()` is called to read and deserialize objects from the loaded files.

5. **Asset Processing Phase**: Finally, `ProcessAssets()` resolves references between objects and sets up object relationships.

Sources: [AssetStudio/AssetsManager.cs:24-63](), [AssetStudio/AssetsManager.cs:65-94](), [AssetStudio/ImportHelper.cs:11-52]()

## File Type Detection and Handling

The system supports various file types which are detected and processed differently:

```mermaid
flowchart TD
    Start["FileReader.CheckFileType()"] --> ReadSignature["Read File Signature"]
    
    ReadSignature --> CheckSignature{"Check Signature"}
    
    CheckSignature -->|"UnityWeb/UnityRaw/\nUnityArchive/UnityFS"| ReturnBundle["Return BundleFile"]
    CheckSignature -->|"UnityWebData1.0"| ReturnWeb["Return WebFile"]
    CheckSignature -->|"Other"| CheckMagic{"Check Magic Bytes"}
    
    CheckMagic -->|"GZip Magic"| ReturnGZip["Return GZipFile"]
    CheckMagic -->|"Brotli Magic"| ReturnBrotli["Return BrotliFile"]
    CheckMagic -->|"Zip Magic"| ReturnZip["Return ZipFile"]
    CheckMagic -->|"None of above"| CheckSerialized{"Is Serialized File?"}
    
    CheckSerialized -->|"Yes"| ReturnAssets["Return AssetsFile"]
    CheckSerialized -->|"No"| ReturnResource["Return ResourceFile"]
```

### AssetsFile Handling

For Unity serialized assets files:
1. Create a new `SerializedFile` instance
2. Read the file header and metadata
3. Read type information
4. Read object info for each object in the file
5. Add the file to the `assetsFileList`
6. Process external references to other assets files

### BundleFile Handling

For Unity bundle files:
1. Create a new `BundleFile` instance
2. Read the bundle header
3. Read blocks info and directory structure
4. Extract files from the bundle
5. For each extracted file, detect its type and process accordingly
6. If it's an assets file, load it as a `SerializedFile`

### WebFile Handling

For Unity web files:
1. Create a new `WebFile` instance
2. Read the web file header
3. Extract files from the web file
4. For each extracted file, detect its type and process accordingly
5. Process assets, bundles, or web files as needed

### Compressed File Handling

For compressed files:
1. Decompress the file using the appropriate method (`DecompressGZip`, `DecompressBrotli`)
2. Create a new `FileReader` for the decompressed data
3. Process the decompressed file according to its type

Sources: [AssetStudio/FileReader.cs:26-64](), [AssetStudio/AssetsManager.cs:96-148](), [AssetStudio/AssetsManager.cs:177-247](), [AssetStudio/ImportHelper.cs:54-80]()

## Asset Deserialization

After files are loaded, the system deserializes the binary data into C# objects:

```mermaid
flowchart TD
    Start["ReadAssets()"] --> CountObjects["Calculate Total Objects"]
    
    CountObjects --> IterateFiles["For Each SerializedFile"]
    IterateFiles --> IterateObjects["For Each ObjectInfo"]
    
    IterateObjects --> CreateReader["Create ObjectReader"]
    CreateReader --> DetermineType{"Determine Object Type"}
    
    DetermineType --> CreateObject["Create Corresponding Object"]
    CreateObject --> AddToAssetsFile["Add Object to AssetsFile"]
    
    AddToAssetsFile --> CheckMoreObjects{"More Objects?"}
    
    CheckMoreObjects -->|"Yes"| IterateObjects
    CheckMoreObjects -->|"No"| CheckMoreFiles{"More Files?"}
    
    CheckMoreFiles -->|"Yes"| IterateFiles
    CheckMoreFiles -->|"No"| End["Asset Deserialization Complete"]
```

The asset deserialization process involves:

1. For each `SerializedFile` in the `assetsFileList`:
   - For each `ObjectInfo` in the file:
     - Create an `ObjectReader` for the object
     - Determine the object type based on the class ID
     - Create the appropriate object instance (Texture2D, Mesh, GameObject, etc.)
     - Add the object to the file's object collection

2. After all objects are deserialized, process them to set up relationships:
   - Link GameObjects to their components
   - Link sprites to sprite atlases
   - Resolve other object references

This process creates a fully connected graph of objects that can be processed by the rest of the system.

Sources: [AssetStudio/AssetsManager.cs:379-501](), [AssetStudio/AssetsManager.cs:503-564]()

## External References Handling

Unity assets often reference other assets across different files. The `PPtr` (Persistent Pointer) class is used to handle these references:

```mermaid
classDiagram
    class PPtr~T~ {
        +int m_FileID
        +long m_PathID
        -SerializedFile assetsFile
        -int index
        +TryGet(out T result)
        +Set(T m_Object)
        +bool IsNull
    }
    
    class Object {
        +long m_PathID
        +SerializedFile assetsFile
    }
    
    class SerializedFile {
        +List~FileIdentifier~ m_Externals
        +List~Object~ Objects
        +Dictionary~long,Object~ ObjectsDic
    }
    
    PPtr~T~ --> Object : references
    PPtr~T~ --> SerializedFile : uses
    Object --> SerializedFile : belongs to
```

The reference resolution process works as follows:

1. If `m_FileID` is 0, the reference points to an object in the same file.
2. If `m_FileID` is positive, the reference points to an object in an external file:
   - The index in `m_Externals` is `m_FileID - 1`
   - The external file name is retrieved
   - The actual file is looked up using `assetsFileIndexCache`
3. Once the file is identified, the object with the matching `m_PathID` is retrieved.

This mechanism allows objects to reference each other across different assets files, creating a complete representation of the Unity project's object graph.

Sources: [AssetStudio/Classes/PPtr.cs:5-130]()

## Handling Unity Version Differences

The asset loading system is designed to handle different Unity versions, as the file formats and structures can change between versions:

```mermaid
flowchart TD
    Start["SerializedFile Constructor"] --> ReadHeader["Read File Header"]
    
    ReadHeader --> CheckVersion{"Check header.m_Version"}
    
    CheckVersion -->|"Version >= 9"| ReadEndianness1["Read Endianness from Header"]
    CheckVersion -->|"Version < 9"| ReadEndianness2["Read Endianness from End of Metadata"]
    
    ReadEndianness1 --> CheckLargeFiles{"Version >= 22?"}
    ReadEndianness2 --> CheckLargeFiles
    
    CheckLargeFiles -->|"Yes"| ReadLargeHeader["Read Extended Header Fields"]
    CheckLargeFiles -->|"No"| ContinueReading["Continue with Standard Header"]
    
    ReadLargeHeader --> ReadMetadata["Read Metadata"]
    ContinueReading --> ReadMetadata
    
    ReadMetadata --> CheckVersion2{"Version >= 7?"}
    
    CheckVersion2 -->|"Yes"| ReadUnityVersion["Read Unity Version"]
    CheckVersion2 -->|"No"| UseDefaultVersion["Use Default Unity Version"]
    
    ReadUnityVersion --> CheckStripped{"Is Version Stripped?"}
    UseDefaultVersion --> CheckStripped
    
    CheckStripped -->|"Yes and No SpecifyUnityVersion"| ThrowError["Throw Exception"]
    CheckStripped -->|"Yes and Has SpecifyUnityVersion"| UseSpecifiedVersion["Use SpecifyUnityVersion"]
    CheckStripped -->|"No"| ContinueLoading["Continue Loading"]
    
    UseSpecifiedVersion --> ContinueLoading
    ContinueLoading --> End["Serialized File Loaded"]
```

Key version handling approaches:

1. The system detects the `SerializedFileFormatVersion` from the file header.
2. Different processing paths are taken based on the version number.
3. If the Unity version information is stripped from the file, the user must specify a version.
4. Type information reading differs based on the Unity version.

Sources: [AssetStudio/SerializedFile.cs:34-217](), [AssetStudio/SerializedFile.cs:349-358](), [AssetStudio/SerializedFileFormatVersion.cs:9-86]()

## Summary

The Asset Loading System in AssetStudio provides a robust framework for loading and deserializing Unity assets from various file formats. It handles complex file structures, different Unity versions, compression, and cross-references between assets, enabling the rest of the application to work with fully formed object graphs.

Its modular design allows for clean separation of concerns:
- `AssetsManager` coordinates the overall loading process
- `FileReader` handles file access and type detection
- `SerializedFile`, `BundleFile`, and `WebFile` process specific Unity file formats
- `ObjectReader` deserializes binary data into typed objects
- `PPtr` resolves references between objects

This system forms the foundation of AssetStudio, enabling the extraction, preview, and export of Unity assets.

---

# Page: AssetsManager

# AssetsManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/AssetsManager.cs](AssetStudio/AssetsManager.cs)
- [AssetStudio/Classes/PPtr.cs](AssetStudio/Classes/PPtr.cs)
- [AssetStudio/SerializedFile.cs](AssetStudio/SerializedFile.cs)
- [AssetStudio/SerializedFileFormatVersion.cs](AssetStudio/SerializedFileFormatVersion.cs)

</details>



## Overview

AssetsManager is the central class in AssetStudio responsible for loading, parsing, and managing Unity asset files. It orchestrates the entire asset loading process, handling various file formats, resolving dependencies between files, and creating in-memory representations of Unity assets.

This document covers how AssetsManager loads and processes asset files. For information about asset conversion after loading, see [Asset Conversion System](#5).

Sources: [AssetStudio/AssetsManager.cs:11-565]()

## Key Components and Properties

AssetsManager maintains several critical data structures that manage the loaded assets:

| Property | Type | Purpose |
|----------|------|---------|
| `assetsFileList` | `List<SerializedFile>` | Stores all loaded asset files |
| `assetsFileIndexCache` | `Dictionary<string, int>` | Cache for quick lookup of asset files by name |
| `resourceFileReaders` | `Dictionary<string, BinaryReader>` | Readers for resource files referenced by assets |
| `SpecifyUnityVersion` | `string` | Allows manually specifying the Unity version when processing stripped files |

Sources: [AssetStudio/AssetsManager.cs:13-17]()

## Asset Loading Architecture

```mermaid
flowchart TB
    subgraph "AssetsManager"
        LoadFiles["LoadFiles()"]
        LoadFolder["LoadFolder()"]
        Load["Load()"]
        LoadFile["LoadFile()"]
        DetectType["Based on FileType"]
        ProcessAssets["ProcessAssets()"]
        ReadAssets["ReadAssets()"]
    end
    
    subgraph "File Types"
        AssetsFile["AssetsFile"]
        BundleFile["BundleFile"]
        WebFile["WebFile"]
        GZipFile["GZipFile"]
        BrotliFile["BrotliFile"]
        ZipFile["ZipFile"]
    end
    
    subgraph "Loading Handlers"
        LoadAssetsFile["LoadAssetsFile()"]
        LoadBundleFile["LoadBundleFile()"]
        LoadWebFile["LoadWebFile()"]
        DecompressGZip["DecompressGZip()"]
        DecompressBrotli["DecompressBrotli()"]
        LoadZipFile["LoadZipFile()"]
    end
    
    subgraph "Asset Processing"
        CreateObjects["Create Objects by type"]
        ProcessReferences["Process Object References"]
    end
    
    User[("User")] -->|"Load Files"| LoadFiles
    User -->|"Load Folder"| LoadFolder
    
    LoadFiles --> Load
    LoadFolder --> Load
    
    Load --> LoadFile
    LoadFile --> DetectType
    
    DetectType -->|"FileType.AssetsFile"| LoadAssetsFile
    DetectType -->|"FileType.BundleFile"| LoadBundleFile
    DetectType -->|"FileType.WebFile"| LoadWebFile
    DetectType -->|"FileType.GZipFile"| DecompressGZip
    DetectType -->|"FileType.BrotliFile"| DecompressBrotli
    DetectType -->|"FileType.ZipFile"| LoadZipFile
    
    LoadAssetsFile --> ReadAssets
    LoadBundleFile --> ReadAssets
    LoadWebFile --> ReadAssets
    DecompressGZip --> LoadFile
    DecompressBrotli --> LoadFile
    LoadZipFile --> LoadFile
    
    ReadAssets --> CreateObjects
    CreateObjects --> ProcessAssets
    ProcessAssets --> ProcessReferences
```

Sources: [AssetStudio/AssetsManager.cs:24-94](), [AssetStudio/AssetsManager.cs:379-564]()

## Loading Process

AssetsManager's loading process follows these key steps:

1. **Initiate loading**: Through either `LoadFiles()` or `LoadFolder()`
2. **Pre-processing**: 
   - Merges split asset files
   - Processes split files to determine which files need to be loaded
3. **Loading loop**: 
   - Loads each file using `LoadFile()`
   - Detects file type and routes to appropriate handler
4. **Reading assets**: Reads all assets from the loaded files
5. **Processing assets**: Processes relationships between loaded assets

Sources: [AssetStudio/AssetsManager.cs:24-63]()

## File Type Detection and Handling

AssetsManager supports multiple file types that Unity uses to store assets:

```mermaid
flowchart LR
    reader["FileReader"] --> FileType{{"File Type?"}}
    
    FileType -->|"AssetsFile"| LoadAssetsFile["LoadAssetsFile()"]
    FileType -->|"BundleFile"| LoadBundleFile["LoadBundleFile()"]
    FileType -->|"WebFile"| LoadWebFile["LoadWebFile()"]
    FileType -->|"GZipFile"| DecompressGZip["DecompressGZip()"]
    FileType -->|"BrotliFile"| DecompressBrotli["DecompressBrotli()"]
    FileType -->|"ZipFile"| LoadZipFile["LoadZipFile()"]
    
    LoadAssetsFile --> SerializedFile["Create SerializedFile"]
    LoadBundleFile --> ExtractBundle["Extract contents"]
    LoadWebFile --> ExtractWeb["Extract contents"]
    DecompressGZip --> Decompress1["Decompress & reload"]
    DecompressBrotli --> Decompress2["Decompress & reload"]
    LoadZipFile --> ExtractZip["Extract & load entries"]
    
    ExtractBundle --> SubFiles1["Process sub-files"]
    ExtractWeb --> SubFiles2["Process sub-files"]
    ExtractZip --> SubFiles3["Process sub-files"]
    
    SubFiles1 --> FileType
    SubFiles2 --> FileType
    SubFiles3 --> FileType
```

Sources: [AssetStudio/AssetsManager.cs:71-346]()

### Assets File Loading

When loading an Assets file (`LoadAssetsFile`), AssetsManager:

1. Creates a new `SerializedFile` instance from the file
2. Checks for Unity version stripping and handles version information
3. Adds the file to the `assetsFileList`
4. Processes external references in the file
5. Recursively loads referenced files if they exist

Sources: [AssetStudio/AssetsManager.cs:96-149]()

### Bundle File Loading

For Bundle files (`LoadBundleFile`), the process:

1. Creates a `BundleFile` instance to parse the bundle
2. Extracts all files contained in the bundle
3. For each extracted file:
   - If it's an Assets file, loads it using Unity version from the bundle
   - Otherwise, stores it in the resource file readers dictionary

Sources: [AssetStudio/AssetsManager.cs:177-210]()

### Web File Loading

Web files (`LoadWebFile`) follow a similar process to bundle files:

1. Create a `WebFile` instance
2. Extract contained files
3. Process each file based on its type (Assets, Bundle, Web, or Resource)

Sources: [AssetStudio/AssetsManager.cs:212-247]()

### Archive Files

For compressed files:
- GZip and Brotli files are decompressed and then reloaded
- Zip files are extracted, and each entry is processed based on its type
- Split files within archives are also merged and processed

Sources: [AssetStudio/AssetsManager.cs:249-346]()

## Asset Reading Phase

After loading all files, the `ReadAssets` method creates objects for each asset entry:

1. For each `SerializedFile` in `assetsFileList`
2. For each object entry in the file
3. Create an `ObjectReader` for the entry
4. Based on the object's `ClassIDType`, create the appropriate asset object type
5. Add the created object to the file's object list

```mermaid
flowchart TB
    ReadAssets["ReadAssets()"] --> ForEachFile["For each SerializedFile"]
    ForEachFile --> ForEachObject["For each ObjectInfo"]
    ForEachObject --> CreateReader["Create ObjectReader"]
    CreateReader --> SwitchType{"Switch on ClassIDType"}
    
    SwitchType -->|"Texture2D"| CreateTexture["new Texture2D()"]
    SwitchType -->|"Mesh"| CreateMesh["new Mesh()"]
    SwitchType -->|"Material"| CreateMaterial["new Material()"]
    SwitchType -->|"GameObject"| CreateGameObject["new GameObject()"]
    SwitchType -->|"Transform"| CreateTransform["new Transform()"]
    SwitchType -->|"MonoBehaviour"| CreateMonoBehaviour["new MonoBehaviour()"]
    SwitchType -->|"Other types..."| CreateOtherTypes["..."]
    
    CreateTexture --> AddObject["Add object to SerializedFile"]
    CreateMesh --> AddObject
    CreateMaterial --> AddObject
    CreateGameObject --> AddObject
    CreateTransform --> AddObject
    CreateMonoBehaviour --> AddObject
    CreateOtherTypes --> AddObject
```

Sources: [AssetStudio/AssetsManager.cs:379-501]()

## Asset Processing Phase

After reading all assets, the `ProcessAssets` method establishes relationships between objects:

1. For each asset in `assetsFileList`
2. For each object in the file
3. Process specific object types to establish references:
   - For `GameObject` objects, link to components like Transform, MeshRenderer, etc.
   - For `SpriteAtlas` objects, establish references to contained sprites

This phase ensures that all object relationships are correctly established in memory.

Sources: [AssetStudio/AssetsManager.cs:503-564]()

## Cross-File Reference Resolution

AssetsManager plays a crucial role in resolving references between different asset files:

```mermaid
flowchart TB
    subgraph "PPtr Resolution"
        PPtr["PPtr<T>"] --> TryGetAssetsFile["TryGetAssetsFile()"]
        TryGetAssetsFile --> FileIdCheck{"m_FileID check"}
        
        FileIdCheck -->|"m_FileID == 0"| SameFile["Use same file"]
        FileIdCheck -->|"m_FileID > 0"| ExternalFile["Find external file"]
        
        ExternalFile --> CheckCache["Check assetsFileIndexCache"]
        CheckCache --> FindInList["Find in assetsFileList"]
        
        SameFile --> PathIDLookup["Look up by m_PathID"]
        FindInList --> PathIDLookup
        
        PathIDLookup --> ReturnObject["Return object"]
    end
    
    subgraph "AssetsManager"
        assetsFileList["assetsFileList"]
        assetsFileIndexCache["assetsFileIndexCache"]
    end
    
    ExternalFile --> assetsFileIndexCache
    FindInList --> assetsFileList
```

This system allows pointers (`PPtr<T>`) to resolve objects across different asset files, using the AssetsManager as the central repository of all loaded assets.

Sources: [AssetStudio/Classes/PPtr.cs:5-130]()

## Unity Version Handling

AssetsManager provides specialized handling for Unity version information:

1. Supports manually setting Unity version via `SpecifyUnityVersion` property
2. Detects version-stripped files and requires version to be specified
3. Passes version information to SerializedFile for proper parsing

This is critical because different Unity versions use different serialization formats.

Sources: [AssetStudio/AssetsManager.cs:349-359](), [AssetStudio/SerializedFile.cs:220-230]()

## Cleanup

AssetsManager provides a `Clear()` method to free all resources:

1. Clears all asset objects from memory
2. Closes all file readers
3. Clears all tracking dictionaries and lists

This should be called when finished with asset processing to free memory.

Sources: [AssetStudio/AssetsManager.cs:361-377]()

---

# Page: Bundle and Web File Processing

# Bundle and Web File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/BuildTarget.cs](AssetStudio/BuildTarget.cs)
- [AssetStudio/BundleFile.cs](AssetStudio/BundleFile.cs)
- [AssetStudio/EndianBinaryReader.cs](AssetStudio/EndianBinaryReader.cs)
- [AssetStudio/EndianType.cs](AssetStudio/EndianType.cs)
- [AssetStudio/FileReader.cs](AssetStudio/FileReader.cs)
- [AssetStudio/FileType.cs](AssetStudio/FileType.cs)
- [AssetStudio/ImportHelper.cs](AssetStudio/ImportHelper.cs)
- [AssetStudio/ObjectInfo.cs](AssetStudio/ObjectInfo.cs)
- [AssetStudio/ObjectReader.cs](AssetStudio/ObjectReader.cs)
- [AssetStudio/SerializedFileHeader.cs](AssetStudio/SerializedFileHeader.cs)
- [AssetStudio/SerializedType.cs](AssetStudio/SerializedType.cs)
- [AssetStudio/StreamFile.cs](AssetStudio/StreamFile.cs)
- [AssetStudio/WebFile.cs](AssetStudio/WebFile.cs)

</details>



## Purpose and Scope

This document explains how AssetStudio processes Unity's asset bundle files, web files, and various compressed archive formats. These file types serve as containers for Unity assets and require special processing before the individual assets can be extracted and viewed. For information about how the extracted assets are subsequently handled, see [Asset Loading System](#3.1) and [Asset Classes](#4).

## File Types and Detection

AssetStudio supports several container and archive formats used by Unity. The system first determines the file type through signature detection before processing it appropriately.

```mermaid
flowchart TD
    input["Input File"] --> detection["FileType Detection"]
    detection --> |"UnityWeb/UnityRaw/\nUnityArchive/UnityFS"| bundleType["BundleFile"]
    detection --> |"UnityWebData1.0"| webType["WebFile"]
    detection --> |"GZip signature"| gzipType["GZipFile"]
    detection --> |"Brotli signature"| brotliType["BrotliFile"]
    detection --> |"ZIP signature"| zipType["ZipFile"]
    detection --> |"Serialized file\nheader check"| assetsType["AssetsFile"]
    detection --> |"Other"| resourceType["ResourceFile"]
    
    bundleType --> processing["Processed by\nappropriate handler"]
    webType --> processing
    gzipType --> decompression["Decompression"]
    brotliType --> decompression
    zipType --> extraction["File Extraction"]
    
    decompression --> detection
    extraction --> detection
```

Sources: [AssetStudio/FileReader.cs:26-65](), [AssetStudio/FileType.cs:9-18]()

The file type detection is performed by examining file signatures and headers. For bundle files, the system checks for signatures like "UnityWeb", "UnityRaw", "UnityArchive", or "UnityFS". Web files are identified by the "UnityWebData1.0" signature. Compressed files are detected by their magic numbers.

## Bundle File Processing

Unity bundle files are archives that contain multiple Unity assets. The exact structure and compression method vary based on the bundle format and version.

### Bundle File Structure

```mermaid
classDiagram
    class BundleFile {
        +Header m_Header
        -StorageBlock[] m_BlocksInfo
        -Node[] m_DirectoryInfo
        +StreamFile[] fileList
        +BundleFile(FileReader)
    }
    
    class Header {
        +string signature
        +uint version
        +string unityVersion
        +string unityRevision
        +long size
        +uint compressedBlocksInfoSize
        +uint uncompressedBlocksInfoSize
        +ArchiveFlags flags
    }
    
    class StorageBlock {
        +uint compressedSize
        +uint uncompressedSize
        +StorageBlockFlags flags
    }
    
    class Node {
        +long offset
        +long size
        +uint flags
        +string path
    }
    
    class StreamFile {
        +string path
        +string fileName
        +Stream stream
    }
    
    BundleFile *-- Header
    BundleFile *-- StorageBlock : contains
    BundleFile *-- Node : contains
    BundleFile *-- StreamFile : produces
```

Sources: [AssetStudio/BundleFile.cs:34-68](), [AssetStudio/StreamFile.cs:5-11]()

### Bundle Format Types

Bundle files come in several formats, each with different processing requirements:

- **UnityFS** - Modern format with adjustable compression
- **UnityWeb** - Older format using LZMA compression
- **UnityRaw** - Older format with no compression
- **UnityArchive** - Specialized archive format

### Bundle Processing Workflow

```mermaid
flowchart TB
    input["BundleFile(FileReader)"] --> checkSignature["Check Signature"]
    
    checkSignature --> |"UnityWeb/UnityRaw v6+"| unityFS["Process as UnityFS"]
    checkSignature --> |"UnityWeb/UnityRaw v<6"| legacyBundle["Process Legacy Bundle"]
    checkSignature --> |"UnityArchive"| archiveBundle["Process Archive (TODO)"]
    
    legacyBundle --> readHeaderAndBlocks["ReadHeaderAndBlocksInfo"]
    legacyBundle --> createStream["CreateBlocksStream"]
    legacyBundle --> readBlocksAndDir["ReadBlocksAndDirectory"]
    legacyBundle --> readFiles["ReadFiles"]
    
    unityFS --> readHeader["ReadHeader"]
    unityFS --> readBlocksInfoAndDirectory["ReadBlocksInfoAndDirectory"]
    unityFS --> createStream
    unityFS --> readBlocks["ReadBlocks"]
    unityFS --> readFiles
    
    subgraph "Decompression Process"
        readBlocksInfoAndDirectory --> detectCompression["Detect Compression Type"]
        detectCompression --> |"None"| noDecompress["Use Raw Data"]
        detectCompression --> |"LZMA"| lzmaDecompress["LZMA Decompression"]
        detectCompression --> |"LZ4/LZ4HC"| lz4Decompress["LZ4 Decompression"]
    end
    
    readFiles --> output["StreamFile[] fileList"]
```

Sources: [AssetStudio/BundleFile.cs:69-102](), [AssetStudio/BundleFile.cs:217-357]()

### Compression Types

AssetStudio supports multiple compression types used in Unity bundles:

| Compression Type | Enum Value | Description |
|------------------|------------|-------------|
| None             | 0          | No compression |
| LZMA             | 1          | Legacy compression, high ratio but slow |
| LZ4              | 2          | Fast compression with good ratio |
| LZ4HC            | 3          | High compression variant of LZ4 |
| LZHAM            | 4          | High compression (rarely used) |

Sources: [AssetStudio/BundleFile.cs:25-32](), [AssetStudio/BundleFile.cs:249-280]()

### Bundle File Flags

Bundle files use flags to indicate various properties:

#### ArchiveFlags

```
CompressionTypeMask = 0x3f
BlocksAndDirectoryInfoCombined = 0x40
BlocksInfoAtTheEnd = 0x80
OldWebPluginCompatibility = 0x100
BlockInfoNeedPaddingAtStart = 0x200
```

#### StorageBlockFlags

```
CompressionTypeMask = 0x3f
Streamed = 0x40
```

Sources: [AssetStudio/BundleFile.cs:9-23]()

## Web File Processing

Web files are another container format used by Unity, primarily for web-based content delivery.

### Web File Structure

```mermaid
classDiagram
    class WebFile {
        +StreamFile[] fileList
        +WebFile(EndianBinaryReader)
    }
    
    class WebData {
        +int dataOffset
        +int dataLength
        +string path
    }
    
    class StreamFile {
        +string path
        +string fileName
        +Stream stream
    }
    
    WebFile *-- WebData : processes
    WebFile *-- StreamFile : produces
```

Sources: [AssetStudio/WebFile.cs:7-46]()

### Web File Processing Flow

```mermaid
flowchart TD
    start["WebFile Constructor"] --> readSignature["Read 'UnityWebData1.0' Signature"]
    readSignature --> readHeaderLength["Read Header Length"]
    readHeaderLength --> readDataEntries["Read Data Entries (WebData)"]
    readDataEntries --> createFileList["Create StreamFile Array"]
    createFileList --> processEntries["For Each Data Entry"]
    processEntries --> createStreamFile["Create StreamFile"]
    createStreamFile --> setPath["Set Path & Filename"]
    setPath --> readData["Read Data into Memory Stream"]
    readData --> addToList["Add to fileList"]
    addToList --> result["Return fileList"]
```

Sources: [AssetStudio/WebFile.cs:18-43]()

Web files have a simpler structure compared to bundle files. They contain a header with metadata about the contained files, followed by the actual file data. The system reads the header to determine the locations and sizes of all contained files, then extracts them into memory streams.

## Compressed Archive Processing

AssetStudio supports several compressed file formats that may contain bundle files or other asset files.

### GZip and Brotli Decompression

```mermaid
flowchart LR
    input["Compressed File"] --> detectType["Detect Type"]
    detectType --> |"GZip"| gzipDecompress["DecompressGZip"]
    detectType --> |"Brotli"| brotliDecompress["DecompressBrotli"]
    
    gzipDecompress --> createGZipStream["Create GZipStream"]
    brotliDecompress --> createBrotliStream["Create BrotliInputStream"]
    
    createGZipStream --> copyToMemory["Copy to Memory Stream"]
    createBrotliStream --> copyToMemory
    
    copyToMemory --> createReader["Create New FileReader"]
    createReader --> redetect["Re-detect File Type"]
```

Sources: [AssetStudio/ImportHelper.cs:54-80](), [AssetStudio/FileReader.cs:40-53]()

When a compressed file is detected, AssetStudio decompresses it into memory and then reprocesses it to determine its actual file type.

### Split File Processing

Unity sometimes splits large files into multiple parts with extensions like `.split0`, `.split1`, etc. AssetStudio provides utilities to merge these files:

```mermaid
flowchart TD
    start["Start Processing"] --> findSplitFiles["Find .split0 Files"]
    findSplitFiles --> forEachSplitFile["For Each .split0 File"]
    forEachSplitFile --> checkDestExists["Check if Destination Exists"]
    checkDestExists --> |"No"| getAllParts["Get All Split Parts"]
    getAllParts --> createDestFile["Create Destination File"]
    createDestFile --> forEachPart["For Each Split Part"]
    forEachPart --> copyPartToDestination["Copy Part to Destination"]
    copyPartToDestination --> nextPart["Next Part"]
    nextPart --> |"More Parts"| forEachPart
    nextPart --> |"Done"| nextSplitFile["Next Split File"]
    nextSplitFile --> |"More Files"| forEachSplitFile
    checkDestExists --> |"Yes"| nextSplitFile
```

Sources: [AssetStudio/ImportHelper.cs:11-35](), [AssetStudio/ImportHelper.cs:37-52]()

## Integration with Asset Loading Pipeline

Bundle and web file processing is a key part of the overall asset loading pipeline in AssetStudio.

```mermaid
flowchart TD
    start["User Selects Files"] --> detectFileType["FileReader Detects Type"]
    
    detectFileType --> |"AssetsFile"| processAssetsFile["Process Assets File"]
    detectFileType --> |"BundleFile"| processBundleFile["Process Bundle File"]
    detectFileType --> |"WebFile"| processWebFile["Process Web File"]
    detectFileType --> |"Compressed"| decompressFile["Decompress File"]
    
    processBundleFile --> extractStreamFiles["Extract StreamFile Array"]
    processWebFile --> extractStreamFiles
    decompressFile --> detectFileType
    
    extractStreamFiles --> forEachFile["For Each StreamFile"]
    forEachFile --> processAsFile["Process as Assets File"]
    processAsFile --> createObjects["Create Asset Objects"]
    processAssetsFile --> createObjects
    
    createObjects --> displayAssets["Display in AssetStudio GUI"]
```

Sources: [AssetStudio/FileReader.cs:26-65](), [AssetStudio/BundleFile.cs:69-102](), [AssetStudio/WebFile.cs:18-43]()

The bundle and web file processing is responsible for extracting the raw asset data from container formats so that it can be passed to the serialized file processor, which then creates the actual asset objects that can be viewed and exported by the user.

---

# Page: Asset Classes

# Asset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/AnimationClip.cs](AssetStudio/Classes/AnimationClip.cs)
- [AssetStudio/Classes/AudioClip.cs](AssetStudio/Classes/AudioClip.cs)
- [AssetStudio/Classes/Avatar.cs](AssetStudio/Classes/Avatar.cs)
- [AssetStudio/Classes/GameObject.cs](AssetStudio/Classes/GameObject.cs)
- [AssetStudio/Classes/Material.cs](AssetStudio/Classes/Material.cs)
- [AssetStudio/Classes/Mesh.cs](AssetStudio/Classes/Mesh.cs)
- [AssetStudio/Classes/MovieTexture.cs](AssetStudio/Classes/MovieTexture.cs)
- [AssetStudio/Classes/Renderer.cs](AssetStudio/Classes/Renderer.cs)
- [AssetStudio/Classes/Shader.cs](AssetStudio/Classes/Shader.cs)
- [AssetStudio/Classes/Sprite.cs](AssetStudio/Classes/Sprite.cs)
- [AssetStudio/Classes/SpriteAtlas.cs](AssetStudio/Classes/SpriteAtlas.cs)
- [AssetStudio/Classes/TextAsset.cs](AssetStudio/Classes/TextAsset.cs)
- [AssetStudio/Classes/Texture.cs](AssetStudio/Classes/Texture.cs)
- [AssetStudio/Classes/Texture2D.cs](AssetStudio/Classes/Texture2D.cs)
- [AssetStudio/Classes/Transform.cs](AssetStudio/Classes/Transform.cs)
- [AssetStudio/Classes/VideoClip.cs](AssetStudio/Classes/VideoClip.cs)
- [AssetStudio/Extensions/BinaryReaderExtensions.cs](AssetStudio/Extensions/BinaryReaderExtensions.cs)
- [AssetStudio/ResourceReader.cs](AssetStudio/ResourceReader.cs)
- [AssetStudioUtility/AudioClipConverter.cs](AssetStudioUtility/AudioClipConverter.cs)
- [AssetStudioUtility/ShaderConverter.cs](AssetStudioUtility/ShaderConverter.cs)
- [AssetStudioUtility/SpriteHelper.cs](AssetStudioUtility/SpriteHelper.cs)

</details>



## Purpose and Scope

This page documents the core asset classes in AssetStudio that represent different Unity asset types. These classes define the structure and format of the deserialized data from Unity asset files. Each asset class corresponds to a specific asset type in Unity (such as textures, meshes, animations) and provides mechanisms to read, interpret, and access the asset data.

For information about loading and processing these assets from files, see [Asset Loading System](#3). For details on how assets are converted to standard formats for export, see [Asset Conversion System](#5).

## Class Hierarchy

The AssetStudio asset classes follow a hierarchical inheritance structure that mirrors Unity's own asset organization:

```mermaid
classDiagram
    class Object {
        +string m_Name
        +Object(ObjectReader reader)
    }
    class NamedObject {
        +NamedObject(ObjectReader reader)
    }
    class EditorExtension {
        +EditorExtension(ObjectReader reader)
    }
    class Component {
        +PPtr~GameObject~ m_GameObject
        +Component(ObjectReader reader)
    }
    class Behaviour {
        +bool m_Enabled
        +Behaviour(ObjectReader reader)
    }
    
    Object <|-- NamedObject
    Object <|-- EditorExtension
    EditorExtension <|-- Component
    Component <|-- Behaviour
    
    NamedObject <|-- Texture
    NamedObject <|-- Mesh
    NamedObject <|-- AnimationClip
    NamedObject <|-- Shader
    NamedObject <|-- TextAsset
    NamedObject <|-- AudioClip
    
    Texture <|-- Texture2D
    Texture <|-- MovieTexture
    
    EditorExtension <|-- GameObject
    
    Component <|-- Transform
    Component <|-- Renderer
    
    Renderer <|-- MeshRenderer
    Renderer <|-- SkinnedMeshRenderer
```

All asset classes ultimately derive from a base `Object` class. The primary branches include:

- `NamedObject`: Base class for most content assets (textures, meshes, audio)
- `EditorExtension`: Base class for scene structure elements (GameObjects)
- `Component`: Base class for components that can be attached to GameObjects

Sources: [AssetStudio/Classes/Mesh.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs), [AssetStudio/Classes/Texture.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture.cs), [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs)

## Common Asset Class Patterns

All asset classes in AssetStudio follow several common patterns:

1. **Versioned Reading**: Asset classes handle different Unity versions by conditionally reading different data structures based on the asset version.

2. **Object Reader Construction**: All asset classes take an `ObjectReader` in their constructor to read data from the binary asset file.

3. **Resource References**: Many assets use `ResourceReader` to handle external data (textures, audio data, mesh data).

4. **Cross-References**: Assets reference other assets using `PPtr<T>` (Persistent Pointer) template.

```mermaid
sequenceDiagram
    participant AssetFile as "Asset File"
    participant ObjectReader as "ObjectReader"
    participant AssetClass as "Asset Class"
    participant ResourceReader as "ResourceReader"
    
    AssetFile->>ObjectReader: Create reader for object data
    ObjectReader->>AssetClass: Construct with reader
    AssetClass->>ObjectReader: Read version info
    AssetClass->>ObjectReader: Read properties based on version
    AssetClass->>ResourceReader: Request external resource data
    ResourceReader->>AssetFile: Read from main or external file
    ResourceReader->>AssetClass: Return resource data
```

Sources: [AssetStudio/Classes/Texture2D.cs:65-144](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs), [AssetStudio/ResourceReader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/ResourceReader.cs)

## Key Asset Types

### Visual Assets

#### Texture2D

Represents a 2D texture asset used for materials, sprites, and UI elements.

```mermaid
classDiagram
    class Texture2D {
        +int m_Width
        +int m_Height
        +TextureFormat m_TextureFormat
        +bool m_MipMap
        +int m_MipCount
        +GLTextureSettings m_TextureSettings
        +ResourceReader image_data
        +StreamingInfo m_StreamData
    }
    
    class StreamingInfo {
        +long offset
        +uint size
        +string path
    }
    
    class GLTextureSettings {
        +int m_FilterMode
        +int m_Aniso
        +float m_MipBias
        +int m_WrapMode
    }
    
    Texture2D --> StreamingInfo
    Texture2D --> GLTextureSettings
```

The `Texture2D` class handles various texture formats and compression types used by Unity. It can read from either embedded data or external resource files referenced by `StreamingInfo`.

Sources: [AssetStudio/Classes/Texture2D.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs)

#### Mesh

Represents 3D geometry data with vertices, normals, UVs, and triangles.

```mermaid
classDiagram
    class Mesh {
        +SubMesh[] m_SubMeshes
        +BlendShapeData m_Shapes
        +Matrix4x4[] m_BindPose
        +int m_VertexCount
        +float[] m_Vertices
        +float[] m_Normals
        +float[] m_UV0, m_UV1, m_UV2, m_UV3
        +float[] m_Tangents
        +List~uint~ m_Indices
        +ProcessData()
    }
    
    class SubMesh {
        +uint firstByte
        +uint indexCount
        +GfxPrimitiveType topology
        +uint triangleCount
    }
    
    class BlendShapeData {
        +BlendShapeVertex[] vertices
        +MeshBlendShape[] shapes
        +MeshBlendShapeChannel[] channels
    }
    
    Mesh --> SubMesh : "contains"
    Mesh --> BlendShapeData : "contains"
```

The `Mesh` class handles complex geometry data including support for:
- Multiple submeshes with different material assignments
- Vertex formats for different Unity versions
- Blend shapes for facial animations and deformations
- Bone weights for skinned meshes

Sources: [AssetStudio/Classes/Mesh.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs)

#### Sprite

Represents 2D game elements that reference texture data with specific regions and properties.

```mermaid
classDiagram
    class Sprite {
        +Rectf m_Rect
        +Vector2 m_Offset
        +Vector4 m_Border
        +float m_PixelsToUnits
        +Vector2 m_Pivot
        +PPtr~SpriteAtlas~ m_SpriteAtlas
        +SpriteRenderData m_RD
    }
    
    class SpriteRenderData {
        +PPtr~Texture2D~ texture
        +PPtr~Texture2D~ alphaTexture
        +Rectf textureRect
        +Vector2 textureRectOffset
        +SpriteSettings settingsRaw
    }
    
    class SpriteAtlas {
        +PPtr~Sprite~[] m_PackedSprites
        +Dictionary~KeyValuePair~Guid,long~,SpriteAtlasData~ m_RenderDataMap
    }
    
    Sprite --> SpriteRenderData : "contains"
    Sprite --> SpriteAtlas : "references"
    SpriteRenderData --> "Texture2D" : "references"
```

Sprites may be individual or part of a sprite atlas. The `SpriteHelper` class provides functionality to extract sprite images from texture data.

Sources: [AssetStudio/Classes/Sprite.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Sprite.cs), [AssetStudio/Classes/SpriteAtlas.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/SpriteAtlas.cs), [AssetStudioUtility/SpriteHelper.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/SpriteHelper.cs)

### Audio Assets

#### AudioClip

Represents sound data that may be compressed in various formats.

```mermaid
classDiagram
    class AudioClip {
        +int m_Format
        +FMODSoundType m_Type
        +AudioCompressionFormat m_CompressionFormat
        +int m_Frequency
        +int m_Channels
        +float m_Length
        +string m_Source
        +ResourceReader m_AudioData
    }
    
    class AudioClipConverter {
        +AudioClip m_AudioClip
        +byte[] ConvertToWav()
        +string GetExtensionName()
        +bool IsSupport
    }
    
    AudioClipConverter --> AudioClip : "converts"
```

The `AudioClip` class supports various audio formats and compression types, with the `AudioClipConverter` providing functionality to convert to standard formats like WAV.

Sources: [AssetStudio/Classes/AudioClip.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AudioClip.cs), [AssetStudioUtility/AudioClipConverter.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/AudioClipConverter.cs)

### Shader Assets

#### Shader

Represents GPU programs used for rendering materials with complex properties.

```mermaid
classDiagram
    class Shader {
        +byte[] m_Script
        +SerializedShader m_ParsedForm
        +byte[] compressedBlob
        +byte[] m_SubProgramBlob
        +ShaderCompilerPlatform[] platforms
    }
    
    class SerializedShader {
        +string m_Name
        +SerializedProperties m_PropInfo
        +SerializedSubShader[] m_SubShaders
        +string m_FallbackName
    }
    
    class SerializedSubProgram {
        +uint m_BlobIndex
        +ParserBindChannels m_Channels
        +ShaderGpuProgramType m_GpuProgramType
    }
    
    class ShaderConverter {
        +string Convert(Shader shader)
    }
    
    Shader --> SerializedShader : "contains"
    SerializedShader --> "SerializedSubShader[]" : "contains"
    "SerializedSubShader[]" --> "SerializedSubProgram[]" : "contains"
    ShaderConverter --> Shader : "converts"
```

The `Shader` class represents complex rendering programs with multiple sub-shaders and variants. The `ShaderConverter` provides functionality to convert Unity shader bytecode to human-readable shader code.

Sources: [AssetStudio/Classes/Shader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Shader.cs), [AssetStudioUtility/ShaderConverter.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/ShaderConverter.cs)

### Animation Assets

#### AnimationClip

Represents keyframe-based animations for properties of game objects.

```mermaid
classDiagram
    class AnimationClip {
        +AnimationType m_AnimationType
        +bool m_Legacy
        +QuaternionCurve[] m_RotationCurves
        +Vector3Curve[] m_PositionCurves
        +Vector3Curve[] m_ScaleCurves
        +FloatCurve[] m_FloatCurves
        +PPtrCurve[] m_PPtrCurves
        +AnimationClipBindingConstant m_ClipBindingConstant
        +AnimationEvent[] m_Events
    }
    
    class AnimationCurve~T~ {
        +Keyframe~T~[] m_Curve
        +int m_PreInfinity
        +int m_PostInfinity
    }
    
    class Keyframe~T~ {
        +float time
        +T value
        +T inSlope
        +T outSlope
    }
    
    class CompressedAnimationCurve {
        +string m_Path
        +PackedIntVector m_Times
        +PackedQuatVector m_Values
        +PackedFloatVector m_Slopes
    }
    
    AnimationClip --> "AnimationCurve~Vector3~[]" : "contains position curves"
    AnimationClip --> "AnimationCurve~Quaternion~[]" : "contains rotation curves"
    AnimationClip --> "CompressedAnimationCurve[]" : "contains compressed curves"
    "AnimationCurve~T~" --> "Keyframe~T~[]" : "contains"
```

The `AnimationClip` class supports various animation types and formats, including legacy and generic animations, humanoid animations, and compressed animations.

Sources: [AssetStudio/Classes/AnimationClip.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs)

### Scene Structure Assets

#### GameObject

Represents objects in a Unity scene that can have components attached.

```mermaid
classDiagram
    class GameObject {
        +PPtr~Component~[] m_Components
        +string m_Name
        +Transform m_Transform
    }
    
    class Transform {
        +Quaternion m_LocalRotation
        +Vector3 m_LocalPosition
        +Vector3 m_LocalScale
        +PPtr~Transform~[] m_Children
        +PPtr~Transform~ m_Father
    }
    
    class Renderer {
        +PPtr~Material~[] m_Materials
        +StaticBatchInfo m_StaticBatchInfo
    }
    
    class MeshRenderer {
    }
    
    class MeshFilter {
        +PPtr~Mesh~ m_Mesh
    }
    
    GameObject --> "Transform" : "has component"
    GameObject --> "Renderer" : "has component"
    GameObject --> "MeshFilter" : "has component"
    Renderer <|-- MeshRenderer
```

The `GameObject` class represents Unity scene objects with a hierarchy defined by `Transform` components. Various components like `MeshRenderer` and `MeshFilter` provide functionality to the GameObject.

Sources: [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs), [AssetStudio/Classes/Transform.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Transform.cs), [AssetStudio/Classes/Renderer.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Renderer.cs)

## Cross-References Between Asset Types

The asset classes in AssetStudio form a complex network of relationships that reflect how Unity's assets reference each other:

```mermaid
graph TB
    GameObject --> |"has"| Transform
    GameObject --> |"has"| MeshFilter
    GameObject --> |"has"| MeshRenderer
    
    MeshFilter --> |"references"| Mesh
    
    MeshRenderer --> |"references"| Material
    
    Material --> |"references"| Shader
    Material --> |"references"| Texture2D
    
    Sprite --> |"references"| Texture2D
    Sprite --> |"may be in"| SpriteAtlas
    
    AnimationClip --> |"animates"| GameObject
    AnimationClip --> |"may reference"| Sprite
    
    AudioSource --> |"references"| AudioClip
```

This network of references is managed through `PPtr<T>` objects, which are persistent pointers that can resolve to actual objects during asset loading.

Sources: [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs), [AssetStudio/Classes/Material.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Material.cs)

## Version Handling

A key feature of the asset classes is their ability to handle different Unity versions. Most classes contain version-specific reading logic:

```
if (version[0] >= 2018) // Unity 2018 and newer
{
    // Read newer format
}
else if (version[0] >= 5) // Unity 5.x
{
    // Read Unity 5 format
}
else
{
    // Read legacy format
}
```

This allows AssetStudio to support a wide range of Unity versions from older projects to the latest releases.

Sources: [AssetStudio/Classes/Mesh.cs:476-680](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs), [AssetStudio/Classes/Texture2D.cs:65-144](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs)

## Resource Management

Many asset types contain both embedded data and references to external resources. The `ResourceReader` class handles accessing this data:

```mermaid
classDiagram
    class ResourceReader {
        +string path
        +SerializedFile assetsFile
        +long offset
        +long size
        +byte[] GetData()
        +void WriteData(string path)
    }
    
    class Texture2D {
        +ResourceReader image_data
        +StreamingInfo m_StreamData
    }
    
    class AudioClip {
        +ResourceReader m_AudioData
        +string m_Source
    }
    
    ResourceReader <-- Texture2D : "uses"
    ResourceReader <-- AudioClip : "uses"
```

The `ResourceReader` can read data from:
1. The main asset file (embedded data)
2. External resource files (referenced by path)
3. Split files (for large assets)

Sources: [AssetStudio/ResourceReader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/ResourceReader.cs), [AssetStudio/Classes/Texture2D.cs:134-143](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs), [AssetStudio/Classes/AudioClip.cs:82-91](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AudioClip.cs)

## Common Data Structures

Several common data structures are used across multiple asset classes:

### Vector and Matrix Types

- `Vector2`, `Vector3`, `Vector4`: Store coordinate data
- `Matrix4x4`: Used for transformations
- `Quaternion`: Used for rotations

### Binary Data Readers

- `BinaryReaderExtensions`: Provides methods to read common data types
- Custom methods for reading arrays, aligned strings, and structures

### Serialized Data Types

- `PackedFloatVector` and `PackedIntVector`: Compressed numeric data
- `SerializedProperties`: Shader and material properties

Sources: [AssetStudio/Extensions/BinaryReaderExtensions.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Extensions/BinaryReaderExtensions.cs), [AssetStudio/Classes/AnimationClip.cs:72-176](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs)

---

# Page: Mesh, Sprite, and Shader Assets

# Mesh, Sprite, and Shader Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/AnimationClip.cs](AssetStudio/Classes/AnimationClip.cs)
- [AssetStudio/Classes/Mesh.cs](AssetStudio/Classes/Mesh.cs)
- [AssetStudio/Classes/MovieTexture.cs](AssetStudio/Classes/MovieTexture.cs)
- [AssetStudio/Classes/Shader.cs](AssetStudio/Classes/Shader.cs)
- [AssetStudio/Classes/Sprite.cs](AssetStudio/Classes/Sprite.cs)
- [AssetStudio/Classes/SpriteAtlas.cs](AssetStudio/Classes/SpriteAtlas.cs)
- [AssetStudio/Classes/TextAsset.cs](AssetStudio/Classes/TextAsset.cs)
- [AssetStudio/Classes/Texture.cs](AssetStudio/Classes/Texture.cs)
- [AssetStudio/Extensions/BinaryReaderExtensions.cs](AssetStudio/Extensions/BinaryReaderExtensions.cs)
- [AssetStudioUtility/ShaderConverter.cs](AssetStudioUtility/ShaderConverter.cs)
- [AssetStudioUtility/SpriteHelper.cs](AssetStudioUtility/SpriteHelper.cs)

</details>



This page documents the core graphics asset classes in AssetStudio: Mesh, Sprite, and Shader. These three asset types form the fundamental building blocks for rendering 3D models, 2D graphics, and custom rendering effects in Unity games. This document explains how AssetStudio represents and processes these assets.

For information about audio and video assets, see [Audio and Video Assets](#4.2).

## Overview

AssetStudio provides specialized classes to parse and extract data from Unity's binary asset formats for meshes, sprites, and shaders:

```mermaid
graph TD
    A["Object<br>(Base class)"] --> B["NamedObject<br>(Named assets)"]
    B --> C["Mesh<br>(3D geometry)"]
    B --> D["Sprite<br>(2D graphics)"]
    B --> E["Shader<br>(Rendering code)"]
    B --> F["Texture<br>(Image data)"]
    F --> G["Texture2D"]
    G -.-> D
    D --> H["SpriteAtlas<br>(Collections of sprites)"]
```

Sources: `AssetStudio/Classes/Mesh.cs`, `AssetStudio/Classes/Sprite.cs`, `AssetStudio/Classes/Shader.cs`, `AssetStudio/Classes/SpriteAtlas.cs`, `AssetStudio/Classes/Texture.cs`

## Mesh Assets

A mesh in Unity represents 3D geometric data consisting of vertices, normals, UVs, and other attributes that define the shape of 3D models.

### Mesh Class Structure

The `Mesh` class in AssetStudio handles the reading and processing of mesh data from Unity asset files, supporting multiple Unity versions.

```mermaid
classDiagram
    class Mesh {
        +SubMesh[] m_SubMeshes
        +BlendShapeData m_Shapes
        +Matrix4x4[] m_BindPose
        +int m_VertexCount
        +float[] m_Vertices
        +float[] m_Normals
        +float[] m_Colors
        +float[] m_UV0...m_UV7
        +float[] m_Tangents
        +List~uint~ m_Indices
        +ProcessData()
    }
    
    class SubMesh {
        +uint firstByte
        +uint indexCount
        +GfxPrimitiveType topology
        +uint triangleCount
        +uint baseVertex
        +uint firstVertex
        +uint vertexCount
        +AABB localAABB
    }
    
    class VertexData {
        +uint m_CurrentChannels
        +uint m_VertexCount
        +ChannelInfo[] m_Channels
        +StreamInfo[] m_Streams
        +byte[] m_DataSize
    }
    
    class CompressedMesh {
        +PackedFloatVector m_Vertices
        +PackedFloatVector m_UV
        +PackedFloatVector m_Normals
        +PackedFloatVector m_Tangents
        +PackedIntVector m_Weights
        +PackedIntVector m_BoneIndices
        +PackedIntVector m_Triangles
    }
    
    Mesh --> "1..*" SubMesh
    Mesh --> "0..1" VertexData
    Mesh --> "0..1" CompressedMesh
    Mesh --> "0..*" BoneWeights4
```

Sources: `AssetStudio/Classes/Mesh.cs:447-681`

### Mesh Data Organization

Unity meshes can store vertex data in different formats depending on the Unity version and compression settings. AssetStudio supports both:

1. **Legacy format** (Unity 3.4.2 and earlier): Direct arrays for vertices, UVs, etc.
2. **Structured format** (Unity 3.5+): Data organized in channels and streams
3. **Compressed format**: For optimized storage

The vertex data typically includes:
- Vertex positions (3D coordinates)
- Normals (direction vectors for lighting)
- UVs (texture coordinates)
- Tangents (for normal mapping)
- Colors
- Bone weights (for skeletal animations)

```mermaid
graph TD
    subgraph "Mesh Structure"
        A["Mesh"] --> B["Vertex Data"]
        A --> C["Index Buffer"]
        A --> D["SubMeshes"]
        A --> E["Blend Shapes"]
        A --> F["Skin Data<br>(for animation)"]
        
        B --> B1["Positions"]
        B --> B2["Normals"]
        B --> B3["UVs (0-7)"]
        B --> B4["Colors"]
        B --> B5["Tangents"]
        
        D --> D1["SubMesh 1"]
        D --> D2["SubMesh 2"]
        D --> D3["..."]
        
        C -.-> D
    end
```

Sources: `AssetStudio/Classes/Mesh.cs:571-872`, `AssetStudio/Classes/Mesh.cs:410-445`

### Mesh Processing

When a mesh is loaded, AssetStudio processes the raw data to make it usable for rendering or export:

1. **Reading vertex data**: Extracts vertex positions, normals, UVs, etc. from the structured format
2. **Decompressing**: Handles compressed mesh data when present
3. **Building triangles**: Processes index data to create the mesh topology

The `ProcessData()` method is responsible for orchestrating this process.

Sources: `AssetStudio/Classes/Mesh.cs:683-704`, `AssetStudio/Classes/Mesh.cs:866-951`

## Sprite Assets

Sprites are 2D graphical objects used in Unity for UI elements, 2D games, and effects. AssetStudio provides classes to extract and process sprite data.

### Sprite Class Structure

```mermaid
classDiagram
    class Sprite {
        +Rectf m_Rect
        +Vector2 m_Offset
        +Vector4 m_Border
        +float m_PixelsToUnits
        +Vector2 m_Pivot
        +uint m_Extrude
        +bool m_IsPolygon
        +SpriteRenderData m_RD
        +PPtr~SpriteAtlas~ m_SpriteAtlas
        +Vector2[][] m_PhysicsShape
    }
    
    class SpriteRenderData {
        +PPtr~Texture2D~ texture
        +PPtr~Texture2D~ alphaTexture
        +Rectf textureRect
        +Vector2 textureRectOffset
        +SpriteSettings settingsRaw
        +float downscaleMultiplier
    }
    
    class SpriteSettings {
        +uint settingsRaw
        +uint packed
        +SpritePackingMode packingMode
        +SpritePackingRotation packingRotation
        +SpriteMeshType meshType
    }
    
    class SpriteAtlas {
        +PPtr~Sprite~[] m_PackedSprites
        +Dictionary~KeyValuePair~Guid,long~,SpriteAtlasData~ m_RenderDataMap
        +bool m_IsVariant
    }
    
    Sprite --> "1" SpriteRenderData
    SpriteRenderData --> "1" SpriteSettings
    Sprite --> "0..1" SpriteAtlas
    SpriteAtlas --> "0..*" Sprite
```

Sources: `AssetStudio/Classes/Sprite.cs:194-259`, `AssetStudio/Classes/SpriteAtlas.cs:45-75`

### Sprite Data and Texture Relationship

A sprite in Unity refers to a section of a texture with specific properties:

- **Texture reference**: Pointer to the image data
- **Rectangle**: The area of the texture that the sprite occupies
- **Pivot**: The anchor point of the sprite (default is center at 0.5, 0.5)
- **Border**: Used for 9-slice rendering in UI elements
- **Pixels to Units**: Scaling factor for converting texture pixels to world units

Sprites can exist individually or as part of a Sprite Atlas (a collection of sprites sharing a texture).

```mermaid
graph TD
    subgraph "Sprite Relationships"
        A["Sprite"] --> B["SpriteRenderData"]
        B --> C["Texture2D<br>(Image Data)"]
        B --> D["TextureRect<br>(Section of texture)"]
        A --> E["SpriteAtlas<br>(Optional)"]
        E --> F["Multiple Sprites"]
        E --> G["Shared Texture"]
    end
```

Sources: `AssetStudio/Classes/Sprite.cs:97-174`, `AssetStudio/Classes/SpriteAtlas.cs:6-42`

### Sprite Extraction and Processing

AssetStudio can extract sprites from their source textures, handling different packing modes and rotations:

1. **Rectangle Mode**: Simple rectangular cutout from the texture
2. **Tight Mode**: Uses a polygon mesh to define the sprite's shape, eliminating transparent areas

The `SpriteHelper` class provides utility methods for extracting sprite images:

```mermaid
graph LR
    subgraph "Sprite Extraction Process"
        A["Sprite"] --> B["GetImage()"]
        B --> C["CutImage()"]
        C --> D["Extract texture region"]
        D --> E["Apply rotation/flipping"]
        E --> F["Process tight packing<br>(if used)"]
        F --> G["Final sprite image"]
    end
```

Sources: `AssetStudioUtility/SpriteHelper.cs:16-118`, `AssetStudioUtility/SpriteHelper.cs:120-173`

## Shader Assets

Shaders are GPU programs that control how objects are rendered. Unity compiles shaders into binary formats, and AssetStudio provides the ability to extract and decompile these shaders back to readable code.

### Shader Class Structure

```mermaid
classDiagram
    class Shader {
        +byte[] m_Script
        +byte[] compressedBlob
        +SerializedShader m_ParsedForm
        +ShaderCompilerPlatform[] platforms
        +uint[][] offsets
        +uint[][] compressedLengths
        +uint[][] decompressedLengths
    }
    
    class SerializedShader {
        +string m_Name
        +SerializedProperties m_PropInfo
        +SerializedSubShader[] m_SubShaders
        +string m_FallbackName
        +string m_CustomEditorName
    }
    
    class SerializedSubShader {
        +SerializedPass[] m_Passes
        +SerializedTagMap m_Tags
        +int m_LOD
    }
    
    class SerializedPass {
        +PassType m_Type
        +SerializedShaderState m_State
        +SerializedProgram progVertex
        +SerializedProgram progFragment
        +SerializedProgram progGeometry
        +SerializedProgram progHull
        +SerializedProgram progDomain
    }
    
    Shader --> "1" SerializedShader
    SerializedShader --> "1..*" SerializedSubShader
    SerializedSubShader --> "1..*" SerializedPass
```

Sources: `AssetStudio/Classes/Shader.cs`, `AssetStudioUtility/ShaderConverter.cs:13-33`

### Shader Decompilation

AssetStudio can convert Unity's compiled shaders back to a human-readable format:

1. **Decompression**: LZ4-compressed shader binary data is decompressed
2. **Parsing**: The binary structure is parsed into objects
3. **Conversion**: The shader is converted to HLSL/GLSL code

The process differs slightly depending on the Unity version:

```mermaid
flowchart TD
    A["Shader Asset"] --> B{"Unity Version?"}
    B -->|"5.3-5.4"| C["Decompress m_SubProgramBlob"]
    B -->|"5.5+"| D["Decompress compressedBlob"]
    
    C --> E["Parse ShaderProgram"]
    D --> F["Process platform-specific data"]
    F --> G["Parse ShaderProgram"]
    
    E --> H["Export to text"]
    G --> H
    
    H --> I["Final shader code"]
```

Sources: `AssetStudioUtility/ShaderConverter.cs:13-33`, `AssetStudioUtility/ShaderConverter.cs:35-59`

### Shader Structure Conversion

The shader conversion process rebuilds the entire shader structure:

1. **Properties**: Shader parameters that can be modified in the editor
2. **SubShaders**: Different implementation variants of the shader
3. **Passes**: Rendering passes defining how objects are drawn
4. **Programs**: The actual GPU code (vertex, fragment, etc. programs)

```mermaid
flowchart TD
    A["ConvertSerializedShader"] --> B["Process shader properties"]
    A --> C["For each SubShader"]
    C --> D["Process SubShader tags & LOD"]
    C --> E["For each Pass"]
    E --> F["Process shader state"]
    E --> G["Process shader programs"]
    G --> H["Process vertex program"]
    G --> I["Process fragment program"]
    G --> J["Process other programs"]
```

Sources: `AssetStudioUtility/ShaderConverter.cs:62-86`, `AssetStudioUtility/ShaderConverter.cs:88-105`, `AssetStudioUtility/ShaderConverter.cs:107-186`

## Relationships Between Asset Types

These three asset types interact in the Unity rendering pipeline:

```mermaid
graph TD
    subgraph "Rendering Pipeline Components"
        A["Mesh<br>(Geometry)"] --> F["Rendering"]
        B["Sprite<br>(2D Graphics)"] --> F
        C["Shader<br>(Rendering Code)"] --> F
        D["Texture2D<br>(Image Data)"] --> B
        D --> E["Material<br>(Property Values)"]
        C --> E
        E --> F
    end
```

Sources: `AssetStudio/Classes/Mesh.cs`, `AssetStudio/Classes/Sprite.cs`, `AssetStudio/Classes/Shader.cs`

## Data Structures

### Key Data Structures for Mesh Assets

| Structure | Purpose |
|-----------|---------|
| `SubMesh` | Defines a part of a mesh with its own material |
| `VertexData` | Structured vertex information (3.5+) |
| `CompressedMesh` | Optimized storage for mesh data |
| `BoneWeights4` | Weights for skinned mesh animations |
| `BlendShapeData` | Data for mesh morphing/shape keys |
| `PackedFloatVector` | Compressed array of floating-point values |

Sources: `AssetStudio/Classes/Mesh.cs:21-271`, `AssetStudio/Classes/Mesh.cs:399-445`

### Key Data Structures for Sprite Assets

| Structure | Purpose |
|-----------|---------|
| `SpriteRenderData` | Rendering information for the sprite |
| `Rectf` | Rectangle definition (position and size) |
| `SpriteSettings` | Configuration for sprite rendering |
| `SpriteAtlasData` | Data for sprites within an atlas |
| `SecondarySpriteTexture` | Additional textures for effects |

Sources: `AssetStudio/Classes/Sprite.cs:7-177`, `AssetStudio/Classes/SpriteAtlas.cs:6-42`

### Key Data Structures for Shader Assets

| Structure | Purpose |
|-----------|---------|
| `SerializedShader` | Parsed shader structure |
| `SerializedSubShader` | SubShader definition |
| `SerializedPass` | Rendering pass configuration |
| `SerializedShaderState` | Render state settings |
| `SerializedProgram` | Container for shader programs |
| `SerializedSubProgram` | Platform-specific shader code |

Sources: `AssetStudio/Classes/Shader.cs`, `AssetStudioUtility/ShaderConverter.cs:62-222`

## Helper Classes and Extensions

AssetStudio includes helper classes for working with these assets:

1. **SpriteHelper**: Provides methods to extract sprite images from textures, handling different packing modes and transformations
2. **ShaderConverter**: Converts binary shader data to readable shader code
3. **BinaryReaderExtensions**: Extension methods for reading Unity-specific data types

Sources: `AssetStudioUtility/SpriteHelper.cs`, `AssetStudioUtility/ShaderConverter.cs`, `AssetStudio/Extensions/BinaryReaderExtensions.cs`

## Version Compatibility

These asset classes include extensive version checking to support different Unity file formats across versions:

```
if (version[0] > 5 || (version[0] == 5 && version[1] >= 6)) //5.6 and up
```

This pattern appears throughout the code to handle format changes between Unity versions.

Sources: `AssetStudio/Classes/Mesh.cs:500-554`, `AssetStudio/Classes/Sprite.cs:209-257`, `AssetStudio/Classes/Shader.cs:246-276`

---

# Page: Audio and Video Assets

# Audio and Video Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/AudioClip.cs](AssetStudio/Classes/AudioClip.cs)
- [AssetStudio/Classes/Texture2D.cs](AssetStudio/Classes/Texture2D.cs)
- [AssetStudio/Classes/VideoClip.cs](AssetStudio/Classes/VideoClip.cs)
- [AssetStudio/ResourceReader.cs](AssetStudio/ResourceReader.cs)
- [AssetStudioUtility/AudioClipConverter.cs](AssetStudioUtility/AudioClipConverter.cs)

</details>



This document covers the processing, extraction, and conversion of audio and video assets in AssetStudio. It explains how Unity's audio and video file formats are handled, including how they are read from assets and converted to standard formats.

## Audio Assets Overview

AssetStudio implements audio asset support through the `AudioClip` class and the `AudioClipConverter` utility. Unity's audio assets are stored in various formats depending on the Unity version and compression settings.

```mermaid
classDiagram
    NamedObject <|-- "AudioClip"
    "AudioClip" o-- "ResourceReader"
    "AudioClipConverter" --> "AudioClip"
    
    class "NamedObject" {
        +string m_Name
    }
    
    class "AudioClip" {
        +int m_Format
        +FMODSoundType m_Type
        +int m_Channels
        +int m_Frequency
        +float m_Length
        +AudioCompressionFormat m_CompressionFormat
        +string m_Source
        +long m_Offset
        +long m_Size
        +ResourceReader m_AudioData
    }
    
    class "AudioClipConverter" {
        +ConvertToWav()
        +GetExtensionName()
        +IsSupport
    }
    
    class "ResourceReader" {
        +GetData()
        +WriteData(string path)
    }
```

Sources: [AssetStudio/Classes/AudioClip.cs:9-92](), [AssetStudioUtility/AudioClipConverter.cs:8-190]()

### Audio Format Handling

AudioClip supports different formats based on Unity version:

| Unity Version | Property Used | Enum | Common Formats |
|---------------|--------------|------|----------------|
| < 5.0         | m_Type       | FMODSoundType | MP3, OGG, WAV, AIFF |
| >= 5.0        | m_CompressionFormat | AudioCompressionFormat | PCM, Vorbis, ADPCM, MP3, AAC |

The representation of formats is handled through two key enumerations:

1. `FMODSoundType` - Used in older Unity versions (< 5.0)
2. `AudioCompressionFormat` - Used in newer Unity versions (>= 5.0)

Sources: [AssetStudio/Classes/AudioClip.cs:95-141]()

### Audio Clip Processing

When an AudioClip is loaded, its metadata and raw audio data are extracted from the asset file:

```mermaid
flowchart TD
    A["AudioClip Constructor"] --> B["Read Metadata"]
    B --> C{"Unity Version?"}
    C -->|"< 5.0"| D["Read Legacy Format"]
    C -->|">= 5.0"| E["Read Modern Format"]
    D --> F["Create ResourceReader"]
    E --> F
    F --> G["m_AudioData = resourceReader"]
    G --> H["Audio Data Available for Conversion"]
```

Sources: [AssetStudio/Classes/AudioClip.cs:34-92]()

### Audio Conversion Process

The `AudioClipConverter` utility converts audio assets to standard WAV format using the FMOD library:

```mermaid
flowchart TD
    A["AudioClipConverter.ConvertToWav()"] --> B["Get Raw Audio Data"]
    B --> C["Initialize FMOD System"]
    C --> D["Create FMOD Sound"]
    D --> E{"Has Subsounds?"}
    E -->|"Yes"| F["Get First Subsound"]
    E -->|"No"| G["Use Main Sound"]
    F --> H["Convert to WAV"]
    G --> H
    H --> I["Add WAV Header"]
    I --> J["Release FMOD Resources"]
    J --> K["Return WAV Data"]
```

The converter performs these key steps:
1. Retrieves raw audio data from the `ResourceReader`
2. Creates and initializes an FMOD sound system
3. Loads the audio data into FMOD
4. Extracts format information (channels, bit depth, frequency)
5. Creates a standard WAV header
6. Combines the header with the audio data
7. Cleans up FMOD resources

Sources: [AssetStudioUtility/AudioClipConverter.cs:17-89]()

## Video Assets Overview

Video assets in Unity are represented by the `VideoClip` class, which stores video metadata and provides access to the raw video data.

```mermaid
classDiagram
    NamedObject <|-- "VideoClip"
    "VideoClip" o-- "StreamedResource"
    "VideoClip" o-- "ResourceReader"
    
    class "VideoClip" {
        +string m_OriginalPath
        +StreamedResource m_ExternalResources
        +ResourceReader m_VideoData
    }
    
    class "StreamedResource" {
        +string m_Source
        +long m_Offset
        +long m_Size
    }
```

Sources: [AssetStudio/Classes/VideoClip.cs:19-71]()

### Video Clip Processing

VideoClip stores information about:
- Original path of the video
- Video dimensions (width, height)
- Frame rate and frame count
- Audio channels and sample rates
- Video format and metadata

Unlike audio assets, AssetStudio doesn't provide built-in conversion for video files. Instead, it extracts the raw video data, which can then be saved with an appropriate extension.

Sources: [AssetStudio/Classes/VideoClip.cs:25-70]()

## Resource Reading System

Both audio and video assets use the `ResourceReader` class to access their data. This system handles:

1. Embedded resources - Data stored directly within the asset file
2. External resources - Data stored in separate files (usually with extensions like `.resS`)

```mermaid
flowchart TD
    A["ResourceReader"] --> B{"Resource Location"}
    B -->|"External File"| C["Create ResourceReader with path"]
    B -->|"Embedded in Asset"| D["Create ResourceReader with reader"]
    
    C --> E["GetData() Method"]
    D --> E
    
    E --> F{"Is External?"}
    F -->|"Yes"| G["Find Resource File"]
    F -->|"No"| H["Use Existing Reader"]
    G --> I["Set Reader Position"]
    H --> I
    I --> J["Read Bytes or Write to File"]
```

The resource reading system handles locating and reading both embedded resources and external resource files, with automatic searching for external files when needed.

Sources: [AssetStudio/ResourceReader.cs:5-91]()

## File Extensions and Support

The `AudioClipConverter` provides a method to determine appropriate file extensions for different audio formats:

| Unity Version | Format | File Extension |
|---------------|--------|---------------|
| < 5.0 | MPEG | .mp3 |
| < 5.0 | OGGVORBIS | .ogg |
| < 5.0 | WAV | .wav |
| >= 5.0 | Most formats | .fsb (FMOD Sound Bank) |
| >= 5.0 | AAC | .m4a |

The `IsSupport` property determines whether a particular audio format can be converted to WAV using the FMOD library.

Sources: [AssetStudioUtility/AudioClipConverter.cs:91-189]()

## Integration with AssetStudio GUI

Audio and video assets integrate with the larger AssetStudio system through:

1. **Preview System** - Audio can be previewed and played in the GUI
2. **Export System** - Audio is converted to WAV format during export, while video is exported in its original format

This functionality builds on the core asset loading system described in [Asset Loading System](#3) and contributes to the export system detailed in [Export System](#6).

---

# Page: Scene Assets and GameObject Hierarchy

# Scene Assets and GameObject Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/Avatar.cs](AssetStudio/Classes/Avatar.cs)
- [AssetStudio/Classes/GameObject.cs](AssetStudio/Classes/GameObject.cs)
- [AssetStudio/Classes/Material.cs](AssetStudio/Classes/Material.cs)
- [AssetStudio/Classes/Renderer.cs](AssetStudio/Classes/Renderer.cs)
- [AssetStudio/Classes/Transform.cs](AssetStudio/Classes/Transform.cs)

</details>



## Introduction

This document explains how AssetStudio represents and processes Unity's scene structure, specifically GameObjects and their hierarchical organization. It covers the core classes responsible for loading, processing, and exporting scene assets from Unity files.

For information about specific asset types like meshes and textures, see [Mesh, Sprite, and Shader Assets](#4.1).
For information about animation clips and animation data, see [Audio and Video Assets](#4.2).

## GameObject Structure

In Unity, GameObjects are the fundamental objects that exist in scenes. They act as containers for components which provide specific functionality. AssetStudio provides classes to read and process GameObject data from Unity asset files.

### GameObject Class Structure

```mermaid
classDiagram
    class GameObject {
        PPtr<Component>[] m_Components
        string m_Name
        Transform m_Transform
        MeshRenderer m_MeshRenderer
        MeshFilter m_MeshFilter
        SkinnedMeshRenderer m_SkinnedMeshRenderer
        Animator m_Animator
        Animation m_Animation
    }
    
    class Component {
    }
    
    GameObject "1" --> "*" Component : contains
```

The `GameObject` class in AssetStudio stores:
- An array of component references (`m_Components`)
- The GameObject's name (`m_Name`)
- Convenience references to common components like Transform, renderers, and animation components

Sources: [AssetStudio/Classes/GameObject.cs:8-36]()

## Transform Hierarchy

The Transform component is special in Unity - every GameObject has exactly one Transform that defines its position, rotation, scale, and hierarchical relationships. In AssetStudio, the `Transform` class contains:

```mermaid
graph TD
    Transform["`Transform`"] --> LocalPosition["`m_LocalPosition (Vector3)`"]
    Transform --> LocalRotation["`m_LocalRotation (Quaternion)`"]
    Transform --> LocalScale["`m_LocalScale (Vector3)`"]
    Transform --> Children["`m_Children (PPtr<Transform>[])`"]
    Transform --> Father["`m_Father (PPtr<Transform>)`"]
```

The Transform's properties are:
- `m_LocalPosition`: Position relative to parent (Vector3)
- `m_LocalRotation`: Rotation relative to parent (Quaternion)
- `m_LocalScale`: Scale relative to parent (Vector3)
- `m_Children`: Array of references to child transforms
- `m_Father`: Reference to parent transform

This structure creates a tree hierarchy where each Transform can have multiple children but only one parent.

Sources: [AssetStudio/Classes/Transform.cs:8-30]()

### Scene Hierarchy Example

```mermaid
graph TD
    RootObj["`Root GameObject`"] --> RootTransform["`Root Transform`"]
    RootTransform --> Child1Transform["`Child Transform 1`"]
    RootTransform --> Child2Transform["`Child Transform 2`"]
    
    Child1Transform --> Child1Obj["`Child GameObject 1`"]
    Child2Transform --> Child2Obj["`Child GameObject 2`"]
    
    Child1Transform --> GrandchildTransform["`Grandchild Transform`"]
    GrandchildTransform --> GrandchildObj["`Grandchild GameObject`"]
```

AssetStudio reconstructs this hierarchy by resolving the parent-child (m_Father and m_Children) relationships between Transform components.

Sources: [AssetStudio/Classes/Transform.cs:8-30](), [AssetStudio/Classes/GameObject.cs:8-36]()

## Renderers and Materials

Renderers are components that make GameObjects visible. AssetStudio provides several renderer implementations:

```mermaid
classDiagram
    class Component {
    }
    
    class Renderer {
        PPtr<Material>[] m_Materials
        StaticBatchInfo m_StaticBatchInfo
    }
    
    class MeshRenderer {
    }
    
    class SkinnedMeshRenderer {
    }
    
    Component <|-- Renderer
    Renderer <|-- MeshRenderer
    Renderer <|-- SkinnedMeshRenderer
```

Each Renderer contains:
- Array of material references (`m_Materials`)
- Static batching information (`m_StaticBatchInfo`)
- Various other rendering properties based on Unity version

Materials in turn reference shaders and contain property data:

```mermaid
graph TD
    Material["`Material`"] --> Shader["`m_Shader (PPtr<Shader>)`"]
    Material --> Properties["`m_SavedProperties (UnityPropertySheet)`"]
    
    Properties --> TexEnvs["`m_TexEnvs (KeyValuePair[])`"]
    Properties --> Floats["`m_Floats (KeyValuePair[])`"]
    Properties --> Colors["`m_Colors (KeyValuePair[])`"]
    Properties --> Ints["`m_Ints (KeyValuePair[])`"]
```

Sources: [AssetStudio/Classes/Renderer.cs:20-155](), [AssetStudio/Classes/Material.cs:63-123]()

## Avatar and Skeleton Structure

For character models, Unity uses Avatar assets to define skeletal structure. The `Avatar` class in AssetStudio provides:

```mermaid
graph TD
    Avatar["`Avatar`"] --> AvatarSize["`m_AvatarSize`"]
    Avatar --> AvatarConstant["`m_Avatar (AvatarConstant)`"]
    Avatar --> TOS["`m_TOS (bone name lookup)`"]
    
    AvatarConstant --> Skeleton["`m_AvatarSkeleton`"]
    AvatarConstant --> SkeletonPose["`m_AvatarSkeletonPose`"]
    AvatarConstant --> Human["`m_Human`"]
    
    Skeleton --> Nodes["`m_Node[]`"]
    Skeleton --> IDs["`m_ID[]`"]
    Skeleton --> AxesArray["`m_AxesArray[]`"]
    
    Human --> RootX["`m_RootX`"]
    Human --> HumanSkeleton["`m_Skeleton`"]
    Human --> Hands["`m_LeftHand, m_RightHand`"]
    Human --> BoneIndices["`m_HumanBoneIndex[]`"]
```

The Avatar system stores:
- Skeleton definition (hierarchy of bones)
- Pose information (transform data for each bone)
- Human-specific data for humanoid avatars
- Bone name lookup table (`m_TOS`)

Sources: [AssetStudio/Classes/Avatar.cs:67-311]()

## Complete GameObject Hierarchy

Putting it all together, a complete scene hierarchy in AssetStudio consists of:

```mermaid
graph TD
    GameObject["`GameObject`"] --> Components["`m_Components[]`"]
    GameObject --> Name["`m_Name`"]
    
    Components --> TransformComponent["`Transform Component`"]
    Components --> RendererComponent["`Renderer Component`"]
    Components --> OtherComponents["`Other Components...`"]
    
    TransformComponent --> LocalData["`Local Position/Rotation/Scale`"]
    TransformComponent --> HierarchyData["`Children[] and Father references`"]
    
    RendererComponent --> Materials["`m_Materials[]`"]
    
    Materials --> Material1["`Material 1`"]
    Materials --> Material2["`Material 2`"]
    
    Material1 --> Shader["`m_Shader`"]
    Material1 --> PropertySheet["`m_SavedProperties`"]
```

When AssetStudio loads a scene, it:
1. Parses GameObject definitions
2. Loads component data for each GameObject
3. Reconstructs the Transform hierarchy
4. Resolves references between GameObjects and their components
5. Sets up renderer and material connections

Sources: [AssetStudio/Classes/GameObject.cs:8-36](), [AssetStudio/Classes/Transform.cs:8-30](), [AssetStudio/Classes/Renderer.cs:20-155]()

## Reading GameObject Data

When loading a GameObject from a Unity asset file, AssetStudio:
1. Reads the component array size
2. Creates PPtr references for each component
3. Reads the GameObject name
4. Processes version-specific data

The loading code handles version differences across Unity releases, ensuring compatibility with a wide range of asset files.

Example GameObject loading:

```
GameObject(ObjectReader reader)
{
    int m_Component_size = reader.ReadInt32();
    m_Components = new PPtr<Component>[m_Component_size];
    // Read each component reference...
    
    var m_Layer = reader.ReadInt32();
    m_Name = reader.ReadAlignedString();
}
```

Sources: [AssetStudio/Classes/GameObject.cs:20-35]()

## Conclusion

AssetStudio's scene asset system provides a comprehensive representation of Unity's GameObject hierarchy, allowing users to inspect and extract scene structures from Unity asset files. The Transform hierarchy, renderer systems, and material connections are all accurately modeled, enabling the exploration and extraction of complex scene data.

---

# Page: Asset Conversion System

# Asset Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/BigArrayPool.cs](AssetStudio/BigArrayPool.cs)
- [AssetStudio/IImported.cs](AssetStudio/IImported.cs)
- [AssetStudioGUI/DirectBitmap.cs](AssetStudioGUI/DirectBitmap.cs)
- [AssetStudioUtility/ImageExtensions.cs](AssetStudioUtility/ImageExtensions.cs)
- [AssetStudioUtility/ModelConverter.cs](AssetStudioUtility/ModelConverter.cs)
- [AssetStudioUtility/Texture2DConverter.cs](AssetStudioUtility/Texture2DConverter.cs)
- [AssetStudioUtility/Texture2DExtensions.cs](AssetStudioUtility/Texture2DExtensions.cs)

</details>



The Asset Conversion System is a critical component of AssetStudio that transforms Unity game assets from their native formats into standard formats that can be previewed and exported. This system bridges the gap between Unity's internal asset representation and industry-standard formats like FBX for models, PNG/JPEG for textures, and standard animation formats.

For information about how exported assets are written to disk, see [Export System](#6).

## System Overview

The Asset Conversion System sits between asset loading and asset export, providing the necessary transformation logic to convert Unity's proprietary formats into universally readable formats. It consists of specialized converters for different asset types along with a common data structure for representing converted assets.

```mermaid
flowchart LR
    subgraph "Asset Conversion System"
        direction TB
        IImported["IImported Interface"]
        MC["ModelConverter"]
        T2D["Texture2DConverter"]
        ImportedTypes["Imported* Classes"]
    end
    
    Assets["Unity Assets"] --> MC & T2D
    MC & T2D --> StandardFormat["Standard Format Assets"]
    IImported -.-> MC
    ImportedTypes -.-> MC & T2D
    
    classDef main fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px
    class MC,T2D component
    class IImported,ImportedTypes main
```

Sources: [AssetStudioUtility/ModelConverter.cs:8-16](), [AssetStudioUtility/Texture2DConverter.cs:7-26](), [AssetStudio/IImported.cs:7-15]()

## Key Components and Data Structures

The system is built around a set of interfaces and classes that define how converted assets are represented:

### IImported Interface

The `IImported` interface serves as the foundation for the Asset Conversion System, defining the common structure that all converted assets must implement.

```mermaid
classDiagram
    class IImported {
        <<interface>>
        +ImportedFrame RootFrame
        +List~ImportedMesh~ MeshList
        +List~ImportedMaterial~ MaterialList
        +List~ImportedTexture~ TextureList
        +List~ImportedKeyframedAnimation~ AnimationList
        +List~ImportedMorph~ MorphList
    }
    
    class ModelConverter {
        +ImportedFrame RootFrame
        +List~ImportedMesh~ MeshList
        +List~ImportedMaterial~ MaterialList
        +List~ImportedTexture~ TextureList
        +List~ImportedKeyframedAnimation~ AnimationList
        +List~ImportedMorph~ MorphList
        +ModelConverter(GameObject, ImageFormat, AnimationClip[])
        +ModelConverter(string, List~GameObject~, ImageFormat, AnimationClip[])
        +ModelConverter(Animator, ImageFormat, AnimationClip[])
        -ConvertMeshRenderer(Renderer)
        -ConvertTexture2D(Texture2D, string)
        -ConvertMaterial(Material)
        -ConvertAnimations()
    }
    
    IImported <|.. ModelConverter
```

Sources: [AssetStudio/IImported.cs:7-15](), [AssetStudioUtility/ModelConverter.cs:8-16]()

### Imported Data Structures

The system uses a hierarchy of specialized classes to represent different aspects of converted assets:

| Class | Purpose | Key Properties |
|-------|---------|---------------|
| `ImportedFrame` | Represents a node in the transformation hierarchy | Name, Path, LocalPosition, LocalRotation, LocalScale |
| `ImportedMesh` | Holds mesh geometry data | Path, VertexList, SubmeshList, BoneList |
| `ImportedMaterial` | Represents material properties | Name, Diffuse, Ambient, Specular, Emissive, Textures |
| `ImportedTexture` | Contains converted texture data | Name, Data |
| `ImportedKeyframedAnimation` | Stores animation data | Name, SampleRate, TrackList |
| `ImportedMorph` | Contains morphing/blendshape data | Path, Channels |

Sources: [AssetStudio/IImported.cs:17-298]()

## Model Conversion Process

The `ModelConverter` class is the primary component responsible for converting Unity 3D models into standard formats. It processes GameObject hierarchies, meshes, materials, textures, and animations.

```mermaid
flowchart TD
    subgraph "ModelConverter Process"
        direction TB
        Init["Initialize ModelConverter with GameObject/Animator"]
        TransformHierarchy["Convert Transform Hierarchy"]
        MeshProcess["Process Meshes"]
        MaterialProcess["Process Materials"]
        TextureProcess["Process Textures"]
        AnimationProcess["Process Animations"]
        MorphProcess["Process Morphs/BlendShapes"]
    end
    
    Init --> TransformHierarchy
    TransformHierarchy --> MeshProcess
    MeshProcess --> MaterialProcess
    MaterialProcess --> TextureProcess
    TextureProcess --> AnimationProcess
    AnimationProcess --> MorphProcess
    
    subgraph "Results"
        ConvertedModel["Converted Model Structure:
        - Transformation Hierarchy
        - Mesh Geometry
        - Materials
        - Textures
        - Animations
        - Morphs"]
    end
    
    MorphProcess --> ConvertedModel
```

Sources: [AssetStudioUtility/ModelConverter.cs:26-49](), [AssetStudioUtility/ModelConverter.cs:147-573]()

### Frame and Transform Conversion

The system first converts the hierarchy of `Transform` components into a tree of `ImportedFrame` objects:

1. Creates a root frame
2. Recursively traverses the GameObject hierarchy
3. Converts each Transform into an ImportedFrame with position, rotation, and scale
4. Builds the parent-child relationships between frames

Sources: [AssetStudioUtility/ModelConverter.cs:219-260]()

### Mesh Conversion

For each MeshRenderer or SkinnedMeshRenderer component:

1. Extracts mesh geometry (vertices, normals, UVs, tangents, colors)
2. Converts submeshes and material references
3. Processes bone weights and influences for skinned meshes
4. Extracts morph target/blendshape data

```mermaid
flowchart TD
    Renderer["Renderer Component"] --> GetMesh["Extract Mesh"]
    GetMesh --> ProcessGeometry["Process Geometry Data"]
    ProcessGeometry --> ExtractSubmeshes["Extract Submeshes"]
    ExtractSubmeshes --> ExtractBones["Extract Bones (if skinned)"]
    ExtractBones --> ExtractMorphs["Extract Morphs (if any)"]
    ExtractMorphs --> Results["Converted Mesh with:
    - Vertex data
    - Face data
    - Material mappings
    - Bone data
    - Morph data"]
```

Sources: [AssetStudioUtility/ModelConverter.cs:147-573]()

### Material and Texture Conversion

Materials and textures are processed as part of the model conversion:

1. Each material referenced by a mesh is converted
2. Standard properties (diffuse, ambient, specular, etc.) are extracted
3. Texture references are processed
4. Textures are converted to standard formats using the Texture2DConverter

Sources: [AssetStudioUtility/ModelConverter.cs:634-749](), [AssetStudioUtility/ModelConverter.cs:751-768]()

### Animation Conversion

The system can convert both legacy and Mecanim (Animator-based) animations:

1. Collects animation clips from the GameObject or Animator
2. Processes rotation, position, scale, and blendshape animations
3. Converts animation data into keyframe-based representation

Sources: [AssetStudioUtility/ModelConverter.cs:770-1529]()

## Texture Conversion System

The `Texture2DConverter` class handles the conversion of Unity's texture formats into standard RGBA pixel data.

```mermaid
flowchart LR
    subgraph "Texture2D Conversion"
        Initialize["Initialize with Texture2D"]
        Detect["Detect Texture Format"]
        ChooseDecoder["Choose Appropriate Decoder"]
        Convert["Apply Format-Specific Conversion"]
        RGBA["RGBA Pixel Data"]
    end
    
    Initialize --> Detect --> ChooseDecoder --> Convert --> RGBA
    
    RGBA --> |"Stream Conversion"| OutputFormats["Output Formats:
    - PNG
    - JPEG
    - BMP
    - TGA"]
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:7-213](), [AssetStudioUtility/Texture2DExtensions.cs:10-45]()

### Supported Texture Formats

The `Texture2DConverter` supports an extensive list of Unity texture formats, including:

- Standard formats (RGB24, RGBA32, etc.)
- Compressed formats (DXT1, DXT5, ETC, PVRTC, etc.)
- HDR formats (RGBAHalf, RGBAFloat, etc.)
- Platform-specific formats (ASTC, BC4/BC5/BC6H/BC7)
- Crunched textures (DXT1Crunched, DXT5Crunched, etc.)

Each format has a specialized decoder that converts the data to a standard RGBA pixel format that can be used to create images.

Sources: [AssetStudioUtility/Texture2DConverter.cs:28-214]()

### Texture Conversion Process

The texture conversion process follows these steps:

1. Initialize `Texture2DConverter` with a Unity `Texture2D` object
2. Allocate a buffer for the decoded data
3. Identify the texture format and select the appropriate decoder
4. Apply format-specific conversion to transform the data to RGBA
5. Create an image from the decoded pixel data
6. Convert the image to the desired output format (PNG, JPEG, etc.)

Sources: [AssetStudioUtility/Texture2DConverter.cs:28-214](), [AssetStudioUtility/Texture2DExtensions.cs:10-45](), [AssetStudioUtility/ImageExtensions.cs:12-45]()

## Integration with AssetStudio

The Asset Conversion System integrates with other components of AssetStudio:

```mermaid
flowchart LR
    subgraph "AssetStudio Workflow"
        Loading["Asset Loading System"] --> |"Raw Assets"| Conversion["Asset Conversion System"]
        Conversion --> |"Converted Assets"| Preview["Preview System"]
        Conversion --> |"Converted Assets"| Export["Export System"]
    end
    
    subgraph "Conversion Components"
        direction TB
        ModelConv["ModelConverter"]
        TextureConv["Texture2DConverter"]
        IImported["IImported Interface"]
    end
    
    Conversion --- ModelConv & TextureConv & IImported
```

Sources: [AssetStudioUtility/ModelConverter.cs:8-16](), [AssetStudioUtility/Texture2DConverter.cs:7-26](), [AssetStudio/IImported.cs:7-15]()

### Usage in Preview System

The conversion system is used by the Preview System to:

1. Convert textures for display in the UI
2. Convert models for 3D preview
3. Convert animations for playback

Sources: [AssetStudioUtility/Texture2DExtensions.cs:10-45]()

### Usage in Export System

The Export System relies on the converted assets to:

1. Export textures in standard image formats
2. Export models in FBX format
3. Export animations with the models
4. Create materials with proper texture references

Sources: [AssetStudioUtility/ModelConverter.cs:634-749](), [AssetStudioUtility/Texture2DExtensions.cs:33-45]()

## Performance Considerations

The Asset Conversion System implements several optimizations to handle large assets efficiently:

1. Uses pooled arrays for large memory buffers to reduce memory allocation pressure
2. Processes data in batches where possible
3. Employs native code for performance-critical operations

Sources: [AssetStudio/BigArrayPool.cs:1-10](), [AssetStudioUtility/Texture2DConverter.cs:35-36](), [AssetStudioUtility/Texture2DExtensions.cs:13-30]()

## Summary

The Asset Conversion System is a fundamental component that enables AssetStudio to bridge between Unity's internal asset formats and standard formats used in the wider computer graphics industry. Through its specialized converters and consistent data structure, it provides the foundation for both previewing and exporting assets from Unity games and applications.

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/IImported.cs](AssetStudio/IImported.cs)
- [AssetStudioFBXNative/api.cpp](AssetStudioFBXNative/api.cpp)
- [AssetStudioFBXNative/api.h](AssetStudioFBXNative/api.h)
- [AssetStudioFBXNative/asfbx_anim_context.cpp](AssetStudioFBXNative/asfbx_anim_context.cpp)
- [AssetStudioFBXNative/asfbx_anim_context.h](AssetStudioFBXNative/asfbx_anim_context.h)
- [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs](AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs)
- [AssetStudioFBXWrapper/FbxExporterContext.cs](AssetStudioFBXWrapper/FbxExporterContext.cs)
- [AssetStudioUtility/ModelConverter.cs](AssetStudioUtility/ModelConverter.cs)

</details>



## Purpose and Scope

This document describes the model conversion system in AssetStudio, which is responsible for transforming Unity's internal 3D model representations into standardized formats (primarily FBX) for export. This system handles the conversion of meshes, materials, textures, animations, and blend shapes (morphs).

For information about exporting the converted models to files, see [Export System](#6), and for texture conversion specifically, see [Texture Conversion](#5.2).

## Overview

The Model Conversion system serves as a bridge between Unity's internal asset representation and industry-standard 3D formats. It extracts all relevant data from Unity's GameObject, Mesh, and Animator components and transforms them into a format-agnostic intermediate representation, which is then used for export.

### Model Conversion Process

```mermaid
flowchart TD
    subgraph "Unity Assets"
        GameObject["GameObject"]
        Animator["Animator"]
        Mesh["Mesh"]
        SkinnedMesh["SkinnedMeshRenderer"]
        Material["Material"]
        Animation["AnimationClip"]
    end

    subgraph "Intermediate Representation"
        ImportedFrame["ImportedFrame"]
        ImportedMesh["ImportedMesh"]
        ImportedMaterial["ImportedMaterial"]
        ImportedTexture["ImportedTexture"]
        ImportedAnimation["ImportedKeyframedAnimation"]
        ImportedMorph["ImportedMorph"]
    end

    subgraph "FBX Export"
        FbxExporterContext["FbxExporterContext"]
        FbxSdk["FBX SDK (Native)"]
    end

    GameObject --> ModelConverter
    Animator --> ModelConverter
    Mesh --> ModelConverter
    SkinnedMesh --> ModelConverter
    Material --> ModelConverter
    Animation --> ModelConverter

    ModelConverter --> ImportedFrame
    ModelConverter --> ImportedMesh
    ModelConverter --> ImportedMaterial
    ModelConverter --> ImportedTexture
    ModelConverter --> ImportedAnimation
    ModelConverter --> ImportedMorph

    ImportedFrame --> FbxExporterContext
    ImportedMesh --> FbxExporterContext
    ImportedMaterial --> FbxExporterContext
    ImportedTexture --> FbxExporterContext
    ImportedAnimation --> FbxExporterContext
    ImportedMorph --> FbxExporterContext

    FbxExporterContext --> FbxSdk
    FbxSdk --> FBXFile["FBX File"]
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:1-1527]()
- [AssetStudio/IImported.cs:1-346]()
- [AssetStudioFBXWrapper/FbxExporterContext.cs:1-643]()

## Key Components

### ModelConverter Class

The `ModelConverter` class is the core component of the model conversion system, implementing the `IImported` interface which defines the structure for all imported assets.

```mermaid
classDiagram
    class IImported {
        +ImportedFrame RootFrame
        +List~ImportedMesh~ MeshList
        +List~ImportedMaterial~ MaterialList
        +List~ImportedTexture~ TextureList
        +List~ImportedKeyframedAnimation~ AnimationList
        +List~ImportedMorph~ MorphList
    }
    
    class ModelConverter {
        -ImageFormat imageFormat
        -Avatar avatar
        -HashSet~AnimationClip~ animationClipHashSet
        -Dictionary~AnimationClip, string~ boundAnimationPathDic
        -Dictionary~uint, string~ bonePathHash
        -Dictionary~Texture2D, string~ textureNameDictionary
        -Dictionary~Transform, ImportedFrame~ transformDictionary
        -Dictionary~uint, string~ morphChannelNames
        +InitWithAnimator()
        +InitWithGameObject()
        +ConvertTransforms()
        +ConvertMeshRenderer()
        +ConvertMaterial()
        +ConvertTexture2D()
        +ConvertAnimations()
    }
    
    IImported <|-- ModelConverter
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:8-16]()
- [AssetStudio/IImported.cs:7-15]()

### Imported Data Structures

The conversion system uses a set of intermediate data structures to represent the converted model:

| Structure | Description | Key Properties |
| --- | --- | --- |
| `ImportedFrame` | Represents a node in the transform hierarchy | Name, Path, LocalPosition, LocalRotation, LocalScale, Parent |
| `ImportedMesh` | Represents a mesh with vertices, faces, and material mappings | Path, VertexList, SubmeshList, BoneList |
| `ImportedVertex` | Represents a vertex with position, normal, UVs, etc. | Vertex, Normal, UV, Tangent, Color, BoneIndices, Weights |
| `ImportedMaterial` | Represents a material with properties and texture references | Name, Diffuse, Ambient, Specular, Textures |
| `ImportedTexture` | Represents a texture with binary data | Name, Data |
| `ImportedKeyframedAnimation` | Represents an animation with keyframe tracks | Name, SampleRate, TrackList |
| `ImportedMorph` | Represents a blend shape with channels and keyframes | Path, Channels |

Sources:
- [AssetStudio/IImported.cs:17-345]()

## Conversion Process Details

### Initialization and Transform Hierarchy

The `ModelConverter` initializes by taking one of the following inputs:
- A GameObject
- An Animator component
- A list of GameObjects

It then constructs a hierarchy of `ImportedFrame` objects that represent the transform hierarchy of the GameObject(s).

```mermaid
sequenceDiagram
    participant Client
    participant MC as "ModelConverter"
    participant GO as "GameObject/Animator"
    participant Frame as "ImportedFrame"
    participant Dict as "Transform Dictionary"
    
    Client->>MC: Create(GameObject/Animator)
    alt GameObject with Animator
        MC->>MC: InitWithAnimator()
        MC->>GO: m_GameObject.Get()
        MC->>MC: InitWithGameObject()
    else GameObject without Animator
        MC->>MC: InitWithGameObject()
    else Multiple GameObjects
        MC->>MC: Create RootFrame
        loop Each GameObject
            MC->>MC: ConvertTransforms()
            MC->>MC: CreateBonePathHash()
            MC->>MC: ConvertMeshRenderer()
        end
    end
    
    MC->>MC: ConvertTransforms(transform, parent)
    loop Each Child Transform
        MC->>Frame: ConvertTransform()
        MC->>Dict: Add(transform, frame)
        MC->>Frame: parent.AddChild(frame)
        MC->>MC: ConvertTransforms(child, frame)
    end
    
    MC->>MC: ConvertAnimations()
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:26-97]()
- [AssetStudioUtility/ModelConverter.cs:108-145]()
- [AssetStudioUtility/ModelConverter.cs:219-265]()

### Mesh Conversion

The `ConvertMeshRenderer` method extracts mesh data from `MeshRenderer` and `SkinnedMeshRenderer` components:

1. Extracts vertex positions, normals, UVs, tangents, and colors
2. Extracts faces (triangles) and material assignments
3. For skinned meshes, extracts bone weights and transforms
4. For blend shapes, extracts channels and keyframes

```mermaid
flowchart TD
    subgraph "Input"
        Renderer["MeshRenderer/SkinnedMeshRenderer"]
        Mesh["Mesh"]
        Materials["Materials"]
    end
    
    subgraph "Output"
        IMesh["ImportedMesh"]
        subgraph "Components"
            Vertices["Vertices"]
            Faces["Faces"]
            UVs["UVs"]
            Normals["Normals"]
            Tangents["Tangents"]
            Colors["Colors"]
            BoneWeights["Bone Weights"]
            BlendShapes["Blend Shapes"]
        end
    end
    
    Renderer -->|"GetMesh()"| Mesh
    Mesh -->|"Extract vertices"| Vertices
    Mesh -->|"Extract triangles"| Faces
    Mesh -->|"Extract UVs"| UVs
    Mesh -->|"Extract normals"| Normals
    Mesh -->|"Extract tangents"| Tangents
    Mesh -->|"Extract colors"| Colors
    Mesh -->|"Extract bones"| BoneWeights
    Mesh -->|"Extract morph targets"| BlendShapes
    Renderer -->|"Get materials"| Materials
    
    Vertices --> IMesh
    Faces --> IMesh
    UVs --> IMesh
    Normals --> IMesh
    Tangents --> IMesh
    Colors --> IMesh
    BoneWeights --> IMesh
    BlendShapes --> ImportedMorph
    Materials -->|"Convert"| ImportedMaterial
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:147-572]()

### Material and Texture Conversion

Materials and textures are converted into `ImportedMaterial` and `ImportedTexture` objects:

1. Extracts material properties (diffuse, ambient, specular, etc.)
2. Extracts texture references and properties (offset, scale)
3. Converts textures to image data

The material conversion process:

```mermaid
flowchart TD
    subgraph "Input"
        Material["Material"]
        Properties["m_SavedProperties"]
        Textures["m_TexEnvs"]
    end
    
    subgraph "Output"
        IMaterial["ImportedMaterial"]
        ITextures["ImportedTexture List"]
    end
    
    Material -->|"Extract properties"| Properties
    Properties -->|"Extract colors"| Colors["Diffuse, Ambient, etc."]
    Properties -->|"Extract floats"| Floats["Shininess, Transparency"]
    Properties -->|"Extract textures"| Textures
    
    Colors --> IMaterial
    Floats --> IMaterial
    
    Textures -->|"For each texture"| ExtractTexture["Extract texture"]
    ExtractTexture -->|"ConvertTexture2D()"| ConvertedTexture["Converted texture"]
    ConvertedTexture --> ITextures
    ITextures --> IMaterial
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:634-748]()
- [AssetStudioUtility/ModelConverter.cs:751-767]()

### Animation Conversion

Animations are converted from Unity's `AnimationClip` to `ImportedKeyframedAnimation`:

1. Collects animation clips from the GameObject or Animator
2. Converts animation curves to keyframe tracks
3. Handles different animation types (legacy or generic)
4. Processes rotation, position, scale, and blend shape animations

```mermaid
flowchart TD
    subgraph "Input"
        AnimClip["AnimationClip"]
        Legacy["m_Legacy"]
        MuscleClip["m_MuscleClip"]
        Curves["Animation Curves"]
    end
    
    subgraph "Output"
        IAnimation["ImportedKeyframedAnimation"]
        Tracks["ImportedAnimationKeyframedTrack List"]
    end
    
    AnimClip --> Legacy
    AnimClip --> MuscleClip
    AnimClip --> Curves
    
    Curves --> RotationCurves["Rotation Curves"]
    Curves --> PositionCurves["Position Curves"]
    Curves --> ScaleCurves["Scale Curves"]
    Curves --> BlendShapeCurves["BlendShape Curves"]
    
    RotationCurves -->|"Convert"| RotationKeys["Rotation Keyframes"]
    PositionCurves -->|"Convert"| PositionKeys["Position Keyframes"]
    ScaleCurves -->|"Convert"| ScaleKeys["Scale Keyframes"]
    BlendShapeCurves -->|"Convert"| BlendShapeKeys["BlendShape Keyframes"]
    
    RotationKeys --> Tracks
    PositionKeys --> Tracks
    ScaleKeys --> Tracks
    BlendShapeKeys --> Tracks
    
    Tracks --> IAnimation
```

Sources:
- [AssetStudioUtility/ModelConverter.cs:770-1024]()

## FBX Export Integration

The intermediate representation created by `ModelConverter` is passed to `FbxExporterContext`, which handles the conversion to FBX format using the native FBX SDK.

### FBX Exporter Architecture

```mermaid
flowchart TD
    subgraph "C# Layer"
        ModelConverter["ModelConverter"]
        FbxExporterContext["FbxExporterContext"]
        PInvoke["FbxExporterContext.PInvoke"]
    end
    
    subgraph "Native Layer"
        API["api.cpp/h"]
        FbxSDK["FBX SDK"]
        AnimContext["asfbx_anim_context"]
        MorphContext["asfbx_morph_context"]
    end
    
    ModelConverter -->|"Creates intermediate data"| FbxExporterContext
    FbxExporterContext -->|"Calls through P/Invoke"| PInvoke
    PInvoke -->|"Marshals data"| API
    API -->|"Uses"| FbxSDK
    API -->|"Uses"| AnimContext
    API -->|"Uses"| MorphContext
    
    FbxSDK -->|"Writes"| FBXFile["FBX File"]
```

Sources:
- [AssetStudioFBXWrapper/FbxExporterContext.cs:1-643]()
- [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs:1-326]()
- [AssetStudioFBXNative/api.cpp:1-1068]()
- [AssetStudioFBXNative/api.h:1-162]()
- [AssetStudioFBXNative/asfbx_anim_context.h:1-33]()
- [AssetStudioFBXNative/asfbx_anim_context.cpp:1-27]()

### FBX Export Process

The FBX export process involves these main steps:

1. **Initialize FBX Context**: Set up the FBX SDK and create a scene
2. **Export Frames**: Create the node hierarchy
3. **Export Meshes**: Convert vertices, faces, materials, etc.
4. **Export Skinning**: Add bone influences
5. **Export Animations**: Add animation curves
6. **Export Morphs**: Add blend shapes
7. **Write FBX File**: Output the final FBX file

```mermaid
sequenceDiagram
    participant EC as "FbxExporterContext"
    participant SDK as "FBX SDK"
    
    EC->>EC: Initialize(fileName, scaleFactor, version)
    EC->>EC: SetFramePaths(framePaths)
    
    EC->>EC: ExportFrame(meshList, meshFrames, rootFrame)
    loop Each Frame
        EC->>SDK: AsFbxExportSingleFrame()
    end
    
    EC->>EC: SetJointsNode(rootFrame, bonePaths)
    
    EC->>EC: PrepareMaterials(materialCount, textureCount)
    
    loop Each Mesh
        EC->>EC: ExportMeshFromFrame()
        EC->>SDK: AsFbxMeshCreateMesh()
        EC->>SDK: AsFbxMeshInitControlPoints()
        EC->>SDK: AsFbxMeshCreateElement*()
        
        loop Each Vertex
            EC->>SDK: AsFbxMeshSetControlPoint()
            EC->>SDK: AsFbxMeshElement*Add()
        end
        
        loop Each Face
            EC->>SDK: AsFbxMeshAddPolygon()
        end
        
        alt Has Bones
            EC->>SDK: AsFbxMeshSkinAddCluster()
            EC->>SDK: AsFbxMeshAddDeformer()
        end
    end
    
    EC->>EC: ExportAnimations(rootFrame, animationList)
    
    EC->>EC: ExportMorphs(rootFrame, morphList)
    
    EC->>SDK: AsFbxExportScene()
```

Sources:
- [AssetStudioFBXWrapper/FbxExporterContext.cs:62-640]()
- [AssetStudioFBXNative/api.cpp:74-1068]()

## Special Cases and Considerations

### Bone Weight and Skinning

For skinned meshes, the conversion process handles bone weights and transformations:

1. Extracts bone influences and weights from the mesh
2. Creates bone clusters for each influence
3. Applies bind pose matrices

Sources:
- [AssetStudioUtility/ModelConverter.cs:418-494]()
- [AssetStudioFBXWrapper/FbxExporterContext.cs:213-245]()
- [AssetStudioFBXWrapper/FbxExporterContext.cs:708-445]()

### Blend Shape (Morph Target) Handling

For meshes with blend shapes:

1. Extracts blend shape channels and keyframes
2. Converts vertex deltas (morph targets)
3. Sets up blend shape animation curves

Sources:
- [AssetStudioUtility/ModelConverter.cs:497-552]()
- [AssetStudioFBXWrapper/FbxExporterContext.cs:578-639]()

### Coordinate System Conversion

Unity uses a left-handed coordinate system, while FBX uses a right-handed coordinate system. The conversion process handles this difference:

1. Flips the X-axis for positions
2. Adjusts rotations accordingly
3. Creates a transformation matrix to convert between coordinate systems

Sources:
- [AssetStudioUtility/ModelConverter.cs:237-242]()
- [AssetStudioUtility/ModelConverter.cs:354-366]()
- [AssetStudioUtility/ModelConverter.cs:476-477]()

## Limitations and Considerations

1. **Materials**: Not all material properties from Unity are perfectly mapped to FBX materials
2. **Complex Animations**: Some complex animation features may not be fully supported
3. **Shader Properties**: Custom shader properties may not be preserved
4. **Large Models**: Very large or complex models may encounter performance issues during conversion

Sources:
- [AssetStudioUtility/ModelConverter.cs:634-748]()
- [AssetStudioUtility/ModelConverter.cs:770-1024]()

## Related Systems

- [Asset Loading System](#3): Provides the input assets for conversion
- [Texture Conversion](#5.2): Handles specific conversion of texture assets
- [Export System](#6): Uses the converted model data for file export
- [FBX Export](#6.2): Details the FBX export process specifically

---

# Page: Texture Conversion

# Texture Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/BigArrayPool.cs](AssetStudio/BigArrayPool.cs)
- [AssetStudioGUI/DirectBitmap.cs](AssetStudioGUI/DirectBitmap.cs)
- [AssetStudioUtility/ImageExtensions.cs](AssetStudioUtility/ImageExtensions.cs)
- [AssetStudioUtility/Texture2DConverter.cs](AssetStudioUtility/Texture2DConverter.cs)
- [AssetStudioUtility/Texture2DExtensions.cs](AssetStudioUtility/Texture2DExtensions.cs)

</details>



## Purpose and Scope

This document details the texture conversion system in AssetStudio, which is responsible for decoding Unity texture assets from their various native formats into standard image formats. The system handles a wide range of compressed texture formats (DXT, ETC, ASTC, etc.) and converts them to common image formats (PNG, JPEG, BMP, TGA) for preview and export purposes.

For information about 3D model conversion, see [Model Conversion](#5.1).

## Overview

The texture conversion process in AssetStudio follows these main steps:

1. Loading a Unity Texture2D asset
2. Detecting the texture format (DXT1, ETC1, ASTC, etc.)
3. Decoding the texture data to a standard RGBA format
4. Converting the decoded data to an image object
5. Exporting or displaying the image in a standard format

```mermaid
graph TD
    Texture2D["Texture2D Asset"] --> T2DConverter["Texture2DConverter"]
    T2DConverter --> |"DecodeTexture2D"| DecodedData["Decoded RGBA Data"]
    DecodedData --> |"ConvertToImage"| Image["Image<Bgra32>"]
    Image --> |"Preview"| GUI["GUI Preview"]
    Image --> |"ConvertToStream"| ImageStream["Memory Stream"]
    ImageStream --> |"Export"| FileSystem["File (PNG, JPEG, BMP, TGA)"]
```

Sources: [AssetStudioUtility/Texture2DConverter.cs](), [AssetStudioUtility/Texture2DExtensions.cs]()

## Key Components

### Texture2DConverter

This is the core class that handles texture format decoding. It takes a `Texture2D` object and decodes its data based on the texture format.

```mermaid
classDiagram
    class Texture2DConverter {
        -ResourceReader reader
        -int m_Width
        -int m_Height
        -TextureFormat m_TextureFormat
        -int[] version
        -BuildTarget platform
        -int outPutSize
        +Texture2DConverter(Texture2D m_Texture2D)
        +bool DecodeTexture2D(byte[] bytes)
    }
    
    class Texture2D {
        +ResourceReader image_data
        +int m_Width
        +int m_Height
        +TextureFormat m_TextureFormat
        +int[] version
        +BuildTarget platform
    }
    
    Texture2DConverter --> Texture2D : converts
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:7-26]()

### Extension Methods

Two key extension classes provide convenient methods for working with textures and images:

1. `Texture2DExtensions` - Provides methods to convert `Texture2D` objects to images or streams
2. `ImageExtensions` - Provides methods to save images to different formats

```mermaid
graph TD
    T2DEx["Texture2DExtensions"] --> |"ConvertToImage"| Image["Image<Bgra32>"]
    T2DEx --> |"ConvertToStream"| Stream["MemoryStream"]
    
    ImgEx["ImageExtensions"] --> |"WriteToStream"| Format{"Format Selection"}
    Format --> |"JPEG"| JPEG[".jpg file"]
    Format --> |"PNG"| PNG[".png file"]
    Format --> |"BMP"| BMP[".bmp file"]
    Format --> |"TGA"| TGA[".tga file"]
```

Sources: [AssetStudioUtility/Texture2DExtensions.cs:10-45](), [AssetStudioUtility/ImageExtensions.cs:12-44]()

## Texture Format Decoding

The `DecodeTexture2D` method is responsible for detecting the texture format and routing to the appropriate decoder. It supports over 40 different texture formats used by Unity.

```mermaid
graph TD
    DecodeTexture2D["DecodeTexture2D"] --> FormatSwitch{"TextureFormat Switch"}
    
    FormatSwitch --> |"Alpha8"| DecodeAlpha8["DecodeAlpha8"]
    FormatSwitch --> |"ARGB4444"| DecodeARGB4444["DecodeARGB4444"]
    FormatSwitch --> |"RGB24"| DecodeRGB24["DecodeRGB24"]
    FormatSwitch --> |"RGBA32"| DecodeRGBA32["DecodeRGBA32"]
    FormatSwitch --> |"DXT1"| DecodeDXT1["DecodeDXT1"]
    FormatSwitch --> |"DXT5"| DecodeDXT5["DecodeDXT5"]
    FormatSwitch --> |"ETC1"| DecodeETC1["DecodeETC1"]
    FormatSwitch --> |"ASTC"| DecodeASTC["DecodeASTC"]
    
    DecodeAlpha8 --> StandardFormat["Standard RGBA Format"]
    DecodeARGB4444 --> StandardFormat
    DecodeRGB24 --> StandardFormat
    DecodeRGBA32 --> StandardFormat
    DecodeDXT1 --> StandardFormat
    DecodeDXT5 --> StandardFormat
    DecodeETC1 --> StandardFormat
    DecodeASTC --> StandardFormat
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:28-213]()

## Supported Texture Formats

The system supports a comprehensive range of texture formats used in Unity across different platforms:

| Category | Formats | Description |
|----------|---------|-------------|
| Standard | RGB24, RGBA32, ARGB32, BGRA32 | Uncompressed color formats |
| DXT/BC | DXT1, DXT5, BC4, BC5, BC6H, BC7 | DirectX/Block Compression formats |
| ETC | ETC_RGB4, ETC2_RGB, ETC2_RGBA1, ETC2_RGBA8 | Ericsson Texture Compression (mobile) |
| ASTC | ASTC_RGB/RGBA (4x4 to 12x12) | Adaptive Scalable Texture Compression (various block sizes) |
| PVRTC | PVRTC_RGB2/4, PVRTC_RGBA2/4 | PowerVR Texture Compression (iOS) |
| ATC | ATC_RGB4, ATC_RGBA8 | AMD Texture Compression |
| Crunched | DXT1/5Crunched, ETC Crunched | Unity's proprietary compression |
| HDR | RHalf, RGHalf, RGBAHalf, RFloat, etc. | High dynamic range formats |

Sources: [AssetStudioUtility/Texture2DConverter.cs:37-211]()

## Decoding Process in Detail

The decoding process follows these steps:

1. Initialize `Texture2DConverter` with `Texture2D` data (width, height, format)
2. Allocate byte array for output RGBA data
3. Extract raw texture data from the `Texture2D` resource
4. Process platform-specific modifications if needed (e.g., byte swapping for Xbox 360)
5. Decode based on the texture format using format-specific methods
6. Return the decoded RGBA data for further processing

```mermaid
sequenceDiagram
    participant App as "Calling Code"
    participant T2D as "Texture2D"
    participant T2DC as "Texture2DConverter"
    participant Format as "Format-Specific Decoder"
    
    App->>T2DC: Create(texture2D)
    T2DC->>T2D: Get properties (width, height, format)
    App->>T2DC: DecodeTexture2D(outputBuffer)
    T2DC->>T2D: Get raw image data
    T2DC->>T2DC: Check platform (Xbox?)
    T2DC->>T2DC: SwapBytes if needed
    T2DC->>Format: Call specific decoder
    Format->>T2DC: Fill output buffer with RGBA data
    T2DC->>App: Return success/failure
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:28-213]()

## Advanced Format Handling

### Crunched Textures

Unity's "Crunched" texture formats require an additional unpacking step before standard decoding:

```mermaid
graph TD
    DecodeTexture2D["DecodeTexture2D"] --> |"*Crunched format"| UnpackCrunch["UnpackCrunch"]
    UnpackCrunch --> |"Unity 2017.3+"| UnpackUnityCrunch["UnpackUnityCrunch"]
    UnpackCrunch --> |"Pre-2017.3"| LegacyUnpackCrunch["UnpackCrunch (Legacy)"]
    UnpackUnityCrunch --> StandardDecoder["Standard Format Decoder"]
    LegacyUnpackCrunch --> StandardDecoder
    StandardDecoder --> RGBAOutput["RGBA Output"]
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:509-531](), [AssetStudioUtility/Texture2DConverter.cs:686-703]()

### Platform-Specific Handling

Some formats require special handling for specific platforms:

```mermaid
graph TD
    DecodeFormat["Decode Format"] --> PlatformCheck{"Platform == XBOX360?"}
    PlatformCheck --> |"Yes"| SwapBytes["SwapBytesForXbox"]
    PlatformCheck --> |"No"| SkipSwap["Skip byte swapping"]
    SwapBytes --> Decode["Format-specific decode"]
    SkipSwap --> Decode
```

Sources: [AssetStudioUtility/Texture2DConverter.cs:216-227]()

## Memory Management

The system uses `BigArrayPool` to efficiently manage memory for large textures, reducing allocation overhead and garbage collection pressure:

```mermaid
graph TD
    Process["Texture Processing"] --> RentBuffer["Rent buffer from BigArrayPool"]
    RentBuffer --> UseBuffer["Process texture data"]
    UseBuffer --> ReturnBuffer["Return buffer to pool"]
```

Sources: [AssetStudio/BigArrayPool.cs:1-10](), [AssetStudioUtility/Texture2DExtensions.cs:13-30]()

## Integration with GUI Preview

For GUI preview, the decoded texture data is used to create an image that can be displayed:

```mermaid
graph TD
    T2D["Texture2D"] --> |"ConvertToImage"| Image["Image<Bgra32>"]
    Image --> |"Optional"| FlipVertical["Flip Vertically"]
    Image --> Preview["Display in Preview Panel"]
```

Sources: [AssetStudioUtility/Texture2DExtensions.cs:10-24]()

## Exporting Textures

To export textures, the system converts them to standard image formats:

```mermaid
graph TD
    T2D["Texture2D"] --> |"ConvertToStream"| ImageFormat{"Select Format"}
    ImageFormat --> |"JPEG"| JPEG[".jpg File"]
    ImageFormat --> |"PNG"| PNG[".png File"]
    ImageFormat --> |"BMP"| BMP[".bmp File"]
    ImageFormat --> |"TGA"| TGA[".tga File"]
```

Sources: [AssetStudioUtility/Texture2DExtensions.cs:33-44](), [AssetStudioUtility/ImageExtensions.cs:12-37]()

## Challenges and Limitations

1. **Proprietary Formats**: Some Unity-specific formats like "Crunched" textures require special handling and may not be fully documented.

2. **Platform Variations**: Different platforms (console, mobile, desktop) may use different texture encoding, requiring platform-specific handling.

3. **HDR Conversion**: Converting HDR formats (like BC6H) to standard 8-bit per channel formats involves data loss and tone mapping.

4. **Memory Usage**: Large textures can consume significant memory during decoding, requiring careful memory management.

---

# Page: Export System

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

# Page: Export Options

# Export Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudioGUI/ExportOptions.Designer.cs](AssetStudioGUI/ExportOptions.Designer.cs)
- [AssetStudioGUI/ExportOptions.cs](AssetStudioGUI/ExportOptions.cs)
- [AssetStudioGUI/Exporter.cs](AssetStudioGUI/Exporter.cs)
- [AssetStudioGUI/Properties/Settings.Designer.cs](AssetStudioGUI/Properties/Settings.Designer.cs)
- [AssetStudioGUI/Properties/Settings.settings](AssetStudioGUI/Properties/Settings.settings)
- [AssetStudioUtility/ModelExporter.cs](AssetStudioUtility/ModelExporter.cs)

</details>



Export Options in AssetStudio control how extracted assets are converted and saved to disk. This page documents the available export settings, how they affect different asset types, and how they interact with the export process. For information about the actual export implementation, see [Export System](#6).

## Overview

AssetStudio provides a comprehensive set of options for exporting various asset types extracted from Unity files. These options are configured through the Export Options dialog and are saved between sessions.

```mermaid
flowchart TD
    subgraph "Export Options System"
        ExportOptionsDialog["ExportOptions Dialog"]
        Settings["User Settings"]
        ExportOptionsDialog -->|"Saves to"| Settings
        ExportOptionsDialog -->|"Loads from"| Settings
    end
    
    subgraph "Export Process"
        Exporter["Exporter Class"]
        ModelExporter["ModelExporter"]
        Settings -->|"Configures"| Exporter
        Settings -->|"Configures"| ModelExporter
        Exporter -->|"Uses for 3D models"| ModelExporter
    end
    
    subgraph "Asset Export"
        Texture["Texture Export"]
        Audio["Audio Export"]
        Model["Model Export"]
        Text["Text Export"]
        Other["Other Assets"]
        
        Exporter -->|"Handles"| Texture
        Exporter -->|"Handles"| Audio
        Exporter -->|"Handles"| Model
        Exporter -->|"Handles"| Text
        Exporter -->|"Handles"| Other
    end
    
    User["User"] -->|"Configures"| ExportOptionsDialog
    User -->|"Initiates Export"| Exporter
```

Sources: [AssetStudioGUI/ExportOptions.cs:1-80](), [AssetStudioGUI/Exporter.cs:1-385]()

## Export Options Dialog

The Export Options dialog is divided into two main sections:

1. **General Export Options**: Controls how assets are organized and converted
2. **FBX Export Options**: Configures 3D model export parameters

```mermaid
classDiagram
    class ExportOptions {
        +InitializeComponent()
        +OKbutton_Click()
        +Cancel_Click()
    }
    
    class Settings {
        +assetGroupOption: int
        +restoreExtensionName: bool
        +convertTexture: bool
        +convertAudio: bool
        +convertType: ImageFormat
        +openAfterExport: bool
        +eulerFilter: bool
        +filterPrecision: decimal
        +exportAllNodes: bool
        +exportSkins: bool
        +exportAnimations: bool
        +exportBlendShape: bool
        +castToBone: bool
        +boneSize: decimal
        +scaleFactor: decimal
        +fbxVersion: int
        +fbxFormat: int
        +exportAllUvsAsDiffuseMaps: bool
        +Save()
    }
    
    ExportOptions --> Settings : uses
```

Sources: [AssetStudioGUI/ExportOptions.Designer.cs:1-535](), [AssetStudioGUI/Properties/Settings.Designer.cs:1-278]()

### General Export Options

| Option | Description | Default |
|--------|-------------|---------|
| Group exported assets by | Determines how exported assets are organized in folders | Type name |
| Restore TextAsset extension name | For text assets, uses original file extension if available | Enabled |
| Convert Texture2D | Converts texture files to standard image formats | Enabled |
| Image format | Format for exported textures (Bmp, Png, Jpeg, Tga) | Png |
| Convert AudioClip to WAV(PCM) | Converts audio files to WAV format | Enabled |
| Open folder after export | Opens the destination folder after export completes | Enabled |

Sources: [AssetStudioGUI/ExportOptions.Designer.cs:94-134](), [AssetStudioGUI/Properties/Settings.settings:14-67]()

### FBX Export Options

| Option | Description | Default |
|--------|-------------|---------|
| EulerFilter | Applies filtering to rotation values to improve animation smoothness | Enabled |
| FilterPrecision | Precision value for the Euler filter | 0.25 |
| Export all nodes | Exports all nodes, even those without components | Enabled |
| Export skins | Exports skinned mesh data including bones and weights | Enabled |
| Export animations | Includes animation data in the exported FBX | Enabled |
| Export blendshape | Includes blend shape data in the exported FBX | Enabled |
| All nodes cast to bone | Treats all nodes as bones | Disabled |
| BoneSize | Size of bone visualization in 3D programs | 10 |
| ScaleFactor | Scaling factor applied to the model | 1.0 |
| FBXFormat | Binary or ASCII format for the FBX file | Binary |
| FBXVersion | Version of the FBX file format | 7.3 |
| Export all UVs as diffuse maps | Treats all UV channels as diffuse maps, helps with some importers | Disabled |

Sources: [AssetStudioGUI/ExportOptions.Designer.cs:236-272](), [AssetStudioGUI/Properties/Settings.settings:29-67]()

## Export Process Implementation

The export process uses the configured options to determine how to export each asset type. The main export workflow is implemented in the `ExportConvertFile` method, which dispatches to type-specific export methods based on the asset type.

```mermaid
flowchart TD
    ExportConvertFile["ExportConvertFile(item, exportPath)"]
    
    subgraph "Asset Type Detection"
        TypeSwitch{"Switch on item.Type"}
    end
    
    subgraph "Asset-Specific Export Methods"
        ExportTexture2D["ExportTexture2D"]
        ExportAudioClip["ExportAudioClip"]
        ExportShader["ExportShader"]
        ExportTextAsset["ExportTextAsset"]
        ExportMonoBehaviour["ExportMonoBehaviour"]
        ExportFont["ExportFont"]
        ExportMesh["ExportMesh"]
        ExportVideoClip["ExportVideoClip"]
        ExportMovieTexture["ExportMovieTexture"]
        ExportSprite["ExportSprite"]
        ExportAnimator["ExportAnimator"]
        ExportRawFile["ExportRawFile"]
    end
    
    ExportConvertFile --> TypeSwitch
    
    TypeSwitch -->|"Texture2D"| ExportTexture2D
    TypeSwitch -->|"AudioClip"| ExportAudioClip
    TypeSwitch -->|"Shader"| ExportShader
    TypeSwitch -->|"TextAsset"| ExportTextAsset
    TypeSwitch -->|"MonoBehaviour"| ExportMonoBehaviour
    TypeSwitch -->|"Font"| ExportFont
    TypeSwitch -->|"Mesh"| ExportMesh
    TypeSwitch -->|"VideoClip"| ExportVideoClip
    TypeSwitch -->|"MovieTexture"| ExportMovieTexture
    TypeSwitch -->|"Sprite"| ExportSprite
    TypeSwitch -->|"Animator"| ExportAnimator
    TypeSwitch -->|"Other"| ExportRawFile
```

Sources: [AssetStudioGUI/Exporter.cs:346-377]()

### Settings Impact on Export Logic

The export options affect how assets are processed during export. Here's how specific settings influence the export process for different asset types:

#### Texture Export

For `Texture2D` assets:
- If `convertTexture` is enabled, textures are converted to the specified image format (`convertType`).
- Otherwise, raw texture data is exported with a `.tex` extension.

```
if (Properties.Settings.Default.convertTexture)
{
    // Convert to specified image format (PNG, BMP, JPG, TGA)
    // Uses image.WriteToStream with the selected format
}
else
{
    // Export raw texture data with .tex extension
}
```

Sources: [AssetStudioGUI/Exporter.cs:12-39]()

#### Audio Export

For `AudioClip` assets:
- If `convertAudio` is enabled and the format is supported, audio is converted to WAV format.
- Otherwise, raw audio data is exported with the original format extension.

Sources: [AssetStudioGUI/Exporter.cs:41-64]()

#### Text Asset Export

For `TextAsset` assets:
- If `restoreExtensionName` is enabled, the exporter attempts to use the original file extension.
- Otherwise, files are exported with a `.txt` extension.

Sources: [AssetStudioGUI/Exporter.cs:76-91]()

#### Model Export (FBX)

For 3D models (Animator, GameObject):
- Multiple FBX options control the export process, including:
  - `eulerFilter` and `filterPrecision` for animation smoothing
  - `exportAllNodes` to include all hierarchy nodes
  - `exportSkins` for skinned mesh data
  - `exportAnimations` for animation data
  - `exportBlendShape` for blend shape data
  - `castToBone` to treat nodes as bones
  - `boneSize` for bone visualization
  - `exportAllUvsAsDiffuseMaps` for UV mapping
  - `scaleFactor` for model scaling
  - `fbxVersion` for FBX file version
  - `fbxFormat` for binary or ASCII format

Sources: [AssetStudioGUI/Exporter.cs:277-326](), [AssetStudioUtility/ModelExporter.cs:1-11]()

## Asset Grouping Options

The `assetGroupOption` setting determines how exported files are organized:

| Value | Option | Description |
|-------|--------|-------------|
| 0 | Type name | Organizes by asset type (Texture2D, AudioClip, etc.) |
| 1 | Container path | Organizes by the Unity container path structure |
| 2 | Source file name | Organizes by the original asset bundle file name |
| 3 | Do not group | Places all files in the root export directory |

The grouping option affects the folder structure created during batch export operations.

Sources: [AssetStudioGUI/ExportOptions.Designer.cs:135-147]()

## Settings Persistence

Export options are stored in the application settings and persist between sessions. The `Properties.Settings` class manages these settings with default values defined in the settings file.

When the Export Options dialog is opened, it loads the current settings. When the user clicks OK, the settings are updated and saved.

```csharp
// When dialog loads
assetGroupOptions.SelectedIndex = Properties.Settings.Default.assetGroupOption;
restoreExtensionName.Checked = Properties.Settings.Default.restoreExtensionName;
// ... more settings loaded

// When user clicks OK
Properties.Settings.Default.assetGroupOption = assetGroupOptions.SelectedIndex;
Properties.Settings.Default.restoreExtensionName = restoreExtensionName.Checked;
// ... more settings saved
Properties.Settings.Default.Save();
```

Sources: [AssetStudioGUI/ExportOptions.cs:9-39](), [AssetStudioGUI/ExportOptions.cs:41-71]()

## Best Practices

1. **For textures**: PNG is recommended for best quality, while JPEG can be used for smaller file sizes.
2. **For models**: Enable `exportSkins` and `exportAnimations` to preserve all model data.
3. **For text assets**: Enable `restoreExtensionName` to maintain the correct file types.
4. **For organization**: Group by "type name" for a clean folder structure or "container path" to preserve Unity's organization.
5. **For FBX compatibility**: Use FBX version 7.3 or 7.4 for best compatibility with modern 3D applications.

---

# Page: FBX Export

# FBX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudioFBXNative/api.cpp](AssetStudioFBXNative/api.cpp)
- [AssetStudioFBXNative/api.h](AssetStudioFBXNative/api.h)
- [AssetStudioFBXNative/asfbx_anim_context.cpp](AssetStudioFBXNative/asfbx_anim_context.cpp)
- [AssetStudioFBXNative/asfbx_anim_context.h](AssetStudioFBXNative/asfbx_anim_context.h)
- [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs](AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs)
- [AssetStudioFBXWrapper/FbxExporterContext.cs](AssetStudioFBXWrapper/FbxExporterContext.cs)

</details>



## Purpose and Scope

The FBX Export system in AssetStudio enables the conversion of extracted Unity assets into industry-standard FBX (Filmbox) format files. This system allows users to export 3D models, animations, materials, and other assets extracted from Unity games for use in external 3D applications such as Blender, Maya, or 3ds Max. 

This document details the architecture and functionality of the FBX export system, including how it interfaces with the Autodesk FBX SDK through a native code bridge, and the specific export capabilities for meshes, materials, animations, and morph targets.

For information about general export options and systems, see [Export System](#6.1).

## System Architecture

The FBX Export system uses a multi-layered architecture to bridge between the C# application code and the native Autodesk FBX SDK.

```mermaid
graph TD
    subgraph "C# Layer"
        FEC["FbxExporterContext"]
        IM["ImportedMesh"]
        IF["ImportedFrame"]
        IMat["ImportedMaterial"]
        IT["ImportedTexture"]
        IKFA["ImportedKeyframedAnimation"]
        IMorph["ImportedMorph"]
    end
    
    subgraph "P/Invoke Layer"
        PI["P/Invoke Methods"]
    end
    
    subgraph "Native C++ Layer"
        AFC["AsFbxContext"]
        AFSC["AsFbxSkinContext"]
        AFAC["AsFbxAnimContext"]
        AFMC["AsFbxMorphContext"]
        FBXSDK["Autodesk FBX SDK"]
    end
    
    FEC -->|"Calls via PInvoke"| PI
    PI -->|"Forwards calls to"| AFC
    PI -->|"Creates when needed"| AFSC
    PI -->|"Creates when needed"| AFAC
    PI -->|"Creates when needed"| AFMC
    AFC -->|"Uses"| FBXSDK
    AFSC -->|"Uses"| FBXSDK
    AFAC -->|"Uses"| FBXSDK
    AFMC -->|"Uses"| FBXSDK
    
    IM -->|"Provided to"| FEC
    IF -->|"Provided to"| FEC
    IMat -->|"Provided to"| FEC
    IT -->|"Provided to"| FEC
    IKFA -->|"Provided to"| FEC
    IMorph -->|"Provided to"| FEC
```

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:9-643](), [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs:7-324](), [AssetStudioFBXNative/api.h:17-162]()

### Key Components

1. **FbxExporterContext (C#)**: The main interface class that handles exporting extracted Unity assets to FBX format.
2. **P/Invoke Layer**: Facilitates communication between managed C# code and unmanaged C++ code.
3. **Native Contexts (C++)**: 
   - **AsFbxContext**: Core context managing the FBX scene and objects
   - **AsFbxSkinContext**: Handles skinned mesh data (bones, weights)
   - **AsFbxAnimContext**: Manages animation data
   - **AsFbxMorphContext**: Handles morph target/blend shape data

## Export Process

The FBX export process follows these sequential steps:

```mermaid
sequenceDiagram
    participant Exporter as "AssetStudio Exporter"
    participant FEC as "FbxExporterContext"
    participant Native as "Native FBX Layer"
    participant SDK as "Autodesk FBX SDK"
    
    Exporter->>FEC: Create FbxExporterContext()
    FEC->>Native: AsFbxCreateContext()
    Native->>SDK: FbxManager::Create()
    Native->>SDK: FbxScene::Create()
    
    Exporter->>FEC: Initialize(filename, options)
    FEC->>Native: AsFbxInitializeContext()
    
    Exporter->>FEC: SetFramePaths(framePaths)
    FEC->>Native: AsFbxSetFramePaths()
    
    Exporter->>FEC: ExportFrame(meshList, frames, rootFrame)
    loop For each frame in hierarchy
        FEC->>Native: AsFbxExportSingleFrame()
        Native->>SDK: FbxNode::Create()
        Native->>SDK: Set transforms
    end
    
    Exporter->>FEC: SetJointsNode(rootFrame, bonePaths, castToBone)
    loop For each bone node
        FEC->>Native: AsFbxSetJointsNode_*()
        Native->>SDK: Configure nodes as bones
    end
    
    Exporter->>FEC: PrepareMaterials(materialCount, textureCount)
    FEC->>Native: AsFbxPrepareMaterials()
    
    Exporter->>FEC: ExportMeshFromFrame(frame, meshes, materials)
    FEC->>Native: Export mesh geometry, materials, and skinning
    
    Exporter->>FEC: ExportAnimations(rootFrame, animations)
    FEC->>Native: Export animation curves and keyframes
    
    Exporter->>FEC: ExportMorphs(rootFrame, morphs)
    FEC->>Native: Export morph targets/blend shapes
    
    Exporter->>FEC: ExportScene()
    FEC->>Native: AsFbxExportScene()
    Native->>SDK: Write FBX file
    
    Exporter->>FEC: Dispose()
    FEC->>Native: AsFbxDisposeContext()
    Native->>SDK: Clean up resources
```

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:17-59](), [AssetStudioFBXWrapper/FbxExporterContext.cs:62-95](), [AssetStudioFBXNative/api.cpp:74-197]()

## Mesh Export

The mesh export process involves translating Unity mesh data into FBX mesh structures, including geometry, materials, and skinning information.

```mermaid
graph TD
    subgraph "Mesh Export Process"
        EM["ExportMesh"] --> PC["Prepare Clusters"]
        PC --> CM["Create FBX Mesh"]
        CM --> ICP["Initialize Control Points"]
        
        ICP --> CN["Create Elements"]
        CN --> CN1["Normal"]
        CN --> CN2["UV Channels"]
        CN --> CN3["Tangent"]
        CN --> CN4["Vertex Color"]
        CN --> CN5["Material"]
        
        CN5 --> PM["Process Materials"]
        PM --> PMat["Create Material"]
        PMat --> LT["Link Textures"]
        
        LT --> AP["Add Polygons"]
        AP --> SD["Set Vertex Data"]
        SD --> VD1["Control Points"]
        SD --> VD2["Normals"]
        SD --> VD3["UVs"]
        SD --> VD4["Tangents"]
        SD --> VD5["Colors"]
        
        VD5 --> SB["Set Bone Weights"]
        SB --> AD["Add Skin Deformer"]
    end
```

The key steps in mesh export are:

1. Create bone clusters for skinned meshes
2. Create the FBX mesh structure
3. Initialize control points (vertices)
4. Create element structures for normals, UVs, tangents, colors, and materials
5. Process and link materials and textures
6. Create polygons from triangular faces
7. Set vertex attributes (positions, normals, UVs, tangents, colors)
8. Set bone weights for skinned meshes
9. Add the skin deformer to the mesh

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:176-446](), [AssetStudioFBXNative/api.cpp:383-768]()

## Material and Texture Export

AssetStudio exports Unity materials to FBX materials, preserving properties and texture connections.

```mermaid
graph TD
    subgraph "Material Export"
        EM["ExportTexture"]
        CM["Create Material"]
        
        EM -->|"Creates"| FT["FBX Texture"]
        FT -->|"Sets"| FN["Filename"]
        FN -->|"Sets"| TP["Texture Properties"]
        
        CM -->|"Creates"| FM["FBX Material"]
        FM -->|"Sets"| MP["Material Properties"]
        MP --> MP1["Diffuse"]
        MP --> MP2["Ambient"]
        MP --> MP3["Emissive"]
        MP --> MP4["Specular"]
        MP --> MP5["Reflection"]
        MP --> MP6["Shininess"]
        MP --> MP7["Transparency"]
        
        TP -->|"Links to"| MP
    end
```

Material properties exported include:
- Diffuse color
- Ambient color
- Emissive color
- Specular color 
- Reflection properties
- Shininess
- Transparency

Textures can be linked to various material properties with the following destinations:
- Destination 0: Diffuse maps
- Destination 1: Normal maps
- Destination 2: Specular maps
- Destination 3: Bump maps

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:184-208](), [AssetStudioFBXNative/api.cpp:322-381](), [AssetStudioFBXNative/api.cpp:525-580]()

## Animation Export

Animation data is exported as keyframed curves in the FBX file.

```mermaid
graph TD
    subgraph "Animation Export"
        EA["ExportAnimations"] --> CAC["Create Animation Context"]
        CAC --> LAA["Loop Through Animations"]
        
        LAA --> PASL["PrepareStackAndLayer"]
        PASL --> EKA["ExportKeyframedAnimation"]
        
        EKA --> LT["Loop Through Tracks"]
        LT --> LC["Load Curves"]
        LC --> BK["Begin Key Modify"]
        
        BK --> AKS["Add Scaling Keys"]
        AKS --> AKR["Add Rotation Keys"]
        AKR --> AKT["Add Translation Keys"]
        AKT --> EK["End Key Modify"]
        
        EK --> AEF["Apply Euler Filter"]
        AEF --> PBS["Process Blend Shapes"]
    end
```

The animation export process:
1. Creates an animation context for each animation
2. Prepares animation stacks and layers
3. For each track:
   - Loads animation curves
   - Adds keyframes for scaling, rotation, and translation
   - Applies Euler filtering for smooth rotations
4. Processes blend shape animations if present

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:467-576](), [AssetStudioFBXNative/api.cpp:770-1026](), [AssetStudioFBXNative/asfbx_anim_context.h:7-32]()

## Morph Target Export

Morph targets (blend shapes) allow for mesh deformation and are commonly used for facial expressions.

```mermaid
graph TD
    subgraph "Morph Export"
        EM["ExportMorphs"] --> CMC["Create Morph Context"]
        CMC --> LM["Loop Through Morphs"]
        
        LM --> IMC["Initialize Morph Context"]
        IMC --> LC["Loop Through Channels"]
        
        LC --> ABSC["Add Blend Shape Channel"]
        ABSC --> LKF["Loop Through Keyframes"]
        
        LKF --> ABSCS["Add Blend Shape Channel Shape"]
        ABSCS --> CCP["Copy Control Points"]
        CCP --> SV["Set Vertices"]
        
        SV --> CN["Has Normals?"]
        CN -->|"Yes"| CCPN["Copy Control Point Normals"]
        CCPN --> SVN["Set Vertex Normals"]
    end
```

The morph export process:
1. Creates a morph context for each morph target
2. For each channel in the morph:
   - Adds a blend shape channel
   - For each keyframe in the channel:
     - Adds a blend shape with the specified weight
     - Copies and sets vertex data
     - Copies and sets normal data if available

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:578-640](), [AssetStudioFBXNative/api.cpp:1028-1163]()

## Skinning (Bones) Export

Skinned meshes require special handling to export the bone hierarchy and skin weights.

```mermaid
graph TD
    subgraph "Skinning Export"
        SJ["SetJointsNode"] --> ETB["Evaluate Bone Type"]
        ETB -->|"Cast to Bone"| CTB["Convert to FBX Bone"]
        ETB -->|"Bone in Path"| BIP["Mark as Bone + Parent"]
        ETB -->|"Generic"| GN["Create Null/Generic Node"]
        
        SC["Skin Creation"] --> CC["Create Clusters"]
        CC --> SCM["Set Cluster Matrix"]
        SCM --> AD["Add Deformer"]
    end
```

The skinning process involves:
1. Marking nodes as bones or generic nodes based on export options
2. Creating clusters for each bone
3. Setting bone weights for vertices
4. Setting cluster transforms (bind poses)
5. Adding the skin deformer to the mesh

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:131-169](), [AssetStudioFBXNative/api.cpp:245-306](), [AssetStudioFBXNative/api.cpp:675-768]()

## Export Options

The FBX Export system provides several configuration options:

| Option | Description | Default Value |
|--------|-------------|---------------|
| FBX Version | Format version (2010-2016) | FBX 2013 |
| ASCII/Binary Format | Whether to use ASCII or binary format | Binary |
| Scale Factor | Scale applied to the exported model | 1.0 |
| 60 FPS | Use 60 FPS for animations instead of default | False |
| Cast To Bone | Cast all frame nodes to bones | False |
| Bone Paths | Specific paths to treat as bones | Empty set |
| Bone Size | Size of bone nodes in the FBX file | 10.0 |
| Euler Filter | Apply Euler filtering to animations | True |
| Filter Precision | Precision for Euler filter | 0.25 |
| Export All UVs As Diffuse Maps | Export all UV channels as diffuse maps | False |

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:62-73](), [AssetStudioFBXNative/api.cpp:64-156]()

## Native Integration

The FBX Export system interfaces with the Autodesk FBX SDK through a native C++ wrapper. This wrapper provides a simplified API for the C# code to use, handling the complexities of the FBX SDK.

The interaction flows through these key components:
1. **FbxExporterContext** (C#): Manages the export process and tracks objects
2. **P/Invoke Methods**: Bridge between C# and C++
3. **Native API** (C++): Implements the FBX SDK functionality
4. **FBX SDK**: Handles the creation and writing of FBX files

This layered approach provides performance benefits while maintaining a clean C# interface for the rest of the application to use.

Sources: [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs:7-324](), [AssetStudioFBXNative/api.h:17-162](), [AssetStudioFBXNative/api.cpp:12-1163]()

---

# Page: Type System and Serialization

# Type System and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/MonoBehaviour.cs](AssetStudio/Classes/MonoBehaviour.cs)
- [AssetStudio/Classes/MonoScript.cs](AssetStudio/Classes/MonoScript.cs)
- [AssetStudio/Classes/Object.cs](AssetStudio/Classes/Object.cs)
- [AssetStudio/TypeTreeHelper.cs](AssetStudio/TypeTreeHelper.cs)
- [AssetStudio/TypeTreeNode.cs](AssetStudio/TypeTreeNode.cs)
- [AssetStudioUtility/MonoBehaviourConverter.cs](AssetStudioUtility/MonoBehaviourConverter.cs)
- [AssetStudioUtility/TypeDefinitionConverter.cs](AssetStudioUtility/TypeDefinitionConverter.cs)

</details>



This document explains how AssetStudio handles Unity's type system and serialization processes. It covers the core components for deserializing Unity assets, reading type data from serialized files, and reconstructing object structures. For information about MonoBehaviour-specific handling, see [MonoBehaviour and Script Assets](#7.2).

## Core Components Overview

The type system in AssetStudio provides a framework for reading and interpreting serialized Unity asset data through several key components:

```mermaid
classDiagram
    class "TypeTree" {
        +List~TypeTreeNode~ m_Nodes
    }
    
    class "TypeTreeNode" {
        +string m_Type
        +string m_Name
        +int m_ByteSize
        +int m_Index
        +int m_TypeFlags
        +int m_Version
        +int m_MetaFlag
        +int m_Level
        +uint m_TypeStrOffset
        +uint m_NameStrOffset
        +ulong m_RefTypeHash
    }
    
    class "TypeTreeHelper" {
        +string ReadTypeString(TypeTree, ObjectReader)
        +OrderedDictionary ReadType(TypeTree, ObjectReader)
        -object ReadValue(List~TypeTreeNode~, BinaryReader, ref int)
        -List~TypeTreeNode~ GetNodes(List~TypeTreeNode~, int)
    }
    
    class "Object" {
        +SerializedFile assetsFile
        +ObjectReader reader
        +SerializedType serializedType
        +string Dump()
        +OrderedDictionary ToType()
    }
    
    class "TypeDefinitionConverter" {
        +List~TypeTreeNode~ ConvertToTypeTreeNodes()
        -List~TypeTreeNode~ TypeRefToTypeTreeNodes(TypeReference, string, int, bool)
    }

    Object --> TypeTreeHelper : uses
    TypeTreeHelper --> TypeTree : processes
    TypeTree *-- TypeTreeNode : contains
    TypeDefinitionConverter --> TypeTreeNode : creates
```

Sources: [AssetStudio/TypeTreeNode.cs:8-31](), [AssetStudio/TypeTreeHelper.cs:9-326](), [AssetStudio/Classes/Object.cs:5-78](), [AssetStudioUtility/TypeDefinitionConverter.cs:10-291]()

## Serialization Format and Type Structure

Unity's serialized assets follow a hierarchical structure. Each field in a serialized object is represented by a node in a tree, with each node containing type information, name, and metadata.

```mermaid
graph TD
    subgraph "Serialized Binary Data"
        BinaryData["Binary File Data"]
    end
    
    subgraph "Deserialization Process"
        ObjectReader["ObjectReader"]
        SerializedType["SerializedType"]
        TypeTree["TypeTree"]
        TypeTreeNodes["TypeTreeNodes"]
    end
    
    subgraph "Deserialized Objects"
        UnityObject["Unity Object"]
        Fields["Object Fields"]
        Values["Field Values"]
    end
    
    BinaryData --> ObjectReader
    ObjectReader --> SerializedType
    SerializedType --> TypeTree
    TypeTree --> TypeTreeNodes
    TypeTreeNodes --> Fields
    ObjectReader --> Values
    Fields --> UnityObject
    Values --> UnityObject
```

Sources: [AssetStudio/Classes/Object.cs:5-78](), [AssetStudio/TypeTreeHelper.cs:9-326]()

## Type Reading Process

The `TypeTreeHelper` class is responsible for reading serialized data according to the type structure defined in the `TypeTree`. It provides two main methods:

1. `ReadTypeString` - Returns a human-readable string representation of the data
2. `ReadType` - Returns the data as an `OrderedDictionary` of field name/value pairs

These methods traverse the nodes in the `TypeTree` and read values from the binary stream accordingly.

```mermaid
sequenceDiagram
    participant Object as "Object"
    participant TypeTreeHelper as "TypeTreeHelper"
    participant TypeTree as "TypeTree"
    participant Reader as "ObjectReader"
    
    Object->>TypeTreeHelper: Dump(TypeTree)
    TypeTreeHelper->>TypeTree: Get m_Nodes
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node
        TypeTreeHelper->>TypeTree: Get node type info
        TypeTreeHelper->>Reader: Read value based on type
    end
    
    TypeTreeHelper-->>Object: Return formatted string
    
    Object->>TypeTreeHelper: ToType(TypeTree)
    TypeTreeHelper->>TypeTree: Get m_Nodes
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node
        TypeTreeHelper->>TypeTree: Get node type info
        TypeTreeHelper->>Reader: Read value based on type
    end
    
    TypeTreeHelper-->>Object: Return OrderedDictionary
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-183](), [AssetStudio/Classes/Object.cs:36-70]()

## Reading Different Types

The `TypeTreeHelper` handles different types differently based on their classification:

| Type Category | Examples | Handling Method |
|---------------|----------|----------------|
| Primitive Types | bool, int, float | Read directly from binary stream |
| Strings | string | Read aligned string with size prefix |
| Arrays | List<T>, T[] | Read size then iterate through elements |
| Maps | Dictionary<K,V> | Read key-value pairs |
| Classes | Custom classes | Read fields recursively |
| Unity-specific Types | Vector3, Quaternion | Special handling based on type |

Sources: [AssetStudio/TypeTreeHelper.cs:185-306]()

## Type Node Structure

Each `TypeTreeNode` represents a field in the type hierarchy and contains essential information:

```mermaid
classDiagram
    class "TypeTreeNode" {
        +string m_Type
        +string m_Name
        +int m_Level
        +int m_MetaFlag
    }
    
    note for TypeTreeNode "m_Type: Field type (e.g., 'int', 'string')\nm_Name: Field name\nm_Level: Nesting level in hierarchy\nm_MetaFlag: Special flags (e.g., alignment)"
```

The `m_Level` property represents the nesting level of the field in the hierarchy, which is used to determine parent-child relationships between nodes.

Sources: [AssetStudio/TypeTreeNode.cs:8-31]()

## Type Definition Conversion

For MonoBehaviour and scriptable objects, AssetStudio needs to convert .NET type definitions to `TypeTree` structures. This is handled by the `TypeDefinitionConverter` class.

```mermaid
flowchart TD
    subgraph "TypeDefinitionConversion"
        TypeDef["TypeDefinition\n(from Assembly)"]
        BaseTypes["Base Types Stack"]
        FieldsList["Fields List"]
        Nodes["TypeTreeNodes"]
        
        TypeDef --> BaseTypes
        BaseTypes --> |"Filter\nSerializable Fields"| FieldsList
        FieldsList --> |"Convert\nField Types"| Nodes
    end
    
    subgraph "FieldTypeProcessing"
        FieldType["Field Type"]
        
        FieldType --> |"IsPrimitive"| Primitive["Map to Unity Primitive"]
        FieldType --> |"IsString"| String["Add String Node"]
        FieldType --> |"IsEnum"| Enum["Add SInt32 Node"]
        FieldType --> |"IsList/IsArray"| Array["Add Array Nodes + Element Type"]
        FieldType --> |"IsUnityEngineObject"| PPtr["Add PPtr Nodes"]
        FieldType --> |"IsSerializableUnityClass"| UnityClass["Add Special Unity Type"]
        FieldType --> |"Other Class/Struct"| Class["Add Class + Recurse"]
    end
    
    FieldsList --> FieldType
```

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:10-290]()

## Type Alignment and Serialization Rules

Unity's serialization requires certain types to be aligned in memory. The `TypeTreeNode` contains an `m_MetaFlag` that indicates whether a type requires alignment:

```mermaid
flowchart LR
    Type["Type Reference"] --> IsStruct{"Is Struct?"}
    Type --> RequiresAlignment{"Requires\nAlignment?"}
    
    IsStruct --> |"Yes"| SetAlign["Set Align Flag"]
    RequiresAlignment --> |"Yes"| SetAlign
    
    subgraph "Types Requiring Alignment"
        Boolean["Boolean"]
        Char["Char"]
        Int16["Int16"]
        UInt16["UInt16"] 
        SByte["SByte"]
        Byte["Byte"]
        Collections["Some Collections"]
    end
```

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:142-155](), [AssetStudioUtility/TypeDefinitionConverter.cs:166-172]()

## Unity-Specific Types

AssetStudio includes special handling for Unity's built-in types:

| Unity Type | Handling Method |
|------------|----------------|
| UnityEngine.Object references | Converted to PPtr nodes |
| AnimationCurve | Custom node structure |
| Gradient | Custom node structure |
| Color32 | Custom node structure |
| Matrix4x4 | Custom node structure |

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:251-279]()

## Using Type Information

Unity Objects in AssetStudio provide methods to utilize type information:

1. `Dump()` - Convert serialized data to a human-readable string format
2. `ToType()` - Convert serialized data to an OrderedDictionary
3. `GetRawData()` - Return the raw binary data

These methods are used throughout AssetStudio to display and export asset data.

Sources: [AssetStudio/Classes/Object.cs:36-76]()

## Reading Serialized Data Example

When an object is loaded, its serialized data is read using the following process:

```mermaid
sequenceDiagram
    participant Application
    participant Object as "Object"
    participant TypeTreeHelper as "TypeTreeHelper"
    participant Reader as "ObjectReader"
    
    Application->>Object: Dump()
    Note over Object: Check if serializedType.m_Type exists
    
    Object->>TypeTreeHelper: ReadTypeString(serializedType.m_Type, reader)
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node in m_Type.m_Nodes
        TypeTreeHelper->>Reader: Read specific type
        Note over TypeTreeHelper: Format value based on type
    end
    
    TypeTreeHelper-->>Object: Return formatted string
    Object-->>Application: Return formatted data
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-26](), [AssetStudio/Classes/Object.cs:36-43]()

## Summary

AssetStudio's type system and serialization handling provides a flexible framework for deserializing Unity's binary asset formats. The system uses type trees to represent the hierarchical structure of serialized objects and provides utilities for reading, interpreting, and converting this data into usable formats.

The core components (`TypeTree`, `TypeTreeNode`, `TypeTreeHelper`, and `TypeDefinitionConverter`) work together to handle the complex task of interpreting serialized binary data according to Unity's serialization rules and type system.

---

# Page: TypeTree and Type Definitions

# TypeTree and Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/MonoBehaviour.cs](AssetStudio/Classes/MonoBehaviour.cs)
- [AssetStudio/Classes/MonoScript.cs](AssetStudio/Classes/MonoScript.cs)
- [AssetStudio/Classes/Object.cs](AssetStudio/Classes/Object.cs)
- [AssetStudio/TypeTreeHelper.cs](AssetStudio/TypeTreeHelper.cs)
- [AssetStudio/TypeTreeNode.cs](AssetStudio/TypeTreeNode.cs)
- [AssetStudioUtility/MonoBehaviourConverter.cs](AssetStudioUtility/MonoBehaviourConverter.cs)
- [AssetStudioUtility/TypeDefinitionConverter.cs](AssetStudioUtility/TypeDefinitionConverter.cs)

</details>



## Purpose and Scope

The TypeTree system is a core component of AssetStudio that enables the reading, interpretation, and conversion of Unity's serialized asset data types. It provides a structured representation of complex object types, allowing AssetStudio to deserialize Unity assets accurately even without prior knowledge of their structure. This page explains the TypeTree system, its components, and how it's used in asset deserialization.

For information about MonoBehaviour and script-specific assets that use this system, see [MonoBehaviour and Script Assets](#7.2).

Sources: [AssetStudio/TypeTreeNode.cs:8-31](), [AssetStudio/Classes/Object.cs:36-70]()

## TypeTree Structure

### Basic Components

The TypeTree structure consists of a hierarchy of nodes, where each node represents a field or a nested type in a serialized Unity object. This structure mirrors Unity's internal type system used during serialization.

```mermaid
classDiagram
    class TypeTree {
        +List~TypeTreeNode~ m_Nodes
    }
    
    class TypeTreeNode {
        +string m_Type
        +string m_Name
        +int m_ByteSize
        +int m_Index
        +int m_TypeFlags
        +int m_Version
        +int m_MetaFlag
        +int m_Level
        +uint m_TypeStrOffset
        +uint m_NameStrOffset
        +ulong m_RefTypeHash
    }
    
    TypeTree "1" o-- "many" TypeTreeNode : Contains
```

The `TypeTreeNode` class contains several important properties:
- `m_Type` - The type name (e.g., "SInt32", "float", "string", "Array")
- `m_Name` - The field name
- `m_Level` - The nesting level within the hierarchy
- `m_MetaFlag` - Flags indicating special behavior (e.g., alignment requirements)

Nodes are organized in a hierarchical structure where the level indicates the nesting depth. This creates a tree-like representation of complex objects with their fields and sub-fields.

Sources: [AssetStudio/TypeTreeNode.cs:8-31](), [AssetStudio/TypeTreeHelper.cs:308-324]()

### Node Hierarchy and Relationships

```mermaid
graph TD
    subgraph "TypeTree Example"
        Root["Root Object"] --> Field1["Field1: int"]
        Root --> Field2["Field2: string"]
        Root --> ComplexField["ComplexField: CustomType"]
        ComplexField --> SubField1["SubField1: float"]
        ComplexField --> SubField2["SubField2: Array"]
        SubField2 --> ArrayElement["data: ElementType"]
    end
```

The TypeTree uses the `m_Level` property to establish parent-child relationships. The `GetNodes` method in `TypeTreeHelper` extracts a subtree starting from a specific node:

```mermaid
flowchart LR
    subgraph "GetNodes Method"
        Start["Start with node at index"] --> AddNode["Add node to list"]
        AddNode --> Loop["Loop through subsequent nodes"]
        Loop --> CheckLevel{"Is level <= original?"}
        CheckLevel -- "Yes" --> Return["Return collected nodes"]
        CheckLevel -- "No" --> AddChild["Add to collected nodes"]
        AddChild --> Loop
    end
```

Sources: [AssetStudio/TypeTreeHelper.cs:308-324]()

## Deserializing Data with TypeTree

### Reading Process

The TypeTree is used to deserialize binary data from Unity's asset files into structured objects. The `TypeTreeHelper` class provides two main methods for this purpose:

1. `ReadTypeString` - Reads the data and formats it as a human-readable string
2. `ReadValue` - Reads the data into a structured object representation

```mermaid
flowchart TD
    subgraph "Deserialization Flow"
        TypeTree["TypeTree Structure"] --> Helper["TypeTreeHelper"]
        BinaryData["Binary Asset Data"] --> Reader["ObjectReader"]
        Reader --> Helper
        Helper --> ResultA["Human-readable string\n(ReadTypeString)"]
        Helper --> ResultB["Structured object\n(ReadValue)"]
    end
```

The deserialization process recursively walks through the TypeTree nodes, reading the appropriate amount of data based on the type of each node. Different data types are handled according to their specific binary format.

Sources: [AssetStudio/TypeTreeHelper.cs:11-26](), [AssetStudio/TypeTreeHelper.cs:166-183]()

### Type Mapping

During deserialization, the TypeTree system maps Unity's serialized types to C# types. Here's a mapping of some common types:

| Unity Type       | C# Type           | Notes                               |
|------------------|-------------------|-------------------------------------|
| SInt8            | sbyte             |                                     |
| UInt8            | byte              |                                     |
| SInt16, short    | short             |                                     |
| UInt16           | ushort            |                                     |
| SInt32, int      | int               |                                     |
| UInt32           | uint              |                                     |
| SInt64, long long| long              |                                     |
| UInt64           | ulong             |                                     |
| float            | float             |                                     |
| double           | double            |                                     |
| bool             | bool              |                                     |
| string           | string            | Special handling for aligned strings|
| Array            | List\<object\>    | Contains collection of elements     |
| map              | List\<KeyValuePair\>| Key-value dictionary structure    |
| TypelessData     | byte[]            | Raw binary data                     |

Sources: [AssetStudio/TypeTreeHelper.cs:185-306]()

### Reading Complex Types

The TypeTreeHelper handles complex types like arrays, maps (dictionaries), and nested classes through recursive processing:

```mermaid
flowchart TD
    subgraph "Complex Type Reading"
        ReadValue["ReadValue method"] --> CheckType{"Check type"}
        CheckType -- "Primitive type" --> ReadPrimitive["Read primitive value"]
        CheckType -- "String" --> ReadString["Read aligned string"]
        CheckType -- "Array" --> ReadArray["Process array elements"]
        CheckType -- "Map" --> ReadMap["Process key-value pairs"]
        CheckType -- "Class" --> ReadClass["Process class fields"]
        
        ReadArray --> CreateList["Create List"]
        ReadArray --> LoopItems["Loop through items"]
        LoopItems --> ReadValue
        
        ReadClass --> CreateDict["Create OrderedDictionary"]
        ReadClass --> LoopFields["Loop through class fields"]
        LoopFields --> ReadValue
    end
```

Sources: [AssetStudio/TypeTreeHelper.cs:185-306]()

## Type Definition Conversion

### Converting .NET Types to TypeTree

The `TypeDefinitionConverter` class in AssetStudioUtility is responsible for converting .NET type definitions (from Mono.Cecil) into TypeTree nodes. This is crucial for handling MonoBehaviour scripts where the type information must be derived from assembly metadata.

```mermaid
flowchart TD
    subgraph "Type Definition Conversion"
        TypeDef["Mono.Cecil TypeDefinition"] --> TDConverter["TypeDefinitionConverter"]
        TDConverter --> Convert["ConvertToTypeTreeNodes()"]
        Convert --> ProcessBaseType["Process base type fields"]
        Convert --> ProcessFields["Process type fields"]
        ProcessBaseType --> Nodes["List of TypeTreeNode"]
        ProcessFields --> Nodes
    end
```

The conversion process:
1. Examines base types to include inherited fields
2. Filters fields based on Unity's serialization rules
3. Converts each field to appropriate TypeTreeNode(s)
4. Handles special Unity types and generic collections

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:25-65]()

### Type Mapping During Conversion

The TypeDefinitionConverter maps C# types to Unity's serialized types:

```mermaid
flowchart LR
    subgraph "Type Mapping Process"
        CSharpType["C# Type"] --> TypeRefToNodes["TypeRefToTypeTreeNodes()"]
        TypeRefToNodes --> CheckType{"Determine type category"}
        CheckType -- "Primitive" --> MapPrimitive["Map to Unity primitive"]
        CheckType -- "String" --> AddString["Add string type"]
        CheckType -- "Enum" --> AddEnum["Add as SInt32"]
        CheckType -- "List/Array" --> AddArray["Add array structure"]
        CheckType -- "UnityEngine.Object" --> AddPPtr["Add PPtr structure"]
        CheckType -- "Unity class/struct" --> AddSpecial["Add special Unity type"]
        CheckType -- "Other class/struct" --> RecurseType["Process recursively"]
    end
```

The system handles specialized Unity types like `AnimationCurve`, `Gradient`, and `Matrix4x4` with dedicated helper methods.

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:162-290]()

## Usage in AssetStudio

### Object Deserialization

The TypeTree system is used by the base `Object` class to deserialize Unity assets:

```mermaid
sequenceDiagram
    participant O as Object
    participant TH as TypeTreeHelper
    participant R as ObjectReader
    
    O->>O: Dump() or ToType()
    O->>TH: ReadTypeString() or ReadType()
    TH->>R: Reset()
    loop For each node
        TH->>R: Read appropriate data type
        R-->>TH: Return binary data
        TH->>TH: Process data according to node type
    end
    TH-->>O: Return structured data or string representation
```

The `Object` class provides methods like `Dump()` and `ToType()` that use the TypeTree to read and interpret the object's serialized data.

Sources: [AssetStudio/Classes/Object.cs:36-70]()

### MonoBehaviour Processing

MonoBehaviour objects use the TypeTree system to deserialize their custom script data:

```mermaid
flowchart TD
    subgraph "MonoBehaviour Deserialization"
        MB["MonoBehaviour"] --> MBC["MonoBehaviourConverter"]
        MBC --> CreateTree["Create TypeTree"]
        MS["MonoScript (referenced)"] --> AL["AssemblyLoader"]
        AL --> GetTypeDef["Get TypeDefinition"]
        GetTypeDef --> TDC["TypeDefinitionConverter"]
        TDC --> Nodes["TypeTree Nodes"]
        CreateTree --> UseTree["Use for Deserialization"]
    end
```

For MonoBehaviour objects, the script type definition is loaded from assemblies, converted to a TypeTree, and then used to deserialize the object data.

Sources: [AssetStudioUtility/MonoBehaviourConverter.cs:7-23]()

## Summary

The TypeTree and Type Definition system in AssetStudio provides a flexible mechanism for handling Unity's serialized data formats. It enables:

1. Reading and interpreting serialized asset data without prior knowledge of structure
2. Converting between binary data and structured objects
3. Supporting custom scripts and MonoBehaviour objects
4. Mapping Unity's type system to C# types

This system forms the backbone of AssetStudio's ability to extract and convert Unity assets across different Unity versions and custom asset types.

Sources: [AssetStudio/TypeTreeHelper.cs:10-325](), [AssetStudio/TypeTreeNode.cs:8-31](), [AssetStudioUtility/TypeDefinitionConverter.cs:10-291]()

---

# Page: MonoBehaviour and Script Assets

# MonoBehaviour and Script Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/MonoBehaviour.cs](AssetStudio/Classes/MonoBehaviour.cs)
- [AssetStudio/Classes/MonoScript.cs](AssetStudio/Classes/MonoScript.cs)
- [AssetStudio/Classes/Object.cs](AssetStudio/Classes/Object.cs)
- [AssetStudio/TypeTreeHelper.cs](AssetStudio/TypeTreeHelper.cs)
- [AssetStudio/TypeTreeNode.cs](AssetStudio/TypeTreeNode.cs)
- [AssetStudioUtility/MonoBehaviourConverter.cs](AssetStudioUtility/MonoBehaviourConverter.cs)
- [AssetStudioUtility/TypeDefinitionConverter.cs](AssetStudioUtility/TypeDefinitionConverter.cs)
- [AssetStudioUtility/Unity.CecilTools/CecilUtils.cs](AssetStudioUtility/Unity.CecilTools/CecilUtils.cs)
- [AssetStudioUtility/Unity.CecilTools/ElementType.cs](AssetStudioUtility/Unity.CecilTools/ElementType.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/MethodDefinitionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/MethodDefinitionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/ResolutionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/ResolutionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/TypeDefinitionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/TypeDefinitionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/TypeReferenceExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/TypeReferenceExtensions.cs)

</details>



## Purpose and Scope

This page explains how AssetStudio processes MonoBehaviour components and script assets from Unity games. It covers how script data is represented, extracted, and converted to usable formats. For information about the broader type system and serialization, see [Type System and Serialization](#7).

## Unity Script Overview

In Unity, MonoBehaviour is the base class from which all game scripts derive. These components contain serialized fields that store game data. AssetStudio extracts both the script definitions (MonoScript assets) and their instances (MonoBehaviour components).

```mermaid
graph TD
    subgraph "Unity Asset Structure"
        GameObject["GameObject"]
        MonoBehaviour["MonoBehaviour Component"]
        MonoScript["MonoScript Asset"]
        Assembly["Assembly/DLL"]
    end

    GameObject -->|"Contains"| MonoBehaviour
    MonoBehaviour -->|"References via m_Script"| MonoScript
    MonoScript -->|"Compiled from"| Assembly

    subgraph "Data Fields"
        MonoScript -->|"Contains"| Metadata["Metadata:
        - m_ClassName
        - m_Namespace
        - m_AssemblyName"]
        MonoBehaviour -->|"Contains"| SerializedData["Serialized Fields
        - Custom fields defined in script
        - Unity-serializable types"]
    end
```

Sources: [AssetStudio/Classes/MonoBehaviour.cs:1-20](), [AssetStudio/Classes/MonoScript.cs:1-44]()

## MonoBehaviour and MonoScript Classes

### MonoBehaviour Class

The MonoBehaviour class extends Behaviour and contains a reference to its MonoScript asset and name.

```
public sealed class MonoBehaviour : Behaviour
{
    public PPtr<MonoScript> m_Script;
    public string m_Name;
}
```

Sources: [AssetStudio/Classes/MonoBehaviour.cs:8-18]()

### MonoScript Class

The MonoScript class contains information about the script's class, namespace, and assembly name, which are essential for identifying and loading the appropriate class definitions.

```
public sealed class MonoScript : NamedObject
{
    public string m_ClassName;
    public string m_Namespace;
    public string m_AssemblyName;
}
```

Sources: [AssetStudio/Classes/MonoScript.cs:8-44]()

## MonoBehaviour Deserialization Process

MonoBehaviours are one of the more complex asset types because they contain arbitrary serialized fields defined by users. AssetStudio handles these through a multi-step process:

```mermaid
flowchart TD
    subgraph "MonoBehaviour Processing"
        MB["MonoBehaviour Asset"] -->|"Extract"| ScriptRef["Script Reference"]
        ScriptRef -->|"Find in"| Assembly["Loaded Assemblies"]
        Assembly -->|"Use reflection via"| TypeDef["Type Definition"]
        TypeDef -->|"Convert using"| TypeDefConv["TypeDefinitionConverter"]
        TypeDefConv -->|"Creates"| TypeNodes["TypeTree Nodes"]
        MB -->|"Deserialize with"| TypeNodes
        TypeNodes -->|"Processed by"| TTHelper["TypeTreeHelper"]
        TTHelper -->|"Produces"| Deserialized["Deserialized Data"]
    end
```

Sources: [AssetStudioUtility/MonoBehaviourConverter.cs:1-26](), [AssetStudio/TypeTreeHelper.cs:1-326]()

## TypeTree Generation for MonoBehaviours

When processing a MonoBehaviour, AssetStudio needs to know the structure of its serialized data. It generates a TypeTree representation by:

1. Creating a base MonoBehaviour TypeTree structure
2. Looking up the script class in loaded assemblies
3. Converting the class definition to TypeTree nodes
4. Using this structure to deserialize the binary data

```mermaid
graph TD
    subgraph "TypeTree Generation"
        MonoBehaviour -->|"ConvertToTypeTree"| Assembly["AssemblyLoader"]
        Assembly -->|"GetTypeDefinition"| TypeDef["Type Definition"]
        TypeDef -->|"TypeDefinitionConverter"| TypeTreeNodes["TypeTree Nodes"]
        TypeTreeNodes -->|"Used for"| Deserialization
    end

    subgraph "Type Definition Processing"
        TypeDef -->|"Process"| BaseTypes["Base Types"]
        TypeDef -->|"Process"| Fields["Fields"]
        BaseTypes -->|"Add"| TypeTreeNodes
        Fields -->|"Add"| TypeTreeNodes
    end
```

Sources: [AssetStudioUtility/MonoBehaviourConverter.cs:7-23](), [AssetStudioUtility/TypeDefinitionConverter.cs:25-65]()

## TypeDefinitionConverter

The TypeDefinitionConverter class analyzes a C# class definition (via Mono.Cecil) and converts it to a TypeTree structure that can be used to deserialize MonoBehaviour data.

### Key Features:

- Resolves class inheritance hierarchy
- Filters fields based on Unity's serialization rules
- Converts various C# types to their TypeTree representation
- Handles special Unity types like Vector3, Color, etc.

### Type Conversion Process

| C# Type | Converted To | Notes |
|---------|--------------|-------|
| Primitives | Corresponding TypeTree types | bool, int, float, etc. |
| String | Special string format | Includes size and alignment |
| Enum | SInt32 | Stored as integers |
| List<T> | Array structure | Contains size and elements |
| Array | Array structure | Contains size and elements |
| UnityEngine.Object | PPtr structure | References to other assets |
| Custom classes | Nested TypeTree | Recursively processes fields |
| Special Unity types | Predefined structures | AnimationCurve, Gradient, etc. |

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:162-290]()

## Reading MonoBehaviour Data

Once a TypeTree structure is available, the TypeTreeHelper class reads binary data according to this structure:

### TypeTreeHelper Methods

- `ReadTypeString`: Converts serialized data to a human-readable string
- `ReadType`: Deserializes data into an OrderedDictionary

```mermaid
flowchart TD
    Object["Object Class"] -->|"Dump() or ToType()"| TypeTreeHelper
    
    subgraph "TypeTreeHelper"
        ReadTypeString["ReadTypeString()"]
        ReadStringValue["ReadStringValue()"]
        ReadType["ReadType()"]
        ReadValue["ReadValue()"]
        GetNodes["GetNodes()"]
    end
    
    TypeTreeHelper -->|"Returns"| Results["Deserialized Data:
    - String Representation
    - OrderedDictionary"]

    ReadTypeString -->|"Uses"| ReadStringValue
    ReadType -->|"Uses"| ReadValue
    ReadStringValue -->|"Uses"| GetNodes
    ReadValue -->|"Uses"| GetNodes
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-306](), [AssetStudio/Classes/Object.cs:36-70]()

## Working with MonoBehaviour Data

To access the data of a MonoBehaviour:

1. Use `ToType()` method to get an OrderedDictionary of field values
2. Use `Dump()` method to get a string representation of the data

### Example Result Structure

```
MonoBehaviour MyComponent
	bool enabled = True
	MonoScript m_Script = {fileID: 11500000, guid: a1234567890abcdef1234567890abcdef, type: 3}
	string m_Name = "PlayerStats"
	int health = 100
	float movementSpeed = 5.5
	Vector3 startPosition
		float x = 0
		float y = 1
		float z = 0
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-26](), [AssetStudio/Classes/Object.cs:36-52]()

## Integration with AssemblyLoader

For AssetStudio to properly process MonoBehaviours, it needs access to the script assembly definitions:

1. Load game assemblies using AssemblyLoader
2. Find the type definition matching the MonoScript reference
3. Generate TypeTree for the script
4. Use TypeTree to deserialize the MonoBehaviour data

Sources: [AssetStudioUtility/MonoBehaviourConverter.cs:7-23]()

## Special Cases and Limitations

- Generic types: Handled through TypeResolver
- Unity-specific serializable types: Handled through SerializedTypeHelper
- Arrays and collections: Special processing in TypeDefinitionConverter
- Private fields with [SerializeField]: Included based on Unity serialization rules
- Not all fields are serialized: Only follows Unity's serialization rules

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:67-102]()

## Technical Details of TypeTree Structure

TypeTreeNode objects represent fields and types in the serialized data structure:

```
public class TypeTreeNode
{
    public string m_Type;   // Type name (e.g., "int", "string", "Vector3")
    public string m_Name;   // Field name
    public int m_Level;     // Hierarchy level for nested structures
    public int m_MetaFlag;  // Flags (e.g., alignment requirements)
    // Additional properties...
}
```

These nodes are organized hierarchically to reflect the nested structure of the serialized data.

Sources: [AssetStudio/TypeTreeNode.cs:8-31]()

## Example Workflow: Processing a MonoBehaviour

1. Load asset file containing MonoBehaviour
2. Extract MonoBehaviour and its referenced MonoScript
3. Load appropriate assemblies
4. Convert script type definition to TypeTree
5. Use TypeTree to deserialize MonoBehaviour data
6. Access structured data for extraction or display

Sources: [AssetStudioUtility/MonoBehaviourConverter.cs:7-23](), [AssetStudio/TypeTreeHelper.cs:166-183]()

---

# Page: Project Architecture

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

# Page: Native Integration

# Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj](AssetStudio.PInvoke/AssetStudio.PInvoke.csproj)
- [AssetStudio.sln](AssetStudio.sln)
- [AssetStudio/AssetStudio.csproj](AssetStudio/AssetStudio.csproj)
- [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj](AssetStudioFBXNative/AssetStudioFBXNative.vcxproj)
- [AssetStudioFBXNative/api.cpp](AssetStudioFBXNative/api.cpp)
- [AssetStudioFBXNative/api.h](AssetStudioFBXNative/api.h)
- [AssetStudioFBXNative/asfbx_anim_context.cpp](AssetStudioFBXNative/asfbx_anim_context.cpp)
- [AssetStudioFBXNative/asfbx_anim_context.h](AssetStudioFBXNative/asfbx_anim_context.h)
- [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj](AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj)
- [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs](AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs)
- [AssetStudioFBXWrapper/FbxExporterContext.cs](AssetStudioFBXWrapper/FbxExporterContext.cs)
- [AssetStudioGUI/AssetStudioGUI.csproj](AssetStudioGUI/AssetStudioGUI.csproj)
- [AssetStudioGUI/Libraries/OpenTK.WinForms.dll](AssetStudioGUI/Libraries/OpenTK.WinForms.dll)
- [AssetStudioUtility/AssetStudioUtility.csproj](AssetStudioUtility/AssetStudioUtility.csproj)
- [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj](Texture2DDecoderNative/Texture2DDecoderNative.vcxproj)
- [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj](Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj)

</details>



This page documents the native libraries that AssetStudio uses for critical functionality that requires high performance or access to platform-specific capabilities. These native components help AssetStudio process and export Unity assets with greater efficiency and format compatibility than would be possible with pure C# code.

## Overview

AssetStudio integrates with two key native libraries:

1. **Texture2DDecoderNative** - For decoding various Unity texture formats
2. **AssetStudioFBXNative** - For exporting 3D models to FBX format using Autodesk's FBX SDK

These native libraries are wrapped by managed C# code that provides a convenient interface for the rest of the application to use. The integration follows a consistent pattern of C# wrapper classes invoking native functions through P/Invoke.

```mermaid
graph TD
    subgraph "AssetStudio C# Application"
        AssetStudioGUI["AssetStudioGUI"]
        AssetStudioUtility["AssetStudioUtility"]
        Wrappers["C# Wrappers"]
    end

    subgraph "Native Libraries"
        FBXNative["AssetStudioFBXNative.dll"]
        TextureNative["Texture2DDecoderNative.dll"]
    end

    subgraph "External Dependencies"
        FBXSDK["Autodesk FBX SDK"]
    end

    AssetStudioGUI --> AssetStudioUtility
    AssetStudioUtility --> Wrappers
    Wrappers --> FBXNative
    Wrappers --> TextureNative
    FBXNative --> FBXSDK
```

Sources: [AssetStudio.sln:1-141](), [AssetStudioGUI/AssetStudioGUI.csproj:1-84](), [AssetStudioUtility/AssetStudioUtility.csproj:1-25]()

## Architecture

The native integration follows a layered architecture:

```mermaid
graph TB
    subgraph "Application Layer"
        UI["AssetStudioGUI"]
        Utility["AssetStudioUtility"]
    end
    
    subgraph "Wrapper Layer"
        FBXWrapper["AssetStudioFBXWrapper"]
        TextureWrapper["Texture2DDecoderWrapper"]
        PInvokeUtil["AssetStudio.PInvoke"]
    end
    
    subgraph "Native Layer (C++)"
        FBXNative["AssetStudioFBXNative.dll"]
        TextureNative["Texture2DDecoderNative.dll"]
    end
    
    UI --> Utility
    Utility --> FBXWrapper
    Utility --> TextureWrapper
    FBXWrapper --> PInvokeUtil
    TextureWrapper --> PInvokeUtil
    PInvokeUtil --> FBXNative
    PInvokeUtil --> TextureNative
```

Sources: [AssetStudio.sln:1-141](), [AssetStudioUtility/AssetStudioUtility.csproj:12-22]()

### Native Library Loading

The native libraries are compiled for both x86 and x64 architectures, and the appropriate version is loaded at runtime based on the process architecture. This is handled by the build process which copies the correct DLLs to architecture-specific folders.

```mermaid
graph TD
    subgraph "Build Process"
        BuildTarget["CopyExtraFiles Target"]
        PublishTarget["PublishExtraFiles Target"]
    end
    
    subgraph "Output Directories"
        X86Folder["x86 Folder"]
        X64Folder["x64 Folder"]
    end
    
    subgraph "Native DLLs"
        FBX_X86["AssetStudioFBXNative.dll (32-bit)"]
        FBX_X64["AssetStudioFBXNative.dll (64-bit)"]
        Texture_X86["Texture2DDecoderNative.dll (32-bit)"]
        Texture_X64["Texture2DDecoderNative.dll (64-bit)"]
    end
    
    BuildTarget --> X86Folder
    BuildTarget --> X64Folder
    PublishTarget --> X86Folder
    PublishTarget --> X64Folder
    
    FBX_X86 --> X86Folder
    FBX_X64 --> X64Folder
    Texture_X86 --> X86Folder
    Texture_X64 --> X64Folder
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:71-83]()

## FBX Export System

The FBX export system enables AssetStudio to convert Unity 3D models to the industry-standard FBX format using Autodesk's FBX SDK.

### Components and Flow

```mermaid
graph TB
    subgraph "C# Code"
        FbxExporter["FbxExporterContext (C#)"]
        PInvoke["P/Invoke Methods"]
    end
    
    subgraph "Native Code"
        Api["api.cpp/h"]
        FbxContext["AsFbxContext"]
        AnimContext["AsFbxAnimContext"]
        MorphContext["AsFbxMorphContext"]
        SkinContext["AsFbxSkinContext"]
    end
    
    subgraph "FBX SDK"
        FbxManager["FbxManager"]
        FbxScene["FbxScene"]
        FbxExporterSdk["FbxExporter"]
    end
    
    FbxExporter --> PInvoke
    PInvoke --> Api
    Api --> FbxContext
    FbxContext --> FbxManager
    FbxContext --> FbxScene
    FbxContext --> FbxExporterSdk
    Api --> AnimContext
    Api --> MorphContext
    Api --> SkinContext
```

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:1-643](), [AssetStudioFBXNative/api.cpp:1-1396](), [AssetStudioFBXNative/api.h:1-162]()

### Key FBX Native Functions

The FBX native library exposes a comprehensive set of functions to handle different aspects of the FBX export process:

| Function Category | Examples | Description |
|-------------------|----------|-------------|
| Context Management | `AsFbxCreateContext`, `AsFbxDisposeContext` | Creating and disposing the FBX context |
| Scene Setup | `AsFbxInitializeContext`, `AsFbxExportScene` | Setting up and exporting the scene |
| Frame Handling | `AsFbxExportSingleFrame`, `AsFbxSetJointsNode_CastToBone` | Creating and configuring frame nodes |
| Material & Texture | `AsFbxCreateMaterial`, `AsFbxCreateTexture` | Creating and configuring materials and textures |
| Mesh Processing | `AsFbxMeshCreateMesh`, `AsFbxMeshSetControlPoint` | Creating and configuring meshes |
| Animation | `AsFbxAnimAddRotationKey`, `AsFbxAnimAddTranslationKey` | Adding animation keys |
| Morphing | `AsFbxMorphAddBlendShapeChannel` | Handling morph targets |

Sources: [AssetStudioFBXNative/api.h:22-161](), [AssetStudioFBXWrapper/FbxExporterContext.PInvoke.cs:10-323]()

### FBX Export Process

```mermaid
sequenceDiagram
    participant UI as AssetStudioGUI
    participant ExporterContext as FbxExporterContext
    participant Native as AssetStudioFBXNative
    participant SDK as FBX SDK
    
    UI->>ExporterContext: Initialize
    ExporterContext->>Native: AsFbxCreateContext
    ExporterContext->>Native: AsFbxInitializeContext
    Native->>SDK: FbxManager::Create
    Native->>SDK: FbxScene::Create
    
    UI->>ExporterContext: ExportFrame
    ExporterContext->>Native: AsFbxExportSingleFrame
    
    UI->>ExporterContext: ExportMesh
    ExporterContext->>Native: AsFbxMeshCreateMesh
    ExporterContext->>Native: AsFbxMeshInitControlPoints
    ExporterContext->>Native: AsFbxMeshSetControlPoint
    
    UI->>ExporterContext: ExportAnimations
    ExporterContext->>Native: AsFbxAnimCreateContext
    ExporterContext->>Native: AsFbxAnimAddRotationKey
    
    UI->>ExporterContext: ExportScene
    ExporterContext->>Native: AsFbxExportScene
    Native->>SDK: FbxExporter::Export
    
    UI->>ExporterContext: Dispose
    ExporterContext->>Native: AsFbxDisposeContext
```

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:10-643](), [AssetStudioFBXNative/api.cpp:74-157](), [AssetStudioFBXNative/api.cpp:183-607]()

## Texture Decoding System

The texture decoding system allows AssetStudio to convert various Unity texture formats to standard formats that can be used by other applications.

### Supported Texture Formats

The Texture2DDecoderNative library supports a wide range of texture compression formats used by Unity:

| Format Family | Description |
|---------------|-------------|
| ASTC | Advanced Scalable Texture Compression |
| ATC | AMD Compressed Texture |
| BCn (DXT) | Block Compression formats (BC1-BC7) |
| Crunch | Unity's variation of texture compression |
| ETC | Ericsson Texture Compression |
| PVRTC | PowerVR Texture Compression |
| Unity Crunch | Unity-specific crunch format |

Sources: [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:21-41]()

### Texture Decoding Process

```mermaid
graph TD
    subgraph "AssetStudio C# Code"
        TextureConverter["Texture Converter"]
        WrapperAPI["Texture2DDecoderWrapper"]
    end
    
    subgraph "Native Decoder Library"
        DecoderDLL["Texture2DDecoderNative.dll"]
        subgraph "Format-Specific Decoders"
            ASTC["ASTC Decoder"]
            ATC["ATC Decoder"]
            BCN["BCn Decoder"]
            ETC["ETC Decoder"]
            PVRTC["PVRTC Decoder"]
            Crunch["Crunch Decoder"]
        end
    end
    
    TextureConverter --> WrapperAPI
    WrapperAPI --> DecoderDLL
    DecoderDLL --> ASTC
    DecoderDLL --> ATC
    DecoderDLL --> BCN
    DecoderDLL --> ETC
    DecoderDLL --> PVRTC
    DecoderDLL --> Crunch
```

Sources: [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:21-41](), [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:44-51]()

## Integration in Build Process

AssetStudio uses custom MSBuild targets to copy the native libraries to the correct locations during build and publish operations:

```mermaid
graph LR
    subgraph "Build Process"
        Build["AfterBuild Target"]
        Publish["AfterPublish Target"]
    end
    
    subgraph "Native Libraries"
        FBX32["AssetStudioFBXNative.dll (32-bit)"]
        FBX64["AssetStudioFBXNative.dll (64-bit)"]
        Texture32["Texture2DDecoderNative.dll (32-bit)"]
        Texture64["Texture2DDecoderNative.dll (64-bit)"]
    end
    
    subgraph "Target Directories"
        X86["$(TargetDir)x86"]
        X64["$(TargetDir)x64"]
        PubX86["$(PublishDir)x86"]
        PubX64["$(PublishDir)x64"]
    end
    
    Build --> X86
    Build --> X64
    Publish --> PubX86
    Publish --> PubX64
    
    FBX32 --> X86
    FBX64 --> X64
    Texture32 --> X86
    Texture64 --> X64
    
    X86 --> PubX86
    X64 --> PubX64
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:71-83]()

## Platform Support

The native integration in AssetStudio is primarily designed for Windows due to its use of Windows-specific DLLs. The solution includes:

1. **Platform-specific compilation** - Both native libraries are compiled for x86 and x64 architectures
2. **Architecture detection** - The appropriate DLL is loaded based on the process architecture
3. **External dependencies** - The FBX export system requires the Autodesk FBX SDK to be installed

Sources: [AssetStudioFBXNative/AssetStudioFBXNative.vcxproj:97-169](), [Texture2DDecoderNative/Texture2DDecoderNative.vcxproj:111-199]()

## Usage in Higher-Level Systems

The native integration components are used by higher-level systems in AssetStudio:

1. The **Asset Conversion System** (see [Asset Conversion System](#5)) uses the texture decoder for converting Unity textures to standard formats.
2. The **Export System** (see [Export System](#6)) uses the FBX exporter for converting 3D models to FBX format.

The native libraries provide critical performance optimizations for these operations that would be difficult or impossible to achieve with pure C# code.

Sources: [AssetStudioFBXWrapper/FbxExporterContext.cs:1-643](), [AssetStudioUtility/AssetStudioUtility.csproj:17-21]()

---

# Page: External Libraries and Dependencies

# External Libraries and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio.PInvoke/AssetStudio.PInvoke.csproj](AssetStudio.PInvoke/AssetStudio.PInvoke.csproj)
- [AssetStudio/AssetStudio.csproj](AssetStudio/AssetStudio.csproj)
- [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj](AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj)
- [AssetStudioGUI/AssetStudioGUI.csproj](AssetStudioGUI/AssetStudioGUI.csproj)
- [AssetStudioGUI/Libraries/OpenTK.WinForms.dll](AssetStudioGUI/Libraries/OpenTK.WinForms.dll)
- [AssetStudioUtility/AssetStudioUtility.csproj](AssetStudioUtility/AssetStudioUtility.csproj)
- [AssetStudioUtility/Unity.CecilTools/CecilUtils.cs](AssetStudioUtility/Unity.CecilTools/CecilUtils.cs)
- [AssetStudioUtility/Unity.CecilTools/ElementType.cs](AssetStudioUtility/Unity.CecilTools/ElementType.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/MethodDefinitionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/MethodDefinitionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/ResolutionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/ResolutionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/TypeDefinitionExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/TypeDefinitionExtensions.cs)
- [AssetStudioUtility/Unity.CecilTools/Extensions/TypeReferenceExtensions.cs](AssetStudioUtility/Unity.CecilTools/Extensions/TypeReferenceExtensions.cs)
- [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj](Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj)

</details>



## Purpose and Scope

This document details the external libraries and dependencies used by AssetStudio, explaining their roles in the application and how they're integrated into the project architecture. Understanding these dependencies is essential for developers who want to extend, maintain, or troubleshoot AssetStudio.

For information about native integration methods, see [Native Integration](#8.1).

## Multi-Framework Support

AssetStudio targets multiple .NET frameworks to ensure broad compatibility:

- .NET Framework 4.7.2 (net472)
- .NET Standard 2.0 (netstandard2.0)
- .NET 5.0 (net5.0)
- .NET 6.0 (net6.0)

Different dependencies are used depending on the target framework to maintain compatibility.

## Native Libraries

Native libraries provide critical functionality for asset processing, 3D model export, and media playback.

### FMOD Audio Library

- **Purpose**: Audio playback and processing for Unity audio assets
- **Files**: x86/fmod.dll and x64/fmod.dll
- **Integration**: Loaded dynamically based on the process architecture
- **Used by**: Asset preview system for audio playback

### FBX SDK

- **Purpose**: Enables export of 3D models to the industry-standard FBX format
- **Files**: x86/AssetStudioFBXNative.dll and x64/AssetStudioFBXNative.dll
- **Integration**: Accessed through the AssetStudioFBXWrapper managed project
- **Used by**: Export system for model conversion

### Texture2DDecoder

- **Purpose**: Decodes various texture formats used in Unity games
- **Files**: x86/Texture2DDecoderNative.dll and x64/Texture2DDecoderNative.dll
- **Integration**: Accessed through the Texture2DDecoderWrapper managed project
- **Used by**: Asset extraction system for texture conversion

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:45-52](), [AssetStudioGUI/AssetStudioGUI.csproj:72-75]()

## Managed Dependencies

### Compression Libraries

- **K4os.Compression.LZ4**
  - **Purpose**: LZ4 compression/decompression for handling compressed Unity asset bundles
  - **Versions**:
    - 1.2.16 for .NET 5.0, .NET 6.0, and .NET Standard 2.0
    - 1.1.11 for .NET Framework 4.7.2
  - **Used by**: Asset loading system to decompress bundle files

### Graphics and Rendering

- **OpenTK**
  - **Purpose**: OpenGL wrapper for 3D rendering of models and scenes
  - **Versions**:
    - 4.6.7 for .NET 5.0 and .NET 6.0 (with OpenTK.WinForms)
    - 3.1.0 with OpenTK.GLControl for .NET Framework 4.7.2
  - **Used by**: Preview system for model visualization

- **SixLabors.ImageSharp.Drawing**
  - **Purpose**: Cross-platform 2D graphics processing for image manipulation
  - **Version**: 1.0.0-beta13
  - **Used by**: Asset conversion system for texture processing

### Data Processing

- **Newtonsoft.Json**
  - **Purpose**: JSON serialization and deserialization
  - **Version**: 13.0.1
  - **Used by**: GUI system for settings and configuration management

### .NET Assembly Analysis

- **Mono.Cecil**
  - **Purpose**: .NET assembly inspection and manipulation
  - **Version**: 0.11.3
  - **Used by**: Unity.CecilTools namespace for processing script assets and type information

Sources: [AssetStudio/AssetStudio.csproj:12-20](), [AssetStudioGUI/AssetStudioGUI.csproj:55-68](), [AssetStudioUtility/AssetStudioUtility.csproj:12-15]()

## Dependency Architecture

The dependency structure follows a layered approach:

```mermaid
graph TD
    subgraph "Application Layer"
        GUI["AssetStudioGUI"]
    end
    
    subgraph "Processing Layer"
        Utility["AssetStudioUtility"]
    end
    
    subgraph "Core Layer"
        Core["AssetStudio"]
    end
    
    subgraph "Native Integration Layer"
        FBXW["AssetStudioFBXWrapper"]
        T2DW["Texture2DDecoderWrapper"]
        PI["AssetStudio.PInvoke"]
    end
    
    GUI --> Utility
    GUI --> Core
    Utility --> Core
    Utility --> FBXW
    Utility --> T2DW
    FBXW --> PI
    T2DW --> PI
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:15-18](), [AssetStudioUtility/AssetStudioUtility.csproj:17-22]()

## Project Dependency Flow

This diagram shows how external libraries are integrated into the AssetStudio project structure:

```mermaid
graph TD
    ASG["AssetStudioGUI"]
    ASU["AssetStudioUtility"]
    AS["AssetStudio"]
    ASFBXW["AssetStudioFBXWrapper"]
    T2DW["Texture2DDecoderWrapper"]
    ASPI["AssetStudio.PInvoke"]
    
    ASG --> ASU
    ASG --> AS
    ASU --> ASFBXW
    ASU --> AS
    ASU --> T2DW
    ASU --> ASPI
    ASFBXW --> ASPI
    ASFBXW --> AS
    T2DW --> ASPI
    
    subgraph "External Libraries"
        NatFBX["AssetStudioFBXNative.dll"]
        NatT2D["Texture2DDecoderNative.dll"]
        NatFMOD["FMOD.dll"]
        
        LZ4["K4os.Compression.LZ4"]
        JSON["Newtonsoft.Json"]
        CECIL["Mono.Cecil"]
        IMSHARP["SixLabors.ImageSharp"]
        OTK["OpenTK"]
    end
    
    ASFBXW -.-> NatFBX
    T2DW -.-> NatT2D
    ASG -.-> NatFMOD
    
    AS -.-> LZ4
    ASG -.-> JSON
    ASG -.-> OTK
    ASU -.-> CECIL
    ASU -.-> IMSHARP
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:15-18](), [AssetStudioUtility/AssetStudioUtility.csproj:17-22](), [AssetStudio/AssetStudio.csproj:12-20]()

## Framework-Specific Dependencies

AssetStudio uses different dependencies based on the target framework:

```mermaid
graph TD
    subgraph "Target Frameworks"
        NET472[".NET Framework 4.7.2"]
        NET5[".NET 5.0"]
        NET6[".NET 6.0"]
        NETSTD[".NET Standard 2.0"]
    end
    
    subgraph ".NET Framework 4.7.2 Specific"
        SYSMEM["System.Memory 4.5.4"]
        IOC["System.IO.Compression 4.0.0"]
        LZ4_472["K4os.Compression.LZ4 1.1.11"]
        OTK_472["OpenTK 3.1.0"]
        OTKGL["OpenTK.GLControl 3.1.0"]
    end
    
    subgraph "Modern .NET Specific"
        LZ4_NEW["K4os.Compression.LZ4 1.2.16"]
        OTK_NEW["OpenTK 4.6.7"]
        OTKWF["OpenTK.WinForms"]
    end
    
    subgraph "Common Dependencies"
        NJSON["Newtonsoft.Json 13.0.1"]
        MCecil["Mono.Cecil 0.11.3"]
        SILIMG["SixLabors.ImageSharp.Drawing 1.0.0-beta13"]
    end
    
    NET472 --> SYSMEM
    NET472 --> IOC
    NET472 --> LZ4_472
    NET472 --> OTK_472
    NET472 --> OTKGL
    
    NET5 --> LZ4_NEW
    NET5 --> OTK_NEW
    NET5 --> OTKWF
    
    NET6 --> LZ4_NEW
    NET6 --> OTK_NEW
    NET6 --> OTKWF
    
    NETSTD --> LZ4_NEW
    
    NET472 --> NJSON
    NET5 --> NJSON
    NET6 --> NJSON
    NETSTD --> NJSON
    
    NET472 --> MCecil
    NET5 --> MCecil
    NET6 --> MCecil
    NETSTD --> MCecil
    
    NET472 --> SILIMG
    NET5 --> SILIMG
    NET6 --> SILIMG
    NETSTD --> SILIMG
```

Sources: [AssetStudio/AssetStudio.csproj:12-20](), [AssetStudioGUI/AssetStudioGUI.csproj:55-68]()

## Native Library Integration

The project uses a wrapper pattern to access native libraries:

```mermaid
graph TD
    subgraph "Managed Code"
        ASFBXW["AssetStudioFBXWrapper"]
        T2DW["Texture2DDecoderWrapper"]
        ASPI["AssetStudio.PInvoke"]
    end
    
    subgraph "Native Libraries"
        NatFBX_x86["AssetStudioFBXNative.dll (x86)"]
        NatFBX_x64["AssetStudioFBXNative.dll (x64)"]
        NatT2D_x86["Texture2DDecoderNative.dll (x86)"]
        NatT2D_x64["Texture2DDecoderNative.dll (x64)"]
        NatFMOD_x86["FMOD.dll (x86)"]
        NatFMOD_x64["FMOD.dll (x64)"]
    end
    
    ASFBXW --> ASPI
    T2DW --> ASPI
    
    ASPI -.-> |"P/Invoke x86"| NatFBX_x86
    ASPI -.-> |"P/Invoke x64"| NatFBX_x64
    ASPI -.-> |"P/Invoke x86"| NatT2D_x86
    ASPI -.-> |"P/Invoke x64"| NatT2D_x64
    ASPI -.-> |"P/Invoke x86"| NatFMOD_x86
    ASPI -.-> |"P/Invoke x64"| NatFMOD_x64
```

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:72-83](), [Texture2DDecoderWrapper/Texture2DDecoderWrapper.csproj:3-11](), [AssetStudioFBXWrapper/AssetStudioFBXWrapper.csproj:3-11]()

## Unity.CecilTools

AssetStudio includes a set of utilities based on Mono.Cecil for processing Unity script assets:

- **ResolutionExtensions**: Safe resolution methods for type references
- **MethodDefinitionExtensions**: Helper methods for working with method definitions
- **TypeDefinitionExtensions**: Helper methods for type hierarchy analysis
- **TypeReferenceExtensions**: Utilities for type reference inspection
- **CecilUtils**: General Mono.Cecil utility functions

These tools help with parsing and analyzing .NET assemblies embedded in Unity assets.

Sources: [AssetStudioUtility/Unity.CecilTools/CecilUtils.cs:14-64](), [AssetStudioUtility/Unity.CecilTools/Extensions/ResolutionExtensions.cs:10-35]()

## Dependency Management

AssetStudio uses several methods to manage dependencies:

1. **Project References**: For internal project dependencies
2. **NuGet Package References**: For managed dependencies
3. **ContentWithTargetPath**: For including native libraries
4. **Post-Build Events**: For copying native libraries to output directories during build
5. **Publish Events**: For including dependencies in published builds

This approach ensures that all necessary dependencies are correctly included and available at runtime for all supported platforms and architectures.

Sources: [AssetStudioGUI/AssetStudioGUI.csproj:45-52](), [AssetStudioGUI/AssetStudioGUI.csproj:72-83]()