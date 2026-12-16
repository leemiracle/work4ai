<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 2 GUI Application · fetched 2026-11-16 -->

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

