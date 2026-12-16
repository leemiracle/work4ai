<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 6 Resources and Assets · fetched 2026-11-16 -->

# Resources and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassInformerRes.qrc](ClassInformerRes.qrc)
- [res/banner.png](res/banner.png)
- [res/icon.png](res/icon.png)

</details>



This page documents all static resources and assets used by the IDA ClassInformer Plugin, including images, audio files, stylesheets, and other media assets. These resources are embedded into the plugin using Qt's resource system to ensure they are always available at runtime.

For information about visual assets specifically, see [Visual Assets](#6.1). For audio and media files, see [Audio and Media](#6.2).

## Purpose and Organization

The plugin uses Qt's resource system to embed all static assets directly into the compiled binary. This eliminates external file dependencies and ensures consistent availability across different IDA Pro installations. All resources are defined in the Qt resource collection file and compiled into the plugin.

## Qt Resource System Integration

The plugin uses Qt's `.qrc` (Qt Resource Collection) system to manage embedded assets. All resources are compiled into the binary and accessed via the `:/` resource prefix at runtime.

```mermaid
graph TD
    QRC["ClassInformerRes.qrc"] --> |"compiled by"| RCC["Qt Resource Compiler"]
    RCC --> |"generates"| QRCPP["qrc_ClassInformerRes.cpp"]
    QRCPP --> |"linked into"| PLUGIN["IDA_ClassInformer.dll"]
    
    subgraph "Runtime Access"
        PLUGIN --> |"QPixmap(':/res/icon.png')"| ICON["Icon Loading"]
        PLUGIN --> |"QFile(':/res/style.qss')"| CSS["Stylesheet Loading"]
        PLUGIN --> |"QMediaPlayer(':/res/completed.ogg')"| AUDIO["Audio Playback"]
    end
    
    subgraph "Resource Categories"
        VISUAL["Visual Assets"] --> ICON
        STYLES["Stylesheets"] --> CSS
        MEDIA["Audio/Media"] --> AUDIO
    end
```

**Sources:** [ClassInformerRes.qrc:1-13]()

## Resource Inventory

The following table lists all resources embedded in the plugin:

| Resource Path | Type | Purpose | Size Category |
|---------------|------|---------|---------------|
| `res/banner.png` | PNG Image | Main dialog banner/header | Large |
| `res/icon.png` | PNG Image | Plugin icon | Small |
| `res/checkbox-checked.png` | PNG Image | Custom checkbox UI element | Small |
| `res/cpp_rtti_text.png` | PNG Image | RTTI-related text graphic | Medium |
| `res/completed.ogg` | OGG Audio | Completion notification sound | Medium |
| `res/drax-building_up_and_down.xm` | XM Module | Special edition background music | Large |
| `res/style.qss` | QSS Stylesheet | Main application styling | Small |
| `res/progress-style.qss` | QSS Stylesheet | Progress bar styling | Small |
| `res/view-style.qss` | QSS Stylesheet | Results view styling | Small |

**Sources:** [ClassInformerRes.qrc:3-11]()

## Resource Access Patterns

The plugin accesses embedded resources using Qt's resource system with the `:/` prefix. This diagram shows the typical access patterns used throughout the codebase:

```mermaid
flowchart LR
    subgraph "UI Components"
        MAINDIALOG["MainDialog"] --> |"loads banner"| BANNER[":/res/banner.png"]
        MAINDIALOG --> |"applies styling"| MAINSTYLE[":/res/style.qss"]
        PROGRESS["Progress Components"] --> |"applies styling"| PROGSTYLE[":/res/progress-style.qss"]
        CHOOSER["Results Chooser"] --> |"applies styling"| VIEWSTYLE[":/res/view-style.qss"]
        CHECKBOX["Custom Checkbox"] --> |"checked state"| CHECKIMG[":/res/checkbox-checked.png"]
    end
    
    subgraph "Audio System"
        COMPLETION["Process Completion"] --> |"plays sound"| COMPLETEAUDIO[":/res/completed.ogg"]
        SPECIAL["Special Edition"] --> |"plays music"| MUSIC[":/res/drax-building_up_and_down.xm"]
    end
    
    subgraph "Plugin System"
        PLUGINMGR["Plugin Manager"] --> |"plugin icon"| ICON[":/res/icon.png"]
        RTTIDISPLAY["RTTI Display"] --> |"text graphic"| RTTITEXT[":/res/cpp_rtti_text.png"]
    end
```

**Sources:** [ClassInformerRes.qrc:1-13]()

## File System Organization

Resources are organized in the `res/` directory within the project structure:

```
IDA_ClassInformer_PlugIn/
├── ClassInformerRes.qrc          # Resource collection definition
└── res/                          # Resource directory
    ├── banner.png                 # Main banner image
    ├── icon.png                   # Plugin icon  
    ├── checkbox-checked.png       # UI element
    ├── cpp_rtti_text.png         # RTTI text graphic
    ├── completed.ogg             # Audio notification
    ├── drax-building_up_and_down.xm  # Music file
    ├── style.qss                 # Main stylesheet
    ├── progress-style.qss        # Progress styling
    └── view-style.qss            # View styling
```

## Build Integration

The resource system integrates with the Visual Studio build process through Qt's build tools:

```mermaid
graph TD
    subgraph "Build Process"
        QRC["ClassInformerRes.qrc"] --> |"Qt RCC"| QRCOBJ["qrc_ClassInformerRes.cpp"]
        QRCOBJ --> |"MSVC"| OBJ["Object File"]
        OBJ --> |"Linker"| DLL["IDA_ClassInformer.dll"]
    end
    
    subgraph "Resource Files"
        IMAGES["*.png files"] --> |"embedded in"| QRC
        AUDIO["*.ogg, *.xm files"] --> |"embedded in"| QRC  
        STYLES["*.qss files"] --> |"embedded in"| QRC
    end
    
    subgraph "Runtime"
        DLL --> |"QResource::registerResource()"| RUNTIME["Resource Access"]
        RUNTIME --> |":/res/..."| ASSETS["Asset Loading"]
    end
```

**Sources:** [ClassInformerRes.qrc:1-13]()

## Resource Categories Overview

### Visual Assets
- **Banner Image**: Main dialog header graphic providing visual branding
- **Icon**: Plugin identification in IDA Pro's interface
- **UI Elements**: Custom checkbox states and RTTI-specific graphics
- **Text Graphics**: Specialized text rendering for RTTI information display

### Stylesheets  
- **Main Style**: Primary application appearance and theming
- **Progress Style**: Progress bar and loading indicator customization
- **View Style**: Results table and chooser window styling

### Audio and Media
- **Notification Sounds**: Process completion audio feedback
- **Background Music**: Special edition enhanced user experience
- **Module Music**: XM tracker format for retro audio experience

**Sources:** [ClassInformerRes.qrc:1-13]()

---

