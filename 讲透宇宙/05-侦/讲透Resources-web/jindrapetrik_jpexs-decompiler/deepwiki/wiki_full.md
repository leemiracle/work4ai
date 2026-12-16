# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [libsrc/ffdec_lib/README.md](libsrc/ffdec_lib/README.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/FrameExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/FrameExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/MorphShapeExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/MorphShapeExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/SpriteExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/SpriteExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/MorphShapeExportSettings.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/MorphShapeExportSettings.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



This document provides a high-level overview of the JPEXS Free Flash Decompiler (FFDec) system architecture and its core components. FFDec is an open-source tool for decompiling, editing, and converting Adobe Flash SWF files, supporting both ActionScript decompilation and comprehensive asset manipulation through its core library (`ffdec_lib`), GUI application (`Main`), and command-line interface (`CommandLineArgumentParser`).

For detailed information about specific subsystems and child pages, see:
- [Features and Capabilities](#1.1) — Detailed overview of decompilation, ActionScript editing, asset extraction, and export formats.
- [Version History](#1.2) — Change log, version history, and update-check infrastructure (`ApplicationInfo`, `NewVersionDialog`).
- [Command Line Interface](#1.3) — Headless usage, `CommandLineArgumentParser`, batch export workflows, and launcher scripts (`ffdec.sh`/`ffdec.bat`).
- Core SWF processing: [SWF File Processing](#2.1)
- ActionScript decompilation: [ActionScript Decompilation](#4) 
- User interface components: [User Interface](#3)
- Asset export/import workflows: [Asset Processing, Export and Import](#5)

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:165-350](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-50]()

## System Architecture

FFDec is organized into several distinct architectural layers that work together to provide comprehensive Flash file manipulation capabilities, separating the core library (`ffdec_lib`) from graphical and headless entry points.

```mermaid
graph TB
    subgraph "Entry Points"
        Main["com.jpexs.decompiler.flash.gui.Main"]
        CLI["com.jpexs.decompiler.flash.console.CommandLineArgumentParser"]
    end
    
    subgraph "User Interface Layer"
        MainFrame["com.jpexs.decompiler.flash.gui.MainPanel"]
        MainPanel["com.jpexs.decompiler.flash.gui.MainPanel"]
    end
    
    subgraph "Core Data Model"
        SWF["com.jpexs.decompiler.flash.SWF"]
        SWFInputStream["com.jpexs.decompiler.flash.SWFInputStream"]
        SWFOutputStream["com.jpexs.decompiler.flash.SWFOutputStream"]
        Configuration["com.jpexs.decompiler.flash.configuration.Configuration"]
    end
    
    subgraph "Content Processing"
        ABCPanel["com.jpexs.decompiler.flash.gui.abc.ABCPanel"]
        ActionPanel["com.jpexs.decompiler.flash.gui.action.ActionPanel"]
        PreviewPanel["com.jpexs.decompiler.flash.gui.PreviewPanel"]
        ImagePanel["com.jpexs.decompiler.flash.gui.ImagePanel"]
    end
    
    Main --> MainFrame
    CLI --> SWF
    MainFrame --> MainPanel
    MainPanel --> SWF
    MainPanel --> ABCPanel
    MainPanel --> ActionPanel
    MainPanel --> PreviewPanel
    MainPanel --> ImagePanel
    SWF --> SWFInputStream
    SWF --> SWFOutputStream
    MainPanel --> Configuration
```

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:165-220](), [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-120](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-50](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:17-60]()

## Core Components and Their Responsibilities

### Application Entry Points

The system provides two primary entry points for interactive and headless usage scenarios:

| Component | Class | Purpose |
|-----------|-------|---------|
| GUI Application | `com.jpexs.decompiler.flash.gui.Main` | Interactive decompiler with full Swing UI |
| Command Line | `com.jpexs.decompiler.flash.console.CommandLineArgumentParser` | Headless batch processing and automation |

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:165-200](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:17-50]()

### Central Control System

```mermaid
graph TB
    MainPanel["com.jpexs.decompiler.flash.gui.MainPanel"]
    
    subgraph "Content Viewers"
        TagTree["com.jpexs.decompiler.flash.gui.tagtree.TagTree"]
        PreviewPanel["com.jpexs.decompiler.flash.gui.PreviewPanel"]
        ABCPanel["com.jpexs.decompiler.flash.gui.abc.ABCPanel"]
        ActionPanel["com.jpexs.decompiler.flash.gui.action.ActionPanel"]
    end
    
    subgraph "Data Management"
        OpenableList["com.jpexs.decompiler.flash.treeitems.OpenableList"]
        TreeItem["com.jpexs.decompiler.flash.treeitems.TreeItem"]
    end
    
    MainPanel --> TagTree
    MainPanel --> PreviewPanel
    MainPanel --> ABCPanel
    MainPanel --> ActionPanel
    MainPanel --> OpenableList
    MainPanel --> TreeItem
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:110-150](), [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:60-80]()

### SWF Data Processing Pipeline

The core SWF processing follows a structured pipeline for reading, parsing, and manipulating Flash files via `SWFInputStream` and strongly typed tag classes:

```mermaid
graph LR
    FileInput["SWF File Input"]
    SWFInputStream["com.jpexs.decompiler.flash.SWFInputStream"]
    SWF["com.jpexs.decompiler.flash.SWF"]
    Tags["Tag Collection"]
    
    subgraph "Tag Types"
        ABCContainerTag["com.jpexs.decompiler.flash.tags.ABCContainerTag"]
        DoActionTag["com.jpexs.decompiler.flash.tags.DoActionTag"]
        CharacterTag["com.jpexs.decompiler.flash.tags.base.CharacterTag"]
        PlaceObjectTag["com.jpexs.decompiler.flash.tags.PlaceObjectTag"]
    end
    
    FileInput --> SWFInputStream
    SWFInputStream --> SWF
    SWF --> Tags
    Tags --> ABCContainerTag
    Tags --> DoActionTag
    Tags --> CharacterTag
    Tags --> PlaceObjectTag
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:100-140](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java:1-50]()

## Configuration and Settings Architecture

FFDec manages application preferences and environment options through a centralized configuration manager backed by storage providers:

```mermaid
graph TB
    subgraph "Configuration Storage"
        LegacyStorage["com.jpexs.decompiler.flash.configuration.LegacyConfigurationStorage"]
        TomlStorage["com.jpexs.decompiler.flash.configuration.TomlConfigurationStorage"]
    end
    
    Configuration["com.jpexs.decompiler.flash.configuration.Configuration"]
    ConfigurationItem["com.jpexs.decompiler.flash.configuration.ConfigurationItem"]
    
    Configuration --> LegacyStorage
    Configuration --> TomlStorage
    Configuration --> ConfigurationItem
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-90](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:1-50]()

## Summary of Child Topics

- **Features and Capabilities**: Covers full SWF decompilation, ActionScript editing, asset extraction, and multi-format exporters. For details, see [Features and Capabilities](#1.1).
- **Version History**: Tracks historical changes, bug fixes, release notes, and update check routines (`ApplicationInfo`, `NewVersionDialog`). For details, see [Version History](#1.2).
- **Command Line Interface**: Details headless execution parameters, help documentation, batch scripts (`ffdec.sh`/`ffdec.bat`), and automation pipelines. For details, see [Command Line Interface](#1.3).

Sources: [CHANGELOG.md:1-50](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-50]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [libsrc/ffdec_lib/README.md](libsrc/ffdec_lib/README.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/FrameExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/FrameExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/MorphShapeExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/MorphShapeExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/SpriteExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/SpriteExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/MorphShapeExportSettings.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/MorphShapeExportSettings.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



This document provides a comprehensive overview of the decompilation, editing, and export capabilities of JPEXS Free Flash Decompiler (FFDec). It covers the core functionality for working with SWF files, ActionScript code, and Flash assets.

For information about the overall system architecture, see [Core Architecture](#2). For details on the user interface components, see [User Interface](#3).

## Core Decompilation Pipeline

FFDec provides a sophisticated decompilation system that can process SWF files and convert bytecode back to readable ActionScript source code. The system supports both legacy ActionScript 1/2 and modern ActionScript 3 formats.

### SWF File Processing

The decompilation process begins with SWF file parsing through the `SWFInputStream` system, which handles various compression formats including uncompressed, ZLIB, and LZMA compression (`com.jpexs.decompiler.flash.SWF` via `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]().

```mermaid
graph LR
    SWFFile["SWF File"] --> SWFInputStream["SWFInputStream"]
    SWFInputStream --> SWF["SWF Object Model"]
    SWF --> TagList["Tag List"]
    TagList --> ABCContainerTag["ABCContainerTag"]
    TagList --> DoActionTag["DoActionTag"] 
    TagList --> CharacterTag["CharacterTag"]
    ABCContainerTag --> ABC["ABC Bytecode"]
    DoActionTag --> ActionList["ActionList"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-803](), [src/com/jpexs/decompiler/flash/gui/Main.java:1-400]()

### ActionScript Decompilation Engine

The core decompilation is handled by a graph-based system (`com.jpexs.decompiler.flash.abc.avm2` and `com.jpexs.decompiler.flash.action`) that converts bytecode to an intermediate representation (`GraphTargetItem`) before generating final source code.

```mermaid
graph TB
    subgraph "AS3 Pipeline"
        ABC --> AVM2Code["AVM2Code"]
        AVM2Code --> AVM2Graph["AVM2Graph"]
        AVM2Graph --> GraphTargetItem["GraphTargetItem IR"]
        GraphTargetItem --> AVM2SourceGenerator["AVM2SourceGenerator"]
        AVM2SourceGenerator --> AS3Source["ActionScript 3 Source"]
    end
    
    subgraph "AS1/2 Pipeline"
        ActionList --> ActionGraph["ActionGraph"]
        ActionGraph --> GraphTargetItem2["GraphTargetItem IR"]
        GraphTargetItem2 --> ActionSourceGenerator["ActionSourceGenerator"]
        ActionSourceGenerator --> AS12Source["ActionScript 1/2 Source"]
    end
    
    subgraph "Deobfuscation"
        GraphTargetItem --> Deobfuscation["Deobfuscation Engine"]
        GraphTargetItem2 --> Deobfuscation
        Deobfuscation --> CleanedIR["Cleaned IR"]
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-500](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:400-800]()

## Asset Processing Capabilities

FFDec provides comprehensive asset extraction, editing, and replacement capabilities for all types of Flash content via exporters (`com.jpexs.decompiler.flash.exporters`) and tag structures.

### Supported Asset Types

| Asset Type | Tag Classes | Export Formats | Editing Support |
|------------|-------------|----------------|-----------------|
| Images | `DefineBitsJPEG2Tag`, `DefineBitsJPEG3Tag`, `DefineBitsLossless2Tag` | PNG, JPEG, BMP, GIF | ✓ |
| Sounds | `DefineSoundTag`, `SoundStreamHeadTypeTag` | MP3, WAV, FLV | ✓ |
| Fonts | `FontTag`, `DefineFont3Tag`, `DefineFont4Tag` | TTF, WOFF, CFF | ✓ |
| Shapes | `ShapeTag`, `DefineShape4Tag` | SVG, PNG | ✓ |
| MorphShapes | `MorphShapeTag`, `DefineMorphShape2Tag` | SVG, PNG | ✓ |
| Text | `TextTag`, `DefineEditTextTag` | Plain text, formatted | ✓ |
| Movies | `DefineVideoStreamTag` | FLV, AVI | Limited |
| Binary Data | `DefineBinaryDataTag` | Raw binary | ✓ |

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:50-100](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:60-120]()

### Asset Processing Architecture

```mermaid
graph TB
    subgraph "Export Pipeline"
        CharacterTag --> ImageExporter["ImageExporter"]
        CharacterTag --> SoundExporter["SoundExporter"] 
        CharacterTag --> FontExporter["FontExporter"]
        CharacterTag --> ShapeExporter["ShapeExporter"]
        
        ImageExporter --> ImageFormats["PNG/JPEG/BMP/GIF"]
        SoundExporter --> SoundFormats["MP3/WAV/FLV"]
        FontExporter --> FontFormats["TTF/WOFF/CFF"]
        ShapeExporter --> ShapeFormats["SVG/PNG"]
    end
    
    subgraph "Import Pipeline"
        ExternalAssets["External Files"] --> ImageImporter["ImageImporter"]
        ExternalAssets --> SoundImporter["SoundImporter"]
        ExternalAssets --> FontImporter["FontImporter"]
        ExternalAssets --> ShapeImporter["ShapeImporter"]
        
        ImageImporter --> UpdatedTags["Updated Tags"]
        SoundImporter --> UpdatedTags
        FontImporter --> UpdatedTags
        ShapeImporter --> UpdatedTags
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:100-200](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:120-200]()

## Script Editing and Compilation

The system provides both high-level ActionScript editing and low-level P-code manipulation capabilities.

### ActionScript 3 Editing

ActionScript 3 editing is handled through the `ABCPanel` and `DecompiledEditorPane` components (`com.jpexs.decompiler.flash.gui.abc`), which provide syntax highlighting, error detection, and compilation back to bytecode via `ActionScript3Parser`.

```mermaid
graph LR
    subgraph "AS3 Editing Flow"
        DecompiledEditorPane["DecompiledEditorPane"] --> ActionScript3Parser["ActionScript3Parser"]
        ActionScript3Parser --> AVM2ParseResult["Parse Result"]
        AVM2ParseResult --> ABC_New["Updated ABC"]
        ABC_New --> SWF_Updated["Modified SWF"]
    end
    
    subgraph "Compilation Options"
        FFDecAs3ScriptReplacer["FFDecAs3ScriptReplacer"]
        MxmlcAs3ScriptReplacer["MxmlcAs3ScriptReplacer"]
        ActionScript3Parser --> FFDecAs3ScriptReplacer
        ActionScript3Parser --> MxmlcAs3ScriptReplacer
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:398-450](), [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java:1-100]()

### ActionScript 1/2 Editing

Legacy ActionScript editing supports both high-level source editing and direct P-code manipulation through the `ActionPanel` (`com.jpexs.decompiler.flash.gui.action`).

```mermaid
graph TB
    ActionPanel["ActionPanel"] --> SourceEditor["AS1/2 Source Editor"]
    ActionPanel --> PCodeEditor["P-code Editor"]
    
    SourceEditor --> ActionScript2Parser["ActionScript2Parser"]
    PCodeEditor --> ASMParser["ASMParser"]
    
    ActionScript2Parser --> ActionList_New["Updated ActionList"]
    ASMParser --> ActionList_New
    
    ActionList_New --> Tag_Updated["Modified Tag"]
```

Sources: [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:1-100](), [src/com/jpexs/decompiler/flash/gui/MainPanel.java:400-450]()

## Export System Architecture

FFDec supports a wide range of export formats through a modular export system that can handle individual assets or complete project exports (`com.jpexs.decompiler.flash.exporters`).

### Export Formats and Modes

```mermaid
graph TB
    subgraph "Project Export"
        SWF --> FLAExporter["FLA Exporter"]
        SWF --> XFLExporter["XFLConverter"]
        SWF --> SwfXmlExporter["SwfXmlExporter"]
        
        FLAExporter --> FLAFile["FLA File"]
        XFLExporter --> XFLProject["XFL Project"]
        SwfXmlExporter --> XMLFile["XML File"]
    end
    
    subgraph "Development Export"
        SWF --> SwfFlashDevelopExporter["SwfFlashDevelopExporter"]
        SWF --> SwfIntelliJIdeaExporter["SwfIntelliJIdeaExporter"]
        SWF --> SwfVsCodeExporter["SwfVsCodeExporter"]
        
        SwfFlashDevelopExporter --> FDProject["FlashDevelop Project"]
        SwfIntelliJIdeaExporter --> IdeaProject["IntelliJ Project"]
        SwfVsCodeExporter --> VSProject["VS Code Project"]
    end
    
    subgraph "Asset Export"
        SWF --> FrameExporter["FrameExporter"]
        SWF --> PreviewExporter["PreviewExporter"]
        
        FrameExporter --> FrameSequence["PNG/GIF Sequence"]
        PreviewExporter --> PreviewImages["Preview Images"]
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:50-150](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:40-100]()

### Command Line Export Interface

The system provides a comprehensive command-line interface (`CommandLineArgumentParser`) for batch processing and automation.

```mermaid
graph LR
    CommandLineArgumentParser["CommandLineArgumentParser"] --> ExportCommand["-export"]
    CommandLineArgumentParser --> ImportCommand["-import"]
    CommandLineArgumentParser --> CompressCommand["-compress"]
    CommandLineArgumentParser --> DecompressCommand["-decompress"]
    
    ExportCommand --> ItemTypes["script,image,sound,shape,font,frame,sprite,button,text,binaryData,all,fla,xfl"]
    ImportCommand --> ImportTypes["script,image,sound,shape,font,text,binaryData"]
    
    ExportCommand --> OutputDirectory["Output Directory"]
    ImportCommand --> InputDirectory["Input Directory"]
```

Sources: [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-400](), [src/com/jpexs/decompiler/flash/console/help.txt:1-200]()

## Advanced Features

### Deobfuscation System

FFDec includes sophisticated deobfuscation capabilities for both ActionScript versions, designed to improve readability of obfuscated code.

```mermaid
graph TB
    subgraph "AS3 Deobfuscation"
        ABC --> AbcMultiNameCollisionFixer["AbcMultiNameCollisionFixer"]
        AbcMultiNameCollisionFixer --> DeobfuscationLevel["DeobfuscationLevel"]
        DeobfuscationLevel --> CleanedABC["Cleaned ABC"]
    end
    
    subgraph "AS1/2 Deobfuscation"
        ActionList --> IdentifiersDeobfuscation["IdentifiersDeobfuscation"]
        IdentifiersDeobfuscation --> UninitializedClassFieldsDetector["UninitializedClassFieldsDetector"]
        UninitializedClassFieldsDetector --> CleanedActions["Cleaned ActionList"]
    end
    
    subgraph "Configuration"
        Configuration --> AutoDeobfuscate["autoDeobfuscate"]
        Configuration --> DeobfuscationTimeout["decompilationTimeoutFile"]
        AutoDeobfuscate --> DeobfuscationLevel
        AutoDeobfuscate --> IdentifiersDeobfuscation
    end
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:580-650](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:80-150]()

### Flash Player Integration and Debugging

The system includes debugging capabilities and Flash Player integration for runtime analysis (`com.jpexs.decompiler.flash.gui.ImagePanel` and `com.jpexs.decompiler.flash.gui.Main`).

```mermaid
graph TB
    subgraph "Debug System"
        DebuggerHandler["DebuggerHandler"] --> Debugger["Flash Debugger"]
        Debugger --> VariableInspection["Variable Inspection"]
        Debugger --> BreakpointManagement["Breakpoint Management"]
        Debugger --> StepExecution["Step Execution"]
    end
    
    subgraph "Player Integration"
        ImagePanel["ImagePanel"] --> MediaDisplay["MediaDisplay"]
        MediaDisplay --> FlashPlayer["Internal Flash Player"]
        MediaDisplay --> ExternalPlayer["External Flash Player"]
    end
    
    subgraph "Memory Analysis"
        SearchInMemory["SearchInMemory"] --> SwfInMemory["SwfInMemory"]
        SwfInMemory --> ProcessMemory["Process Memory"]
        ProcessMemory --> LoadedSWFs["Loaded SWF Files"]
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:190-300](), [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:150-250]()

### Configuration and Customization

FFDec provides extensive configuration options stored via `TomlConfigurationStorage` or legacy binary storage (`Configuration`).

```mermaid
graph LR
    subgraph "Configuration Storage"
        Configuration["Configuration"] --> TomlConfigurationStorage["TomlConfigurationStorage"]
        Configuration --> LegacyConfigurationStorage["LegacyConfigurationStorage"]
    end
    
    subgraph "Configuration Categories"
        TomlConfigurationStorage --> ExportConfig["Export Settings"]
        TomlConfigurationStorage --> ScriptConfig["Script Settings"]
        TomlConfigurationStorage --> UIConfig["UI Settings"]
        TomlConfigurationStorage --> DecompilationConfig["Decompilation Settings"]
        TomlConfigurationStorage --> DisplayConfig["Display Settings"]
    end
    
    subgraph "SWF-Specific Config"
        SwfSpecificCustomConfiguration["SwfSpecificCustomConfiguration"] --> CustomConfigurationKeys["CustomConfigurationKeys"]
        CustomConfigurationKeys --> LibraryConfig["Library Selection (AIR/Flash)"]
        CustomConfigurationKeys --> DecompilerConfig["Decompiler Options"]
    end
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:50-200](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:1-100]()

## Format Support and Compatibility

### SWF Version Support

FFDec supports all SWF versions from Flash 1 through the latest versions, including specialized formats.

| Format | File Extensions | Compression | Version Range |
|--------|----------------|-------------|---------------|
| Standard SWF | `.swf` | None, ZLIB, LZMA | 1-64 |
| ScaleForm GFX | `.gfx` | None, ZLIB | All versions |
| Harman Encrypted | `.swf` | ZLIB, LZMA + Encryption | 10+ |
| Generator Templates | `.swt` | None | 3-5 |
| Future Splash | `.spl` | None | 1 |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:640-660](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:320-380]()

### Asset Format Compatibility

```mermaid
graph TB
    subgraph "Import Formats"
        ImageImport["Images: PNG, JPEG, BMP, GIF, WebP, SVG"]
        SoundImport["Sounds: MP3, WAV, OGG"]
        FontImport["Fonts: TTF, OTF, WOFF"]
        ShapeImport["Shapes: SVG"]
        MovieImport["Movies: FLV, AVI, MP4"]
    end
    
    subgraph "Export Formats"
        ImageExport["Images: PNG, JPEG, BMP, GIF, WebP, SVG, PDF"]
        SoundExport["Sounds: MP3, WAV, FLV, OGG"]
        FontExport["Fonts: TTF, WOFF, CFF, EOT"]
        ShapeExport["Shapes: SVG, PNG, PDF"]
        MovieExport["Movies: FLV, AVI, GIF"]
    end
    
    subgraph "Special Formats"
        SolFiles["Flash Cookies: SOL files"]
        AmfData["AMF0/AMF3 Data"]
        PackedData["Packed Binary Data"]
    end
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:60-120](), [CHANGELOG.md:20-60]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [lib/minimal-json-0.9.5.jar](lib/minimal-json-0.9.5.jar)
- [lib/minimal-json.license.txt](lib/minimal-json.license.txt)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/ApplicationInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/ApplicationInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/Version.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/Version.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/NewVersionDialog.java](src/com/jpexs/decompiler/flash/gui/NewVersionDialog.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



This document covers the comprehensive version history, change tracking, and the runtime version/update-check infrastructure of JPEXS Free Flash Decompiler (FFDec). It details how changes are logged across releases and how the application manages version metadata (`ApplicationInfo`) and update notifications (`NewVersionDialog`).

For information about current application features and capabilities, see [Features and Capabilities](#1.1). For details about core system architecture, see [Core Architecture](#2).

## Overview and Changelog Management

The project follows a semantic versioning scheme (`Major.Minor.Patch`) and maintains an active changelog in `CHANGELOG.md`. Releases are categorized into sections including features, bug fixes, and performance improvements, with references to specific issue numbers and pull requests.

```mermaid
graph LR
    subgraph "Changelog Entry Structure"
        Version["Version Number<br/>## [26.4.0] - 2026-10-19"]
        Added["### Features<br/>New Capabilities"]
        Fixed["### Bug Fixes<br/>Issue Corrections"]
        Perf["### Performance Improvements<br/>Optimizations"]
    end
    
    subgraph "Reference Tracking"
        IssueRefs["Issue References<br/>[#2755], [#2760]"]
        PRRefs["Pull Request References<br/>[PR266], [PR288]"]
    end
    
    Version --> Added
    Version --> Fixed
    Version --> Perf
    Added --> IssueRefs
    Fixed --> IssueRefs
    Perf --> PRRefs
```

**Changelog Management Structure**

Sources: [CHANGELOG.md:1-90]()

## Version and Update-Check Infrastructure

The application embeds runtime version tracking and an update verification subsystem. This involves core metadata definitions and GUI dialog management to notify users of newer releases.

```mermaid
graph TB
    subgraph "Code Entity Space"
        AI["com.jpexs.decompiler.flash.ApplicationInfo"]
        Ver["com.jpexs.decompiler.flash.Version"]
        Main["com.jpexs.decompiler.flash.gui.Main"]
        Dlg["com.jpexs.decompiler.flash.gui.NewVersionDialog"]
        Menu["com.jpexs.decompiler.flash.gui.MainFrameMenu"]
    end
    
    subgraph "Execution Flow"
        Check["Check for Updates Trigger"]
        Query["HTTP Query to Repository"]
        Compare["Version.compare()"]
        Show["NewVersionDialog.setVisible(true)"]
    end
    
    AI --> Ver
    Main --> Menu
    Menu --> Check
    Check --> Query
    Query --> Compare
    Compare -->|Newer Available| Show
    Dlg --> Main
```

**Version/Update-Check Infrastructure Data Flow**

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:27-40](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:40-44]()

### Key Classes in Version Management
- `ApplicationInfo`: Stores static compile-time and runtime application constants, such as the current version string.
- `Version`: Implements parsing and comparison logic for semantic version tokens.
- `NewVersionDialog`: A Swing dialog class responsible for rendering update availability prompts, download links, and release notes.
- `Main`: Orchestrates startup tasks, configuration loading, and background update checks.

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:27-160]()

## Version History Milestones

Recent development spans major iterations implementing enhanced vector editing, advanced AVM1/AVM2 deobfuscation, and expanded exporter formats.

```mermaid
timeline
    title "Version Evolution Milestones"
    
    section "Recent Releases"
        26.3.0 : GFX font strip fixes
               : AS3 import collision fixes
               : Substance skin plugin support
        26.4.0 : Multiple tags dialog
               : Sound waveform clickable preview
               : BioShock SWF profile support
               : PlaceObject tween support
```

**Major Version Milestones**

Sources: [CHANGELOG.md:4-137]()

## Configuration System Evolution

Configuration persistence has shifted from legacy binary formats to a human-readable TOML-backed storage mechanism managed by `Configuration`.

```mermaid
graph TB
    subgraph "Configuration Architecture"
        Cfg["Configuration<br/>(Static Settings Holder)"]
        LegacyStorage["LegacyConfigurationStorage<br/>(Binary Backend)"]
        TomlStorage["TomlConfigurationStorage<br/>(TOML Backend)"]
    end
    
    subgraph "Settings Categories"
        UI["UI Settings<br/>openMultipleFiles, useRibbonInterface"]
        Script["Script Settings<br/>decompile, autoDeobfuscate"]
        Decompilation["Decompilation Settings<br/>parallelSpeedUp"]
    end
    
    Cfg --> LegacyStorage
    Cfg --> TomlStorage
    TomlStorage --> UI
    TomlStorage --> Script
    TomlStorage --> Decompilation
```

**Configuration Storage Architecture**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [build.properties](build.properties)
- [build.xml](build.xml)
- [cicd_scripts/format_release_info.php](cicd_scripts/format_release_info.php)
- [cicd_scripts/update_changelog.php](cicd_scripts/update_changelog.php)
- [graphics/logo2.svg](graphics/logo2.svg)
- [libsrc/ffdec_cli/build.properties](libsrc/ffdec_cli/build.properties)
- [libsrc/ffdec_cli/build.xml](libsrc/ffdec_cli/build.xml)
- [libsrc/ffdec_cli/nbproject/project.xml](libsrc/ffdec_cli/nbproject/project.xml)
- [libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java](libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java)
- [libsrc/ffdec_lib/build.properties](libsrc/ffdec_lib/build.properties)
- [libsrc/ffdec_lib/build.xml](libsrc/ffdec_lib/build.xml)
- [libsrc/ffdec_lib/nbproject/ide-file-targets.xml](libsrc/ffdec_lib/nbproject/ide-file-targets.xml)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [nbproject/ide-file-targets.xml](nbproject/ide-file-targets.xml)
- [nbproject/ide-targets.xml](nbproject/ide-targets.xml)
- [resources/Icon.icns](resources/Icon.icns)
- [resources/ffdec](resources/ffdec)
- [resources/ffdec.bat](resources/ffdec.bat)
- [resources/ffdec.sh](resources/ffdec.sh)
- [resources/icon.ico](resources/icon.ico)
- [resources/icon.png](resources/icon.png)
- [resources/soleditor.bat](resources/soleditor.bat)
- [resources/soleditor.sh](resources/soleditor.sh)
- [resources/translator.sh](resources/translator.sh)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



## Overview and Scope
The Command Line Interface (CLI) provides headless capabilities for JPEXS Free Flash Decompiler (`FFDec`), enabling batch processing, script extraction, asset exporting, and SWF modification without launching the graphical user interface. The subsystem is driven by the `ffdec_cli` wrapper project, which delegates argument parsing to `CommandLineArgumentParser` and handles execution based on pre-defined operation modes specified in `help.txt`.

Sources: `libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java`, `src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java`, `src/com/jpexs/decompiler/flash/console/help.txt`

---

## Launcher Scripts and Execution Environment
Execution from a terminal or shell environment is managed via native launcher scripts (`ffdec.sh` for Unix-like systems and `ffdec.bat` for Windows). These scripts configure the Java runtime environment, locate the correct application classpath (including bundled libraries), and pass all command-line arguments to the `ffdec_cli` entry point.

```mermaid
graph TD
    A["UserTerminal"] -->|Calls| B["ffdec.sh / ffdec.bat"]
    B -->|Invokes JVM| C["CommandlineInterface.main"]
    C -->|Delegates to| D["CommandLineArgumentParser.parse"]
    
    subgraph "Execution Space"
    C
    D
    end

    Sources: resources/ffdec.sh, resources/ffdec.bat, libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java
```

Sources: `resources/ffdec.sh`, `resources/ffdec.bat`, `libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java`

---

## CLI Architecture and Argument Parsing
The `CommandlineInterface` class located in the `ffdec_cli` project serves as the main entry point (`main()`) for non-GUI operations. It inspects incoming arguments and passes them directly to `CommandLineArgumentParser`.

`CommandLineArgumentParser` processes flags, configuration overrides, mode selection (such as export, import, decompile, or pcode/disassemble), and target input files. It configures the global `Configuration` parameters programmatically when custom CLI settings are provided.

```mermaid
graph TD
    CLI["CommandlineInterface.main"] -->|Passes String[] args| PARSER["CommandLineArgumentParser.parse"]
    PARSER -->|Configures| CONFIG["Configuration"]
    PARSER -->|Executes Action| TASK["Export/Decompile/Import Worker"]
    
    subgraph "Parser Processing"
    PARSER
    CONFIG
    end

    Sources: libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java, src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java
```

Sources: `libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java`, `src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java`

---

## Commands and Help Reference
Usage instructions, available command categories, and syntax requirements are documented in `help.txt`. The help text outlines options for exporting specific asset types (e.g., `script`, `image`, `shape`, `sound`, `binaryData`, `fla`), importing replacements, handling obfuscation levels, and specifying custom SWF profiles (such as `bioshock` or `castlecrashers`).

| Command Category | Description | Common CLI Flags |
| :--- | :--- | :--- |
| **Export** | Extracts assets or scripts from a SWF | `-export`, `-format`, `-select` |
| **Import** | Replaces assets or scripts within a SWF | `-replace`, `-import` |
| **Decompile / Dump** | Dumps ActionScript source or P-code disassembly | `-decompile`, `-disassemble` |
| **Configuration** | Overrides runtime configurations | `-config`, `-set`, `-tagprofile` |

Sources: `src/com/jpexs/decompiler/flash/console/help.txt`, `src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java`

---

## Batch Export Workflows
Headless batch processing utilizes loops within shell scripts combined with `CommandLineArgumentParser` execution to process multiple SWF containers sequentially. By omitting GUI initialization, batch workflows achieve higher throughput when converting assets or extracting ActionScript across large directory structures.

```mermaid
graph TD
    START["Batch Script Loop"] -->|Invokes| CLIExec["java -jar ffdec.jar -export script dest_dir file.swf"]
    CLIExec -->|Loads SWF| SWFLoad["SWFInputStream / SWF"]
    SWFLoad -->|Exports Assets| Exporter["AS3ScriptExporter / ImageExporter"]
    Exporter -->|Writes Output| Disk["Target Directory"]
    Disk -->|Next File| START

    Sources: src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java
```

Sources: `src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java](src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java)
- [src/com/jpexs/decompiler/flash/gui/FolderListPanel.java](src/com/jpexs/decompiler/flash/gui/FolderListPanel.java)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java](src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PinButton.java](src/com/jpexs/decompiler/flash/gui/PinButton.java)
- [src/com/jpexs/decompiler/flash/gui/PinsPanel.java](src/com/jpexs/decompiler/flash/gui/PinsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TreeNodeType.java](src/com/jpexs/decompiler/flash/gui/TreeNodeType.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java)

</details>



This page provides an overview of the core `ffdec_lib` library architecture, which handles the SWF container model, binary stream parsing, tag hierarchies, timeline states, configuration systems, and shared helper utilities. 

For user interface details, see [User Interface](#3). For ActionScript decompilation specifics, see [ActionScript Decompilation](#4).

## 2.1. SWF File Processing

The core data model for SWF files centers around the `SWF` class (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()`), which coordinates binary streams, tag parsing, compression handling, and caching. Binary parsing and serialization are performed by `SWFInputStream` (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java]()`) and `SWFOutputStream` (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java]()`), supporting various compression formats including ZLIB, LZMA, and Harman encryption (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/harman/HarmanSwfEncrypt.java]()`).

**SWF Processing Pipeline**

```mermaid
graph TD
    SWFInputStream["SWFInputStream"] --> SWFParser["SWF Parser"]
    SWFParser --> SWFHeader["SWF Header"]
    SWFParser --> ReadOnlyTagList["ReadOnlyTagList"]
    ReadOnlyTagList --> SWF["SWF"]
    SWF --> Timeline["Timeline"]
    SWF --> SWFOutputStream["SWFOutputStream"]
```

For detailed information on bit-level I/O, header structures, compression codecs, and disk caching helpers, see [SWF File Processing](#2.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java]()

## 2.2. Tag System and Timeline

SWF files are structured as a sequential list of records known as tags. The base `Tag` class (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java:1-27]()`) defines common tag metadata and binary serialization interfaces. The timeline system (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java]()`) evaluates these tags across frames and depths using `Frame` and `DepthState` records.

**Tag and Timeline Structure**

```mermaid
graph TD
    SWF["SWF"] --> TagList["ReadOnlyTagList"]
    TagList --> Tag["Tag"]
    Tag --> CharacterTag["CharacterTag"]
    Tag --> ControlTag["ControlTag"]
    Tag --> ABCContainerTag["ABCContainerTag"]
    SWF --> Timeline["Timeline"]
    Timeline --> Frame["Frame"]
    Frame --> DepthState["DepthState"]
```

For detailed information on character/display tags (shapes, sprites, buttons, images), primitive types, bitmap filters, fonts, and the complete tag hierarchy, see [Tag System and Timeline](#2.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java:1-27](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()

## 2.3. Configuration and Settings

The configuration subsystem (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192]()`) manages application-wide preferences, compiler flags, export options, and limits using type-safe `ConfigurationItem<T>` instances. It supports multiple persistence backends, including modern TOML storage (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java]()`) and legacy storage (`LegacyConfigurationStorage`), alongside per-SWF custom settings (`SwfSpecificCustomConfiguration`).

**Configuration Architecture**

```mermaid
graph TD
    Configuration["Configuration"] --> ConfigurationItem["ConfigurationItem<T>"]
    ConfigurationItem --> TomlConfigurationStorage["TomlConfigurationStorage"]
    ConfigurationItem --> LegacyConfigurationStorage["LegacyConfigurationStorage"]
    Configuration --> SwfSpecificCustomConfiguration["SwfSpecificCustomConfiguration"]
```

For details on setting storage, preference dialog integration, and SWF-specific profiles, see [Configuration and Settings](#2.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java]()

## 2.4. Helpers and Bundled Libraries

The core library incorporates numerous shared utilities (such as `Helper`, `Path`, `ReflectionTools`, and `Cache`) and plugin hook mechanisms (`SWFDecompilerPlugin`). It also bundles several third-party libraries under `libsrc/` (e.g., `jsyntaxpane`, `gnujpdf`, LZMA decoders, TrueType font utilities, and GUI extensions).

**Helper and Library Ecosystem**

```mermaid
graph TD
    ffdec_lib["ffdec_lib Core"] --> Helper["Helper / ReflectionTools / Path / Cache"]
    ffdec_lib --> SWFDecompilerPlugin["SWFDecompilerPlugin"]
    ffdec_lib --> BundledLibs["Third-party libsrc<br/>(jsyntaxpane, gnujpdf, LZMA, ttf)"]
```

For details on shared helpers, plugin architectures, and bundled third-party projects, see [Helpers and Bundled Libraries](#2.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()

---

# Page: SWF File Processing

# SWF File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/Cache.java](libsrc/ffdec_lib/src/com/jpexs/helpers/Cache.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/FileHashMap.java](libsrc/ffdec_lib/src/com/jpexs/helpers/FileHashMap.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileHashMapTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileHashMapTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java](src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java)
- [src/com/jpexs/decompiler/flash/gui/FolderListPanel.java](src/com/jpexs/decompiler/flash/gui/FolderListPanel.java)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java](src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PinButton.java](src/com/jpexs/decompiler/flash/gui/PinButton.java)
- [src/com/jpexs/decompiler/flash/gui/PinsPanel.java](src/com/jpexs/decompiler/flash/gui/PinsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TreeNodeType.java](src/com/jpexs/decompiler/flash/gui/TreeNodeType.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java)

</details>



This document explains how the JPEXS Free Flash Decompiler (FFDec) core library reads, parses, modifies, and writes SWF files. The process revolves around bit-level input/output streams, compression detection, container initialization within the `SWF` class, timeline resolution, and caching helpers. For ActionScript decompilation details, see [ActionScript Decompilation](#4).

## 1. Overview of SWF Processing Flow

The SWF file processing pipeline ingests raw bytes, parses headers, detects and handles compression algorithms, deserializes sequential tags, indexes character definitions, and constructs internal timeline representations.

```mermaid
flowchart TD
    FileBytes["RawSWFBytes"] --> ReadHeader["SWFInputStream.readHeader"]
    ReadHeader --> CheckCompression["SWF.checkCompression"]
    CheckCompression -->|"CWS/ZWS/ABC"| Decompress["DecompressStream"]
    CheckCompression -->|"FWS/GFX"| ReadContent["ReadUncompressedContent"]
    Decompress --> ReadContent
    ReadContent --> ReadTags["Tag.readTagList"]
    ReadTags --> BuildTimeline["Timeline.buildTimeline"]
    ReadTags --> CharacterMapping["SWF.buildCharacterMaps"]
    BuildTimeline --> CompleteSwf["SWF Instance"]
    CharacterMapping --> CompleteSwf
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:234-450](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java]()

## 2. SWF Header and Bit-Level IO (`SWFInputStream` / `SWFOutputStream`)

SWF files utilize packed bit-level layouts for primitives (such as `RECT`, `MATRIX`, and variable-length integer fields). The bit-level streaming logic is handled by `SWFInputStream` and `SWFOutputStream`.

```mermaid
classDiagram
    class SWFInputStream {
        +String signature
        +int version
        +long fileLength
        +RECT displayRect
        +float frameRate
        +int frameCount
        +readUB(int numBits)
        +readSB(int numBits)
        +readFB(int numBits)
        +readRECT()
        +readMATRIX()
    }

    class SWFOutputStream {
        +writeUB(int numBits, int value)
        +writeSB(int numBits, int value)
        +writeRECT(RECT rect)
        +writeMATRIX(MATRIX matrix)
    }

    class SWFHeader {
        +String signature
        +int version
        +long fileLength
    }

    SWFInputStream --> SWFHeader : parses
    SWFOutputStream --> SWFHeader : serializes
```

The header encodes file signatures identifying container types and encryption states:
- `FWS`: Uncompressed Flash
- `CWS`: ZLib compressed Flash
- `ZWS`: LZMA compressed Flash
- `GFX`: Uncompressed ScaleForm GFx
- `CFX`: Compressed ScaleForm GFx
- `ABC`: Non-standard LZMA compressed Flash
- `fWS`, `cWS`, `zWS`: Harman encrypted variants

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:631-641](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java]()

## 3. SWF Compression Handling

FFDec detects compression during stream initialization and routes bytes through appropriate decompression wrappers.

```mermaid
classDiagram
    class SWFCompression {
        <<enumeration>>
        NONE
        ZLIB
        LZMA
        LZMA2
    }

    class SWF {
        +SWFCompression compression
        +byte[] decompress(InputStream, SWFCompression)
        +void compress(OutputStream, SWFCompression)
    }

    SWF --> SWFCompression : uses
```

When loading an SWF, `SWFInputStream` evaluates the 3-byte signature. If compressed (`CWS` or `ZWS`), it extracts the uncompressed length field (4 bytes following the signature) and passes the remaining payload through a ZLib or LZMA decoder (`SevenZip.Compression.LZMA.Decoder`).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:293](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java]()

## 4. Core Data Structures (`SWF`, `Tag`, `Timeline`)

The `SWF` class serves as the central domain model container for all parsed tags, character mappings, and timeline structures. 

```mermaid
classDiagram
    class SWF {
        +List~Tag~ tags
        +RECT displayRect
        +float frameRate
        +int frameCount
        +int version
        +SWFCompression compression
        +Timeline timeline
        +CharacterTag getCharacter(int characterId)
        +List~CharacterTag~ getCharacters()
        +Timeline getTimeline()
    }

    class Tag {
        +int id
        +boolean modified
        +SWF swf
        +String getTagName()
        +int getCharacterId()
        +byte[] serialize()
    }

    class Timeline {
        +Timelined timelined
        +List~Frame~ frames
        +Map characters
        +int getFrameCount()
        +Frame getFrame(int index)
    }

    SWF --> "0..*" Tag : contains
    SWF --> Timeline : manages
```

This bridge diagram maps the core architectural concepts of SWF parsing to their exact Java classes (`SWF`, `Tag`, `Timeline`), fields, and accessor methods within the `ffdec_lib` library.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:234-450](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java]()

## 5. SWF Loading, Tag Parsing & Character Mapping

The tag parsing sequence reads sequential tag headers and instantiates concrete tag subclasses.

```mermaid
sequenceDiagram
    participant User as Caller
    participant SWFInst as SWF
    participant Stream as SWFInputStream
    participant Factory as TagFactory
    
    User->>SWFInst: new SWF(InputStream, ProgressListener)
    SWFInst->>Stream: readHeader()
    Stream-->>SWFInst: header fields & version
    SWFInst->>Stream: readTagList()
    loop Until EndTag
        Stream->>Factory: readNextTag()
        Factory-->>Stream: Tag instance
        Stream->>SWFInst: add(Tag)
    end
    SWFInst->>SWFInst: buildCharacterMaps()
    SWFInst->>SWFInst: createTimeline()
    SWFInst-->>User: initialized SWF object
```

```mermaid
flowchart TD
    StartMap["Start Character Mapping"] --> IterateTags["Iterate Through swf.tags"]
    IterateTags --> CheckChar{"Is CharacterTag?"}
    CheckChar -->|"Yes"| ExtractID["Get characterId"]
    ExtractID --> PutMap["Store in characterMap"]
    CheckChar -->|"No"| Next["Advance Iterator"]
    PutMap --> Next
    Next --> MoreTags{"More Tags?"}
    MoreTags -->|"Yes"| IterateTags
    MoreTags -->|"No"| EndMap["Mapping Complete"]
```

This diagram illustrates the code-level flow in `SWF` where tags implementing character interfaces are indexed into internal lookup maps for O(1) resolution by `characterId`.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:348-390](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java]()

## 6. Timeline Building

The `Timeline` class models the sequence of display frames, depth states, and object states across the main movie or individual sprite symbols (`DefineSpriteTag`).

```mermaid
classDiagram
    class Timeline {
        +List~Frame~ frames
        +Map~Integer, Frame~ framesByLabel
        +int maxDepth
        +int getFrameCount()
        +Frame getFrame(int index)
    }

    class Frame {
        +int frameNumber
        +List~DepthState~ layers
        +List~Tag~ innerTags
        +DepthState getDepth(int depth)
    }

    class DepthState {
        +int depth
        +CharacterTag characterTag
        +MATRIX matrix
        +ColorTransform colorTransform
        +String instanceName
        +boolean visible
    }

    Timeline --> "1..*" Frame : contains
    Frame --> "0..*" DepthState : tracks
```

The timeline builder scans tags sequentially, tracking `PlaceObject`, `PlaceObject2`, `PlaceObject3`, `PlaceObject4`, and `RemoveObject` instructions to maintain depth hierarchies for every frame delimited by `ShowFrameTag`.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java]()

## 7. Caching and Helpers

To accelerate rendering and decompilation operations, FFDec utilizes helper caches (`Cache`, `AS2Cache`, `AS3Cache`) for parsed bytecode, shapes, and frame renders.

```mermaid
classDiagram
    class Cache {
        +put(Object key, Object value)
        +get(Object key)
        +remove(Object key)
        +clear()
    }

    class FileHashMap {
        +Map storage
        +flushToDisk()
    }

    Cache <|-- FileHashMap
```

Configuration settings such as `cacheOnDisk` determine whether caches reside in memory or use temporary disk storage via `FileHashMap`.

Sources: [libsrc/ffdec_lib/src/com/jpexs/helpers/Cache.java](), [libsrc/ffdec_lib/src/com/jpexs/helpers/FileHashMap.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java]()

## 8. SWF Saving Process

When modifying and saving an SWF file, modified tags are re-serialized, updated for length changes, and wrapped with header and compression parameters.

```mermaid
flowchart TD
    StartSave["Save SWF Request"] --> Serialize["Serialize All Tags (SWFOutputStream)"]
    Serialize --> RecalcLen["Recalculate Header Lengths"]
    RecalcLen --> Compress["Apply Selected SWFCompression"]
    Compress --> WriteFile["Write Signature, Version, Length, and Payload"]
    WriteFile --> EndSave["File Write Complete"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java]()

---

# Page: Tag System and Timeline

# Tag System and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/SVGExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/SVGExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineEditTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineEditTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineText2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineText2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FrameLabelTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FrameLabelTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject3Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject3Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject4Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject4Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObjectTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObjectTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/RemoveObject2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/RemoveObject2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/RemoveObjectTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/RemoveObjectTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DepthTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DepthTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DrawableTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DrawableTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/FontTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/FontTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ImageTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ImageTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/MorphShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/MorphShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/PlaceObjectTypeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/PlaceObjectTypeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/RemoveTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/RemoveTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/StaticTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/StaticTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/TextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/TextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/AS2Package.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/AS2Package.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/AS3Package.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/AS3Package.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Frame.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Frame.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/FrameScript.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/FrameScript.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TagScript.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TagScript.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/AS3ClassTreeItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/AS3ClassTreeItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/FolderItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/FolderItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/HeaderItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/HeaderItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/TreeItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/treeitems/TreeItem.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ClassesListTreeModel.java](src/com/jpexs/decompiler/flash/gui/abc/ClassesListTreeModel.java)

</details>



This page provides a high-level overview of the tag-based architecture and timeline management system in JPEXS Free Flash Decompiler (`ffdec_lib`). SWF files are structured as a sequential stream of binary tags that define assets, control flows, and display lists, while timelines coordinate the temporal playback and layer states of these tags across frames.

For low-level SWF parsing details, see [SWF File Processing](#2.1). For details on ActionScript decompilation, see [ActionScript Decompilation](#4).

---

## Core Timeline Architecture

The timeline system organizes SWF content temporally. The central coordinator is the `Timeline` class [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java:112-116](), which manages frames, depth layers, actions, and sound streams for either the main SWF document or nested sprites (`DefineSpriteTag`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java:62-92]().

### Timeline Structure and Depth States

```mermaid
graph TB
    Timeline["Timeline (com.jpexs.decompiler.flash.timeline.Timeline)"] --> SWF["SWF (com.jpexs.decompiler.flash.SWF)"]
    Timeline --> Timelined["Timelined (com.jpexs.decompiler.flash.timeline.Timelined)"]
    Timeline --> FrameList["List<Frame> frames"]
    
    Timelined --> SWFImpl["SWF"]
    Timelined --> DefineSpriteTag["DefineSpriteTag"]
    
    FrameList --> Frame["Frame (com.jpexs.decompiler.flash.timeline.Frame)"]
    Frame --> DepthStates["Map<Integer, DepthState> layers"]
    
    DepthStates --> DepthState["DepthState (com.jpexs.decompiler.flash.timeline.DepthState)"]
    DepthState --> CharRef["characterId / className"]
    DepthState --> Transform["MATRIX & ColorTransform"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java:112-162](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java:62-92]()

The timeline processes tags sequentially, mapping display object placements (`PlaceObjectTag`, `PlaceObject2Tag`, `PlaceObject3Tag`, `PlaceObject4Tag`) to specific integer depths within each `Frame`.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java:504-712]()

---

## Tag System Architecture

The tag system uses a polymorphic class hierarchy rooted in the abstract `Tag` class. Specific tags implement capability interfaces such as `CharacterTag`, `DrawableTag`, `BoundedTag`, and `ASMSourceContainer`.

### Tag Inheritance Hierarchy

```mermaid
graph TB
    Tag["Tag (com.jpexs.decompiler.flash.tags.Tag)"] --> CharacterTag["CharacterTag (interface)"]
    Tag --> DrawableTag["DrawableTag (com.jpexs.decompiler.flash.tags.base.DrawableTag)"]
    Tag --> PlaceObjectTypeTag["PlaceObjectTypeTag (com.jpexs.decompiler.flash.tags.base.PlaceObjectTypeTag)"]
    
    CharacterTag --> FontTag["FontTag (com.jpexs.decompiler.flash.tags.base.FontTag)"]
    CharacterTag --> ImageTag["ImageTag (com.jpexs.decompiler.flash.tags.base.ImageTag)"]
    CharacterTag --> ShapeTag["ShapeTag (com.jpexs.decompiler.flash.tags.base.ShapeTag)"]
    CharacterTag --> ButtonTag["ButtonTag (com.jpexs.decompiler.flash.tags.base.ButtonTag)"]
    CharacterTag --> DefineSpriteTag["DefineSpriteTag"]
    
    DrawableTag --> TextTag["TextTag (com.jpexs.decompiler.flash.tags.base.TextTag)"]
    DrawableTag --> StaticTextTag["StaticTextTag (com.jpexs.decompiler.flash.tags.base.StaticTextTag)"]
    DrawableTag --> DefineEditTextTag["DefineEditTextTag"]
    
    PlaceObjectTypeTag --> PlaceObject4Tag["PlaceObject4Tag"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java:68](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DrawableTag.java:1-50](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/PlaceObject4Tag.java:60-65]()

---

## Character and Display Tags

Display and character tags represent visual elements that can be placed on the stage, embedded as assets, or structured into container objects. These include vector shapes (`ShapeTag`), morph shapes (`MorphShapeTag`), sprites (`DefineSpriteTag`), interactive buttons (`ButtonTag`), bitmap images (`ImageTag`), and display list manipulation tags (`PlaceObject4Tag`).

For detailed documentation on vector geometry, morphing, sprites, buttons, media files, and display list tags, see the child page:
👉 **[Character and Display Tags](#2.2.1)**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ShapeTag.java:59-65](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/MorphShapeTag.java:58-70](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonTag.java:50-55]()

---

## Basic Types, Filters and Fonts

SWF primitive records form the building blocks of complex tags. These include geometric and color structures such as `RECT`, `MATRIX`, `RGBA`, `GRADIENT`, `LINESTYLE`, and `BUTTONRECORD`. Additionally, bitmap filters (`FILTER`) and font definitions (`FontTag` and `FontHelper`) handle typography and visual effects.

For detailed reference on primitive structures, bitmap filters, and the font tag family, see the child page:
👉 **[Basic Types, Filters and Fonts](#2.2.2)**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base.FontTag.java:63-68](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineEditTextTag.java:94-150]()

---

## Tag Classification and Frame Management

Tags are grouped into functional folders (such as `FOLDER_SHAPES`, `FOLDER_SPRITES`, `FOLDER_TEXTS`, and `FOLDER_IMAGES`) within the tag tree GUI model. Frames maintain active depth states, ensuring correct z-ordering and transform propagation across timeline playback.

Sources: [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java:259-345](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Frame.java]()

---

# Page: Character and Display Tags

# Character and Display Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLosslessTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLosslessTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShape2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShape2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSceneAndFrameLabelDataTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSceneAndFrameLabelDataTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoActionTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoActionTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoInitActionTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoInitActionTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ExportAssetsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ExportAssetsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssets2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssets2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssetsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssetsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SymbolClassTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SymbolClassTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ASMSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ASMSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonAction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonAction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/AbstractGfxImageTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/AbstractGfxImageTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalGradient.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalGradient.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineGradientMap.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineGradientMap.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineSubImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineSubImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/ExporterInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/ExporterInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/FontTextureInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/FontTextureInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/DottedIdentifier.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/DottedIdentifier.java)
- [src/com/jpexs/decompiler/flash/gui/PathResolvingDialog.java](src/com/jpexs/decompiler/flash/gui/PathResolvingDialog.java)
- [src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_cs.properties)

</details>



The purpose and scope of this section cover the detailed reference and technical implementation of **Character Tags** (reusable asset definitions such as shapes, morph shapes, sprites, buttons, bitmaps, video streams, and sounds), **Display/Timeline Tags** (display list manipulations via place and remove object tags), and **Scaleform (GFX) Extension Tags** within the `ffdec_lib` core architecture.

---

## 1. Character Tag Hierarchy and Asset Definitions

SWF files organize reusable assets as "characters," each identified by a unique 16-bit integer (`characterID`). In `ffdec_lib`, these asset definitions extend base classes like `CharacterTag`, `DrawableTag`, `ImageTag`, and `ButtonTag`.

### Button Tags
Buttons support state records (`BUTTONRECORD`) and conditional actions (`BUTTONCONDACTION` or action bytes). 
- `DefineButtonTag`: Defines basic button characters (`ID = 7`), reading shape records and simple action blocks [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java:55-121]().
- `DefineButton2Tag`: Extends button capabilities (`ID = 34`) to support menu tracking (`trackAsMenu`) and multi-state event action transitions (`BUTTONCONDACTION`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java:53-143]().

```mermaid
Title: "Character Tag Hierarchy"
graph TD
  Tag["Tag"] --> CharacterTag["CharacterTag"]
  CharacterTag --> ImageTag["ImageTag"]
  CharacterTag --> ButtonTag["ButtonTag"]
  CharacterTag --> DrawableTag["DrawableTag"]
  ImageTag --> DefineBitsJPEG3Tag["DefineBitsJPEG3Tag"]
  ImageTag --> DefineBitsJPEG4Tag["DefineBitsJPEG4Tag"]
  ImageTag --> DefineBitsLossless2Tag["DefineBitsLossless2Tag"]
  ButtonTag --> DefineButtonTag["DefineButtonTag"]
  ButtonTag --> DefineButton2Tag["DefineButton2Tag"]
  DrawableTag --> DefineVideoStreamTag["DefineVideoStreamTag"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java`*

### Video Streams
- `DefineVideoStreamTag`: Defines a video stream character (`ID = 60`) supporting codecs such as Sorenson H.263, Screen Video, On2 VP6, and AVC. It implements `DrawableTag`, `BoundedTag`, and `Timelined`, managing frame extraction through `SimpleMediaPlayer` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java:80-124]().

### Image Tags
Bitmap assets are handled via a hierarchy extending `ImageTag`:
- `DefineBitsJPEG3Tag`: Contains JPEG image data with a separate zlib-compressed alpha channel (`ID = 35`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java:52-122]().
- `DefineBitsJPEG4Tag`: Adds a deblocking filter parameter to JPEG images with alpha (`ID = 90`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java:52-122]().
- `DefineBitsLossless2Tag`: Stores 8-bit colormapped or 32-bit ARGB lossless compressed image data with opacity (`ID = 36`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java:52-141]().

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java`

---

## 2. Parsing Data Flow for Complex Tags

When SWF streams are parsed, `SWFInputStream` delegates record parsing to specific tag constructors and auxiliary structures like `BUTTONCONDACTION` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java:98-114]() and `CLIPACTIONRECORD` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java:223-235]().

```mermaid
Title: "Parsing Data Flow for Complex Tags"
graph TD
  SWFInputStream["SWFInputStream"] -->|reads tag header and ID| TagFactory["Tag Parser"]
  TagFactory -->|instantiates| DefineButton2Tag["DefineButton2Tag"]
  TagFactory -->|instantiates| DefineVideoStreamTag["DefineVideoStreamTag"]
  DefineButton2Tag -->|reads BUTTONRECORD list| BUTTONRECORD["BUTTONRECORD"]
  DefineButton2Tag -->|reads BUTTONCONDACTION list| BUTTONCONDACTION["BUTTONCONDACTION"]
  BUTTONCONDACTION -->|reads action bytes| ByteArrayRange["ByteArrayRange"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java`*

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java`

---

## 3. Scaleform (GFX) Extension Tags

Scaleform-specific extensions introduce external asset references, textures, and UI rendering hints for game development integration:
- `DefineExternalImage`: Links an external image file format (`ID = 1001`) with export names and target dimensions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java:43-85]().
- `DefineExternalImage2`: Extends external image definition (`ID = 1009`) with ID type specification and bitmap formatting options [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java:45-91]().

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java`

---

# Page: Basic Types, Filters and Fonts

# Basic Types, Filters and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/FontHelper.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/FontHelper.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonCxformTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonCxformTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonSoundTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonSoundTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontAlignZonesTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontAlignZonesTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfo2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfo2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfoTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfoTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontNameTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontNameTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineScalingGridTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineScalingGridTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FILLSTYLE.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FILLSTYLE.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FOCALGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FOCALGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHFOCALGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHFOCALGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGB.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGB.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGBA.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGBA.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BEVELFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BEVELFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BLURFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BLURFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/COLORMATRIXFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/COLORMATRIXFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/CONVOLUTIONFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/CONVOLUTIONFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/DROPSHADOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/DROPSHADOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GLOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GLOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/GradientUtil.java](libsrc/ffdec_lib/src/com/jpexs/helpers/GradientUtil.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ButtonRecordTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ButtonRecordTest.java)
- [src/com/jpexs/decompiler/flash/gui/FontEmbedDialog.java](src/com/jpexs/decompiler/flash/gui/FontEmbedDialog.java)
- [src/com/jpexs/decompiler/flash/gui/FontPanel.java](src/com/jpexs/decompiler/flash/gui/FontPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TextPanel.java](src/com/jpexs/decompiler/flash/gui/TextPanel.java)

</details>



This page documents the SWF primitive record types (`RECT`, `MATRIX`, `RGBA`, `GRADIENT`, `LINESTYLE`, `BUTTONRECORD`), the bitmap filter architecture (`FILTER`, `Filtering`), and the font tag family (`FontTag`, `DefineFontTag`, `DefineFont2Tag`, `DefineFont3Tag`, `DefineCompactedFont`) along with `FontHelper` utilities in `ffdec_lib`.

---

## 1. SWF Primitive Record Types

The `ffdec_lib` core parses and serializes low-level SWF binary records into dedicated Java type classes. These primitive records represent layout geometry, colors, gradients, lines, and interactive button definitions.

* **`RECT`**: Represents bounding boxes using twips (1/20th of a pixel), storing minimum and maximum X/Y integer coordinates.
* **`MATRIX`**: Represents 2D affine transformations (scale, rotate/skew, and translate) used by place objects and button records.
* **`RGBA` and `RGB`**: Color structures supporting 24-bit RGB and 32-bit RGBA color values with alpha transparency.
* **`GRADIENT` / `GRADRECORD`**: Define linear and radial gradients via arrays of color transition points (`RGBA`) and ratio offsets (`UI8`).
* **`LINESTYLE` / `LINESTYLE2`**: Describe line thickness, join/cap styles, scaling flags, and fill information for vector shapes.
* **`BUTTONRECORD`**: Encapsulates character placement, states (up, over, down, hit test), matrices, color transforms, filter lists, and blend modes for interactive buttons.

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java:1-351
```

---

## 2. Bitmap Filters and Filtering Architecture

Flash SWF files support visual effects applied to shapes and display objects via the `FILTER` structure and its subclasses.

### 2.1 Filter Class Hierarchy

The abstract base class `FILTER` defines the interface for all filter types, including an internal `enabled` flag used by the GUI editor [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:35-58](). Concrete subclasses include:
* `BLURFILTER`: Applies horizontal and vertical blur using configurable passes.
* `GLOWFILTER`: Adds a glowing effect around object edges.
* `DROPSHADOWFILTER`: Renders a shadow with offset, blur, and color properties.
* `BEVELFILTER`: Creates a raised or lowered edge effect.
* `GRADIENTGLOWFILTER` and `GRADIENTBEVELFILTER`: Glow and bevel effects utilizing multi-color gradients instead of flat colors [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java:35-115](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java:35-117]().
* `COLORMATRIXFILTER`: Transforms image colors using a 4x5 color matrix.
* `CONVOLUTIONFILTER`: Applies custom matrix convolutions for sharpening, embossing, or edge detection.

### 2.2 Pixel Manipulation and Rendering (`Filtering`)

The `Filtering` utility class provides Java-based image processing algorithms to simulate Flash filter rendering when exporting assets or previewing in the GUI:
* **Box Blur Implementation**: Uses two-pass horizontal and vertical box blur routines (`boxBlurHorizontal` and `boxBlurVertical`) bounded by pixel limits configuration [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java:153-182]().
* **Gradient Conversion**: Maps SWF 0–255 gradient ratios to Java `LinearGradientPaint` floating-point ratios via `convertRatiosToJavaGradient` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:103-139]().

```mermaid
graph TD
  FilterBase["FILTER"] --> Blur["BLURFILTER"]
  FilterBase --> Glow["GLOWFILTER"]
  FilterBase --> Shadow["DROPSHADOWFILTER"]
  FilterBase --> Bevel["BEVELFILTER"]
  FilterBase --> GradGlow["GRADIENTGLOWFILTER"]
  FilterBase --> GradBev["GRADIENTBEVELFILTER"]
  FilterBase --> ColorMat["COLORMATRIXFILTER"]
  FilterBase --> Conv["CONVOLUTIONFILTER"]
  Blur --> ImgProc["Filtering.boxBlurHorizontal / Filtering.boxBlurVertical"]
  Glow --> ImgProc
  Shadow --> ImgProc
  GradGlow --> ImgProc
  GradBev --> ImgProc
```

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:1-141, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java:40-205, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java:35-132, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java:35-135
```

---

## 3. Font Tags and Font Helper

Font embedding and vector glyph definitions are managed through the `FontTag` hierarchy and helper utilities.

### 3.1 Font Tag Family

* **`FontTag`**: Abstract base class representing font character definitions.
* **`DefineFontTag` (ID 10)**: Earliest font definition tag; stores unscaled shape records mapped via offset tables and relies on separate `DefineFontInfo` tags for character codes [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java:45-114]().
* **`DefineFont2Tag` (ID 48)**: Integrates font flags, name, layout metrics (ascent, descent, leading), glyph shapes, advance tables, bounds tables, and kerning records directly into a single tag [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java:49-110]().
* **`DefineFont3Tag` (ID 75)**: Extends `DefineFont2Tag` for SWF version 8+, utilizing finer coordinate precision [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java:49-107]().
* **`DefineCompactedFont` (ID 1005)**: Scaleform (GFX) extension tag defining compacted font structures and glyph info types [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java:52-125]().

### 3.2 FontHelper Utilities

`FontHelper` bridges Java AWT font rendering environments with SWF font data:
* **`getInstalledFonts()`**: Queries `GraphicsEnvironment` for available system fonts, filtering out logical Java font families [libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:56-108]().
* **Kerning and Metrics**: Calculates character advance values and extracts kerning pairs using `GlyphVector` and TTF parsing loaders [libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:148-187]().

### 3.3 GUI Integration

* **`FontPanel`**: Provides UI controls in the Swing interface for inspecting font attributes, embedding new characters, and editing font metrics [src/com/jpexs/decompiler/flash/gui/FontPanel.java:69-160]().
* **`TextPanel`**: Manages editing of dynamic/edit text tags (`DefineEditTextTag`) and text layout alignment [src/com/jpexs/decompiler/flash/gui/TextPanel.java:53-156]().

```mermaid
graph TD
  FontTagBase["FontTag"] --> DefFont["DefineFontTag"]
  FontTagBase --> DefFont2["DefineFont2Tag"]
  FontTagBase --> DefFont3["DefineFont3Tag"]
  FontTagBase --> DefComp["DefineCompactedFont"]
  DefFont2 --> Helper["FontHelper"]
  DefFont3 --> Helper
  DefComp --> Helper
  Helper --> SysFonts["FontHelper.getInstalledFonts"]
  Helper --> Kerning["FontHelper.getFontKerningPairs"]
  FontPanel["FontPanel"] --> FontTagBase
  TextPanel["TextPanel"] --> FontTagBase
```

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java:45-114, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java:49-110, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java:49-107, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java:52-125, libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:56-187, src/com/jpexs/decompiler/flash/gui/FontPanel.java:69-160, src/com/jpexs/decompiler/flash/gui/TextPanel.java:53-156
```

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [lib/antlr-runtime-4.11.1.jar](lib/antlr-runtime-4.11.1.jar)
- [lib/tomlj-1.1.1.jar](lib/tomlj-1.1.1.jar)
- [libsrc/ffdec_lib/lib/antlr-runtime-4.11.1.jar](libsrc/ffdec_lib/lib/antlr-runtime-4.11.1.jar)
- [libsrc/ffdec_lib/lib/tomlj-1.1.1.jar](libsrc/ffdec_lib/lib/tomlj-1.1.1.jar)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/ConfigurationStorage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/ConfigurationStorage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/LegacyConfigurationStorage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/LegacyConfigurationStorage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/SwfSpecificCustomConfiguration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/SwfSpecificCustomConfiguration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/AllowedObjectInputStream.java](libsrc/ffdec_lib/src/com/jpexs/helpers/AllowedObjectInputStream.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



This page details the configuration and settings system in JPEXS Free Flash Decompiler (`ffdec_lib`), describing how application preferences are declared, stored across TOML and legacy backends, accessed programmatically, modified via the GUI, and tailored per-SWF file or through the command line interface.

---

## 1. Configuration Architecture and Definition Layer

The configuration system relies on a centralized `Configuration` class that exposes type-safe settings wrapped in `ConfigurationItem<T>` instances [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-80](). Settings are decorated with annotations such as `@ConfigurationDefaultBoolean`, `@ConfigurationDefaultInt`, `@ConfigurationDefaultString`, and `@ConfigurationCategory` to define default values and UI grouping categories.

```mermaid
graph TB
    subgraph "com.jpexs.decompiler.flash.configuration"
        ConfigClass["Configuration<br/>(Configuration.java)"]
        ConfigItem["ConfigurationItem&lt;T&gt;<br/>(Type-safe wrapper)"]
        ConfigStorage["ConfigurationStorage<br/>(ConfigurationStorage.java)"]
        TomlStorage["TomlConfigurationStorage<br/>(TomlConfigurationStorage.java)"]
        LegacyStorage["LegacyConfigurationStorage<br/>(LegacyConfigurationStorage.java)"]
        
        ConfigClass --> ConfigItem
        ConfigClass --> ConfigStorage
        TomlStorage -- "implements" --> ConfigStorage
        LegacyStorage -- "implements" --> ConfigStorage
    end
    
    subgraph "Application Integration"
        MainPanel["MainPanel<br/>(MainPanel.java)"]
        CLIParser["CommandLineArgumentParser<br/>(CommandLineArgumentParser.java)"]
        SwfConfig["SwfSpecificCustomConfiguration<br/>(SwfSpecificCustomConfiguration.java)"]
        
        MainPanel --> ConfigClass
        CLIParser --> ConfigClass
        SwfConfig --> ConfigClass
    end
```

### Key Classes and Methods
- `Configuration`: Holds public static `ConfigurationItem` fields (e.g., `openMultipleFiles`, `decompile`, `parallelSpeedUp`, `autoDeobfuscate`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:70-100]().
- `ConfigurationItem<T>`: Encapsulates the getter `get()` and setter `set(T value)`, default values, and listener registration for configuration changes.

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:1-50]()

---

## 2. Storage Backends: TOML and Legacy Storage

Persistence is managed via `ConfigurationStorage` implementations [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:59-61](). The decompiler supports modern human-readable TOML storage (`TomlConfigurationStorage`) as well as backward-compatible legacy binary storage (`LegacyConfigurationStorage`).

```mermaid
graph LR
    subgraph "Code Entity Space"
        CS[ConfigurationStorage] -->|Reads/Writes| TCS[TomlConfigurationStorage]
        CS -->|Fallback/Migration| LCS[LegacyConfigurationStorage]
        CFG[Configuration] -->|Uses| CS
    end
    
    subgraph "Storage Files"
        TCS -->|config.toml| TOMLFile[(TOML File)]
        LCS -->|config.dat| LegacyFile[(Legacy Dat File)]
    end
```

### Storage Mechanisms
- `TomlConfigurationStorage`: Parses and serializes settings using the embedded `tomlj` library, organizing items into sections corresponding to their `@ConfigurationCategory` annotations [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:1-120]().
- **Migration**: On initialization, if a legacy configuration file exists while no TOML configuration is present, values are automatically read from the legacy format and persisted into `config.toml`.

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:59-65](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:1-150](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/LegacyConfigurationStorage.java:1-82]()

---

## 3. Configuration Access, Change Notifications, and GUI Integration

Application components query settings dynamically through `ConfigurationItem.get()` or register change listeners (`ConfigurationItemChangeListener`) to react immediately when settings are altered via preferences dialogs or the command line.

```mermaid
graph TB
    subgraph "Access and Notification Flow"
        UI["AdvancedSettingsDialog / MainPanel"] -->|Calls set()| CI["ConfigurationItem&lt;T&gt;"]
        CI -->|Notifies| LISTENER["ConfigurationItemChangeListener&lt;T&gt;"]
        CI -->|Persists via| STORE["TomlConfigurationStorage"]
        
        ENG["Decompilation Engine / Exporters"] -->|Calls get()| CI
    end
```

### Configuration Categories
The UI groups configuration properties into distinct tabs or panels based on their assigned category:
- `ui`: User interface choices (e.g., `useRibbonInterface`, `openMultipleFiles`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:73-76]()
- `script`: ActionScript parsing and deobfuscation preferences (`decompile`, `autoDeobfuscate`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:77-92]()
- `decompilation`: Performance tuning (`parallelSpeedUp`, `parallelSpeedUpThreadCount`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:81-88]()
- `export`: Output file handling (`overwriteExistingFiles`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:155-158]()
- `display`: Rendering and visualization options (`dumpView`, `useHexColorFormat`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:116-123]()

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:70-160](), [src/com/jpexs/decompiler/flash/gui/MainPanel.java:40-46]()

---

## 4. SWF-Specific Configuration Overrides

Certain SWF files require custom settings that differ from global preferences (e.g., runtime library choices or specific decompilation timeouts). The `SwfSpecificCustomConfiguration` and `CustomConfigurationKeys` classes manage these scoped overrides.

```mermaid
graph TB
    subgraph "SWF Override Scope"
        SWF["SWF Instance (SWF.java)"] -->|Queries| SWFCONFIG["SwfSpecificCustomConfiguration"]
        SWFCONFIG -->|Looks up key| KEYS["CustomConfigurationKeys"]
        SWFCONFIG -->|Falls back if missing| GLOBAL["Configuration (Global Defaults)"]
    end
```

### Key Implementation Details
- `SwfSpecificCustomConfiguration`: Binds custom metadata and options directly to an open `SWF` container instance [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/SwfSpecificCustomConfiguration.java:1-70]().
- `CustomConfigurationKeys`: Defines constants used for per-SWF configuration overrides such as runtime target libraries and compatibility flags [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java:1-41]().

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/SwfSpecificCustomConfiguration.java:1-70](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java:1-41](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:75-82]()

---

## 5. Command Line Configuration Interface

Headless execution via `ffdec_cli` allows overriding configuration parameters directly from the terminal using `CommandLineArgumentParser`.

```mermaid
graph LR
    subgraph "CLI Execution"
        ARGS[CommandLineArgumentParser] -->|"-config <key> <value>"| SET["Configuration.setItem()"]
        ARGS -->|"-configFile <file>"| LOAD["TomlConfigurationStorage.load()"]
        ARGS -->|"-storeConfigFile <file>"| SAVE["TomlConfigurationStorage.save()"]
    end
```

Supported console arguments allow batch workflows to load custom TOML configuration files, modify specific configuration properties on the fly, or export settings for portable environments [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:50-60]().

**Sources:** [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:50-70](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java:50-100]()

---

# Page: Helpers and Bundled Libraries

# Helpers and Bundled Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/gnujpdf.jar](lib/gnujpdf.jar)
- [lib/substance-fix.jar](lib/substance-fix.jar)
- [lib/ttf.jar](lib/ttf.jar)
- [libsrc/LZMA/src/SevenZip/Compression/LZ/BinTree.java](libsrc/LZMA/src/SevenZip/Compression/LZ/BinTree.java)
- [libsrc/LZMA/src/SevenZip/Compression/LZ/InWindow.java](libsrc/LZMA/src/SevenZip/Compression/LZ/InWindow.java)
- [libsrc/avi/nbproject/build-impl.xml](libsrc/avi/nbproject/build-impl.xml)
- [libsrc/ffdec_lib/lib/gnujpdf.jar](libsrc/ffdec_lib/lib/gnujpdf.jar)
- [libsrc/ffdec_lib/lib/ttf.jar](libsrc/ffdec_lib/lib/ttf.jar)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/AVM2InstructionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/AVM2InstructionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/FastAVM2List.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/FastAVM2List.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/FastAVM2ListIterator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/fastavm2/FastAVM2ListIterator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageTagBufferedImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageTagBufferedImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerAdapter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerAdapter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerListener.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerListener.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/Path.java](libsrc/ffdec_lib/src/com/jpexs/helpers/Path.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java](libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java)
- [libsrc/flamingo/src/org/pushingpixels/flamingo/api/common/AbstractFileViewPanel.java](libsrc/flamingo/src/org/pushingpixels/flamingo/api/common/AbstractFileViewPanel.java)
- [libsrc/gif/nbproject/build-impl.xml](libsrc/gif/nbproject/build-impl.xml)
- [libsrc/gnujpdf/nbproject/project.properties](libsrc/gnujpdf/nbproject/project.properties)
- [libsrc/gnujpdf/src/gnu/jpdf/MyRect.java](libsrc/gnujpdf/src/gnu/jpdf/MyRect.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFAnnot.java](libsrc/gnujpdf/src/gnu/jpdf/PDFAnnot.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFBorder.java](libsrc/gnujpdf/src/gnu/jpdf/PDFBorder.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFCatalog.java](libsrc/gnujpdf/src/gnu/jpdf/PDFCatalog.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFDocument.java](libsrc/gnujpdf/src/gnu/jpdf/PDFDocument.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFEmbeddedFont.java](libsrc/gnujpdf/src/gnu/jpdf/PDFEmbeddedFont.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFFont.java](libsrc/gnujpdf/src/gnu/jpdf/PDFFont.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java](libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java](libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFInfo.java](libsrc/gnujpdf/src/gnu/jpdf/PDFInfo.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFJob.java](libsrc/gnujpdf/src/gnu/jpdf/PDFJob.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFMask.java](libsrc/gnujpdf/src/gnu/jpdf/PDFMask.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFObject.java](libsrc/gnujpdf/src/gnu/jpdf/PDFObject.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFOutline.java](libsrc/gnujpdf/src/gnu/jpdf/PDFOutline.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPageList.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPageList.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPrinterJob.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPrinterJob.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFStringHelper.java](libsrc/gnujpdf/src/gnu/jpdf/PDFStringHelper.java)
- [libsrc/gnujpdf/src/gnu/jpdf/RawPrintWriter.java](libsrc/gnujpdf/src/gnu/jpdf/RawPrintWriter.java)
- [libsrc/gnujpdf/src/gnu/jpdf/Test.java](libsrc/gnujpdf/src/gnu/jpdf/Test.java)
- [libsrc/gnujpdf/src/gnu/jpdf/TtfParser.java](libsrc/gnujpdf/src/gnu/jpdf/TtfParser.java)
- [libsrc/jlayer-1.0.2/src/main/java/javazoom/jl/decoder/OutputChannels.java](libsrc/jlayer-1.0.2/src/main/java/javazoom/jl/decoder/OutputChannels.java)
- [libsrc/jpacker/nbproject/build-impl.xml](libsrc/jpacker/nbproject/build-impl.xml)
- [libsrc/jpacker/src/com/jpacker/evaluators/Evaluator.java](libsrc/jpacker/src/com/jpacker/evaluators/Evaluator.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/DefaultSyntaxKit.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/DefaultSyntaxKit.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/SyntaxView.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/SyntaxView.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/UniTools.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/UniTools.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/ActionUtils.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/ActionUtils.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/CompleteWordAction.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/CompleteWordAction.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/XmlTagCompleteAction.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/XmlTagCompleteAction.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/gui/ComboCompletionDialog.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/gui/ComboCompletionDialog.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/gui/ReflectCompletionDialog.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/actions/gui/ReflectCompletionDialog.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/ReflectUtils.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/ReflectUtils.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/StringUtils.java](libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/StringUtils.java)
- [libsrc/plugins/build.xml](libsrc/plugins/build.xml)
- [libsrc/plugins/nbproject/build-impl.xml](libsrc/plugins/nbproject/build-impl.xml)
- [libsrc/plugins/nbproject/genfiles.properties](libsrc/plugins/nbproject/genfiles.properties)
- [libsrc/plugins/nbproject/project.properties](libsrc/plugins/nbproject/project.properties)
- [libsrc/plugins/nbproject/project.xml](libsrc/plugins/nbproject/project.xml)
- [libsrc/plugins/src/AS3JumpOverflowFix.java](libsrc/plugins/src/AS3JumpOverflowFix.java)
- [libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/FixedShadowPopupFactory.java](libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/FixedShadowPopupFactory.java)
- [libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/ShadowPopup.java](libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/ShadowPopup.java)
- [libsrc/treetable/nbproject/build-impl.xml](libsrc/treetable/nbproject/build-impl.xml)
- [libsrc/ttf/nbproject/project.properties](libsrc/ttf/nbproject/project.properties)
- [libsrc/ttf/src/fontastic/Fontastic.java](libsrc/ttf/src/fontastic/Fontastic.java)
- [libsrc/ttf/src/org/doubletype/ossa/Engine.java](libsrc/ttf/src/org/doubletype/ossa/Engine.java)
- [libsrc/ttf/src/org/doubletype/ossa/module/GlyphFile.java](libsrc/ttf/src/org/doubletype/ossa/module/GlyphFile.java)
- [libsrc/ttf/src/org/doubletype/ossa/module/TypefaceFile.java](libsrc/ttf/src/org/doubletype/ossa/module/TypefaceFile.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/FontFileWriter.java](libsrc/ttf/src/org/doubletype/ossa/truetype/FontFileWriter.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/GlyfWriter.java](libsrc/ttf/src/org/doubletype/ossa/truetype/GlyfWriter.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/HeadWriter.java](libsrc/ttf/src/org/doubletype/ossa/truetype/HeadWriter.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/HheaWriter.java](libsrc/ttf/src/org/doubletype/ossa/truetype/HheaWriter.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/OS2Writer.java](libsrc/ttf/src/org/doubletype/ossa/truetype/OS2Writer.java)
- [libsrc/ttf/src/org/doubletype/ossa/truetype/PostWriter.java](libsrc/ttf/src/org/doubletype/ossa/truetype/PostWriter.java)
- [libsrc/uploader/nbproject/build-impl.xml](libsrc/uploader/nbproject/build-impl.xml)
- [src/com/jpexs/decompiler/flash/gui/MySubstanceToolTipUI.java](src/com/jpexs/decompiler/flash/gui/MySubstanceToolTipUI.java)
- [src/de/javagl/treetable/TreeTableModel.java](src/de/javagl/treetable/TreeTableModel.java)

</details>



## Purpose and Scope
This page details the shared helper utilities, the event/plugin hook architecture, and the embedded third-party `libsrc` libraries that support core processing, syntax highlighting, PDF export, font management, and UI rendering within JPEXS Free Flash Decompiler (`ffdec_lib`).

---

## 1. Shared Helper Utilities

The `com.jpexs.helpers` package provides core utility classes handling reflection, file paths, caching, and common type conversions.

* **`ReflectionTools`**: Located at `[libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java]().` Facilitates runtime field inspection, constant name mapping via regular expressions using `getConstNamesMap()` [libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java:45-79](), safe value retrieval (`getValue()`) [libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java:81-104](), array/list introspection (`getFieldSubSize()`) [libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java:116-129](), and notification dispatching through `FieldChangeObserver` [libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java:131-135]().
* **`Path`**: Located at `[libsrc/ffdec_lib/src/com/jpexs/helpers/Path.java]().` Provides cross-platform file path manipulation, normalization, and directory resolution utilities used throughout asset export and batch workflows.

```mermaid
graph TD
    A["ReflectionTools"] --> B["getConstNamesMap()"]
    A --> C["getValue() / setValue()"]
    A --> D["getFieldSubSize()"]
    E["Path"] --> F["normalize()"]
    E --> G["resolve()"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Helper Utilities Architecture.*

Sources: `[libsrc/ffdec_lib/src/com/jpexs/helpers/ReflectionTools.java](), [libsrc/ffdec_lib/src/com/jpexs/helpers/Path.java]()`

---

## 2. Plugin Hook System

The plugin infrastructure allows external modules and internal listeners to hook into lifecycle events, decompilation passes, and export procedures.

* **`SWFDecompilerPlugin`**: Located at `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java]().` Defines the interface for loading custom plugins that intercept SWF loading, tag modifications, and export operations.
* **`SWFDecompilerListener`**: Located at `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerListener.java]().` Provides callback hooks for asynchronous operations, progress updates, and error logging.

```mermaid
graph TD
    SWF["SWF Container"] -->|Notifies| Listener["SWFDecompilerListener"]
    Manager["PluginManager"] -->|Loads| Plugin["SWFDecompilerPlugin"]
    Plugin -->|Hooks into| SWF
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Plugin and Listener Hook Flow.*

Sources: `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerListener.java]()`

---

## 3. Bundled Third-Party `libsrc` Libraries

JPEXS bundles several customized or standalone open-source libraries under `libsrc/` to handle specialized text editing, vector-to-PDF rendering, compression, font parsing, and Swing UI fixes.

### 3.1 jsyntaxpane
* **Path**: `libsrc/jsyntaxpane/`
* **Role**: Provides syntax highlighting, code folding, and editing utilities for ActionScript 1/2/3 and P-code editors.
* **Key Classes**:
  * `DefaultSyntaxKit`: Located at `[libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/DefaultSyntaxKit.java]()`. Acts as the primary entry point for configuring lexers, UI components, popup menus, and toolbars [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/DefaultSyntaxKit.java:69-155]().
  * `SyntaxView`: Located at `[libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/SyntaxView.java]()`. Handles token-based rendering, line wrapping, and margin lines during text component painting [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/SyntaxView.java:42-130]().
  * `ReflectUtils`: Located at `[libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/ReflectUtils.java]()`. Assists with code completion and member reflection [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/util/ReflectUtils.java:36-110]().

### 3.2 gnujpdf and DualPdfGraphics2D
* **Path**: `libsrc/gnujpdf/`
* **Role**: Enables vector shape and text rendering directly to PDF documents without requiring heavy external dependencies.
* **Key Classes**:
  * `PDFGraphics`: Located at `[libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java]()`. Implements `java.awt.Graphics2D` to translate AWT drawing commands into PDF stream operators.
  * `PDFPage`: Located at `[libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java]()`. Represents individual pages within the generated PDF document [libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java:45-144]().
  * `PDFImage`: Located at `[libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java]()`. Manages image XObjects, Base85 encoding, and deflation filters [libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java:39-112]().
  * `DualPdfGraphics2D`: Located at `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java]()`. Multiplexes drawing operations across both an AWT `BufferedImage` and a `PDFGraphics` instance simultaneously [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java:67-87]().

### 3.3 ttf (Fontastic / DoubleType)
* **Path**: `libsrc/ttf/`
* **Role**: Parses TrueType font files, extracts glyph outlines, and supports font embedding and reconstruction.
* **Key Classes**:
  * `Fontastic`: Located at `[libsrc/ttf/src/fontastic/Fontastic.java]()`. Manages typeface creation and temporary font build files [libsrc/ttf/src/fontastic/Fontastic.java:68-86]().
  * `FGlyph` & `FContour`: Located at `[libsrc/ttf/src/fontastic/FGlyph.java]()` and `[libsrc/ttf/src/fontastic/FContour.class]()`. Represent vector contours and glyph metrics during TTF generation.

### 3.4 substance-fix
* **Path**: `libsrc/substance-fix/`
* **Role**: Provides Swing look-and-feel compatibility patches, fixing popup shadow clipping and window focus issues under modern JVMs.
* **Key Classes**:
  * `FixedShadowPopupFactory`: Located at `[libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/FixedShadowPopupFactory.java]()`. Overrides default popup creation to properly manage heavy-weight and light-weight window layering [libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/FixedShadowPopupFactory.java:31-70]().
  * `ShadowPopup`: Located at `[libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/ShadowPopup.java]()`. Manages border shadows and background painting for dropdowns and tooltips [libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/ShadowPopup.java:54-76]().

```mermaid
graph TD
    FFDec["ffdec_lib Exporters"] -->|Renders via| Dual["DualPdfGraphics2D"]
    Dual -->|Image Path| AWT["BufferedImage"]
    Dual -->|PDF Path| PDF["PDFGraphics (gnujpdf)"]
    PDF -->|Outputs| Page["PDFPage / PDFImage"]
    
    Editor["AS3/AS2 EditorPane"] -->|Uses| Kit["DefaultSyntaxKit (jsyntaxpane)"]
    Kit -->|Paints via| View["SyntaxView"]
    
    UI["Swing GUI"] -->|Patches Popups| Fix["FixedShadowPopupFactory (substance-fix)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Third-Party Libraries Integration Flow.*

Sources: `[libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/DefaultSyntaxKit.java](), [libsrc/jsyntaxpane/jsyntaxpane/src/main/java/jsyntaxpane/SyntaxView.java](), [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java](), [libsrc/ttf/src/fontastic/Fontastic.java](), [libsrc/substance-fix/src/org/pushingpixels/substance/internal/contrib/jgoodies/looks/common/FixedShadowPopupFactory.java]()`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/MenuBuilder.java](src/com/jpexs/decompiler/flash/gui/MenuBuilder.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



Overview of the Swing GUI architecture supporting ribbon, classic and Easy interface modes. Links to child pages.

## GUI Architecture and Interface Modes

The JPEXS Free Flash Decompiler (FFDec) user interface is built on top of Java Swing, providing a modular architecture centered around `MainPanel` [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118]() and managed by different top-level window implementations depending on user preference. FFDec supports three primary interface layouts: a modern ribbon-based interface (`MainFrameRibbon`), a traditional menu-and-toolbar classic interface (`MainFrameClassic`), and a simplified Easy editing mode (`EasyPanel`).

```mermaid
graph TD
    EntryPoint["Main.java"] --> Choice{Configuration}
    Choice -->|"useRib3 = true"| Ribbon["MainFrameRibbon"]
    Choice -->|"useRib3 = false"| Classic["MainFrameClassic"]
    Choice -->|"Easy Mode"| Easy["EasySwfPanel"]
    
    Ribbon --> MainPanel["MainPanel"]
    Classic --> MainPanel
    Easy --> MainPanel
    
    MainPanel --> TagTree["TagListTree / TagTree"]
    MainPanel --> ContentPanel["CardLayout Content Area"]
    MainPanel --> DetailPanel["DetailPanel"]
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118](), [src/com/jpexs/decompiler/flash/gui/Main.java:157-172]()

## Main Application Structure

The main application frame coordinates menus, toolbars, docking panes, and central content switching. Depending on settings in `Configuration` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154](), either `MainFrameRibbon` or `MainFrameClassic` wraps the central `MainPanel`. The view architecture utilizes utility classes to organize tag hierarchies (`TagListTree`, `DumpTree`), pin frequently accessed elements, manage search dialogs across ActionScript and binary data, and handle logging and Substance-based theme skins.

For details, see [Main Application Structure](#3.1).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154]()

## ActionScript Editing Interface

Editing ActionScript 1, 2, and 3 bytecode and source is handled by dedicated panel components. `ABCPanel` governs ActionScript 3 (ABC) containers, exposing traits lists, method bodies, the ABC explorer, and linkage dialogs. Code views include `DecompiledEditorPane` for high-level source and `ASMSourceEditorPane` for P-code assembly, backed by the simple-parser based code intelligence engine.

For details, see [ActionScript Editing Interface](#3.2).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:100-110]()

## Tag and Asset Editing

Low-level and media-specific SWF tags can be inspected and modified using generic and specialized editors. `GenericTagPanel` and components under `generictageditors` render property tables for raw fields, while `ImagePanel` and preview renderers handle visual transforms, shape point editing, text formatting, font metrics, and hex/dump views.

For details, see [Tag and Asset Editing](#3.3).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:110-125](), [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165]()

## Easy Editor GUI

For non-technical users or quick modifications, FFDec provides a simplified "Easy" editing mode. This mode abstracts away raw SWF tag ordering, presenting users with `EasySwfPanel`, timeline modification panels, a library tree table, high-level properties panels, filter editors, and an integrated `UndoManager` workflow.

For details, see [Easy Editor GUI](#3.4).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:49-52]()

## Media Playback and Preview

Visual elements, animations, and sound tracks can be previewed directly inside the GUI. `PlayerControls` and `MediaDisplay` implementations handle frame-by-frame timeline playback, sound waveform rendering, and object preview exporting without requiring an external Flash player instance.

```mermaid
graph TD
    UserAction["User Interaction"] --> Controls["PlayerControls"]
    Controls --> Display["MediaDisplay (ImagePanel / PreviewPanel)"]
    Display --> Timeline["Timeline / Frame State"]
    Timeline --> Render["RenderContext & DrawableTag"]
    Controls --> Sound["Sound Playback / Waveform"]
```

Sources: [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165](), [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:33-35]()

For details, see [Media Playback and Preview](#3.5).

Sources: [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165](), [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:33-35]()

## Internationalization

All GUI labels, dialog text, error messages, and P-code documentation strings are localized through resource property bundles (`MainFrame.properties`, `AdvancedSettingsDialog.properties`, etc.). The localization system is managed via `AppResources`, supporting runtime language switching and providing developer tools like the `Translator` utility and resource consistency checkers.

For details, see [Internationalization](#3.6).

Sources: [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:1-30]()

---

# Page: Main Application Structure

# Main Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/DeobfuscationLevel.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/DeobfuscationLevel.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/DeobfuscationScope.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/DeobfuscationScope.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ABCSearchResult.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ABCSearchResult.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ActionScriptSearch.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ActionScriptSearch.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ActionSearchResult.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ActionSearchResult.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ScriptSearchListener.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ScriptSearchListener.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/CancellableWorker.java](libsrc/ffdec_lib/src/com/jpexs/helpers/CancellableWorker.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/AboutDialog.java](src/com/jpexs/decompiler/flash/gui/AboutDialog.java)
- [src/com/jpexs/decompiler/flash/gui/AppDialog.java](src/com/jpexs/decompiler/flash/gui/AppDialog.java)
- [src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java](src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java)
- [src/com/jpexs/decompiler/flash/gui/FolderListPanel.java](src/com/jpexs/decompiler/flash/gui/FolderListPanel.java)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/LinkLabel.java](src/com/jpexs/decompiler/flash/gui/LinkLabel.java)
- [src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java](src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/MenuBuilder.java](src/com/jpexs/decompiler/flash/gui/MenuBuilder.java)
- [src/com/jpexs/decompiler/flash/gui/PinButton.java](src/com/jpexs/decompiler/flash/gui/PinButton.java)
- [src/com/jpexs/decompiler/flash/gui/PinsPanel.java](src/com/jpexs/decompiler/flash/gui/PinsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/SearchDialog.java](src/com/jpexs/decompiler/flash/gui/SearchDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SearchResultsDialog.java](src/com/jpexs/decompiler/flash/gui/SearchResultsDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SearchResultsStorage.java](src/com/jpexs/decompiler/flash/gui/SearchResultsStorage.java)
- [src/com/jpexs/decompiler/flash/gui/SelectLanguageDialog.java](src/com/jpexs/decompiler/flash/gui/SelectLanguageDialog.java)
- [src/com/jpexs/decompiler/flash/gui/TreeNodeType.java](src/com/jpexs/decompiler/flash/gui/TreeNodeType.java)
- [src/com/jpexs/decompiler/flash/gui/View.java](src/com/jpexs/decompiler/flash/gui/View.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DeobfuscationDialog.java](src/com/jpexs/decompiler/flash/gui/abc/DeobfuscationDialog.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_pl.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_pl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/DebugLogDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/DebugLogDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/FontEmbedDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/FontEmbedDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/LoadFromCacheFrame_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/LoadFromCacheFrame_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ReplaceTraceDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/ReplaceTraceDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchResultsDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchResultsDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchResultsDialog_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchResultsDialog_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/UsageFrame_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/UsageFrame_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/proxy/ProxyFrame_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/proxy/ProxyFrame_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java)

</details>



This document provides a technical specification of the main application structure for JPEXS Free Flash Decompiler (FFDec), focusing on the Swing graphical user interface architecture, layout managers, container panels (`MainPanel`), frame variants (`MainFrameRibbon` versus `MainFrameClassic`), menu systems, tree views, view utilities, pins, search infrastructure, error logging, and look-and-feel theming.

---

## Overview and Frame Variants

The entry point for the desktop GUI application is `com.jpexs.decompiler.flash.gui.Main` [src/com/jpexs/decompiler/flash/gui/Main.java:17-160](), which parses command-line flags or launches the window hierarchy. Depending on user configuration (`Configuration.useRibbonInterface`), the application instantiates either `MainFrameRibbon` or `MainFrameClassic` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154](). Both frames embed `MainPanel` as their central workspace component.

```mermaid
graph TD
    classDef codeStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;
    
    MainClass["com.jpexs.decompiler.flash.gui.Main"]:::codeStyle -->|Config check| RibbonCheck{"Configuration.useRibbonInterface"}
    RibbonCheck -->|True| RibbonFrame["com.jpexs.decompiler.flash.gui.MainFrameRibbon"]:::codeStyle
    RibbonCheck -->|False| ClassicFrame["com.jpexs.decompiler.flash.gui.MainFrameClassic"]:::codeStyle
    
    RibbonFrame --> RibbonMenu["com.jpexs.decompiler.flash.gui.MainFrameRibbonMenu"]:::codeStyle
    ClassicFrame --> ClassicMenu["com.jpexs.decompiler.flash.gui.MainFrameClassicMenu"]:::codeStyle
    
    RibbonFrame --> MainPanelInst["com.jpexs.decompiler.flash.gui.MainPanel"]:::codeStyle
    ClassicFrame --> MainPanelInst
```

Sources: [src/com/jpexs/decompiler/flash/gui/Main.java:1-160](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154]()

---

## Central Panel Layout (`MainPanel`)

`MainPanel` acts as the primary coordinator for SWF container editing, utilizing nested Swing `JSplitPane` components (`JPersistentSplitPane`) and a `CardLayout`-driven content area.

```mermaid
graph TD
    classDef codeStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;

    MainPanel["MainPanel"]:::codeStyle --> SplitPane1["JPersistentSplitPane (splitPane1)"]:::codeStyle
    SplitPane1 --> LeftContainer["Left Sidebar Container"]:::codeStyle
    SplitPane1 --> SplitPane2["JPersistentSplitPane (splitPane2)"]:::codeStyle
    
    LeftContainer --> TagTree["com.jpexs.decompiler.flash.gui.tagtree.TagTree"]:::codeStyle
    LeftContainer --> TagListTree["com.jpexs.decompiler.flash.gui.taglistview.TagListTree"]:::codeStyle
    LeftContainer --> DumpTree["com.jpexs.decompiler.flash.gui.dumpview.DumpTree"]:::codeStyle
    
    SplitPane2 --> ContentCardPanel["contentPanel (CardLayout)"]:::codeStyle
    SplitPane2 --> DetailTabPane["detailPanel (JTabbedPane)"]:::codeStyle
    
    ContentCardPanel --> ABCPanel["com.jpexs.decompiler.flash.gui.abc.ABCPanel"]:::codeStyle
    ContentCardPanel --> ActionPanel["com.jpexs.decompiler.flash.gui.action.ActionPanel"]:::codeStyle
    ContentCardPanel --> PreviewPanel["com.jpexs.decompiler.flash.gui.PreviewPanel"]:::codeStyle
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:109-125](), [src/com/jpexs/decompiler/flash/gui/MainPanel.java:366-426]()

---

## Menus and Context Menus

FFDec provides dual menuing systems to support ribbon and classic layouts, alongside context-sensitive popup menus for tree nodes.

- **Ribbon Menu (`MainFrameRibbonMenu`)**: Organizes commands into tabs (Home, Tools, View, Help) using third-party ribbon components.
- **Classic Menu (`MainFrameClassicMenu`)**: Implements traditional JMenuBar structures matching properties bundles in `MainFrame.properties` [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:15-44]().
- **Context Menus (`TagTreeContextMenu`)**: Right-clicking nodes in `TagTree` invokes `TagTreeContextMenu`, which dynamically populates export options, raw editing tools, and tree navigation functions [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java:180-355]().

```mermaid
graph LR
    classDef codeStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;

    UserAction([User Interaction]) --> ClickSource{Interaction Type}
    ClickSource -->|Ribbon Mode| RibbonMenu["MainFrameRibbonMenu"]:::codeStyle
    ClickSource -->|Classic Mode| ClassicMenu["MainFrameClassicMenu"]:::codeStyle
    ClickSource -->|Right-Click Tree| ContextMenu["TagTreeContextMenu"]:::codeStyle

    RibbonMenu --> CommandExec["Execute Action / Export / Settings"]:::codeStyle
    ClassicMenu --> CommandExec
    ContextMenu --> CommandExec
```

Sources: [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:15-44](), [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java:180-355]()

---

## Tag Trees, List Trees, and Dump Trees

The sidebar trees present different relational hierarchies of the open `SWF` file model [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:234-291]():

1. **`TagTree` (`TagTreeModel`)**: Groups tags by resource category (sprites, shapes, images, sounds, binary data, scripts, and fonts) as defined in resource nodes [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:57-68]().
2. **`TagListTree` (`TagListTreeModel`)**: Displays a flat, sequential list of raw SWF tags in order of appearance.
3. **`DumpTree` (`DumpTreeModel`)**: Displays byte-level SWF syntax tree structures for debugging and low-level inspection.

Sources: [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java](), [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java](), [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:57-68]()

---

## View Utilities and Management

The `View` class (`com.jpexs.decompiler.flash.gui.View`) provides static helper methods to coordinate dialog presentation, status updates, progress bars during loading/decompilation (`work.decompiling`, `work.reading.swf`) [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:96-98](), and switching active card panels inside `MainPanel`.

```mermaid
graph TD
    classDef codeStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;

    CallSite["User or Controller Event"]:::codeStyle --> ViewUtil["com.jpexs.decompiler.flash.gui.View"]:::codeStyle
    ViewUtil -->|Updates UI state| MainPanelInst["MainPanel"]:::codeStyle
    ViewUtil -->|Shows modal/non-modal dialogs| AppDialog["com.jpexs.decompiler.flash.gui.AppDialog"]:::codeStyle
    ViewUtil -->|Manages progress workers| Worker["CancellableWorker"]:::codeStyle
```

Sources: [src/com/jpexs/decompiler/flash/gui/View.java]()

---

## Pins and Search Dialogs

- **Pins (`PinsPanel`)**: Allows users to bookmark specific tags, classes, or script methods for quick access across different SWF sessions.
- **Search Dialogs (`SearchDialog`, `SearchResultsDialog`, `ActionScriptSearch`)**: Enables text, property, and ActionScript opcode searching across all loaded scripts and tags. Search results are tracked via `SearchResultsStorage` and displayed in tabular form.

```mermaid
graph TD
    classDef codeStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;

    UserQuery([User Search Input]) --> SearchDlg["com.jpexs.decompiler.flash.gui.SearchDialog"]:::codeStyle
    SearchDlg --> ASQuery["ActionScriptSearch"]:::codeStyle
    ASQuery --> MatchResults["SearchResultsStorage"]:::codeStyle
    MatchResults --> ResultsView["com.jpexs.decompiler.flash.gui.SearchResultsDialog"]:::codeStyle
```

Sources: [src/com/jpexs/decompiler/flash/gui/SearchDialog.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/search/ActionScriptSearch.java](), [src/com/jpexs/decompiler/flash/gui/SearchResultsDialog.java]()

---

## Error Logging and Theming

- **Error Logging (`ErrorLogFrame`)**: Captures uncaught exceptions, compilation warnings, and processing errors, displaying them in a dedicated log window.
- **Theming**: FFDec integrates with the Substance Look and Feel library (`org.pushingpixels.substance.api.SubstanceLookAndFeel`) to support dynamic skinning and custom color palettes across all Swing components [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:149-154]().

Sources: [src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java](), [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:149-154]()

---

# Page: ActionScript Editing Interface

# ActionScript Editing Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/flashdebugger.jar](lib/flashdebugger.jar)
- [libsrc/ffdec_lib/lib/flashdebugger.jar](libsrc/ffdec_lib/lib/flashdebugger.jar)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/NumberContext.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/NumberContext.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AbcIndexing.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AbcIndexing.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/usages/simple/ABCCleaner.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/usages/simple/ABCCleaner.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/usages/simple/ABCSimpleUsageDetector.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/usages/simple/ABCSimpleUsageDetector.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScript2SimpleParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScript2SimpleParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/ClassTrait.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/ClassTrait.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Import.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Import.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/LinkHandler.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/LinkHandler.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Namespace.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Namespace.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/SimpleParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/SimpleParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Type.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Type.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Variable.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/simpleparser/Variable.java)
- [libsrc/ffdec_lib/testdata/decimal/bin/decimal.abc](libsrc/ffdec_lib/testdata/decimal/bin/decimal.abc)
- [libsrc/ffdec_lib/testdata/decimal/bin/decimal.cpp](libsrc/ffdec_lib/testdata/decimal/bin/decimal.cpp)
- [libsrc/ffdec_lib/testdata/decimal/src/mypkg/MyClass.as](libsrc/ffdec_lib/testdata/decimal/src/mypkg/MyClass.as)
- [src/com/jpexs/decompiler/flash/gui/DebugLogDialog.java](src/com/jpexs/decompiler/flash/gui/DebugLogDialog.java)
- [src/com/jpexs/decompiler/flash/gui/DebugPanel.java](src/com/jpexs/decompiler/flash/gui/DebugPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java](src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java](src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java](src/com/jpexs/decompiler/flash/gui/DebuggerSession.java)
- [src/com/jpexs/decompiler/flash/gui/DocsPanel.java](src/com/jpexs/decompiler/flash/gui/DocsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/FilesChangedDialog.java](src/com/jpexs/decompiler/flash/gui/FilesChangedDialog.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ABCExplorerDialog.java](src/com/jpexs/decompiler/flash/gui/abc/ABCExplorerDialog.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java](src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java](src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/TraitsList.java](src/com/jpexs/decompiler/flash/gui/abc/TraitsList.java)
- [src/com/jpexs/decompiler/flash/gui/abc/TraitsListItem.java](src/com/jpexs/decompiler/flash/gui/abc/TraitsListItem.java)
- [src/com/jpexs/decompiler/flash/gui/abc/TraitsListModel.java](src/com/jpexs/decompiler/flash/gui/abc/TraitsListModel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/UsageFrame.java](src/com/jpexs/decompiler/flash/gui/abc/UsageFrame.java)
- [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java](src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)
- [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java](src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java](src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java](src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog_cs.properties)

</details>



This leaf page documents the GUI components, editor panes, parsing engine, code intelligence, and compilation workflows responsible for editing ActionScript 3 (AS3) and ActionScript 1/2 (AS1/2) code within the JPEXS Free Flash Decompiler (FFDec) Swing user interface.

## 1. ActionScript Editing Overview

The editing system bridges raw ActionScript Byte Code (ABC) / ActionScript records and human-readable source code. It relies on specialized Swing panels (`ABCPanel` for AS3 and `ActionPanel` for AS1/2) backed by subclassed text components (`DecompiledEditorPane`, `ASMSourceEditorPane`, `DebuggableEditorPane`), along with the simple-parser engine (`ActionScript3SimpleParser`) and syntax highlighters (`VariableMarker`).

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language & GUI Space"]
        UI["User Interaction"] --> ABCPanel["ABCPanel\n(src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)"]
        UI --> ActionPanel["ActionPanel\n(src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ABCPanel --> DecompiledEditorPane["DecompiledEditorPane\n(src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)"]
        ABCPanel --> ASMSourceEditorPane["ASMSourceEditorPane\n(src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)"]
        DecompiledEditorPane --> VariableMarker["VariableMarker\n(src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java)"]
        DecompiledEditorPane --> SimpleParser["ActionScript3SimpleParser\n(libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java)"]
        ASMSourceEditorPane --> ASM3Parser["ASM3Parser\n(src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java)"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](), [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java](), [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](), [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](), [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java]()

---

## 2. ActionScript 3 Editing Interface (`ABCPanel` & Associated Components)

The AS3 editor is encapsulated in `ABCPanel`, which coordinates the traits tree navigator, the decompiled text editor, and the trait detail pane (`DetailPanel`).

### 2.1 Component Architecture

| Component Class | File Path | Role |
|----------------|-----------|------|
| `ABCPanel` | `src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java` | Main container for AS3 script visualization, trait navigation, and editing splits. |
| `DecompiledEditorPane` | `src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java` | Text editor pane displaying decompiled AS3 high-level code with caret listeners and highlighting. |
| `ASMSourceEditorPane` | `src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java` | P-code/ASM editor pane for viewing and editing low-level AVM2 instructions (`Flasm3Lexer`, `ASM3Parser`). |
| `DetailPanel` | `src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java` | Card-layout container showing trait-specific properties, methods, slots, or class headers. |

```mermaid
flowchart TD
    subgraph "ABCPanel Hierarchy"
        ABCPanel["ABCPanel\n(src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)"] --> TraitsList["TraitsList Navigator\n(src/com/jpexs/decompiler/flash/gui/abc/TraitsList.java)"]
        ABCPanel --> DecompiledEditorPane["DecompiledEditorPane\n(src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)"]
        ABCPanel --> DetailPanel["DetailPanel\n(src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java)"]
        
        DetailPanel --> MethodTraitDetailPanel["MethodTraitDetailPanel"]
        DetailPanel --> SlotConstTraitDetailPanel["SlotConstTraitDetailPanel"]
        DetailPanel --> ClassTraitDetailPanel["ClassTraitDetailPanel"]
        
        MethodTraitDetailPanel --> ASMSourceEditorPane["ASMSourceEditorPane\n(src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](), [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](), [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](), [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java]()

### 2.2 Navigation and Traits Lists

`ABCPanel` instantiates a `TraitsList` or tree table to inspect scripts, classes, interfaces, and namespaces defined inside the `ABC` structure [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](). Selecting an item in the trait tree updates `DecompiledEditorPane` via `DecompiledEditorPane.setSource(...)` [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java:]() and populates `DetailPanel` cards based on whether the selected item is a `TraitMethodGetterSetter`, `TraitSlotConst`, or `TraitClass` [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java:]().

Sources: [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](), [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](), [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java]()

---

## 3. ActionScript 1/2 Editing Interface (`ActionPanel`)

ActionScript 1 and 2 scripts (attached to frames, buttons, or movie clips via `DoAction` or `DoInitAction` tags) are managed by `ActionPanel` [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:]().

```mermaid
flowchart TD
    subgraph "ActionPanel Structure"
        ActionPanel["ActionPanel\n(src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)"] --> SplitPane["JPersistentSplitPane"]
        SplitPane --> ASMEditor["editor (DebuggableEditorPane)\n(AS1/2 P-code ASM)"]
        SplitPane --> DecompiledEditor["decompiledEditor (DebuggableEditorPane)\n(Decompiled AS2 Code)"]
        
        ActionPanel --> Toolbar["Buttons & Actions\n(saveButton, editButton, cancelButton)"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:130-155]()

`ActionPanel` provides dual panes: one for decompiled ActionScript 2 text and one for disassembled P-code (`ASMSource`). Users can toggle edit modes, compile back using `ActionScript2Parser` or `ASMParser`, and commit changes back to the SWF tag container [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:]().

Sources: [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:127-203]()

---

## 4. Code Intelligence and Simple-Parser Integration

FFDec incorporates a lightweight recursive-descent parser infrastructure (the simple-parser package) to perform code navigation, variable occurrence highlighting, error checking, and token type resolution without requiring a full heavyweight compiler frontend.

### 4.1 Key Code Intelligence Classes

| Class Name | File Path | Responsibilities |
|------------|-----------|------------------|
| `VariableMarker` | `src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java` | Syntax component managing token types, caret listeners, error underlines, and occurrence highlights (`UnderlinePainter`). |
| `ActionScript3SimpleParser` | `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java` | Parses AS3 source snippets to track scopes, variables, imports, and types. |
| `AbcIndexing` | `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AbcIndexing.java` | Indexes ABC files and SWF containers for rapid class and property name resolution (`PropertyDef`). |
| `LineMarkedEditorPane` | `src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java` | Editor base implementing `LinkHandler` for click-to-definition navigation across scripts and files. |

```mermaid
flowchart TD
    subgraph CodeIntelligence["Code Intelligence Architecture"]
        EditorPane["DecompiledEditorPane / LineMarkedEditorPane"] --> VariableMarker["VariableMarker\n(src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java)"]
        VariableMarker --> SimpleParser["ActionScript3SimpleParser\n(ActionScript3SimpleParser.java)"]
        SimpleParser --> AbcIndexing["AbcIndexing\n(AbcIndexing.java)"]
        AbcIndexing --> PropertyDef["PropertyDef & ClassIndex"]
        
        VariableMarker --> LinkHandler["LinkHandler Interface\n(LinkHandler.java)"]
        LinkHandler --> Nav["Jump to Definition / Trait"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java:101-161], [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3SimpleParser.java:58-80], [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AbcIndexing.java:57-110], [src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java:62-118]()

### 4.2 Error Detection and Background Parsing

`VariableMarker` registers document listeners and caret listeners to trigger background parsing tasks (`parseTimer` and `errorsTimer`) [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java:102-120] with a delay (e.g., `ERROR_DELAY = 2000` ms). Syntax errors or unresolved identifiers are collected into `errors` map and visually flagged using `LineMarker` highlights on `LineMarkedEditorPane` [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java:116] [src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java:197-222].

Sources: [src/com/jpexs/decompiler/flash/gui/editor/VariableMarker.java:101-125], [src/com/jpexs/decompiler/flash/gui/editor/LineMarkedEditorPane.java:197-222]()

---

## 5. Compilation and Assembly Pipeline

When editing code in `ASMSourceEditorPane` or `ActionPanel`, changes are compiled back to bytecode using dedicated parsers:

1. **AS3 P-code Assembly**: `ASMSourceEditorPane` invokes `ASM3Parser` with `Flasm3Lexer` to compile text back into `AVM2Code` instruction lists and `MethodBody` structures [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java:25-27].
2. **AS1/2 Assembly**: `ActionPanel` uses `ASMParser` and `FlasmLexer` to convert edited P-code into an `ActionList` [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:29-31].
3. **High-level Script Replacement**: Integration with `FFDecAs3ScriptReplacer` allows compiling complete `.as` script files back into the SWF ABC structure [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java:80-84].

```mermaid
flowchart TD
    subgraph CompilationPipeline["Compilation and Assembly Workflow"]
        EditedText["User Edit in Editor Pane"] --> Parser["ASM3Parser / ASMParser / ActionScript3SimpleParser"]
        Parser --> InstructionModel["AVM2Code / ActionList / MethodBody"]
        InstructionModel --> ABCContainer["ABC Container / Tag Update"]
        ABCContainer --> SWFModel["SWF Modified State"]
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java:25-27], [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java:29-31], [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java:80-84]()

---

# Page: Tag and Asset Editing

# Tag and Asset Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3Value.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3Value.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FileAttributesTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FileAttributesTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONEDATA.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONEDATA.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONERECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONERECORD.java)
- [src/com/jpexs/decompiler/flash/gui/BinaryPanel.java](src/com/jpexs/decompiler/flash/gui/BinaryPanel.java)
- [src/com/jpexs/decompiler/flash/gui/BoundsChangeListener.java](src/com/jpexs/decompiler/flash/gui/BoundsChangeListener.java)
- [src/com/jpexs/decompiler/flash/gui/ButtonsPanel.java](src/com/jpexs/decompiler/flash/gui/ButtonsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java](src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/GenericTagPanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagPanel.java)
- [src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java](src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java)
- [src/com/jpexs/decompiler/flash/gui/HeaderLabel.java](src/com/jpexs/decompiler/flash/gui/HeaderLabel.java)
- [src/com/jpexs/decompiler/flash/gui/MyRibbonApplicationMenuButtonUI.java](src/com/jpexs/decompiler/flash/gui/MyRibbonApplicationMenuButtonUI.java)
- [src/com/jpexs/decompiler/flash/gui/OceanicSkin.java](src/com/jpexs/decompiler/flash/gui/OceanicSkin.java)
- [src/com/jpexs/decompiler/flash/gui/SelectFramePositionDialog.java](src/com/jpexs/decompiler/flash/gui/SelectFramePositionDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SelectTagPositionDialog.java](src/com/jpexs/decompiler/flash/gui/SelectTagPositionDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SoundWaveformPanel.java](src/com/jpexs/decompiler/flash/gui/SoundWaveformPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java](src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TransformPanel.java](src/com/jpexs/decompiler/flash/gui/TransformPanel.java)
- [src/com/jpexs/decompiler/flash/gui/action/AddScriptDialog.java](src/com/jpexs/decompiler/flash/gui/action/AddScriptDialog.java)
- [src/com/jpexs/decompiler/flash/gui/controls/JPersistentSplitPane.java](src/com/jpexs/decompiler/flash/gui/controls/JPersistentSplitPane.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTreeModel.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/Amf3ValueEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/Amf3ValueEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/BinaryDataEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/BinaryDataEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/BooleanEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/BooleanEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/ColorEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/ColorEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/FloatEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/FloatEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/GenericTagEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/GenericTagEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/StringEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/StringEditor.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/buttonicon_clear_256.png](src/com/jpexs/decompiler/flash/gui/graphics/buttonicon_clear_256.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/frameinvalid16.png](src/com/jpexs/decompiler/flash/gui/graphics/frameinvalid16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/rotateanticlockwise16.png](src/com/jpexs/decompiler/flash/gui/graphics/rotateanticlockwise16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/rotateclockwise16.png](src/com/jpexs/decompiler/flash/gui/graphics/rotateclockwise16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/scriptadd32.png](src/com/jpexs/decompiler/flash/gui/graphics/scriptadd32.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/spriteinvalid16.png](src/com/jpexs/decompiler/flash/gui/graphics/spriteinvalid16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/transformmove16.png](src/com/jpexs/decompiler/flash/gui/graphics/transformmove16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/transformrotate16.png](src/com/jpexs/decompiler/flash/gui/graphics/transformrotate16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/transformscale16.png](src/com/jpexs/decompiler/flash/gui/graphics/transformscale16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/transformskew16.png](src/com/jpexs/decompiler/flash/gui/graphics/transformskew16.png)
- [src/com/jpexs/decompiler/flash/gui/hexview/HexView.java](src/com/jpexs/decompiler/flash/gui/hexview/HexView.java)
- [src/com/jpexs/decompiler/flash/gui/hexview/HexViewListener.java](src/com/jpexs/decompiler/flash/gui/hexview/HexViewListener.java)
- [src/com/jpexs/decompiler/flash/gui/hexview/HexViewTableModel.java](src/com/jpexs/decompiler/flash/gui/hexview/HexViewTableModel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog_cs.properties)

</details>



This leaf page covers the tag and asset editing capabilities within JPEXS Free Flash Decompiler. The system provides generic property editing (`GenericTagPanel`, `generictageditors`), geometric transformations (`TransformPanel`), media and folder previews (`FolderPreviewPanel`), specialized text and font editing (`TextPanel`, `FontPanel`), binary/hexadecimal inspection (`HexView`, `DumpViewPanel`), and metadata displays (`HeaderInfoPanel`, `TagInfoPanel`).

For the broader GUI architecture, see [Main Application Structure](#3.1). For ActionScript editing, see [ActionScript Editing Interface](#3.2).

## Architecture Overview

The tag and asset editing system utilizes modular Swing components that bind directly to SWF container models, tag data structures, and serialization utilities.

```mermaid
graph TB
    subgraph "Controllers and Panels"
        MainPanel["MainPanel<br/>src/com/jpexs/decompiler/flash/gui/MainPanel.java"]
        GenericTagPanel["GenericTagPanel<br/>src/com/jpexs/decompiler/flash/gui/GenericTagPanel.java"]
        TransformPanel["TransformPanel<br/>src/com/jpexs/decompiler/flash/gui/TransformPanel.java"]
        HeaderInfoPanel["HeaderInfoPanel<br/>src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java"]
        TagInfoPanel["TagInfoPanel<br/>src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java"]
    end
    
    subgraph "Editor Modules"
        GenericEditors["generictageditors<br/>NumberEditor, StringEditor, ColorEditor, BooleanEditor, BinaryDataEditor"]
        TextPanel["TextPanel<br/>src/com/jpexs/decompiler/flash/gui/TextPanel.java"]
        FontPanel["FontPanel<br/>src/com/jpexs/decompiler/flash/gui/FontPanel.java"]
    end
    
    subgraph "Inspection Views"
        HexView["HexView<br/>src/com/jpexs/decompiler/flash/gui/hexview/HexView.java"]
        DumpViewPanel["DumpViewPanel<br/>src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java"]
        FolderPreviewPanel["FolderPreviewPanel<br/>src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java"]
    end
    
    MainPanel --> GenericTagPanel
    MainPanel --> TransformPanel
    MainPanel --> HeaderInfoPanel
    MainPanel --> TagInfoPanel
    MainPanel --> TextPanel
    MainPanel --> FontPanel
    MainPanel --> FolderPreviewPanel
    
    GenericTagPanel --> GenericEditors
    DumpViewPanel --> HexView
```

Sources: [src/com/jpexs/decompiler/flash/gui/TransformPanel.java:1-120](), [src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java:51-128](), [src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java:45-60](), [src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java:66-105]()

## Generic Tag Editing System

The generic tag editing components allow modification of arbitrary SWF tags using reflection, annotation parsing (`@SWFType`, `@Conditional`), and specialized editor bindings found in `com.jpexs.decompiler.flash.gui.generictageditors`.

### Property Editors and Reflection Binding

Editors implement the `GenericTagEditor` interface, providing `reset()` to load state from underlying model fields via `ReflectionTools`, and `save()` to commit validated inputs back to the object model.

```mermaid
graph LR
    subgraph "Data Access"
        ReflectionTools["ReflectionTools<br/>com.jpexs.helpers.ReflectionTools"]
        TagObject["Tag / Field Model"]
    end
    
    subgraph "Editor Components"
        GenericTagEditor["GenericTagEditor<br/>com.jpexs.decompiler.flash.gui.generictageditors.GenericTagEditor"]
        NumberEditor["NumberEditor<br/>NumberEditor.java"]
        StringEditor["StringEditor<br/>StringEditor.java"]
        ColorEditor["ColorEditor<br/>ColorEditor.java"]
        BooleanEditor["BooleanEditor<br/>BooleanEditor.java"]
        BinaryDataEditor["BinaryDataEditor<br/>BinaryDataEditor.java"]
    end
    
    GenericTagEditor --> NumberEditor
    GenericTagEditor --> StringEditor
    GenericTagEditor --> ColorEditor
    GenericTagEditor --> BooleanEditor
    GenericTagEditor --> BinaryDataEditor
    
    NumberEditor --> ReflectionTools
    StringEditor --> ReflectionTools
    ReflectionTools --> TagObject
```

- `NumberEditor` manages `UI8`, `UI16`, `UI32`, `SI8`, `SI16`, `SI32`, `SB`, and `UB` types using `SpinnerNumberModel` configuration [src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java:40-196]().
- `StringEditor`, `ColorEditor`, `BooleanEditor`, and `BinaryDataEditor` bind to text strings, ARGB color definitions, boolean flags, and byte arrays respectively.

Sources: [src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java:40-150]()

## Transform Panel

`TransformPanel` supplies geometric manipulation tools for shapes, sprites, and graphical elements, including movement, scaling, rotation, skewing, and full 3x3 affine matrix manipulation (`MATRIX`).

```mermaid
graph TB
    subgraph "Transform UI Controls"
        MoveControls["Move Controls<br/>moveHorizontalTextField, moveVerticalTextField, moveRelativeCheckBox"]
        ScaleControls["Scale Controls<br/>scaleWidthTextField, scaleHeightTextField, scaleProportionallyCheckBox"]
        RotateControls["Rotate Controls<br/>rotateTextField, rotateClockwiseToggleButton"]
        SkewControls["Skew Controls<br/>skewHorizontalTextField, skewVerticalTextField"]
        MatrixControls["Matrix Controls<br/>matrixATextField - matrixFTextField"]
    end
    
    subgraph "Parsing & Processing"
        RegexPatterns["Regex Patterns<br/>matrixPattern, movePattern, rotatePattern, scalePattern, skewPattern"]
        AffineTransform["AffineTransform<br/>java.awt.geom.AffineTransform"]
        Clipboard["System Clipboard<br/>loadClipboardButton, applyClipboardButton"]
    end
    
    MoveControls --> RegexPatterns
    ScaleControls --> RegexPatterns
    RotateControls --> RegexPatterns
    SkewControls --> RegexPatterns
    MatrixControls --> RegexPatterns
    
    RegexPatterns --> AffineTransform
    Clipboard --> RegexPatterns
```

- **Operations**: Translates unit-aware values (`PX`, `TWIP`, `PERCENT`, `DEG`, `RAD`) via regex parsers (`matrixPattern`, `movePattern`, `rotatePattern`, `scalePattern`, `skewPattern`) [src/com/jpexs/decompiler/flash/gui/TransformPanel.java:114-121]().
- **Clipboard Integration**: Supports loading and applying matrix strings directly from the system clipboard [src/com/jpexs/decompiler/flash/gui/TransformPanel.java:111-113]().

Sources: [src/com/jpexs/decompiler/flash/gui/TransformPanel.java:80-121]()

## Preview and Media Display Panels

`FolderPreviewPanel` provides grid-based visual overviews for collections of SWF items or library assets, utilizing concurrent execution threads and caching.

```mermaid
graph TB
    subgraph "Folder Preview Architecture"
        FolderPreviewPanel["FolderPreviewPanel<br/>src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java"]
        ThreadPool["ExecutorService<br/>Parallel SpeedUp Thread Pool"]
        Cache["Cache<Integer, SerializableImage><br/>cachedPreviews"]
    end
    
    subgraph "Interaction & Selection"
        MouseAdapter["MouseAdapter<br/>Click, Double-Click Navigation"]
        PopupMenu["Context Menu<br/>mainPanel.getContextPopupMenu()"]
        TreeItem["TreeItem List<br/>items"]
    end
    
    FolderPreviewPanel --> ThreadPool
    FolderPreviewPanel --> Cache
    FolderPreviewPanel --> MouseAdapter
    MouseAdapter --> PopupMenu
    MouseAdapter --> TreeItem
```

- **Asynchronous Rendering**: Utilizes a configurable fixed thread pool (`ExecutorService`) governed by `Configuration.parallelSpeedUp` to render preview thumbnails [src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java:51-97]().
- **Caching**: Leverages `Cache` to store serializable thumbnail representations (`SerializableImage`) of assets [src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java:78-102]().

Sources: [src/com/jpexs/decompiler/flash/gui/FolderPreviewPanel.java:66-105]()

## Text and Font Asset Editors

Text and font editing is handled by dedicated panels supporting character embedding, font metrics, and markup parsing.

```mermaid
graph TB
    subgraph "Asset Editors"
        TextPanel["TextPanel<br/>Rich Text and Markup Editing"]
        FontPanel["FontPanel<br/>Font Metrics and Glyph Management"]
    end
    
    subgraph "Capabilities"
        TextMarkup["Syntax Highlighting<br/>LineMarkedEditorPane"]
        FontMetrics["Font Metrics<br/>Ascent, Descent, Leading"]
        Glyphs["Glyph Outlines<br/>SHAPE tables & TTF import"]
    end
    
    TextPanel --> TextMarkup
    FontPanel --> FontMetrics
    FontPanel --> Glyphs
```

- **Text Management**: `TextPanel` allows editing text tags, alignment properties, and variable bindings with syntax highlighting.
- **Font Management**: `FontPanel` manages `DefineFont2Tag` and `DefineFont3Tag` instances, adjusting layout metrics and character mapping tables.

Sources: [src/com/jpexs/decompiler/flash/gui/TransformPanel.java:1-50]()

## Hexadecimal and Dump Views

Deep binary analysis and raw tag inspection are provided by `HexView` and `DumpViewPanel`.

```mermaid
graph TB
    subgraph "Dump and Hex Architecture"
        DumpViewPanel["DumpViewPanel<br/>src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java"]
        DumpTree["DumpTree<br/>Syntax tree model"]
        HexView["HexView<br/>Hexadecimal JTable Component"]
    end
    
    subgraph "Interactive Inspection"
        HighlightRenderer["HighlightCellRenderer<br/>Range Highlighting and Alternate Rows"]
        MouseListener["HexViewMouseAdapter<br/>Address Jumping and Context Popups"]
        ByteInfo["Selected Byte Info<br/>Addr, Hex, Dec, Bin, Ascii"]
    end
    
    DumpViewPanel --> DumpTree
    DumpViewPanel --> HexView
    HexView --> HighlightRenderer
    HexView --> MouseListener
    HexView --> ByteInfo
```

- **Hex Table Rendering**: `HexView` extends `JTable` with custom table cell renderers (`HighlightCellRenderer`) that paint syntax highlight blocks and cursor focus states across 16-byte rows [src/com/jpexs/decompiler/flash/gui/hexview/HexView.java:50-121]().
- **Inspect State Sync**: `DumpViewPanel` synchronizes selection between the hierarchical `DumpTree` and raw byte offsets in `HexView`, displaying real-time ASCII, decimal, binary, and hexadecimal representations [src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java:68-150]().

Sources: [src/com/jpexs/decompiler/flash/gui/hexview/HexView.java:50-142](), [src/com/jpexs/decompiler/flash/gui/dumpview/DumpViewPanel.java:68-150]()

## Header and Tag Info Panels

Metadata inspection and container modifications are managed by `HeaderInfoPanel` and `TagInfoPanel`.

```mermaid
graph TB
    subgraph "Header & Info Panels"
        HeaderInfoPanel["HeaderInfoPanel<br/>src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java"]
        TagInfoPanel["TagInfoPanel<br/>src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java"]
    end
    
    subgraph "Operations"
        SWFHeader["SWF Header Controls<br/>Compression, Version, FrameRate, RECT"]
        HtmlMetadata["HTML Metadata Display<br/>Hyperlinked Tag and Character References"]
    end
    
    HeaderInfoPanel --> SWFHeader
    TagInfoPanel --> HtmlMetadata
```

- **Header Manipulation**: `HeaderInfoPanel` allows editing global SWF parameters including compression methods (`SWFCompression.NONE`, `ZLIB`, `LZMA`), version numbers, frame rates, frame counts, and display boundaries (`RECT`) [src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java:51-128]().
- **Tag Info Inspection**: `TagInfoPanel` presents structured metadata in an HTML-formatted view (`JEditorPane`), supporting interactive hyperlinks to characters and frames (`char`, `frame`, `expand`) [src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java:45-112]().

Sources: [src/com/jpexs/decompiler/flash/gui/HeaderInfoPanel.java:51-128](), [src/com/jpexs/decompiler/flash/gui/TagInfoPanel.java:45-112]()

---

# Page: Easy Editor GUI

# Easy Editor GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/DepthState.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/DepthState.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TweenDetector.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TweenDetector.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TweenRange.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/TweenRange.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle_cs.properties](libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle_cs.properties)
- [src/com/jpexs/decompiler/flash/easygui/CharacterTagTransferHandler.java](src/com/jpexs/decompiler/flash/easygui/CharacterTagTransferHandler.java)
- [src/com/jpexs/decompiler/flash/easygui/CharacterTagTransferable.java](src/com/jpexs/decompiler/flash/easygui/CharacterTagTransferable.java)
- [src/com/jpexs/decompiler/flash/easygui/EasyPanel.java](src/com/jpexs/decompiler/flash/easygui/EasyPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java](src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/FiltersTreeTable.java](src/com/jpexs/decompiler/flash/easygui/FiltersTreeTable.java)
- [src/com/jpexs/decompiler/flash/easygui/FrameSelectionListener.java](src/com/jpexs/decompiler/flash/easygui/FrameSelectionListener.java)
- [src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java](src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java)
- [src/com/jpexs/decompiler/flash/easygui/TabSwitchedListener.java](src/com/jpexs/decompiler/flash/easygui/TabSwitchedListener.java)
- [src/com/jpexs/decompiler/flash/easygui/TimelineBodyPanel.java](src/com/jpexs/decompiler/flash/easygui/TimelineBodyPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/TimelineDepthPanel.java](src/com/jpexs/decompiler/flash/easygui/TimelineDepthPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/TimelinePanel.java](src/com/jpexs/decompiler/flash/easygui/TimelinePanel.java)
- [src/com/jpexs/decompiler/flash/easygui/TimelineTimePanel.java](src/com/jpexs/decompiler/flash/easygui/TimelineTimePanel.java)
- [src/com/jpexs/decompiler/flash/easygui/TimelinedTagListDoableOperation.java](src/com/jpexs/decompiler/flash/easygui/TimelinedTagListDoableOperation.java)
- [src/com/jpexs/decompiler/flash/easygui/UndoManager.java](src/com/jpexs/decompiler/flash/easygui/UndoManager.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/AbstractPropertyField.java](src/com/jpexs/decompiler/flash/easygui/properties/AbstractPropertyField.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/FloatPropertyField.java](src/com/jpexs/decompiler/flash/easygui/properties/FloatPropertyField.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/GradientEditor.java](src/com/jpexs/decompiler/flash/easygui/properties/GradientEditor.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/IntegerPropertyField.java](src/com/jpexs/decompiler/flash/easygui/properties/IntegerPropertyField.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/PropertyEditor.java](src/com/jpexs/decompiler/flash/easygui/properties/PropertyEditor.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/PropertyValidationInterface.java](src/com/jpexs/decompiler/flash/easygui/properties/PropertyValidationInterface.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/TextPropertyField.java](src/com/jpexs/decompiler/flash/easygui/properties/TextPropertyField.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/panels/AbstractPropertiesPanel.java](src/com/jpexs/decompiler/flash/easygui/properties/panels/AbstractPropertiesPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/panels/DocumentPropertiesPanel.java](src/com/jpexs/decompiler/flash/easygui/properties/panels/DocumentPropertiesPanel.java)
- [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java](src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TimelinedMaker.java](src/com/jpexs/decompiler/flash/gui/TimelinedMaker.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/ChangeListener.java](src/com/jpexs/decompiler/flash/gui/generictageditors/ChangeListener.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/linkbreak16.png](src/com/jpexs/decompiler/flash/gui/graphics/linkbreak16.png)
- [src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties](src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/EasyPanel_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/EasyPanel_cs.properties)

</details>



## Purpose and Scope

The Easy Editor GUI provides a simplified, visual WYSIWYG-style editing mode within JPEXS Free Flash Decompiler (FFDec). It allows users to modify SWF documents by manipulating timelines, nesting sprites or buttons, organizing library assets, adjusting instance properties (position, size, color effects, blending, caching), applying bitmap filters, and managing an undo/redo stack without requiring direct manipulation of raw SWF tag structures or low-level ActionScript bytecode.

Sources: `[src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java:90-115]()`, `[src/com/jpexs/decompiler/flash/easygui/EasyPanel.java:32-48]()`

---

## Main Panel Architecture and Component Layout

The Easy Editor interface is structured hierarchically. At the top level, `EasyPanel` manages multiple SWF tabs via `TabSwitcher` [src/com/jpexs/decompiler/flash/easygui/EasyPanel.java:34-48](). Each active SWF document is rendered inside an `EasySwfPanel`, which coordinates the stage preview, library tree, timeline view, and property inspector panels.

```mermaid
graph TD
    EP["EasyPanel"] --> TS["TabSwitcher"]
    TS --> ESP["EasySwfPanel"]
    ESP --> LTT["LibraryTreeTable"]
    ESP --> SP["ImagePanel (stagePanel)"]
    ESP --> TP["TimelinePanel"]
    ESP --> IPP["InstancePropertiesPanel"]
    ESP --> DPP["DocumentPropertiesPanel"]
    ESP --> FTT["FiltersTreeTable"]

    style EP fill:none,stroke:#000,stroke-width:1px
    style ESP fill:none,stroke:#000,stroke-width:1px
    style LTT fill:none,stroke:#000,stroke-width:1px
    style SP fill:none,stroke:#000,stroke-width:1px
    style TP fill:none,stroke:#000,stroke-width:1px
    style IPP fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.4.1: Easy Editor GUI Component Hierarchy*

Sources: `[src/com/jpexs/decompiler/flash/easygui/EasyPanel.java:32-48]()`, `[src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java:90-115]()`

---

## Library Management and Asset Tree

The asset library is presented via `LibraryTreeTable`, which subclasses `JTreeTable` to display characters, symbols, and media items categorized into structured folders (`images`, `graphics`, `shapeTweens`, `texts`, `fonts`, `movieClips`, `buttons`, `sounds`, `videos`) [src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java:61-68](), `[src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:18-26]`.

- **LibraryTreeTableModel**: Resolves SWF tags into hierarchical nodes mapping assets to their identifiers and ActionScript linkage names (`library.header.name`, `library.header.asLinkage`) [src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:28-29]().
- **Drag and Drop**: Supports dropping character tags from the library onto the stage or timeline using `CharacterTagTransferHandler` [src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java:111-112]().
- **Double-Click Action**: Double-clicking a timelined character (such as a sprite or button) switches the active timeline view context to that character (`Timelined`) [src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java:135-137]().

Sources: `[src/com/jpexs/decompiler/flash/easygui/LibraryTreeTable.java:61-142]`, `[src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:16-40]`

---

## Timeline Subsystem

The timeline view is composed of several synchronized sub-panels that render frames, depth layers, keyframes, and tween states.

```mermaid
graph LR
    TP["TimelinePanel"] --> TTP["TimelineTimePanel"]
    TP --> TDP["TimelineDepthPanel"]
    TP --> TBP["TimelineBodyPanel"]
    TBP --> DS["DepthState"]

    style TP fill:none,stroke:#000,stroke-width:1px
    style TTP fill:none,stroke:#000,stroke-width:1px
    style TDP fill:none,stroke:#000,stroke-width:1px
    style TBP fill:none,stroke:#000,stroke-width:1px
    style DS fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.4.2: Timeline Subsystem Data Flow*

### Key Timeline Components
- **TimelinePanel**: Acts as the master container binding horizontal and vertical scrollbars between `TimelineTimePanel`, `TimelineDepthPanel`, and `TimelineBodyPanel` [src/com/jpexs/decompiler/flash/easygui/TimelinePanel.java:43-116]().
- **TimelineTimePanel**: Renders frame numbers, marker ticks, and handles frame selection clicks (`frameSelect(int frame)`) [src/com/jpexs/decompiler/flash/easygui/TimelineTimePanel.java:34-85]().
- **TimelineDepthPanel**: Displays the vertical stack of object depths (`depth`) present in the current frame container.
- **TimelineBodyPanel**: Renders the grid blocks for frames, keyframes, shape tweens (`SHAPE_TWEEN_COLOR`), and motion tweens (`MOTION_TWEEN_COLOR`) [src/com/jpexs/decompiler/flash/easygui/TimelineBodyPanel.java:73-88]().
- **DepthState**: Represents the exact transformation, filter, color effect, and character configuration at a specific depth and frame index [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/DepthState.java:44-115]().

Sources: `[src/com/jpexs/decompiler/flash/easygui/TimelinePanel.java:43-133]`, `[src/com/jpexs/decompiler/flash/easygui/TimelineBodyPanel.java:73-184]`, `[src/com/jpexs/decompiler/flash/easygui/TimelineTimePanel.java:34-63]`, `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/DepthState.java:44-115]`

---

## Properties Inspection and Editing

The properties inspector panel dynamically switches between document-level properties (`DocumentPropertiesPanel`) and instance-level properties (`InstancePropertiesPanel`) depending on current selection on the stage or timeline [src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java:108-113]().

### Instance Properties
- **Position and Size**: `xPropertyField`, `yPropertyField`, `wPropertyField`, and `hPropertyField` bounded between `-8192` and `8192` [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:100-103]().
- **Color Effect**: Alpha, Red, Green, Blue percentage multipliers and additive offset sliders (`CXFORMWITHALPHA`) [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:105-112]().
- **Display Properties**: Visibility checkbox, blending modes (`blendingComboBox`), and bitmap caching (`cacheAsBitmapCheckBox`) [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:124-126]().

Sources: `[src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:98-142]`, `[src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:73-117]`

---

## Filters Editing

Filters applied to display objects are managed through `FiltersTreeTable`, which extends `JTreeTable` to display filter properties hierarchically [src/com/jpexs/decompiler/flash/easygui/FiltersTreeTable.java:91-96]().

- **Supported Filters**: Includes Bevel (`BEVELFILTER`), Blur (`BLURFILTER`), Adjust Color / Color Matrix (`COLORMATRIXFILTER`), Convolution (`CONVOLUTIONFILTER`), Drop Shadow (`DROPSHADOWFILTER`), Glow (`GLOWFILTER`), Gradient Bevel, and Gradient Glow [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:48-56]().
- **Context Operations**: Supports adding, removing, and clearing filters, as well as copying and pasting filter sets via an internal clipboard mechanism (`filterClipboard`) [src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:137-164]().

Sources: `[src/com/jpexs/decompiler/flash/easygui/FiltersTreeTable.java:91-146]`, `[src/com/jpexs/decompiler/flash/easygui/properties/panels/InstancePropertiesPanel.java:133-190]`

---

## Undo Management

Modifications made within the Easy Editor GUI (such as frame insertions, property changes, and transformations) are recorded via an internal `UndoManager` instance [src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java:98-100](). 

- **Doable Operations**: Commands are encapsulated into undoable actions (e.g., `PropertyChangeDoableOperation` `[src/com/jpexs/decompiler/flash/easygui/properties/PropertyChangeDoableOperation.java:1-1]`, `TimelinedTagListDoableOperation` `[src/com/jpexs/decompiler/flash/easygui/TimelinedTagListDoableOperation.java:1-1]`).
- **UI Integration**: Undo and redo buttons (`undoButton`, `redoButton`) dynamically update their tooltips and enabled states based on localized string templates (`undo`, `undo.cannot`, `redo`, `redo.cannot`) [src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:42-45]().

Sources: `[src/com/jpexs/decompiler/flash/easygui/EasySwfPanel.java:90-100]`, `[src/com/jpexs/decompiler/flash/gui/locales/EasyPanel.properties:42-45]`

---

# Page: Media Playback and Preview

# Media Playback and Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SoundImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SoundImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSoundTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSoundTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHead2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHead2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHeadTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHeadTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/SoundTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/SoundTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalSound.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalSound.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalStreamSound.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalStreamSound.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/SoundStreamFrameRange.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/SoundStreamFrameRange.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/NoDecoder.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/NoDecoder.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/SoundFormat.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/SoundFormat.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/MovieBinDataGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/MovieBinDataGenerator.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/types/sound/SoundFormatTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/types/sound/SoundFormatTest.java)
- [src/com/jpexs/decompiler/flash/gui/AdvancedSettingsDialog.java](src/com/jpexs/decompiler/flash/gui/AdvancedSettingsDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SoundTagPlayer.java](src/com/jpexs/decompiler/flash/gui/SoundTagPlayer.java)
- [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java](src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java)
- [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java](src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java)

</details>



## Purpose and Scope

This page documents the technical implementation of media playback, sound rendering, player controls, and the preview exportation subsystem within JPEXS Free Flash Decompiler (FFDec). This subsystem enables interactive viewing and playback of SWF timelines, individual sound assets, morph shapes, video streams, and standalone preview generation for extracted elements.

---

## 1. Media Display and Player Controls Architecture

The playback interface revolves around the `MediaDisplay` contract and the `PlayerControls` Swing user interface component. 

### MediaDisplay Interface

`MediaDisplay` [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:26-89]() defines the abstract lifecycle and viewport operations required for any playable asset or timeline container within the decompiler UI. Implementors (such as SWF display renderers and audio tag players) must support:
- Frame navigation (`getCurrentFrame()`, `getTotalFrames()`, `gotoFrame(int)`) [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:28-46]()
- Playback state management (`play()`, `pause()`, `stop()`, `rewind()`, `isPlaying()`) [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:34-43]()
- Viewport features (`zoom(Zoom)`, `printScreen()`, `getBackgroundColor()`) [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:32-70]()
- Audio and muting controls (`setMuted(boolean)`, `isMutable()`) [src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:80-82]()

### PlayerControls Panel

`PlayerControls` [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:67-639]() is a composite Swing `JPanel` embedded in the UI layout to drive `MediaDisplay` instances. It includes:
- Play/Pause toggle buttons and timeline progress visualization (`JProgressBar`, time/frame labels) [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:69-84]()
- Graphical toggles for Multi-Sample Anti-Aliasing (`msaaButton` bound to `Configuration.useMsaaForDisplay`) [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:161-171]()
- Background color selection (`selectColorButton`) [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:131-158]()
- Snapshot capture (`snapshotButton`) [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:107-180]() and zoom management (`ZoomPanel`) [src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:94-174]()

```mermaid
graph TD
    UI["MainPanel / GUI"] --> PC["PlayerControls"]
    PC -->|Controls Action| MD["MediaDisplay Interface"]
    MD --> STP["SoundTagPlayer"]
    MD --> SWFR["SWF Timeline Renderer"]
    
    subclass[Code Entity Space]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.5.1: Bridge from UI controls to the `MediaDisplay` backend.*

Sources: `src/com/jpexs/decompiler/flash/gui/player/MediaDisplay.java:26-89`, `src/com/jpexs/decompiler/flash/gui/player/PlayerControls.java:67-189`

---

## 2. Sound Playback and Audio Subsystem

Flash sound assets and streaming audio are processed and played back using Java Sound API (`javax.sound.sampled`) integrated via `SoundTagPlayer`.

### Sound Tag Hierarchy

Sound data in SWF files is represented by several tag types implementing the `SoundTag` interface:
- `DefineSoundTag`: Defines an embedded sound character with specific compression formats, sampling rates, and raw byte ranges [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSoundTag.java:43-111]().
- `SoundStreamHeadTag` / `SoundStreamHead2Tag`: Contain sound stream header information for timeline-synchronized streaming audio [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHeadTag.java:46-127](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SoundStreamHead2Tag.java:45-118]().
- `DefineExternalSound` / `DefineExternalStreamSound`: GFX extension tags referencing external audio files (`.wav` or external paths) relative to the SWF [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalSound.java:45-120](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalStreamSound.java:48-124]().

### SoundTagPlayer Implementation

`SoundTagPlayer` implements `MediaDisplay` specifically for audio tags, managing background worker threads (`Sound tag player`), audio line buffering, decoding, and asynchronous microsecond position tracking [src/com/jpexs/decompiler/flash/gui/SoundTagPlayer.java:48-212]().

```mermaid
graph TD
    ST["SoundTag"] -->|Raw Data| STP["SoundTagPlayer"]
    STP -->|Decodes via| SF["SoundFormat"]
    SF -->|Decoder Strategy| DEC["SoundDecoder / MP3Decoder / AdpcmDecoder"]
    DEC -->|PCM Audio| SDL["SourceDataLine"]
    SDL -->|Audio Output| HW["Java Sound Subsystem"]
```
*Figure 3.5.2: Audio decoding and playback pipeline.*

### Sound Formats and Importers

`SoundFormat` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/SoundFormat.java:39-108]() abstracts compression identifiers (`FORMAT_UNCOMPRESSED_NATIVE_ENDIAN`, `FORMAT_ADPCM`, `FORMAT_MP3`, `FORMAT_NELLYMOSER`, `FORMAT_SPEEX`) and supplies appropriate decoding strategies via `getDecoder()` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/SoundFormat.java:145-166](). 

`SoundImporter` handles reading external audio files (such as WAV or MP3 files with ID3 tag stripping) and converting them into valid SWF sound structures [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SoundImporter.java:68-153]().

Sources: `src/com/jpexs/decompiler/flash/gui/SoundTagPlayer.java:48-212`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSoundTag.java:43-196`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/sound/SoundFormat.java:39-166`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SoundImporter.java:68-153`

---

## 3. Frame Preview and Preview Exporter

The `PreviewExporter` class generates standalone SWF preview files for non-scene assets (such as individual shapes, morph shapes, buttons, sprites, and fonts) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java:102-145]().

### Preview Generation Workflow

When a user requests a preview of a complex asset (e.g., a `DefineMorphShapeTag`), `PreviewExporter` constructs a temporary wrapper SWF containing:
1. `SetBackgroundColorTag` and initial header settings [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java:102-115]()
2. Character definition tags required by the asset
3. Timeline control tags (`PlaceObject2Tag`, `ShowFrameTag`) to animate or display the asset over a calculated frame range (defaulting to 2 seconds at 30 FPS for morph shapes) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java:104-110]()
4. Interactive progress bar shapes and playback buttons injected into the timeline via `addControls()` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java:121-145]()

```mermaid
graph LR
    PE["PreviewExporter"] -->|Builds Wrapper SWF| SWF["SWF Container"]
    SWF -->|Defines Asset| TAG["DefineMorphShapeTag / DefineSpriteTag"]
    SWF -->|Ininjects UI| CTRL["addControls() & Progress Bar"]
    CTRL -->|Renders| OUT["Interactive Preview SWF"]
```
*Figure 3.5.3: Preview Exporter architecture for asset visualization.*

Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/PreviewExporter.java:102-145`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRANSLATIONS.md](TRANSLATIONS.md)
- [lib/gif.jar](lib/gif.jar)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/UrlResolver.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/UrlResolver.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PushByteIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PushByteIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PushShortIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PushShortIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ABCException.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ABCException.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/ecma/EcmaScript.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/ecma/EcmaScript.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/IggyIndexBuilder.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/IggyIndexBuilder.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources_cs.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources_cs.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources_zh.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources_zh.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3other_zh.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3other_zh.properties)
- [libsrc/gif/src/net/weiner/kevin/AnimatedGifEncoder.java](libsrc/gif/src/net/weiner/kevin/AnimatedGifEncoder.java)
- [libsrc/gif/src/net/weiner/kevin/LZWEncoder.java](libsrc/gif/src/net/weiner/kevin/LZWEncoder.java)
- [libsrc/gif/src/net/weiner/kevin/NeuQuant.java](libsrc/gif/src/net/weiner/kevin/NeuQuant.java)
- [nsis_locales/Slovak.nsh](nsis_locales/Slovak.nsh)
- [open_with.rc](open_with.rc)
- [resources/ffdec-cli.exe](resources/ffdec-cli.exe)
- [resources/ffdec.exe](resources/ffdec.exe)
- [src/com/jpexs/decompiler/flash/console/ConsoleUrlResolver.java](src/com/jpexs/decompiler/flash/console/ConsoleUrlResolver.java)
- [src/com/jpexs/decompiler/flash/easygui/EasyStrings.java](src/com/jpexs/decompiler/flash/easygui/EasyStrings.java)
- [src/com/jpexs/decompiler/flash/easygui/EasyTagNameResolver.java](src/com/jpexs/decompiler/flash/easygui/EasyTagNameResolver.java)
- [src/com/jpexs/decompiler/flash/gui/AsLinkageDialog.java](src/com/jpexs/decompiler/flash/gui/AsLinkageDialog.java)
- [src/com/jpexs/decompiler/flash/gui/abc/As3ClassLinkageDialog.java](src/com/jpexs/decompiler/flash/gui/abc/As3ClassLinkageDialog.java)
- [src/com/jpexs/decompiler/flash/gui/helpers/CheckResources.java](src/com/jpexs/decompiler/flash/gui/helpers/CheckResources.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/AboutDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ca.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ca.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_de.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_es.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_es.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_it.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_it.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ja.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ja.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_pl.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_pl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_pt_BR.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_pt_BR.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ru.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_ru.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sv.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sv.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_tr.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_tr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/AsLinkageDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/BreakpointListDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/BreakpointListDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/CollectDepthAsSpritesDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/CollectDepthAsSpritesDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertPlaceObjectTypeDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertPlaceObjectTypeDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertShapeTypeDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertShapeTypeDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/EasyPanel_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/EasyPanel_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/FlaExportDialog_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/FlaExportDialog_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/FontEmbedDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/FontEmbedDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/LoadFromMemoryFrame_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/LoadFromMemoryFrame_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_ca.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_ca.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_es.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_es.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_fr.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_fr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_it.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_it.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_nl.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_nl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_pl.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_pl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_pt_BR.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_pt_BR.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_ru.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_ru.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sv.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sv.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_tr.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_tr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/NewFileDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/NewFileDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/SearchDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SelectFramePositionDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/SelectFramePositionDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SelectTagOfTypeDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/SelectTagOfTypeDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/SelectTagPositionDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/SelectTagPositionDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/XmlExportDialog_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/XmlExportDialog_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/ABCExplorerDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/AddClassDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/AddClassDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/As3ClassLinkageDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/DeobfuscationDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/DeobfuscationDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/SelectDoABCDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/SelectDoABCDialog_zh.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/UsageFrame_it.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/UsageFrame_it.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/action/AddScriptDialog_zh.properties)
- [test/com/jpexs/decompiler/flash/gui/AS2ExecuteTask.java](test/com/jpexs/decompiler/flash/gui/AS2ExecuteTask.java)

</details>



This page covers the internationalization (i18n) and localization architecture in JPEXS Free Flash Decompiler (FFDec). The system provides multi-language support for GUI dialogs, core application resources (`AppResources`), P-code documentation translations, resource integrity checking, and the built-in Translator tool.

For information about the overall GUI architecture, see [User Interface](#3). For details about configuration and settings management, see [Configuration and Settings](#2.3).

## Architecture Overview

The internationalization system relies on Java's standard `ResourceBundle` mechanism alongside custom bundle managers. Localization data is separated into property bundles categorized by component type, core strings, and documentation/help files.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserLang["User Language Selection<br/>(e.g., hu, es, zh)"]
        LocalizedStrings["Localized UI Strings & Docs"]
    end

    subgraph "Code Entity Space — com.jpexs.decompiler.flash.locales"
        AppResources["AppResources.java<br/>Core Library Resource Loader"]
        AppProps["AppResources.properties<br/>Base Core Bundles"]
        AppPropsLang["AppResources_XX.properties<br/>Localized Core Bundles"]
    end

    subgraph "Code Entity Space — com.jpexs.decompiler.flash.gui"
        MainFrame["MainFrame_XX.properties<br/>GUI Window Bundles"]
        AdvancedSettings["AdvancedSettingsDialog_XX.properties<br/>Settings Bundles"]
        CheckResources["CheckResources.java<br/>Resource Integrity Checker"]
    end

    UserLang --> AppResources
    AppResources --> AppProps
    AppResources --> AppPropsLang
    AppResources --> LocalizedStrings
    MainFrame --> LocalizedStrings
    AdvancedSettings --> LocalizedStrings
    CheckResources --> AppResources
```

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources.properties:1-1](), [src/com/jpexs/decompiler/flash/gui/helpers/CheckResources.java:1-1]()

## File Organization Structure

Localization assets are split between the core library (`ffdec_lib`) and the main GUI module, adhering to distinct naming conventions based on ISO language codes.

```mermaid
graph TD
    Root["Localization File Repositories"]
    
    subgraph "Core Library Locales"
        LibLocales["libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/"]
        AppRes["AppResources.properties<br/>AppResources_cs.properties, etc."]
        PCodeDocs["docs/pcode/<br/>AS3other_zh.properties, etc."]
    end
    
    subgraph "GUI Application Locales"
        GuiLocales["src/com/jpexs/decompiler/flash/gui/locales/"]
        MainFrameFiles["MainFrame_XX.properties"]
        AdvancedFiles["AdvancedSettingsDialog_XX.properties"]
        DialogFiles["ExportDialog_XX.properties, EasyPanel_XX.properties"]
    end
    
    Root --> LibLocales
    LibLocales --> AppRes
    LibLocales --> PCodeDocs
    
    Root --> GuiLocales
    GuiLocales --> MainFrameFiles
    GuiLocales --> AdvancedFiles
    GuiLocales --> DialogFiles
```

**Sources:** [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/AppResources.properties:1-1](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties:1-1](), [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_hu.properties:1-1]()

## Supported Languages

FFDec supports a wide variety of languages across its GUI and resource bundles, tracked via community contributions:

| Language | Code | MainFrame | AdvancedSettings | Status |
|----------|------|-----------|------------------|--------|
| Hungarian | `hu` | ✓ | ✓ | Complete |
| Spanish | `es` | ✓ | ✓ | Complete |
| French | `fr` | ✓ | ✓ | Complete |
| Chinese | `zh` | ✓ | ✓ | Complete |
| Russian | `ru` | ✓ | ✓ | Complete |
| Swedish | `sv` | ✓ | ✓ | Complete |
| Italian | `it` | ✓ | ✓ | Complete |
| German | `de` | ✓ | Partial | Partial |
| Catalan | `ca` | ✓ | ✓ | Complete |
| Portuguese (BR) | `pt_BR` | ✓ | ✓ | Complete |
| Polish | `pl` | ✓ | ✓ | Complete |
| Dutch | `nl` | ✓ | Partial | Partial |
| Japanese | `ja` | Partial | ✓ | Partial |
| Portuguese | `pt` | ✓ | Partial | Partial |
| Turkish | `tr` | Partial | ✓ | Partial |

**Sources:** [TRANSLATIONS.md:1-25](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties:1-568](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_es.properties:1-141]()

## Property File Structure and Naming Conventions

Property files follow standard Java hierarchical key naming patterns reflecting component structure and namespaces.

### MainFrame Properties

The `MainFrame_XX.properties` files contain localized strings for the main application window menus, status indicators, and tree nodes:

```properties
menu.file = File
menu.file.open = Open...
menu.file.save = Save
menu.file.saveas = Save as...
menu.tools = Tools
menu.tools.searchas = Search all ActionScript...
menu.settings = Settings
menu.settings.language = Change language
```

**Sources:** [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties:15-44]()

### AdvancedSettingsDialog Properties

Configuration dialog items map configuration group names, parameter settings, and tooltips:

```properties
advancedSettings.dialog.title = Advanced Settings
advancedSettings.columns.name = Name
advancedSettings.columns.value = Value
advancedSettings.columns.description = Description
config.group.name.export = Export
config.group.description.export = Export configuration
```

**Sources:** [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_hu.properties:15-22]()

## P-Code Documentation Translations

In addition to UI strings, the decompiler supports localized documentation for ActionScript P-code instructions and bytecode structures. These are stored as separate property resource archives under `docs/pcode/` (e.g., `AS3other_zh.properties`). 

Translating these files is optional and secondary to core UI bundles, allowing developers to read instruction documentation in native languages during P-code disassembly viewing [TRANSLATIONS.md:50-51]().

**Sources:** [TRANSLATIONS.md:50-51](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3other_zh.properties:1-1]()

## The Translator Tool and Resource Checking

FFDec includes a dedicated graphical Translator tool (`translator.exe`, `translator.sh`, or invoked via `java -jar ffdec.jar -translator`) for community contributors to inspect, modify, and add locales [TRANSLATIONS.md:43-48]().

### Resource Integrity Checking

To prevent missing translation keys or malformed property tokens between language updates, the codebase provides resource checking helpers such as `CheckResources.java`. 

```mermaid
graph TD
    subgraph "Resource Validation Workflow"
        CheckRes["CheckResources.java<br/>Main Integrity Task"]
        LoadBase["Load Base AppResources.properties"]
        LoadTarget["Load Localized Bundles (_XX.properties)"]
        CompareKeys["Compare Keys & Missing Tokens"]
        ReportIssues["Log Missing or Extraneous Keys"]
    end

    CheckRes --> LoadBase
    CheckRes --> LoadTarget
    LoadBase --> CompareKeys
    LoadTarget --> CompareKeys
    CompareKeys --> ReportIssues
```

**Sources:** [TRANSLATIONS.md:43-48](), [src/com/jpexs/decompiler/flash/gui/helpers/CheckResources.java:1-1]()

## Special Formatting, Placeholders, and Escaping

The localization system processes runtime formatting rules:

* **Parameter Substitution:** Dynamic tokens use `%count%`, `%time%`, or `%value%`:
  ```properties
  message.rename.renamed = %count% identifiers renamed
  export.finishedin = Exported in %time%
  ```
* **Unicode Escaping:** Non-ASCII characters are explicitly encoded using standard Unicode escape notation:
  ```properties
  menu.file = F\u00e1jl
  menu.file.open = Megnyit\u00e1s...
  ```
* **Line Breaks:** Multi-line confirmation messages use carriage return and line feed characters (`\r\n`):
  ```properties
  message.confirm.experimental = The following procedure may damage the SWF file...\r\nUSE IT AT YOUR OWN RISK.
  ```

**Sources:** [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties:15-116]()

## Configuration and Runtime Integration

Locale selection is tied directly to the application configuration settings (`config.name.locale`). When a user updates the language via the settings dialog or the Translator tool, the choice is persisted, and the resource bundles are reloaded upon application restart.

```mermaid
graph LR
    UserAction["User Selects Language<br/>(menu.settings.language)"] --> ConfigStore["Save to Configuration Settings"]
    ConfigStore --> RestartReq["Application Restart / Reload"]
    RestartReq --> ResourceLoader["AppResources / ResourceBundle Loader"]
    ResourceLoader --> ApplyUI["Update GUI Component Text"]
```

**Sources:** [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_hu.properties:37-37](), [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_sv.properties:101-101]()

---

# Page: ActionScript Decompilation

# ActionScript Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml)
- [libsrc/ffdec_lib/testdata/as3_new/src/Main.as](libsrc/ffdec_lib/testdata/as3_new/src/Main.as)

</details>



The purpose of this section is to provide a high-level overview of the decompilation engine in JPEXS Free Flash Decompiler, which translates low-level AVM1 (ActionScript 1/2) and AVM2 (ActionScript 3) bytecode into readable, high-level ActionScript source code. 

The decompilation pipeline relies on a shared control-flow graph framework (`Graph`, `GraphPart`, and `GraphSource`) that bridges raw instructions to an abstract syntax tree (`GraphTargetItem`), branching into version-specific processors for ActionScript 3 and ActionScript 1/2.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-90](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-51](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-110]()

```mermaid
flowchart TB
    subgraph "ActionScript Decompilation Overview"
        Bytecode["Bytecode (AVM1 / AVM2)"] --> GraphEngine["Graph Control-Flow Framework"]
        GraphEngine --> AVM2Proc["AVM2 Processing (AS3)"]
        GraphEngine --> AS12Proc["ActionScript 1/2 Processing"]
        AVM2Proc --> Deobfuscation["Deobfuscation System"]
        AS12Proc --> Deobfuscation
        Deobfuscation --> SourceGen["ActionScript Source Generation"]
    end
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-90](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-51]()

---

## 4.1. Core Decompilation Engine

The foundational architecture of the decompiler is built around the `Graph` class and its supporting classes (`GraphPart`, `GraphSource`, and `GraphTargetItem`). This control-flow engine transforms linear bytecode streams into basic blocks, detects loops and try-finally structures, and constructs an abstract syntax tree (`GraphTargetItem`) representation of the program logic.

For deep technical details on control-flow analysis, loop structuring, and AST node models, see [Core Decompilation Engine](#4.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-106](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java:28-35]()

---

## 4.2. AVM2 (ActionScript 3) Processing

ActionScript 3 bytecode is stored inside ABC (ActionScript Byte Code) files and processed via `AVM2Graph`. This subsystem handles constant pools, multinames (`FullMultinameAVM2Item`), metadata traits, script packs, and the `AVM2Code` instruction set to reconstruct typed AS3 classes and methods.

For details on ABC parsing, multiname resolution, and AVM2 instruction modeling, see [AVM2 (ActionScript 3) Processing](#4.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-89](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java:43-55]()

---

## 4.3. ActionScript 1/2 Processing

Legacy ActionScript 1 and 2 bytecode (AVM1) uses action records read by `ActionListReader` and processed through `ActionGraph`. This module handles prototype-based object models, function definitions (`ActionDefineFunction`, `ActionDefineFunction2`), class detection (`ActionScript2ClassDetector`), and the ASM P-code assembler.

For details on AVM1 action records, AS2 class reconstruction, and parsers, see [ActionScript 1/2 Processing](#4.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-125](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/as2/ActionScript2ClassDetector.java]()

---

## 4.4. Deobfuscation System

To counteract obfuscation techniques commonly applied to Flash SWF files, the decompiler includes dedicated deobfuscation pipelines. AVM2 utilizes specialized deobfuscators (targeting jumps, registers, getters/setters, and dead code), while AS1/2 relies on `ActionDeobfuscator` and `FastActionList` to clean up control flow and identifier naming.

For details on deobfuscation levels, algorithms, and identifier cleanup, see [Deobfuscation System](#4.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java:308-350](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-110]()

---

# Page: Core Decompilation Engine

# Core Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/FixItemCounterTranslateStack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/FixItemCounterTranslateStack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/InstructionDefinition.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/InstructionDefinition.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/SetTypeIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/SetTypeIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/localregs/GetLocalTypeIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/localregs/GetLocalTypeIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/localregs/SetLocalTypeIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/localregs/SetLocalTypeIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetGlobalSlotIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetGlobalSlotIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetPropertyIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetPropertyIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetSlotIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetSlotIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/InitPropertyIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/InitPropertyIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetPropertyIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetPropertyIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetSlotIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetSlotIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/DupIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/DupIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CoerceAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CoerceAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConvertAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConvertAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/AsciiToCharActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/AsciiToCharActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CharToAsciiActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CharToAsciiActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBAsciiToCharActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBAsciiToCharActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBCharToAsciiActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBCharToAsciiActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBStringLengthActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/MBStringLengthActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StringLengthActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StringLengthActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToIntegerActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToIntegerActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToNumberActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToNumberActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToStringActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ToStringActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/TypeOfActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/TypeOfActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/StringAddActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/StringAddActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDefineLocal.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDefineLocal.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphTargetItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphTargetItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/ScopeStack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/ScopeStack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/TranslateStack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/TranslateStack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/BinaryOpItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/BinaryOpItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/DuplicateItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/DuplicateItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/DuplicateSourceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/DuplicateSourceItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/NotItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/NotItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/TemporaryItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/TemporaryItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/UnaryOpItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/UnaryOpItem.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml)
- [libsrc/ffdec_lib/testdata/as3_new/src/Main.as](libsrc/ffdec_lib/testdata/as3_new/src/Main.as)
- [libsrc/ffdec_lib/testdata/as3_new/src/tests/TestConvert.as](libsrc/ffdec_lib/testdata/as3_new/src/tests/TestConvert.as)

</details>



This document covers the core graph-based decompilation engine that converts Flash bytecode into readable ActionScript source code. The engine forms the foundation for both ActionScript 3 (AVM2) and ActionScript 1/2 decompilation processes. For ActionScript-specific processing details, see [AVM2 (ActionScript 3) Processing](#4.2) and [ActionScript 1/2 Processing](#4.3). For deobfuscation techniques, see [Deobfuscation System](#4.4).

## Architecture Overview

The core decompilation engine is built around a graph-based approach where bytecode instructions are organized into a control flow graph, then systematically translated into high-level programming constructs.

### Core Decompilation Flow

```mermaid
graph TB
    subgraph "Input Processing"
        ByteCode["Bytecode Instructions"] --> GraphSource["GraphSource"]
        Exceptions["Exception Information"] --> GraphSource
    end
    
    subgraph "Graph Construction"
        GraphSource --> makeGraph["makeGraph()"]
        makeGraph --> GraphParts["GraphPart Collection"]
        GraphParts --> populateParts["populateParts()"]
    end
    
    subgraph "Analysis Phase"
        populateParts --> getLoops["getLoops()"]
        getLoops --> LoopDetection["Loop Detection"]
        LoopDetection --> BackEdges["getBackEdges()"]
        BackEdges --> PrecontinueDetection["Precontinue Detection"]
    end
    
    subgraph "Translation Phase"
        PrecontinueDetection --> printGraph["printGraph()"]
        printGraph --> GraphTargetItems["GraphTargetItem List"]
        GraphTargetItems --> PostProcess["Post Processing"]
        PostProcess --> SourceCode["ActionScript Source"]
    end
    
    style GraphSource fill:#f9f9f9
    style GraphTargetItems fill:#f9f9f9
    style SourceCode fill:#e1f5e1
```

**Core Translation Pipeline**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:939-1041]()

## Class Hierarchy

The decompilation engine follows a class hierarchy with `Graph` as the abstract base class and specialized implementations for different ActionScript versions.

### Graph Class Structure

```mermaid
graph TB
    subgraph "Core Classes"
        Graph["Graph<br/>Abstract Base Class"]
        GraphSource["GraphSource<br/>Bytecode Container"]
        GraphPart["GraphPart<br/>Code Block"]
        GraphTargetItem["GraphTargetItem<br/>AST Node"]
    end
    
    subgraph "Specialized Implementations"
        AVM2Graph["AVM2Graph<br/>ActionScript 3"]
        ActionGraph["ActionGraph<br/>ActionScript 1/2"]
        AVM2GraphSource["AVM2GraphSource"]
        ActionGraphSource["ActionGraphSource"]
    end
    
    subgraph "Supporting Classes"
        Loop["Loop<br/>Loop Detection"]
        ThrowState["ThrowState<br/>Exception Handling"]
        TranslateStack["TranslateStack<br/>Stack Simulation"]
    end
    
    Graph --> AVM2Graph
    Graph --> ActionGraph
    GraphSource --> AVM2GraphSource
    GraphSource --> ActionGraphSource
    Graph --> GraphSource
    Graph --> GraphPart
    Graph --> GraphTargetItem
    Graph --> Loop
    Graph --> ThrowState
    Graph --> TranslateStack
```

**Class Hierarchy and Key Components**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:86-170](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:156-239](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:86-170]()

## Core Data Structures

### GraphPart

A `GraphPart` represents a basic block of code with defined entry and exit points. Each part contains:

| Property | Type | Description |
|----------|------|-------------|
| `start` | `int` | Starting instruction index |
| `end` | `int` | Ending instruction index |
| `nextParts` | `List<GraphPart>` | Successor blocks |
| `refs` | `List<GraphPart>` | Predecessor blocks |
| `path` | `TranslateStack` | Stack state at entry |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java:34-65]()

### GraphTargetItem

`GraphTargetItem` represents high-level programming constructs in the Abstract Syntax Tree (AST):

```mermaid
graph LR
    subgraph "Control Flow Items"
        IfItem["IfItem<br/>If statements"]
        WhileItem["WhileItem<br/>While loops"]
        ForItem["ForItem<br/>For loops"]
        SwitchItem["SwitchItem<br/>Switch statements"]
    end
    
    subgraph "Expression Items"
        BinaryOpItem["BinaryOpItem<br/>Binary operations"]
        UnaryOpItem["UnaryOpItem<br/>Unary operations"]
        TernarOpItem["TernarOpItem<br/>Ternary operations"]
    end
    
    subgraph "Statement Items"
        SetTemporaryItem["SetTemporaryItem<br/>Variable assignments"]
        PushItem["PushItem<br/>Stack operations"]
        PopItem["PopItem<br/>Stack operations"]
    end
    
    GraphTargetItem --> IfItem
    GraphTargetItem --> WhileItem
    GraphTargetItem --> ForItem
    GraphTargetItem --> SwitchItem
    GraphTargetItem --> BinaryOpItem
    GraphTargetItem --> UnaryOpItem
    GraphTargetItem --> TernarOpItem
    GraphTargetItem --> SetTemporaryItem
    GraphTargetItem --> PushItem
    GraphTargetItem --> PopItem
```

**GraphTargetItem Hierarchy for AST Representation**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphTargetItem.java:50-150](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:25-82]()

## Translation Process

The core translation method orchestrates the entire decompilation process:

### Phase 1: Graph Construction

```mermaid
graph TB
    subgraph "Graph Building"
        init["init(localData)"] --> makeGraph["makeGraph(code, exceptions)"]
        makeGraph --> heads["List<GraphPart> heads"]
        heads --> populateParts["populateParts(allParts)"]
    end
    
    subgraph "Part Processing"
        populateParts --> setTime["setTime() for ordering"]
        setTime --> setNumblocks["setNumblocks() for structure"]
    end
```

**Graph Construction Phase**

### Phase 2: Loop Analysis

The engine performs sophisticated loop detection to identify control flow patterns:

```mermaid
graph TB
    subgraph "Loop Detection"
        getLoops["getLoops(heads, loops)"] --> BackEdgeDetection["Back Edge Detection"]
        BackEdgeDetection --> LoopClassification["Loop Classification"]
        LoopClassification --> PrecontinueDetection["GraphPrecontinueDetector"]
    end
    
    subgraph "Loop Types"
        WhileLoops["While Loops"]
        DoWhileLoops["Do-While Loops"]
        ForLoops["For Loops"]
        ForInLoops["For-In Loops"]
    end
    
    LoopClassification --> WhileLoops
    LoopClassification --> DoWhileLoops
    LoopClassification --> ForLoops
    LoopClassification --> ForInLoops
```

**Loop Detection and Classification**

### Phase 3: Code Generation

```mermaid
graph TB
    subgraph "Translation"
        printGraph["printGraph(localData, stack, parts)"] --> translatePart["translatePart() for each part"]
        translatePart --> GraphTargetItems["GraphTargetItem generation"]
    end
    
    subgraph "Post Processing"
        GraphTargetItems --> processIfGotos["processIfGotos()"]
        processIfGotos --> processIfs["processIfs()"]
        processIfs --> propagateBreaks["propagateBreaks()"]
        propagateBreaks --> finalProcess["finalProcessAll()"]
    end
```

**Code Generation and Post-Processing**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:939-1041]()

## ActionScript Version Specialization

### AVM2Graph (ActionScript 3)

The `AVM2Graph` class extends the base `Graph` with ActionScript 3 specific features:

- **Exception Handling**: Advanced try-catch-finally processing [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:80-84]()
- **Register Management**: Local register usage tracking [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:63]()
- **Type Coercion**: Automatic type conversion handling [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:52-54]()
- **Scope Stack**: ActionScript 3 scope chain management [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:104]()

### ActionGraph (ActionScript 1/2)

The `ActionGraph` class handles legacy ActionScript features:

- **Function Detection**: Identification of function boundaries using `ActionDefineFunction` and `ActionDefineFunction2` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:47-50]()
- **Register Optimization**: AS1/2 register usage patterns [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:32-34]()
- **Class Detection**: ActionScript 2 class structure recognition via `ActionScript2ClassDetector` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:22]()

```mermaid
graph LR
    subgraph "AS3 Features"
        AVM2Code["AVM2Code"] --> AVM2Graph
        ABCException["ABCException"] --> AVM2Graph
        MethodBody["MethodBody"] --> AVM2Graph
    end
    
    subgraph "AS1/2 Features" 
        ActionList["ActionList"] --> ActionGraph
        ActionDefineFunction["ActionDefineFunction"] --> ActionGraph
        ActionScript2ClassDetector["ActionScript2ClassDetector"] --> ActionGraph
    end
    
    Graph --> AVM2Graph
    Graph --> ActionGraph
```

**ActionScript Version Specializations**

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:21-91](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:22-50]()

## Control Flow Analysis

### Common Part Detection

The engine uses sophisticated algorithms to identify common successors in control flow:

- `getCommonPart()`: Finds the common successor of multiple graph parts
- `getMostCommonPart()`: Used for switch statement detection by finding the most frequent common successor
- `calculateClosedTime()`: Determines node closing order for proper code structure

### Switch Detection

Switch statements are detected through pattern matching:

1. **Pattern Recognition**: Identifies lookup tables and jump patterns
2. **Case Grouping**: Groups related cases with fall-through behavior  
3. **Default Handling**: Manages default case placement and execution

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:551-815]()

## Stack Simulation

The `TranslateStack` class simulates the runtime stack during decompilation:

```mermaid
graph TB
    subgraph "Stack Operations"
        push["push(item)"] --> StackGrowth["Stack Growth"]
        pop["pop()"] --> StackShrink["Stack Shrinkage"]
        peek["peek()"] --> StackInspection["Stack Inspection"]
    end
    
    subgraph "Stack States"
        StackGrowth --> StackState["Current Stack State"]
        StackShrink --> StackState
        StackInspection --> StackState
    end
    
    subgraph "Code Generation"
        StackState --> ExpressionBuilding["Expression Building"]
        ExpressionBuilding --> GraphTargetItems["GraphTargetItem Creation"]
    end
```

**Stack Simulation for Expression Reconstruction**

The stack simulation enables the engine to reconstruct high-level expressions from stack-based bytecode operations, maintaining proper operator precedence and expression nesting.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:965-993](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/TranslateStack.java]()

---

# Page: AVM2 (ActionScript 3) Processing

# AVM2 (ActionScript 3) Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugByteArrayLoadedEvent.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugByteArrayLoadedEvent.as)
- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugConnection.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugConnection.as)
- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugLoader.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugLoader.as)
- [libsrc/debugswf/debug/DOMDocument.xml](libsrc/debugswf/debug/DOMDocument.xml)
- [libsrc/debugswf/debug/META-INF/metadata.xml](libsrc/debugswf/debug/META-INF/metadata.xml)
- [libsrc/debugswf/debug/PublishSettings.xml](libsrc/debugswf/debug/PublishSettings.xml)
- [libsrc/debugswf/debug/bin/SymDepend.cache](libsrc/debugswf/debug/bin/SymDepend.cache)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/CodeStats.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/CodeStats.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorGetSet.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorGetSet.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorJumps.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorJumps.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegisters.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegisters.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegistersOld.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegistersOld.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimpleOld.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimpleOld.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/ConstructIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/ConstructIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/ConstructPropIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/ConstructPropIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewClassIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewClassIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropLexIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropLexIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropVoidIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropVoidIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropertyIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/executing/CallPropertyIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetLexIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/GetLexIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetGlobalSlotIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetGlobalSlotIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetSuperIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/SetSuperIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallMethodAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallMethodAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallPropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallPropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallStaticAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallStaticAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallSuperAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/CallSuperAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructPropAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructPropAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructSuperAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ConstructSuperAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FindPropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FindPropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetPropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetPropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetSlotAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetSlotAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetSuperAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetSuperAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitPropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitPropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/IntegerValueAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/IntegerValueAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/LocalRegAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/LocalRegAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewArrayAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewArrayAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetLocalAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetLocalAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetPropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetPropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetSlotAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetSlotAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetSuperAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/SetSuperAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ThisAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/ThisAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/DeclarationAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/DeclarationAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/TryAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/TryAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/DeletePropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/DeletePropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/EqAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/EqAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/GeAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/GeAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/GtAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/GtAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/InAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/InAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/InstanceOfAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/InstanceOfAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/IsTypeAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/IsTypeAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/LeAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/LeAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/LtAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/LtAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/NeqAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/NeqAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/StrictEqAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/StrictEqAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/StrictNeqAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/operations/StrictNeqAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ScriptInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ScriptInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/CommaExpressionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/CommaExpressionItem.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/AVM2CodeRemoveIgnoredTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/AVM2CodeRemoveIgnoredTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorLocalRegsTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorLocalRegsTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorReplacementsTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorReplacementsTest.java)
- [libsrc/ffdec_lib/testdata/as3_new/src/tests_classes/myvar.as](libsrc/ffdec_lib/testdata/as3_new/src/tests_classes/myvar.as)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebugAdapter.java](src/com/jpexs/decompiler/flash/gui/debugger/DebugAdapter.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebugListener.java](src/com/jpexs/decompiler/flash/gui/debugger/DebugListener.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java](src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java](src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/debug.swf](src/com/jpexs/decompiler/flash/gui/debugger/debug.swf)

</details>



## Purpose and Scope

This document covers the ActionScript 3 (AVM2) processing architecture within the JPEXS Free Flash Decompiler. This includes the ActionScript Bytecode (ABC) file format structure, constant pools, multinames, traits, script packs, the `AVM2Code` instruction set, and the high-level AVM2 item model. 

As a parent page, this document provides a high-level architectural overview of these structures. For detailed information regarding parsing, source generation, index resolution, and the P-code assembler, see [AS3 Compilation and Assembly](#4.2.1). For the core decompilation control-flow graph engine, see [Core Decompilation Engine](#4.1).

---

## ABC File Format and Constant Pools

ActionScript Bytecode (ABC) files serve as the container format for AVM2 instructions, metadata, type definitions, and constant pools. The core structure is represented by the `ABC` class and its associated helper types, such as `MethodBody` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java:68-155]() and constant pool tables.

### ABC Structure and Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ABCContainer["ABC File Container"]
        ConstantPool["Constant Pool Tables"]
        MethodBodyStore["Method Bodies and Code Bytes"]
    end
    
    subgraph "CodeEntitySpace"
        ABC["ABC class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java"]
        AVM2ConstantPool["AVM2ConstantPool class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java"]
        MethodBody["MethodBody class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java"]
    end
    
    ABCContainer --> ABC
    ConstantPool --> AVM2ConstantPool
    MethodBodyStore --> MethodBody
    
    style ABC fill:#e1f5fe
    style AVM2ConstantPool fill:#e1f5fe
    style MethodBody fill:#e1f5fe
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java:68-155]()

---

## Traits and Script Packs

A **Script Pack** represents a collection of traits contained within the same script in an ABC file, capable of holding either a single externally visible definition or multiple definitions (`ScriptPack`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java:87-125](). **Traits** define classes, interfaces, slots, constants, functions, getters, and setters (`Trait`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java:66-172]().

### Trait Hierarchy and Script Pack Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ScriptPackUnit["Script Pack Unit"]
        BaseTrait["Trait Definition"]
        ClassTrait["Class Trait"]
        SlotConstTrait["Slot and Const Trait"]
        MethodTrait["Method, Getter, Setter Trait"]
    end
    
    subgraph "CodeEntitySpace"
        ScriptPack["ScriptPack class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java"]
        Trait["Trait class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java"]
        TraitClass["TraitClass class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java"]
        TraitSlotConst["TraitSlotConst class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java"]
        TraitMethodGetterSetter["TraitMethodGetterSetter class<br/>libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java"]
    end
    
    ScriptPackUnit --> ScriptPack
    BaseTrait --> Trait
    ClassTrait --> TraitClass
    SlotConstTrait --> TraitSlotConst
    MethodTrait --> TraitMethodGetterSetter
    
    TraitClass -- "extends" --> Trait
    TraitSlotConst -- "extends" --> Trait
    TraitMethodGetterSetter -- "extends" --> Trait
    
    style ScriptPack fill:#e1f5fe
    style Trait fill:#e1f5fe
    style TraitClass fill:#e1f5fe
    style TraitSlotConst fill:#e1f5fe
    style TraitMethodGetterSetter fill:#e1f5fe
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java:87-125](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java:66-172](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java:67-78](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java:56-77](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java:49-60]()

---

## AVM2 Instruction Set and Item Model

The low-level instruction stream of a method body is wrapped by `AVM2Code`, which parses raw bytecode into `AVM2Instruction` entries backed by specific `InstructionDefinition` classes [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java:17-45](). During decompilation, these instructions translate into high-level AVM2 item models (`GraphTargetItem`).

### Core Instruction Components

| Component | Description | Location |
|-----------|-------------|----------|
| `AVM2Code` | Instruction container and translator entry point | [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java:17-45]() |
| `AVM2Instruction` | Individual instruction instance with opcode and operands | [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java:32-37]() |
| `InstructionDefinition` | Base class defining behavior, flags, and formatting for opcodes | [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/InstructionDefinition.java]() |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java:17-45]()

---

## AS3 Compilation and Assembly

For details regarding source parsing, AST generation, bytecode emission via `AVM2SourceGenerator`, `ActionScript3Parser`, `AbcIndexing` symbol resolution, and the P-code assembler (`ASM3Parser`), see [AS3 Compilation and Assembly](#4.2.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java]()

---

# Page: AS3 Compilation and Assembly

# AS3 Compilation and Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/jsyntaxpane-0.9.5.jar](lib/jsyntaxpane-0.9.5.jar)
- [libsrc/ffdec_lib/lexers/actionscript3_pcode.flex](libsrc/ffdec_lib/lexers/actionscript3_pcode.flex)
- [libsrc/ffdec_lib/lexers/actionscript3_pcode_hilight.flex](libsrc/ffdec_lib/lexers/actionscript3_pcode_hilight.flex)
- [libsrc/ffdec_lib/lexers/actionscript3_script.flex](libsrc/ffdec_lib/lexers/actionscript3_script.flex)
- [libsrc/ffdec_lib/lexers/actionscript_script.flex](libsrc/ffdec_lib/lexers/actionscript_script.flex)
- [libsrc/ffdec_lib/lexers/text.flex](libsrc/ffdec_lib/lexers/text.flex)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2InstructionFlag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2InstructionFlag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/ConvertF4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/ConvertF4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Lf32x4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Lf32x4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/PushFloat4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/PushFloat4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Sf32x4Ins.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/other/floatsupport/Sf32x4Ins.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/AVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/AVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/RegExpAvm2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/RegExpAvm2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ParsedSymbol.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ParsedSymbol.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolGroup.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolGroup.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/SymbolType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScriptLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScriptLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/SymbolType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/SymbolType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/AbstractDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/AbstractDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeOtherDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As3PCodeOtherDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/docs.css](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/docs.css)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/graphviz/Flasm3Lexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/graphviz/Flasm3Lexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/GraphTextWriter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/GraphTextWriter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/HighlightedTextWriter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/HighlightedTextWriter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightSpecialType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/hilight/HighlightSpecialType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_ca.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_ca.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_cs.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_cs.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_pt_BR.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_pt_BR.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_tr.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_tr.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_zh.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS3_zh.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/text/TextLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/text/TextLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/parser/ConditionLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/parser/ConditionLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSourceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSourceItem.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript3.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/actionscript3.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/flasm3.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/flasm3.flex)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/swftext.flex](libsrc/jsyntaxpane/jsyntaxpane/src/main/jflex/jsyntaxpane/lexers/swftext.flex)

</details>



## Purpose and Scope

This page documents the ActionScript 3 (AS3) compilation, parsing, and assembly infrastructure within `ffdec_lib`. This subsystem is responsible for translating high-level ActionScript 3 source code or low-level AVM2 P-code back into valid ABC (ActionScript Byte Code) structures, method bodies, and constant pool entries [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110]().

---

## Architecture and Compilation Flow

The compilation and assembly pipeline bridges high-level text input to binary AVM2 bytecode structures (`ABC`, `AVM2ConstantPool`, and `MethodBody`).

```mermaid
graph TD
    subcode["Source Code / P-Code Text"] --> lexer["ActionScriptLexer / Flasm3Lexer"]
    lexer --> parser["ActionScript3Parser / ASM3Parser"]
    parser --> ast["AST Model / GraphTargetItem"]
    ast --> resolver["AbcIndexing & PropertyAVM2Item"]
    resolver --> generator["AVM2SourceGenerator"]
    generator --> bytecode["AVM2Instruction List & MethodBody"]
    bytecode --> abc["ABC Container & AVM2ConstantPool"]
```
*Figure 1: High-level compilation and assembly data flow.*

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:1-139`

---

## ActionScript 3 Parsing and AST Generation

High-level AS3 scripts edited by users or imported via script replacement are processed by `ActionScript3Parser`. This parser converts raw character streams into expression and statement representations that inherit from `GraphTargetItem` and `AssignableAVM2Item`.

- **`ActionScript3Parser`**: Implements grammatical rules for AS3 statements, declarations, classes, packages, and expressions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115]().
- **`PropertyAVM2Item`**: Represents property accesses, method calls, and attribute lookups (`object.property`), holding references to namespace qualifiers and scope information [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java:60-140]().
- **`UnresolvedAVM2Item`**: Acts as a placeholder for variables, types, or methods that require deferred symbol resolution against the constant pool [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java:53-118]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java:1-115`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java:60-140`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java:53-118`

---

## AVM2 Bytecode Generation (`AVM2SourceGenerator`)

Once the AST is constructed and symbols are resolved, `AVM2SourceGenerator` translates the graph nodes into linear lists of `AVM2Instruction` objects [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139]().

```mermaid
graph TD
    gen["AVM2SourceGenerator"] --> index["AbcIndexing abcIndex"]
    gen --> emit["Emit AVM2Instruction"]
    emit --> cp["AVM2ConstantPool"]
    emit --> body["MethodBody"]
```
*Figure 2: Bytecode generation relationships.*

- **`AVM2SourceGenerator`**: Implements `SourceGenerator` to traverse target graphs and output stack-based AVM2 opcodes [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139]().
- **Instruction Emission**: Emits specialized instructions such as `JumpIns`, `KillIns`, `PopScopeIns`, and `ConstructSuperIns` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:28-31]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:1-139`

---

## ABC Indexing and Name Resolution

Symbol resolution relies heavily on `AbcIndexing`, which maps classes, scripts, methods, and multinames across ABC files [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:135-138]().

- **`AbcIndexing`**: Provides indexing services to resolve fully qualified names, inherited members, and type dependencies during compilation.
- **`Multiname`**: Represents constant pool entries specifying multi-namespace or qualified identifiers (`QName`, `Multiname`, `TypeName`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java:42-108]().
- **`AVM2ConstantPool`**: Manages constant pools for integers, unsigned integers, doubles, strings, namespaces, namespace sets, and multinames [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java:48-120]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java:133-139`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java:42-108`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java:48-120`

---

## Low-Level P-Code Assembly (`ASM3Parser`)

For direct manipulation of low-level ActionScript 3 assembly (Flasm3 / P-code), `ASM3Parser` parses text representations into instructions and updates method bodies directly [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-64]().

- **`ASM3Parser`**: Parses instruction mnemonics, operands, offsets, and label definitions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110]().
- **`AVM2Instruction`**: Encapsulates an instruction definition (`InstructionDefinition`), operand arrays, and source code positioning [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java:56-108]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/ASM3Parser.java:60-110`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/AVM2Instruction.java:56-108`

---

## Lexers and Tokenization

Both high-level AS3 compilation and low-level P-code assembly depend on lexers generated via JFlex to break character streams into lexical symbols [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-35]().

- **`ActionScriptLexer`**: Tokenizes high-level AS3 scripts, supporting lexical states for strings, XML literals, and identifiers [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-67]().
- **`Flasm3Lexer`**: Scans tokens for AVM2 P-code assembly files and instruction streams [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/pcode/Flasm3Lexer.java:1-50]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScriptLexer.java:30-67`

---

## Script Replacer and Compiler Integration

When replacing scripts in the GUI or via batch workflows, `ffdec_lib` integrates either its internal parser/compiler or external Flex/mxmlc-based toolchains to compile modified source text back into binary ABC blocks contained within `ABCContainerTag` and `ABC` instances [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java:88-160]().

**Sources:**
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java:88-160`

---

# Page: ActionScript 1/2 Processing

# ActionScript 1/2 Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/lexers/actionscript_pcode.flex](libsrc/ffdec_lib/lexers/actionscript_pcode.flex)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PopIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/stack/PopIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/ExceptionAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/clauses/ExceptionAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Action.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Action.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionList.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionList.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionListReader.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionListReader.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/as2/ActionScript2ClassDetector.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/as2/ActionScript2ClassDetector.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/deobfuscation/ActionDeobfuscator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/deobfuscation/ActionDeobfuscator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/flashlite/ActionFSCommand2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/flashlite/ActionFSCommand2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/flashlite/ActionStrictMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/flashlite/ActionStrictMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/As2ClassMemberScope.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/As2ClassMemberScope.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallFunctionActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallFunctionActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallMethodActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallMethodActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CloneSpriteActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CloneSpriteActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DefineLocalActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DefineLocalActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DeleteActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DeleteActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DirectValueActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/DirectValueActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FSCommand2ActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FSCommand2ActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FSCommandActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FSCommandActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FunctionActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FunctionActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetMemberActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetMemberActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetPropertyActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetPropertyActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetURL2ActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetURL2ActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetVariableActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GetVariableActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GotoFrame2ActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/GotoFrame2ActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadMovieActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadMovieActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadMovieNumActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadMovieNumActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadVariablesActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadVariablesActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadVariablesNumActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/LoadVariablesNumActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/NewMethodActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/NewMethodActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/NewObjectActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/NewObjectActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PostDecrementActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PostDecrementActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PostIncrementActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PostIncrementActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintAsBitmapActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintAsBitmapActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintAsBitmapNumActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintAsBitmapNumActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintNumActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/PrintNumActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ReturnActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/ReturnActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetMemberActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetMemberActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetPropertyActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetPropertyActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetVariableActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/SetVariableActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StoreRegisterActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StoreRegisterActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StrictModeActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/StrictModeActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnLoadMovieActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnLoadMovieActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnLoadMovieNumActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnLoadMovieNumActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnresolvedConstantActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/UnresolvedConstantActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/ClassActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/ClassActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/ForInActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/ForInActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/TryActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/TryActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/WithActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/clauses/WithActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/PreDecrementActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/PreDecrementActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/PreIncrementActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/operations/PreIncrementActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParsedSymbol.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParsedSymbol.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/FlasmLexer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/FlasmLexer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScript2Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScript2Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionSourceGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionSourceGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/special/ActionUnknown.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/special/ActionUnknown.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf3/ActionWaitForFrame.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf3/ActionWaitForFrame.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGetProperty.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGetProperty.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGetURL2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGetURL2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGotoFrame2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionGotoFrame2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionIf.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionIf.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionJump.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionJump.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionPush.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionPush.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionRandomNumber.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionRandomNumber.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetProperty.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetProperty.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetVariable.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetVariable.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionWaitForFrame2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionWaitForFrame2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionCallMethod.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionCallMethod.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDefineFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDefineFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionSetMember.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionSetMember.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionWith.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionWith.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf7/ActionDefineFunction2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf7/ActionDefineFunction2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf7/ActionTry.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf7/ActionTry.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As12PCodeDocs.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/docs/As12PCodeDocs.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/PcodeGraphVizExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/PcodeGraphVizExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_cs.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_cs.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_de.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_de.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_sk.properties](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/locales/docs/pcode/AS2_sk.properties)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/AbstractSwfProfile.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/AbstractSwfProfile.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/BioshockSwfProfile.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/BioshockSwfProfile.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/CastleCrashersSwfProfile.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/CastleCrashersSwfProfile.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/SwfProfile.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/SwfProfile.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/SwfProfiles.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/profiles/SwfProfiles.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/profiles/castlecrashers/PixlImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/profiles/castlecrashers/PixlImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SourceGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SourceGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/AnyItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/AnyItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/Helper.java](libsrc/ffdec_lib/src/com/jpexs/helpers/Helper.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ClassesTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ClassesTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2CompilerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2CompilerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ModificationTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ModificationTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2UninitializedFieldsTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2UninitializedFieldsTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/PixlImageAlignmentTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/PixlImageAlignmentTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/PixlImageTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/PixlImageTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfProfileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfProfileTest.java)
- [libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/TestLoader.as](libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/TestLoader.as)
- [libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/testcases/TestReturnInConstructor.as](libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/testcases/TestReturnInConstructor.as)
- [libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/testcases/TestUnpopped.as](libsrc/ffdec_lib/testdata/as2/com/jpexs/flash/test/testcases/TestUnpopped.as)
- [src/com/jpexs/decompiler/flash/gui/graphics/swfprofile16.png](src/com/jpexs/decompiler/flash/gui/graphics/swfprofile16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/swfprofile_castle_crashers16.png](src/com/jpexs/decompiler/flash/gui/graphics/swfprofile_castle_crashers16.png)

</details>



ActionScript 1/2 (AS1/AS2) processing in JPEXS Free Flash Decompiler handles legacy ActionScript bytecode (AVM1) found in older SWF files. This system includes binary action record reading via `ActionListReader`, control flow graph construction via `ActionGraph`, deobfuscation via `ActionDeobfuscator`, structured action model items, AS2 class detection, parsing and source generation via `ActionScript2Parser` and `ActionSourceGenerator`, and P-code assembly via `ASMParser`. For information about ActionScript 3 processing, see [AVM2 (ActionScript 3) Processing](#4.2).

## Architecture Overview

ActionScript 1/2 processing transforms low-level AVM1 action records into structured graphs, AST model items, and readable source code through a comprehensive compiler and decompiler pipeline.

**ActionScript 1/2 Processing Pipeline**
```mermaid
graph TD
    SWF["SWF File"] --> ActionListReader["ActionListReader.readActionList()"]
    ActionListReader --> ActionList["ActionList"]
    ActionList --> ActionDeobfuscator["ActionDeobfuscator.actionListParsed()"]
    ActionDeobfuscator --> ActionGraph["ActionGraph"]
    ActionGraph --> AS2Parser["ActionScript2Parser"]
    AS2Parser --> ActionSourceGenerator["ActionSourceGenerator"]
    ActionSourceGenerator --> SourceCode["AS1/AS2 Source Code"]
    
    ASMParser["ASMParser / FlasmLexer"] --> ActionList
    ActionList --> PcodeExporter["PcodeGraphVizExporter.exportAs12()"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionListReader.java:86-167](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/deobfuscation/ActionDeobfuscator.java:114-143](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/PcodeGraphVizExporter.java:88-92]()

## AVM1 Action Records, ActionListReader, and ActionGraph

AVM1 actions consist of variable-length bytecode instructions (`Action` records) stored within SWF tags such as `DoAction` and `DoInitAction`. 

- **`ActionListReader`**: Responsible for parsing raw action streams from `SWFInputStream` into ordered `ActionList` collections up to `ActionEnd` or stream termination [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionListReader.java:70-135](). It handles timeout wrapping, constant pool indexing, and jump resolution.
- **`ActionGraph`**: Constructs control flow graphs (`Graph`, `GraphPart`) from the flat `ActionList` for advanced structuring loops, conditional blocks, and try-catch-finally clauses.
- **`ActionDeobfuscator`**: Operates on a `FastActionList` representation to eliminate common obfuscation patterns, such as redundant `GetTime` checks, dead code branches, and fake function results [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/deobfuscation/ActionDeobfuscator.java:114-143]().

**AVM1 Reading and Graph Flow**
```mermaid
graph TD
    SWFInputStream["SWFInputStream"] --> ActionListReader["ActionListReader.readActionList()"]
    ActionListReader --> ActionMap["Map<Long, Action> actionMap"]
    ActionMap --> ActionList["ActionList"]
    ActionList --> ActionDeobfuscator["ActionDeobfuscator"]
    ActionDeobfuscator --> FastActionList["FastActionList"]
    FastActionList --> ActionGraph["ActionGraph"]
    ActionGraph --> GraphParts["GraphPart Flow Blocks"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionListReader.java:126-167](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/deobfuscation/ActionDeobfuscator.java:114-143](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/PcodeGraphVizExporter.java:88-92]()

## Action Model Items

When decompiling bytecode, expressions and statements are mapped to concrete subclasses of `ActionItem` and `GraphTargetItem`. Key model items include:

- **`FunctionActionItem`**: Represents function definitions, methods, and closures, storing parameters, register allocations, local variables, and inner functions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FunctionActionItem.java:66-137]().
- **`CallMethodActionItem` / `CallFunctionActionItem`**: Handles method invocations and function calls, managing implicit `this` bindings, getter/setter resolution, and argument lists [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallMethodActionItem.java:42-84]().
- **`DirectValueActionItem`**: Encapsulates literal values, strings, numbers, booleans, `Null`, `Undefined`, and register references pushed via `ActionPush` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionPush.java:67-147]().
- **Clause Items**: Includes `TryActionItem`, `ForInActionItem`, `WithActionItem`, and `ClassActionItem` which represent structured control blocks.

**Action Model Hierarchy**
```mermaid
classDiagram
    class GraphTargetItem {
        <<abstract>>
        +toString(GraphTextWriter writer, LocalData localData)
        +toSource(SourceGeneratorLocalData localData, SourceGenerator generator)
    }
    
    class ActionItem {
        <<abstract>>
    }
    
    class FunctionActionItem {
        +List~GraphTargetItem~ actions
        +List~String~ paramNames
        +Map~Integer, String~ regNames
        +boolean isGetter
        +boolean isSetter
    }
    
    class CallMethodActionItem {
        +GraphTargetItem methodName
        +GraphTargetItem scriptObject
        +List~GraphTargetItem~ arguments
        +boolean isGetter
    }
    
    class DirectValueActionItem {
        +Object value
    }
    
    GraphTargetItem <|-- ActionItem
    ActionItem <|-- FunctionActionItem
    ActionItem <|-- CallMethodActionItem
    ActionItem <|-- DirectValueActionItem
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/FunctionActionItem.java:66-142](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/model/CallMethodActionItem.java:42-84](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionPush.java:67-147]()

## AS2 Class Detection

ActionScript 2 introduced object-oriented programming constructs built on top of prototype chains. The decompiler identifies AS2 classes using helper detectors such as `ActionScript2ClassDetector`, recognizing standard class declaration patterns (e.g., `class ClassName extends SuperClass`), interface definitions, and static initializers encapsulated in `DoInitAction` tags [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Action.java:63-64]().

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Action.java:63-64]()

## ActionScript2Parser and ActionSourceGenerator

### ActionScript2Parser

`ActionScript2Parser` parses ActionScript 1/2 source code strings (or edited scripts in the UI) and compiles them back into low-level action bytecode. It supports standard statements, expressions, control flow, functions, classes, and interfaces.

### ActionSourceGenerator

`ActionSourceGenerator` performs the reverse operation, converting high-level AST `GraphTargetItem` nodes into a sequence of `Action` objects (such as `ActionPush`, `ActionIf`, `ActionJump`, `ActionGetVariable`, and `ActionSetVariable`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionSourceGenerator.java:136-172]().

**Parser and Source Generator Flow**
```mermaid
graph TD
    SourceText["AS1/AS2 Source Code"] --> Parser["ActionScript2Parser"]
    Parser --> AST["GraphTargetItem AST"]
    AST --> SourceGen["ActionSourceGenerator.toSource()"]
    SourceGen --> Actions["List<Action> Bytecode"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionScript2Parser.java:189-314](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/script/ActionSourceGenerator.java:136-172]()

## ASM P-code Assembler

The P-code assembler suite (`ASMParser`, `FlasmLexer`) enables reading and writing textual Flash assembly (Flasm / P-code format). 

- **`ASMParser`**: Parses text assembly files and produces `ActionList` instances containing concrete action instructions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParser.java:17-30]().
- **Localization & P-code Docs**: Documentation and instruction metadata for AS1/2 P-code are mapped via resource bundles like `AS2.properties`.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/parser/pcode/ASMParser.java:17-30]()

---

# Page: Deobfuscation System

# Deobfuscation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SourceGeneratorLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABC.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ClassPath.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2ConstantPool.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Deobfuscation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorGetSet.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorGetSet.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorJumps.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorJumps.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegisters.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegisters.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegistersOld.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorRegistersOld.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimpleOld.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimpleOld.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/InitVectorAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/AVM2SourceGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ActionScript3Parser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/CallAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/ConstructSomethingAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/IndexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespaceItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/NamespacedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/PropertyAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/UnresolvedAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/parser/script/XMLAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/InstanceInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Multiname.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/Namespace.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/ActionItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/ActionItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/FastActionList.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/FastActionList.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/FastActionListIterator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/FastActionListIterator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/enums/GridSnapAccuracy.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/enums/GridSnapAccuracy.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/enums/GuidesSnapAccuracy.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/enums/GuidesSnapAccuracy.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/DottedChain.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/AVM2CodeRemoveIgnoredTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/AVM2CodeRemoveIgnoredTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorLocalRegsTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorLocalRegsTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorReplacementsTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorReplacementsTest.java)
- [src/com/jpexs/decompiler/flash/gui/ColorNames.java](src/com/jpexs/decompiler/flash/gui/ColorNames.java)
- [src/com/jpexs/decompiler/flash/gui/ColorSelectionButton.java](src/com/jpexs/decompiler/flash/gui/ColorSelectionButton.java)
- [src/com/jpexs/decompiler/flash/gui/GridDialog.java](src/com/jpexs/decompiler/flash/gui/GridDialog.java)
- [src/com/jpexs/decompiler/flash/gui/GuidesDialog.java](src/com/jpexs/decompiler/flash/gui/GuidesDialog.java)
- [src/com/jpexs/decompiler/flash/gui/SnappingDialog.java](src/com/jpexs/decompiler/flash/gui/SnappingDialog.java)
- [src/com/jpexs/decompiler/flash/gui/ViewMessages.java](src/com/jpexs/decompiler/flash/gui/ViewMessages.java)
- [src/com/jpexs/decompiler/flash/gui/colordialog/MyColorChooserDialog.java](src/com/jpexs/decompiler/flash/gui/colordialog/MyColorChooserDialog.java)
- [src/com/jpexs/decompiler/flash/gui/colordialog/MyRecentSwatchPanel.java](src/com/jpexs/decompiler/flash/gui/colordialog/MyRecentSwatchPanel.java)
- [src/com/jpexs/decompiler/flash/gui/colordialog/MySwatchChooserPanel.java](src/com/jpexs/decompiler/flash/gui/colordialog/MySwatchChooserPanel.java)
- [src/com/jpexs/decompiler/flash/gui/colordialog/MySwatchPanel.java](src/com/jpexs/decompiler/flash/gui/colordialog/MySwatchPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/ColorChooserDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/ColorChooserDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ColorChooserDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/ColorChooserDialog_cs.properties)

</details>



The Deobfuscation System cleans up obfuscated Flash bytecode and improves readability during decompilation. It handles both ActionScript 1/2 (`ActionDeobfuscator`, `FastActionList`) and ActionScript 3 (AVM2 deobfuscators such as `AVM2DeobfuscatorSimple`, `AVM2DeobfuscatorJumps`, `AVM2DeobfuscatorGetSet`, and `IdentifiersDeobfuscation`), removing common obfuscation patterns, optimizing control flow, and renaming obfuscated identifiers.

For information about the core decompilation engine that processes bytecode before deobfuscation, see [Core Decompilation Engine](#4.1). For details about ActionScript-specific processing after deobfuscation, see [AVM2 (ActionScript 3) Processing](#4.2) and [ActionScript 1/2 Processing](#4.3).

## Architecture Overview

The deobfuscation system consists of component layers that operate on parsed instruction lists and method bodies:

**Deobfuscation System Architecture**
```mermaid
graph TB
    subgraph "Input"
        SWFFile["SWFFile"] --> ActionListReader["ActionListReader"]
        ActionListReader --> ActionList["ActionList"]
        ActionListReader --> AVM2Code["AVM2Code"]
    end
    
    subgraph "Core Deobfuscation Components"
        ActionDeobfuscator["ActionDeobfuscator"]
        AVM2Deobfuscation["AVM2Deobfuscation"] 
        IdentifiersDeobfuscation["IdentifiersDeobfuscation"]
    end
    
    subgraph "AVM2 Deobfuscators"
        AVM2DeobfuscatorSimple["AVM2DeobfuscatorSimple"]
        AVM2DeobfuscatorJumps["AVM2DeobfuscatorJumps"]
        AVM2DeobfuscatorGetSet["AVM2DeobfuscatorGetSet"]
    end
    
    subgraph "Supporting Systems"
        FastActionList["FastActionList"]
    end
    
    ActionList --> ActionDeobfuscator
    AVM2Code --> AVM2Deobfuscation
    AVM2Deobfuscation --> AVM2DeobfuscatorSimple
    AVM2Deobfuscation --> AVM2DeobfuscatorJumps
    AVM2Deobfuscation --> AVM2DeobfuscatorGetSet
    
    ActionDeobfuscator --> FastActionList
    ActionDeobfuscator --> IdentifiersDeobfuscation
    AVM2Deobfuscation --> IdentifiersDeobfuscation
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/AVM2Code.java:23-27](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java:1-53]()

## ActionScript 1/2 Deobfuscation

The `ActionDeobfuscator` class handles deobfuscation of AS1/2 bytecode by removing common obfuscation patterns, expanding pushes, removing unknown/dead code, and optimizing jumps.

### FastActionList Integration

The `FastActionList` class provides fast manipulation capabilities for action lists during deobfuscation passes:
- **Linked Structure**: Actions are stored in an efficient structure for item traversal and modification.
- **Jump Tracking**: Maintains links between jump instructions and targets.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/fastactionlist/FastActionList.java:1-50]()

## ActionScript 3 (AVM2) Deobfuscation

AVM2 bytecode deobfuscation is orchestrated via `AVM2Deobfuscation` and implemented through specialized sub-deobfuscators located in `com.jpexs.decompiler.flash.abc.avm2.deobfuscation`.

### AVM2 Deobfuscation Components

**AVM2 Deobfuscation Pipeline**
```mermaid
graph TB
    subgraph "AVM2 Input"
        MethodBody["MethodBody"] --> AVM2Code["AVM2Code"]
    end
    
    subgraph "Deobfuscators"
        AVM2DeobfuscatorGetSet["AVM2DeobfuscatorGetSet"]
        AVM2DeobfuscatorJumps["AVM2DeobfuscatorJumps"]
        AVM2DeobfuscatorSimple["AVM2DeobfuscatorSimple"]
    end
    
    subgraph "Output"
        OptimizedCode["Cleaned AVM2 Instructions"]
    end
    
    MethodBody --> AVM2Code
    AVM2Code --> AVM2DeobfuscatorGetSet
    AVM2DeobfuscatorGetSet --> AVM2DeobfuscatorJumps
    AVM2DeobfuscatorJumps --> AVM2DeobfuscatorSimple
    AVM2DeobfuscatorSimple --> OptimizedCode
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java:23-27](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java:92-98]()

### Key AVM2 Deobfuscators

| Class | Purpose |
|-------|---------|
| `AVM2DeobfuscatorSimple` | Executes execution simulation within limits (`executionLimit = 30000`) to eliminate dead branches and constant-folded obfuscation ifs. |
| `AVM2DeobfuscatorJumps` | Optimizes redundant jumps and conditional targets. |
| `AVM2DeobfuscatorGetSet` | Normalizes getter and setter invocations. |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/deobfuscation/AVM2DeobfuscatorSimple.java:92-98]()

## Identifier Deobfuscation

The `IdentifiersDeobfuscation` class provides identifier validation and renaming across AS1/2 and AS3 codebases.

### Renaming Strategies and Scope

Identifiers can be renamed using strategies such as:
- `RenameType.TYPENUMBER`: Generates sequentially numbered names (e.g. `_SafeStr_0`, `instance1`).
- `RenameType.RANDOMWORD`: Generates pronounceable random strings using syllable patterns (`FOO_CHARACTERS` and `FOO_JOIN_CHARACTERS`).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/IdentifiersDeobfuscation.java:52-90]()

---

# Page: Asset Processing, Export and Import

# Asset Processing, Export and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java)

</details>



This section provides an overview of the asset processing, export, and import subsystem in JPEXS Free Flash Decompiler. The architecture bridges raw SWF tag data and external file formats, enabling round-trip editing, media extraction, and project conversion.

```mermaid
graph TB
    subgraph "SWF File Core"
        SWF["SWF Container & Tags"]
    end
    
    subgraph "Export Subsystem"
        MediaExport["Media Export System (5.1)<br/>Frame, Shape, Image, Sound, Font, Text"]
        FLAExport["FLA/XFL & IDE Export (5.2)<br/>XFLConverter, FlashDevelop/IntelliJ"]
        ScriptExport["Script Export & Import (5.3)<br/>AS2/AS3 Exporters, Replacers"]
    end
    
    subgraph "Import Subsystem"
        AssetImports["Asset Importers (5.4)<br/>SVG, Shape, Image, Sound, Morph"]
        OtherFormats["XML, AMF & Other Formats (5.5)<br/>SWF<->XML, SOL, Iggy"]
    end
    
    SWF --> MediaExport
    SWF --> FLAExport
    SWF --> ScriptExport
    
    AssetImports --> SWF
    OtherFormats --> SWF
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:117-156](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110]()

## 5.1 Media Export System

The media export subsystem converts individual timeline frames, vector shapes, morph shapes, raster images, audio streams, fonts, text blocks, and binary data into standard formats such as PNG, JPEG, BMP, WEBP, SVG, PDF, TTF, WOFF, WAV, MP3, and FLV. Exporters like `FrameExporter`, `ShapeExporter`, `ImageExporter`, `SoundExporter`, and `TextExporter` manage rendering, scale transformations, and batch output through robust retry tasks and event listeners.

For detailed information, see [Media Export System](#5.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:117-156](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java:58-94](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java:65-86](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java:49-108]()

## 5.2 FLA/XFL Export and IDE Project Export

Flash movies can be exported into rich authoring structures such as Adobe Flash FLA/XFL project formats via `XFLConverter`, which handles shape fixing and asset referencing pipelines. Additionally, complete SWF contents can be exported into external IDE build configurations including FlashDevelop, IntelliJ IDEA, and VSCode projects, as well as standalone SWC libraries and executable project files.

For detailed information, see [FLA/XFL Export and IDE Project Export](#5.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java:48-126]()

## 5.3 Script Export and Import

ActionScript 2 and ActionScript 3 scripts can be extracted, parsed for dependencies, and exported into readable `.as` source text files. Conversely, the script import and replacement framework allows developers to modify source code, compile it using embedded parsers or external compilers like Flex/mxmlc, and re-inject modified ABC blocks or AVM1 action records back into the SWF container.

For detailed information, see [Script Export and Import](#5.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java:54-126]()

## 5.4 Asset Importers

External assets can be imported back into SWF containers using specialized importer utilities. The SVG importer handles path parsing and style mapping to generate vector shapes (`ShapeTag`), while image, sprite, and sound importers convert external bitmap files, audio tracks, and morph shapes into valid SWF character tags with proper geometry and matrix transformations.

For detailed information, see [Asset Importers](#5.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java:58-94]()

## 5.5 XML, AMF and Other Formats

Beyond standard media and scripts, the decompiler supports round-trip translation between SWF files and structured XML representations. It also includes support for parsing AMF0/AMF3 data streams, editing local shared objects (`.sol` files), and converting proprietary binary structures such as the Scaleform Iggy file format.

For detailed information, see [XML, AMF and Other Formats](#5.5).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java:54-159]()

---

# Page: Media Export System

# Media Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/gnujpdf.jar](lib/gnujpdf.jar)
- [libsrc/ffdec_lib/lib/gnujpdf.jar](libsrc/ffdec_lib/lib/gnujpdf.jar)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/FontNormalizer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/FontNormalizer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageTagBufferedImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageTagBufferedImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/XamlExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/XamlExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/XamlExporterStub.zip](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/XamlExporterStub.zip)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/LineStyle.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/LineStyle.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/ShapeExportMode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/modes/ShapeExportMode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/CanvasMorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/CanvasMorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/DefaultSVGMorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/DefaultSVGMorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/IMorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/IMorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/MorphShapeExporterBase.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/MorphShapeExporterBase.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/SVGMorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/morphshape/SVGMorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ShapeExportSettings.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ShapeExportSettings.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/AS3ShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/AS3ShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/BitmapExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/BitmapExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/CanvasShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/CanvasShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/DefaultSVGShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/DefaultSVGShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/IShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/IShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/PathExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/PathExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/SVGShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/SVGShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/ShapeExportData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/ShapeExportData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/ShapeExporterBase.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/ShapeExporterBase.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/XamlShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/XamlShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/morphshape/ShapeForMorphExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/morphshape/ShapeForMorphExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/canvas.js](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/canvas.js)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/exporters/shape/PathExporterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/exporters/shape/PathExporterTest.java)
- [libsrc/gnujpdf/nbproject/project.properties](libsrc/gnujpdf/nbproject/project.properties)
- [libsrc/gnujpdf/src/gnu/jpdf/MyRect.java](libsrc/gnujpdf/src/gnu/jpdf/MyRect.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFAnnot.java](libsrc/gnujpdf/src/gnu/jpdf/PDFAnnot.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFBorder.java](libsrc/gnujpdf/src/gnu/jpdf/PDFBorder.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFCatalog.java](libsrc/gnujpdf/src/gnu/jpdf/PDFCatalog.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFDocument.java](libsrc/gnujpdf/src/gnu/jpdf/PDFDocument.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFEmbeddedFont.java](libsrc/gnujpdf/src/gnu/jpdf/PDFEmbeddedFont.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFFont.java](libsrc/gnujpdf/src/gnu/jpdf/PDFFont.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java](libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java](libsrc/gnujpdf/src/gnu/jpdf/PDFImage.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFInfo.java](libsrc/gnujpdf/src/gnu/jpdf/PDFInfo.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFJob.java](libsrc/gnujpdf/src/gnu/jpdf/PDFJob.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFMask.java](libsrc/gnujpdf/src/gnu/jpdf/PDFMask.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFObject.java](libsrc/gnujpdf/src/gnu/jpdf/PDFObject.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFOutline.java](libsrc/gnujpdf/src/gnu/jpdf/PDFOutline.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPage.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPageList.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPageList.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFPrinterJob.java](libsrc/gnujpdf/src/gnu/jpdf/PDFPrinterJob.java)
- [libsrc/gnujpdf/src/gnu/jpdf/PDFStringHelper.java](libsrc/gnujpdf/src/gnu/jpdf/PDFStringHelper.java)
- [libsrc/gnujpdf/src/gnu/jpdf/RawPrintWriter.java](libsrc/gnujpdf/src/gnu/jpdf/RawPrintWriter.java)
- [libsrc/gnujpdf/src/gnu/jpdf/Test.java](libsrc/gnujpdf/src/gnu/jpdf/Test.java)
- [libsrc/gnujpdf/src/gnu/jpdf/TtfParser.java](libsrc/gnujpdf/src/gnu/jpdf/TtfParser.java)
- [libsrc/ttf/nbproject/project.properties](libsrc/ttf/nbproject/project.properties)
- [src/com/jpexs/decompiler/flash/gui/ExportDialog.java](src/com/jpexs/decompiler/flash/gui/ExportDialog.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/exportall16.png](src/com/jpexs/decompiler/flash/gui/graphics/exportall16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/exportall32.png](src/com/jpexs/decompiler/flash/gui/graphics/exportall32.png)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_hu.properties](src/com/jpexs/decompiler/flash/gui/locales/ExportDialog_hu.properties)

</details>



The Media Export System provides comprehensive export capabilities for frames, shapes, morph shapes, images, sounds, fonts, texts, and binary data from SWF files to various formats. This system consists of specialized exporter classes that handle different media types, each supporting multiple output formats with configurable settings, along with SVG, canvas, bitmap, PDF, and XAML renderers. For ActionScript code export, see [ActionScript Decompilation](#4).

## Core Export Architecture

The export system is built around specialized exporter classes that handle different media types. Each exporter implements a consistent interface for processing SWF elements and generating output files, utilizing configuration classes like `FrameExportSettings` and `ShapeExportSettings` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:111-143]().

```mermaid
graph TB
    subgraph "Export System Core"
        AbortRetryIgnoreHandler["AbortRetryIgnoreHandler<br/>com.jpexs.decompiler.flash.AbortRetryIgnoreHandler"]
        EventListener["EventListener<br/>com.jpexs.decompiler.flash.EventListener"]
        RetryTask["RetryTask<br/>com.jpexs.decompiler.flash.RetryTask"]
    end
    
    subgraph "Media Exporters"
        FrameExporter["FrameExporter<br/>com.jpexs.decompiler.flash.exporters.FrameExporter"]
        ShapeExporter["ShapeExporter<br/>com.jpexs.decompiler.flash.exporters.ShapeExporter"]
        MorphShapeExporter["MorphShapeExporter<br/>com.jpexs.decompiler.flash.exporters.MorphShapeExporter"]
        FontExporter["FontExporter<br/>com.jpexs.decompiler.flash.exporters.FontExporter"]
        SoundExporter["SoundExporter<br/>com.jpexs.decompiler.flash.exporters.SoundExporter"]
        MovieExporter["MovieExporter<br/>com.jpexs.decompiler.flash.exporters.MovieExporter"]
        ImageExporter["ImageExporter<br/>com.jpexs.decompiler.flash.exporters.ImageExporter"]
        TextExporter["TextExporter<br/>com.jpexs.decompiler.flash.exporters.TextExporter"]
        BinaryDataExporter["BinaryDataExporter<br/>com.jpexs.decompiler.flash.exporters.BinaryDataExporter"]
        Font4Exporter["Font4Exporter<br/>com.jpexs.decompiler.flash.exporters.Font4Exporter"]
    end
    
    subgraph "Export Settings"
        FrameExportSettings["FrameExportSettings"]
        ShapeExportSettings["ShapeExportSettings"]
        SoundExportSettings["SoundExportSettings"]
        ImageExportSettings["ImageExportSettings"]
    end
    
    AbortRetryIgnoreHandler --> FrameExporter
    AbortRetryIgnoreHandler --> ShapeExporter
    AbortRetryIgnoreHandler --> SoundExporter
    EventListener --> FrameExporter
    EventListener --> ShapeExporter
    RetryTask --> FrameExporter
    
    FrameExportSettings --> FrameExporter
    ShapeExportSettings --> ShapeExporter
    SoundExportSettings --> SoundExporter
    ImageExportSettings --> ImageExporter
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:111-143](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:72](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java:65]()

## Exporter Classes and Export Modes

Each exporter class handles specific SWF tag types and provides multiple export modes through enum-based configuration [src/com/jpexs/decompiler/flash/gui/ExportDialog.java:138-154]().

### FrameExporter Export Pipeline

```mermaid
graph LR
    Timeline["Timeline/DefineSpriteTag"] --> FrameExporter["com.jpexs.decompiler.flash.exporters.FrameExporter"]
    ButtonTag["ButtonTag"] --> FrameExporter
    FrameExporter --> FrameExportMode["com.jpexs.decompiler.flash.exporters.modes.FrameExportMode"]
    
    subgraph "FrameExportMode Values"
        PNG_MODE["PNG"]
        BMP_MODE["BMP"] 
        GIF_MODE["GIF"]
        AVI_MODE["AVI"]
        SVG_MODE["SVG"]
        CANVAS_MODE["CANVAS"]
        PDF_MODE["PDF"]
        SWF_MODE["SWF"]
        WEBP_MODE["WEBP"]
    end
    
    FrameExportMode --> PNG_MODE
    FrameExportMode --> BMP_MODE
    FrameExportMode --> GIF_MODE
    FrameExportMode --> AVI_MODE
    FrameExportMode --> SVG_MODE
    FrameExportMode --> CANVAS_MODE
    FrameExportMode --> PDF_MODE
    FrameExportMode --> SWF_MODE
    FrameExportMode --> WEBP_MODE
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:115-182](), [src/com/jpexs/decompiler/flash/gui/ExportDialog.java:147]()

### Core Exporter Classes and Supported Tags

| Exporter Class | Input Tag Types | Primary Method | Export Modes |
|----------------|-----------------|----------------|--------------|
| `FrameExporter` | Timeline, DefineSpriteTag, ButtonTag | `exportFrames()` | PNG, BMP, GIF, AVI, SVG, CANVAS, PDF, SWF, WEBP |
| `ShapeExporter` | ShapeTag implementations | `exportShapes()` | SVG, PNG, BMP, CANVAS, SWF, WEBP |
| `MorphShapeExporter` | MorphShapeTag | `exportMorphShapes()` | SVG, PNG_START_END, BMP_START_END, CANVAS, SWF, WEBP_START_END |
| `FontExporter` | FontTag | `exportFonts()` | TTF, WOFF |
| `SoundExporter` | SoundTag | `exportSounds()` | WAV, MP3, FLV |
| `MovieExporter` | DefineVideoStreamTag | `exportMovies()` | FLV |
| `ImageExporter` | ImageTag | `exportImages()` | PNG, JPEG, BMP, WEBP, PNG_GIF_JPEG_ALPHA |
| `TextExporter` | TextTag | `exportTexts()` | PLAIN, FORMATTED, SVG |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java:69](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java]()

## Export Process Flow and Error Handling

The export system implements a robust process with error recovery via `RetryTask` and progress updates through `EventListener` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/RetryTask.java]().

### Standard Export Flow

```mermaid
sequenceDiagram
    participant UI as "MainPanel UI"
    participant Exporter as "FrameExporter"
    participant RetryTask as "RetryTask"
    participant EventListener as "EventListener"
    participant FileSystem as "File System"
    
    UI->>Exporter: exportFrames(handler, outdir, swf, containerId, frames, ...)
    Exporter->>EventListener: handleExportingEvent(type, current, total, name)
    
    loop For each frame/tag
        Exporter->>RetryTask: new RetryTask(exportOperation)
        RetryTask->>RetryTask: Attempt export operation
        alt Success
            RetryTask->>FileSystem: Write output file
        else Failure
            RetryTask->>RetryTask: Retry with AbortRetryIgnoreHandler
        end
    end
    
    Exporter->>EventListener: handleExportedEvent(type, current, total, name)
    Exporter->>UI: Return List<File> exported files
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java]()

### Frame Export Specialized Flow

The `FrameExporter` class handles complex scenarios including subframes, button states, and sprite animations using specialized renderers like `SVGExporter`, `CanvasShapeExporter`, and `PDFGraphics` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:184-260](), [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java]().

```mermaid
graph TD
    InputTags["Input: containerId, frames, settings"] --> FrameExporter["com.jpexs.decompiler.flash.exporters.FrameExporter"]
    FrameExporter --> Timeline["Get Timeline from SWF/Sprite"]
    Timeline --> FrameMode{"Export Mode?"}
    
    FrameMode --> SVG_Path["SVG Export Path"]
    FrameMode --> CANVAS_Path["CANVAS Export Path"] 
    FrameMode --> SWF_Path["SWF Export Path"]
    FrameMode --> Raster_Path["Raster Export Path<br/>(PNG/BMP/GIF/AVI/WEBP)"]
    FrameMode --> PDF_Path["PDF Export Path"]
    
    SVG_Path --> SVGExporter["com.jpexs.decompiler.flash.exporters.commonshape.SVGExporter"]
    CANVAS_Path --> CanvasShapeExporter["com.jpexs.decompiler.flash.exporters.shape.CanvasShapeExporter"]
    SWF_Path --> PreviewExporter["PreviewExporter"]
    Raster_Path --> MyFrameIterator["MyFrameIterator for BufferedImage sequence"]
    PDF_Path --> PDFGraphics["gnu.jpdf.PDFGraphics with font normalization"]
    
    MyFrameIterator --> GIF_AVI{"GIF or AVI?"}
    GIF_AVI --> makeGIF["makeGIF() with AnimatedGifEncoder"]
    GIF_AVI --> makeAVI["makeAVI() with AVIWriter"]
    GIF_AVI --> Individual["Individual PNG/BMP/WEBP files"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:184-260](), [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java]()

## Export Settings and Configuration

Export behavior is controlled through settings objects that specify format, quality, and processing options.

### FrameExportSettings Configuration

```mermaid
classDiagram
    class FrameExportSettings {
        +FrameExportMode mode
        +double zoom
        +boolean transparentBackground
        +int aaScale
        +getFileExtension() String
    }
    
    class FrameExportMode {
        <<enumeration>>
        PNG
        BMP
        GIF
        AVI
        SVG
        CANVAS
        PDF
        SWF
        WEBP
    }
    
    class MyFrameIterator {
        -Timeline tim
        -List~Integer~ fframes
        -EventListener evl
        -boolean usesTransparency
        -Color backgroundColor
        +hasNext() boolean
        +next() BufferedImage
    }
    
    FrameExportSettings --> FrameExportMode
    FrameExporter --> MyFrameIterator : creates for raster exports
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:184-260](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/FrameExportSettings.java]()

## Specialized Export Implementations and Renderers

### Shape and Vector Export Processing

The `ShapeExporter` and `BitmapExporter` process vector shapes with format-specific rendering pipelines, supporting anti-aliased bitmap exports via `AntialiasedBitmapExporter` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/BitmapExporter.java:180-187]().

```mermaid
graph LR
    ShapeTag --> ShapeExporter["com.jpexs.decompiler.flash.exporters.ShapeExporter"]
    ShapeExporter --> ExportMode{"Export Mode"}
    
    ExportMode --> SVG_Export["SVG: SVGExporter.toSVG()"]
    ExportMode --> Raster_Export["PNG/BMP/WEBP: BitmapExporter / SerializableImage"]
    ExportMode --> Canvas_Export["CANVAS: CanvasShapeExporter"]
    ExportMode --> SWF_Export["SWF: PreviewExporter"]
    
    SVG_Export --> SVGFile[".svg file"]
    Raster_Export --> ImageFile[".png/.bmp/.webp file"]
    Canvas_Export --> HTMLBundle[".html + .js + canvas.js"]
    SWF_Export --> SWFFile[".swf file"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:111-175](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/BitmapExporter.java:180-187]()

### Font Export with Fontastic Integration

Font export converts Flash font definitions to standard font formats (`.ttf`, `.woff`) using the `Fontastic` library and `PathExporter` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java:68-177]().

```mermaid
graph TD
    FontTag --> FontExporter["com.jpexs.decompiler.flash.exporters.FontExporter"]
    FontExporter --> ClassicFont["toClassicFont()"]
    ClassicFont --> GlyphShapes["getGlyphShapeTable()"]
    
    GlyphShapes --> Fontastic["fontastic.Fontastic font builder"]
    Fontastic --> PathExporter["com.jpexs.decompiler.flash.exporters.shape.PathExporter for glyph outlines"]
    PathExporter --> FGlyph["fontastic.FGlyph objects"]
    
    FGlyph --> TTF_Build["buildFont() -> TTF"]
    TTF_Build --> TTF_Output[".ttf file"]
    TTF_Build --> WOFF_Convert["google.typography WoffWriter conversion"]
    WOFF_Convert --> WOFF_Output[".woff file"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java:160-185](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/PathExporter.java]()

### PDF and Dual Graphics Rendering

PDF export relies on the bundled `gnujpdf` library via `PDFGraphics`, `PDFDocument`, and `DualPdfGraphics2D`, which mirrors all graphics commands to both an AWT image buffer and the PDF document stream [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java:67-81]().

```mermaid
graph TD
    FrameExporter --> DualPdfGraphics2D["DualPdfGraphics2D"]
    DualPdfGraphics2D --> imageGraphics["Graphics2D (Raster Image)"]
    DualPdfGraphics2D --> pdfGraphics["gnu.jpdf.PDFGraphics (PDF Stream)"]
    pdfGraphics --> PDFDocument["gnu.jpdf.PDFDocument"]
    PDFDocument --> PDFPage["gnu.jpdf.PDFPage"]
    PDFPage --> PDF_Output[".pdf file"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java:67-81](), [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java]()

## Configuration Integration and Class Name Export

The export system integrates with global preferences via `Configuration` to support class-name-based file naming and identifier deobfuscation [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java:111-124]().

### Configuration-Driven Export Behavior

```mermaid
graph TD
    Configuration --> as3ExportNamesUseClassNamesOnly["as3ExportNamesUseClassNamesOnly"]
    Configuration --> autoDeobfuscateIdentifiers["autoDeobfuscateIdentifiers"]
    Configuration --> setFFDecVersionInExportedFont["setFFDecVersionInExportedFont"]
    
    as3ExportNamesUseClassNamesOnly --> ClassNameExport["Use class names for file naming"]
    autoDeobfuscateIdentifiers --> DottedChain["com.jpexs.decompiler.graph.DottedChain.toPrintableString()"]
    setFFDecVersionInExportedFont --> FontMetadata["ApplicationInfo version in font metadata"]
    
    ClassNameExport --> FileNaming["Helper.makeFileName(className + extension)"]
    DottedChain --> DeobfuscatedName["Clean class names"]
    FontMetadata --> ApplicationInfo["ApplicationInfo.shortApplicationVerName"]
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java:111-124](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/ApplicationInfo.java]()

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/BitmapExporter.java](), [libsrc/gnujpdf/src/gnu/jpdf/PDFGraphics.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java](), [src/com/jpexs/decompiler/flash/gui/ExportDialog.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/SVGShapeExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/DualPdfGraphics2D.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/ShapeExporterBase.java](), [src/com/jpexs/decompiler/flash/gui/locales/ExportDialog.properties]()

---

# Page: FLA/XFL Export and IDE Project Export

# FLA/XFL Export and IDE Project Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [lib/flacomdoc.jar](lib/flacomdoc.jar)
- [lib/flacomdoc.license.txt](lib/flacomdoc.license.txt)
- [libsrc/ffdec_lib/lib/flacomdoc.jar](libsrc/ffdec_lib/lib/flacomdoc.jar)
- [libsrc/ffdec_lib/lib/flacomdoc.license.txt](libsrc/ffdec_lib/lib/flacomdoc.license.txt)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/FlashPlayerVersion.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/FlashPlayerVersion.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfFlashDevelopExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfFlashDevelopExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfIntelliJIdeaExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfIntelliJIdeaExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfVsCodeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfVsCodeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/math/BezierEdge.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/math/BezierEdge.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/math/Intersections.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/math/Intersections.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/shapes/ShapeTransformer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/shapes/ShapeTransformer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/shapes/package-info.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/shapes/package-info.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/SoundStreamHeadTypeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/SoundStreamHeadTypeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/EasingDetector.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/EasingDetector.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/FLAVersion.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/FLAVersion.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/MorphShapeFixer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/MorphShapeFixer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/PathArea.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/PathArea.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/ShapeFixer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/ShapeFixer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/SwitchedFillSidesFixer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/SwitchedFillSidesFixer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/SwitchedFillSidesFixerFloat.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/SwitchedFillSidesFixerFloat.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/CreateCertificate.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/CreateCertificate.bat)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/PackageApp.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/PackageApp.bat)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/Packager.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/Packager.bat)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/RunApp.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/RunApp.bat)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/SetupApp.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/SetupApp.bat)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/SetupSDK.bat](libsrc/ffdec_lib/src/com/jpexs/helpers/resource/fd_air/bat/SetupSDK.bat)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/xfl/XFLConverterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/xfl/XFLConverterTest.java)
- [libsrc/ffdec_lib/testdata/morphshape_ease/morphshape_ease/DOMDocument.xml](libsrc/ffdec_lib/testdata/morphshape_ease/morphshape_ease/DOMDocument.xml)
- [libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline.html](libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline.html)
- [libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline.swf](libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline.swf)
- [libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/DOMDocument.xml](libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/DOMDocument.xml)
- [libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/META-INF/metadata.xml](libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/META-INF/metadata.xml)
- [libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/MobileSettings.xml](libsrc/ffdec_lib/testdata/morphshape_timeline/morphshape_timeline/MobileSettings.xml)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



This document details the FLA/XFL export system and IDE project export capabilities in FFDec. It covers conversion of SWF files into editable Adobe Flash/Animate formats via `XFLConverter`, the shape fixing pipeline (`ShapeFixer`), supported FLA versions (`FLAVersion`), and exporting SWF files into development projects for FlashDevelop (`SwfFlashDevelopExporter`), IntelliJ IDEA (`SwfIntelliJIdeaExporter`), and VS Code (`SwfVsCodeExporter`), as well as SWC libraries and executable projectors (`ExeExportMode`).

## Overview

The asset export and conversion pipeline allows compiled SWF files to be transformed back into editable authoring formats or structured software project environments. This functionality enables developers and designers to recover project sources, rebuild assets, or transition legacy applications to modern IDE toolchains.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java:1-216](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfFlashDevelopExporter.java]()

## Supported FLA Versions

FFDec supports exporting to a broad range of legacy and modern FLA and XFL versions via `FLAVersion` and associated configuration options:

| Version | Description | Format |
|---------|-------------|--------|
| CS6 (Default) | Adobe Flash CS6 | FLA/XFL |
| CC | Adobe Animate CC | FLA/XFL |
| CS5.5 | Adobe Flash CS5.5 | FLA/XFL |
| CS5 | Adobe Flash CS5 | FLA/XFL |
| CS4 | Adobe Flash CS4 | FLA/XFL |
| CS3 | Adobe Flash CS3 | FLA/XFL |
| Flash 8 | Macromedia Flash 8 | FLA |
| MX 2004 | Macromedia Flash MX 2004 | FLA |
| MX | Macromedia Flash MX | FLA |
| Flash 5 | Macromedia Flash 5 | FLA |

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/FLAVersion.java](), [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:108-111]()

## XFLConverter and Shape Fixing Pipeline

The core conversion engine is implemented in `XFLConverter`, which inspects the SWF tag list, decomposes timelines, handles fonts and sounds, and generates the XML structure or container for XFL/FLA outputs.

Because SWF and Adobe Animate handle vector geometry and fills differently, complex shapes undergo geometric correction through the shape fixing pipeline (`ShapeFixer`, `MorphShapeFixer`, and `SwitchedFillSidesFixer`).

```mermaid
graph TD
    SWF["SWF Object"] --> XFLConverter["com.jpexs.decompiler.flash.xfl.XFLConverter"]
    XFLConverter --> TimelineProc["Timeline & Symbol Processing"]
    XFLConverter --> ShapePipeline["Shape & MorphShape Pipeline"]
    
    ShapePipeline --> ShapeFixer["com.jpexs.decompiler.flash.xfl.shapefixer.ShapeFixer"]
    ShapePipeline --> MorphShapeFixer["com.jpexs.decompiler.flash.xfl.shapefixer.MorphShapeFixer"]
    ShapePipeline --> FillSidesFixer["com.jpexs.decompiler.flash.xfl.shapefixer.SwitchedFillSidesFixer"]
    
    ShapeFixer --> CleanShape["Normalized XFL Shape XML"]
    MorphShapeFixer --> CleanMorph["Normalized XFL Morph Shape"]
    FillSidesFixer --> FixedSides["Corrected Fill Winding Sides"]
    
    CleanShape --> DomXML["DOMDocument.xml / Library Items"]
    CleanMorph --> DomXML
    FixedSides --> DomXML
```

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java:100-300](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/ShapeFixer.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/shapefixer/MorphShapeFixer.java]()

## SWF Export to IDE Projects and Projectors

Beyond FLA/XFL authoring documents, FFDec can package a SWF file into structured IDE source projects (`FlashDevelop`, `IntelliJ IDEA`, `VS Code`), compiled component libraries (`SWC`), or standalone native executables (`EXE` Projectors).

```mermaid
graph TD
    SWFInput["SWF File / Object"] --> ExporterSelector{"Export Target"}
    
    ExporterSelector -->|"FlashDevelop"| FDExporter["com.jpexs.decompiler.flash.exporters.swf.SwfFlashDevelopExporter"]
    ExporterSelector -->|"IntelliJ IDEA"| IJExporter["com.jpexs.decompiler.flash.exporters.swf.SwfIntelliJIdeaExporter"]
    ExporterSelector -->|"VS Code"| VSExporter["com.jpexs.decompiler.flash.exporters.swf.SwfVsCodeExporter"]
    ExporterSelector -->|"SWC Archive"| SWCExporter["com.jpexs.decompiler.flash.exporters.swf.SwfToSwcExporter"]
    ExporterSelector -->|"EXE Projector"| EXEExporter["com.jpexs.decompiler.flash.exporters.modes.ExeExportMode"]
    
    FDExporter --> FDFiles["FlashDevelop Project Files (.fdp / .as3proj)"]
    IJExporter --> IJFiles["IntelliJ IDEA Module Files (.iml)"]
    VSExporter --> VSFiles["VS Code Workspace & Launch Configs"]
    SWCExporter --> SWCFile["Compiled SWC Library (.swc)"]
    EXEExporter --> EXEFile["Standalone Projector Executable (.exe)"]
```

### IDE Exporter Details
- **FlashDevelop Exporter (`SwfFlashDevelopExporter`)**: Generates project files configured for ActionScript 3 compilation within FlashDevelop or FlashBuilder structures.
- **IntelliJ IDEA Exporter (`SwfIntelliJIdeaExporter`)**: Creates `.iml` module files and project configurations recognizing extracted AS3 source roots and library dependencies.
- **VS Code Exporter (`SwfVsCodeExporter`)**: Produces workspace configurations (`.vscode/settings.json`, `launch.json`) tailored for ActionScript/MXML extensions in Visual Studio Code.
- **SWC Exporter (`SwfToSwcExporter`)**: Bundles symbols, classes, and library definitions into a standard ActionScript SWC component archive.
- **EXE Projector (`ExeExportMode`)**: Wraps the SWF file into a standalone executable player projector for distribution.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfFlashDevelopExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfIntelliJIdeaExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfVsCodeExporter.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToSwcExporter.java](), [src/com/jpexs/decompiler/flash/exporters/modes/ExeExportMode.java]()

## User Interface and CLI Integration

Export actions can be triggered interactively through the Swing user interface or headlessly via the command-line interface (`CommandLineArgumentParser`).

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant MainPanel as "MainPanel / Main"
    participant Converter as "XFLConverter / IDE Exporters"
    participant Disk as "File System"
    
    User->>MainPanel: Request FLA/XFL or IDE Project Export
    MainPanel->>Converter: invoke export routine with Configuration/Settings
    Converter->>Converter: Process timelines, scripts, and geometry fixes
    Converter->>Disk: Write output structure (FLA container, XFL folder, or Project files)
    Disk-->>MainPanel: Completion status
    MainPanel-->>User: Display success message or open output folder
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:398-460](), [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:365-370]()

---

# Page: Script Export and Import

# Script Export and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/RetryTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/RetryTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/OffsetUpdater.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/OffsetUpdater.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/cache/ScriptDecompiledListener.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/cache/ScriptDecompiledListener.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS2ScriptExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS2ScriptExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS3ScriptExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS3ScriptExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportPackTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportPackTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/LinkReportExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/LinkReportExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ScriptExportSettings.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ScriptExportSettings.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToSwcExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToSwcExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcAs3ScriptReplacer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcAs3ScriptReplacer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcRunner.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcRunner.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS2ScriptImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS2ScriptImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS3ScriptImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS3ScriptImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplaceException.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplaceException.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplacerInterface.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplacerInterface.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/converters/TextTypeConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/converters/TextTypeConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPartEdge.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPartEdge.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/GotoItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/GotoItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/LabelItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/LabelItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/ImmediateFuture.java](libsrc/ffdec_lib/src/com/jpexs/helpers/ImmediateFuture.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2DeobfuscatorTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2DeobfuscatorTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ParserTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ParserTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ExportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ExportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileTestBase.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileTestBase.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfXmlExportImportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfXmlExportImportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/TextTypeConverterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/TextTypeConverterTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/flexsdk/As3ScriptReplacerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/flexsdk/As3ScriptReplacerTest.java)
- [src/com/jpexs/decompiler/flash/gui/ConvertTextTypeDialog.java](src/com/jpexs/decompiler/flash/gui/ConvertTextTypeDialog.java)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_de.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_ru.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_ru.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_sl.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_sl.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_tr.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_tr.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_zh.properties](src/com/jpexs/decompiler/flash/gui/locales/ConvertTextTypeDialog_zh.properties)

</details>



## Purpose and Scope

The Script Export and Import subsystem handles the extraction, decompilation, dependency resolution, compilation, and replacement of ActionScript code (AVM1 AS1/AS2 and AVM2 AS3) within SWF files. It also provides text type conversions between static text, editable text, and vector shapes.

---

## 1. ActionScript Exporters

The export framework serializes decompiled ActionScript or P-code into text files or streams. ActionScript 2 scripts are processed by `AS2ScriptExporter`, while ActionScript 3 script packs are processed by `AS3ScriptExporter`. Both utilize `ScriptExportSettings` to configure export modes (`ScriptExportMode`), file structure (single file vs. directory trees), and asset embedding options.

- `AS2ScriptExporter` manages extraction of `ASMSource` items, uninitialized class trait detection, and parallelized worker tasks `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS2ScriptExporter.java:51-222]()`.
- `AS3ScriptExporter` handles ABC script packs, trait methods, MXML integration, and formatting `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS3ScriptExporter.java:123-757]()`.
- `ScriptExportSettings` defines settings such as file extensions, frame script exclusion, and inclusion of all classes `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ScriptExportSettings.java:27-150]()`.

```mermaid
graph TD
    SWF["SWF Container"] -->|Get ASMSources| AS2[AS2ScriptExporter]
    SWF -->|Get ABC ScriptPacks| AS3[AS3ScriptExporter]
    Settings["ScriptExportSettings"] --> AS2
    Settings --> AS3
    AS2 --> Files["Exported .as / .pcode Files"]
    AS3 --> Files
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS2ScriptExporter.java:51-223`(), `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/AS3ScriptExporter.java:123-758`(), `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/settings/ScriptExportSettings.java:27-150`()*

---

## 2. Dependency Parser

`DependencyParser` analyzes namespace references, multinames, and bytecode instruction streams to discover dependencies between scripts, packages, and external classes.

- `parseDependenciesFromNS` extracts package and namespace dependencies from namespace indices `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java:71-117]`.
- `parseDependenciesFromMultiname` recursively inspects multiname structures, parameterizations (such as `Vector.<T>`), and type constraints to build dependency lists `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java:133-145]`.

```mermaid
graph TD
    Multiname["Multiname m"] -->|Inspect Kind| CheckType{m.kind == TYPENAME?}
    CheckType -->|Yes| ParseParams["Parse Generic Parameters"]
    CheckType -->|No| ExtractQName["Extract QName & Namespace"]
    ParseParams --> AddDep["Add Dependency to List"]
    ExtractQName --> AddDep
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java:57-145`()*

---

## 3. Script Importers and Replacers

Script replacement and importation allow modified ActionScript source code to be compiled back into bytecode and injected into an existing SWF file structure.

- `FFDecAs3ScriptReplacer` implements `As3ScriptReplacerInterface` to remove old script packs, calculate new class indices, invoke `ActionScript3Parser.compile`, and update the ABC structure `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java:38-124]`.
- Alternative replacers utilize external compilers (such as `MxmlcAs3ScriptReplacer` interfacing via `MxmlcRunner`).
- `AS3ScriptImporter` and `AS2ScriptImporter` handle importing bulk script files into SWF containers.

```mermaid
graph TD
    Replacer["FFDecAs3ScriptReplacer"] -->|Delete Old ScriptPack| RemoveOld["Remove ScriptInfo & Traits"]
    RemoveOld --> Index["AbcIndexing Select & Refresh"]
    Index --> Compile["ActionScript3Parser.compile()"]
    Compile --> Pack["ABC.pack()"]
    Pack --> MarkModified["Mark Tag Modified"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java:38-124`()*

---

## 4. Text Type Conversion

`TextTypeConverter` facilitates conversions between different Flash text rendering types and vector shape representations.

- `convertStaticText` converts between `DefineText` (version 1) and `DefineText2` (version 2) tags, adjusting color representations (`RGB` vs `RGBA`) `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/converters/TextTypeConverter.java:65-96]`.
- `editTextToStaticText` converts `DefineEditTextTag` instances into static text records by evaluating bounds, offsets, and glyph entries `[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/converters/TextTypeConverter.java:107-157]`.
- Additional conversion routines support converting text tags directly into `DefineShapeTag` or `DefineShape3Tag` geometry.

```mermaid
graph TD
    InputTag["DefineEditTextTag"] -->|Extract Records| Records["List<TEXTRECORD>"]
    Records --> CalculateBounds["Calculate Text Bounds & Matrix"]
    CalculateBounds --> OutputTag["StaticTextTag (DefineText / DefineText2)"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/converters/TextTypeConverter.java:50-157`()*

---

# Page: Asset Importers

# Asset Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/jpexs-jxr-1.0.0.jar](lib/jpexs-jxr-1.0.0.jar)
- [lib/jpexs-jxr.license.txt](lib/jpexs-jxr.license.txt)
- [libsrc/ffdec_lib/lib/jpexs-jxr-1.0.0.jar](libsrc/ffdec_lib/lib/jpexs-jxr-1.0.0.jar)
- [libsrc/ffdec_lib/lib/jpexs-jxr.license.txt](libsrc/ffdec_lib/lib/jpexs-jxr.license.txt)
- [libsrc/ffdec_lib/nbproject/project.xml](libsrc/ffdec_lib/nbproject/project.xml)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/ImageHelper.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/ImageHelper.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ImageImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ImageImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ShapeImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ShapeImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/morphshape/MorphShapeGenerator.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/morphshape/MorphShapeGenerator.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/CubicToQuad.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/CubicToQuad.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgColor.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgColor.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgFill.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgFill.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgGradient.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgGradient.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgGradientUnits.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgGradientUnits.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgInterpolation.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgInterpolation.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLineCap.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLineCap.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLineJoin.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLineJoin.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLinearGradient.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgLinearGradient.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyle.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyle.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyleProperty.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyleProperty.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgTransparentFill.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgTransparentFill.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/TagChangedListener.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/TagChangedListener.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/enums/ImageFormat.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/enums/ImageFormat.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MATRIX.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MATRIX.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/shaperecords/SHAPERECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/shaperecords/SHAPERECORD.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SpriteImporterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SpriteImporterTest.java)
- [nbproject/project.xml](nbproject/project.xml)

</details>



## Purpose and Scope
This page covers the asset import architecture of JPEXS Free Flash Decompiler (`ffdec_lib`). It documents how external files—such as Scalable Vector Graphics (SVG), raster images (PNG, JPEG, GIF, BMP, WebP, JXR), audio tracks, sprites, and morph shapes—are parsed, transformed, and injected into SWF container tags (`Tag`, `ShapeTag`, `ImageTag`, `DefineSpriteTag`, `MorphShapeTag`). It also details style handling, geometric conversions (such as cubic-to-quadratic Bezier transformations), and matrix utility helpers used during asset insertion.

---

## 1. SVG Importer and Style Handling
The SVG import mechanism is centered around `SvgImporter`, which parses SVG XML strings or DOM elements and converts vector paths, styles, fills, strokes, and gradients into native Flash shape structures (`SHAPEWITHSTYLE`, `SHAPERECORD`).

### Architectural Data Flow for SVG Import
```mermaid
graph TD
    A["SVG XML String / InputStream"] -->|Parse XML DOM| B[SvgImporter]
    B -->|Resolve Attributes & CSS| C[SvgStyle]
    C -->|Parse Styles & Colors| D["SvgFill / SvgColor"]
    B -->|Convert Paths & Curves| E[CubicToQuad]
    E -->|Quadratic Bezier Records| F["SHAPEWITHSTYLE (Fill/Line Styles)"]
    F -->|Inject into| G["ShapeTag / MorphShapeTag"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImporter.java`*, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyle.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/CubicToQuad.java`

### Key Classes and Roles
- **`SvgImporter`**: Main entry point (`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImporter.java`) for importing SVG into `ShapeTag`, `MorphShapeTag`, or dual start/end morph shapes. It parses viewBox dimensions, coordinates, and builds fill/line arrays.
- **`SvgStyle`**: Responsible for evaluating CSS rules, inline `style` attributes, presentation attributes, and inheritance (`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyle.java`). It uses `SvgStyleProperty` to validate supported properties and compute resolved colors, opacities, and fill rules.
- **`CubicToQuad`**: Handles conversion of cubic Bezier curves (`C`, `c`, `S`, `s`) found in SVG paths into Flash-compatible quadratic Bezier curves (`CurvedEdgeRecord`), since Flash SWF natively supports only quadratic splines (`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/CubicToQuad.java`).

---

## 2. Shape, Image, Sprite, and Sound Importers
Asset importing spans multiple specialized manager classes that handle format detection, conversion, and timeline integration.

### Importer Hierarchy
```mermaid
classDiagram
    class TagImporter {
        +import()
    }
    class ImageImporter {
        +importImage(ImageTag it, byte[] newData, int tagType)
        +importImageAlpha(ImageTag it, byte[] newData)
    }
    class ShapeImporter {
        +importImage(ShapeTag st, byte[] newData)
        +addImage(Tag st, byte[] newData, int tagType)
    }
    class SpriteImporter {
        +importSprite(DefineSpriteTag spriteTag, InputStream is)
    }

    TagImporter <|-- ImageImporter
    ShapeImporter --> ImageImporter : adds images as fills
    SpriteImporter --> ImageImporter : generates multi-frame sprites from animated media

    classDef default stroke:#000,fill:#fff;
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ImageImporter.java`*, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ShapeImporter.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java`

### Implementation Details
- **`ImageImporter`**: Manages bitmap replacements across various tag types (`DefineBitsTag`, `DefineBitsJPEG2Tag`, `DefineBitsJPEG3Tag`, `DefineBitsJPEG4Tag`, `DefineBitsLosslessTag`, `DefineBitsLossless2Tag`) [`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ImageImporter.java:119-161`](). It auto-detects formats such as BMP, PNG, JPEG, WebP (via `WebPCodec`), and JXR, converting non-native formats into PNG/JPEG streams before insertion.
- **`ShapeImporter`**: Allows importing raster images or SVGs directly into shape fills (`ShapeTag` or `MorphShapeTag`) [`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ShapeImporter.java:71-150`](). It wraps raw image bytes into appropriate image tags (`addImage`) and generates corresponding `SHAPEWITHSTYLE` rectangles and texture mapping coordinates.
- **`SpriteImporter`**: Converts animated containers (GIF, APNG, animated WebP, or sequences of images/SVGs) into multi-frame `DefineSpriteTag` timelines (`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java`). It resamples frame durations to match the target SWF frame rate and inserts `PlaceObject2Tag` and `ShowFrameTag` records.

---

## 3. Morph Shape Generation and Matrix/Geometry Helpers
Morph shapes require generating intermediate geometric states between start and end shapes, relying on helper classes for bounds calculations and coordinate transformation.

### Geometry & Transformation Pipeline
```mermaid
graph LR
    A["Matrix / AffineTransform"] -->|Transform Coordinates| B["RECT / ExportRectangle"]
    B -->|Bounds Calculation| C[SHAPERECORD]
    C -->|Interpolate Edges| D[MorphShapeGenerator]
    D -->|Generate Morph Records| E["DefineMorphShape / DefineMorphShape2Tag"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java`*, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/shaperecords/SHAPERECORD.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/morphshape/MorphShapeGenerator.java`

### Key Utility Classes
- **`Matrix`**: Located in `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java`, this class encapsulates Flash `MATRIX` transformations (`scaleX`, `scaleY`, `rotateSkew0`, `rotateSkew1`, `translateX`, `translateY`). It provides delta and full point transformations, rectangle bounds bounding-box mapping, and interoperability with `AffineTransform` [`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java:29-134`]().
- **`SHAPERECORD` & Bounds**: Provides static methods like `getBounds(...)` to compute precise bounding rectangles (`RECT`) for shape record sequences, factoring in line widths and half-stroke expansions [`libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/shaperecords/SHAPERECORD.java:84-112`]().
- **`MorphShapeGenerator`**: Generates interpolated shape morphing structures between start and end geometries for `DefineMorphShapeTag` and `DefineMorphShape2Tag` variants.

---

## Sources
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImporter.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgStyle.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/CubicToQuad.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ShapeImporter.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/ImageImporter.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Matrix.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/shaperecords/SHAPERECORD.java`

---

# Page: XML, AMF and Other Formats

# XML, AMF and Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/Amf0InputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/Amf0InputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/Amf0OutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/Amf0OutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/DateType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/DateType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/EcmaArrayType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/EcmaArrayType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/XmlDocumentType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf0/types/XmlDocumentType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3OutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3OutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3Value.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3Value.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/ListMap.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/ListMap.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/ObjectTypeSerializeHandler.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/ObjectTypeSerializeHandler.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Traits.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Traits.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/AbstractVectorType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/AbstractVectorType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ArrayType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ArrayType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ByteArrayType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ByteArrayType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/DateType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/DateType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/DictionaryType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/DictionaryType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ObjectType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/types/ObjectType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/amf/amf0/Amf0Exporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/amf/amf0/Amf0Exporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/amf/amf3/Amf3Exporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/amf/amf3/Amf3Exporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/DataType.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/DataType.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharAdvances.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharAdvances.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharIndices.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharIndices.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharKerning.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharKerning.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharOffset.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyCharOffset.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyDeclStrings.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyDeclStrings.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFile.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFile.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader32.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader32.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader64.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader64.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeaderInterface.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeaderInterface.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFont.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFont.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFontTypeInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFontTypeInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyHeader.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyHeader.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyShape.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyShape.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyShapeNode.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyShapeNode.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySubFileEntry.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySubFileEntry.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySwf.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySwf.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyText.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyText.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggySwfBundle.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggySwfBundle.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggyToSwfConvertor.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggyToSwfConvertor.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/SwfShapeToIggyConvertor.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/SwfShapeToIggyConvertor.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/SwfToIggyConvertor.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/SwfToIggyConvertor.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/AbstractDataStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/AbstractDataStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/IggyIndexParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/IggyIndexParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/RandomAccessFileDataStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/RandomAccessFileDataStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/ReadDataStreamInterface.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/ReadDataStreamInterface.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/WriteDataStreamInterface.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/streams/WriteDataStreamInterface.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/amf/amf0/Amf0Importer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/amf/amf0/Amf0Importer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/amf/amf3/Amf3Importer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/amf/amf3/Amf3Importer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImageRendering.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/svg/SvgImageRendering.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/sol/LsoTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/sol/LsoTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FileAttributesTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/FileAttributesTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONEDATA.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONEDATA.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONERECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/ZONERECORD.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/AmfIntegerStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/AmfIntegerStreamTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStreamTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/amf3/Amf3OutputStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/amf/amf3/Amf3OutputStreamTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/importers/amf/amf3/parser/Amf3ImporterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/importers/amf/amf3/parser/Amf3ImporterTest.java)
- [libsrc/ffdec_lib/testdata/sharedobjects/MyClass.as](libsrc/ffdec_lib/testdata/sharedobjects/MyClass.as)
- [libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects.swf](libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects.swf)
- [libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/DOMDocument.xml](libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/DOMDocument.xml)
- [libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/META-INF/metadata.xml](libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/META-INF/metadata.xml)
- [libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/bin/SymDepend.cache](libsrc/ffdec_lib/testdata/sharedobjects/sharedobjects/bin/SymDepend.cache)
- [src/com/jpexs/decompiler/flash/gui/GenericTagPanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagPanel.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/Amf3ValueEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/Amf3ValueEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/BinaryDataEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/BinaryDataEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/BooleanEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/BooleanEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/ColorEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/ColorEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/FloatEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/FloatEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/GenericTagEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/GenericTagEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/NumberEditor.java)
- [src/com/jpexs/decompiler/flash/gui/generictageditors/StringEditor.java](src/com/jpexs/decompiler/flash/gui/generictageditors/StringEditor.java)
- [src/com/jpexs/decompiler/flash/gui/soleditor/SharedObjectsStorage.java](src/com/jpexs/decompiler/flash/gui/soleditor/SharedObjectsStorage.java)

</details>



## Purpose and Scope

This section covers the serialization, deserialization, and translation subsystems for alternate data formats supported by JPEXS Free Flash Decompiler (FFDec). This includes the full serialization roundtrip between binary SWF structures and hierarchical XML documents (`SwfXmlExporter` and `SwfXmlImporter`), binary Action Message Format stream parsing (AMF0/AMF3) alongside Local Shared Object (`.sol`) manipulation, and the Scaleform Iggy file format converter architecture (`IggyFile`, `IggyToSwfConvertor`, and related parsers).

---

## SWF to XML Export and Import

FFDec implements a reflection-driven serialization mechanism to convert complete SWF container objects, tag arrays, and complex internal record structures into a descriptive XML format, and vice versa.

### SWF XML Exporter
The `SwfXmlExporter` class iterates through SWF properties and tags via Java reflection, writing tag hierarchies, headers, scripts, and asset references using `XMLStreamWriter` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java:68-115](). It handles external asset extraction (such as images, sounds, and raw ActionScript source files) alongside the main XML manifest.

### SWF XML Importer
Conversely, `SwfXmlImporter` reads XML representations back into valid `SWF` instances, parsing element trees, attributes, and child tags to reconstruct character IDs, matrix definitions, color transforms, ABC blocks, and shape records [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java:1-139]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["SWF"] -->|"SwfXmlExporter.exportXml()"| B["XML Document + Assets"]
    B -->|"SwfXmlImporter"| C["Reconstructed SWF"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfXmlExporter.java:68-115`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SwfXmlImporter.java:1-139`

---

## AMF Streams and Shared Object (SOL) Editing

Action Message Format (AMF) is used for serializing Flash objects and remote procedure calls. FFDec implements both AMF0 and AMF3 standards, supporting stream reading, writing, and editing of Local Shared Objects (`.sol` files).

### AMF Streams
- `Amf3InputStream` and `Amf3OutputStream` handle data stream encapsulation, object reference tracking, multi-byte integer decoding (e.g., variable-length U32 / `readU32()`), and container type mapping for AMF3 payloads [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStream.java:51-116]().
- `Amf0InputStream` and `Amf0OutputStream` provide equivalent stream translation for legacy AMF0 specifications.

### Shared Object Storage
Local Shared Objects (`.sol`) are managed via `SharedObjectsStorage`, allowing users to inspect, modify, and serialize ActionScript variable maps stored by Flash applications locally.

**Sources:** `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/amf/amf3/Amf3InputStream.java:51-116`, `src/com/jpexs/decompiler/flash/gui/soleditor/SharedObjectsStorage.java`

---

## Iggy File Format Converter

Scaleform Iggy is a proprietary binary UI format. FFDec includes a dedicated parser and converter engine to unpack Iggy containers (`IggyFile`), map their internal structures (`IggySwf`), and translate them into standard SWF movies or extract individual assets like fonts and timelines (`IggyToSwfConvertor`).

### Architecture and Data Flow
- `IggyFile`: Represents the top-level container structure supporting multiple variants (`Variant.X86`, `Variant.X64`, `Variant.X86_LEGACY`), managing sub-file entry tables, headers, and fixups [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFile.java:45-95]().
- `IggySwf`: Manages the embedded movie/library block, maintaining dictionaries, font lists (`IggyFont`), text fields, ABC blocks, and frame labels [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySwf.java:42-111]().
- `IggyToSwfConvertor`: Assembles a standard `SWF` object from parsed Iggy structures, setting up display rectangles, background colors, embedded fonts, sprites, and export timelines [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggyToSwfConvertor.java:58-98]().
- `IggyFlashHeader64`: Implements the 64-bit header specification, tracking segment offsets such as dictionary slot arrays (`off_base`), font ends, and timeline pointers [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader64.java:33-125]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["IggyFile"] -->|"Reads Stream via RandomAccessFileDataStream"| B["IggySwf"]
    B -->|"Extracts Fonts/Texts/Timelines"| C["IggyToSwfConvertor.getSwf()"]
    C -->|"Produces"| D["SWF"]
    B -->|"Header Layout"| E["IggyFlashHeader64"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFile.java:45-95`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggySwf.java:42-111`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/conversion/IggyToSwfConvertor.java:58-98`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/iggy/IggyFlashHeader64.java:33-125`

---

# Page: Debugging System

# Debugging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/flashdebugger.jar](lib/flashdebugger.jar)
- [libsrc/ffdec_lib/lib/flashdebugger.jar](libsrc/ffdec_lib/lib/flashdebugger.jar)
- [src/com/jpexs/decompiler/flash/gui/DebugPanel.java](src/com/jpexs/decompiler/flash/gui/DebugPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java](src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java](src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java](src/com/jpexs/decompiler/flash/gui/DebuggerSession.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java](src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java](src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java)
- [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java](src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)
- [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java](src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java)

</details>



The debugging system provides runtime debugging and inspection capabilities for Flash applications. It supports two main pillars: interactive ActionScript debugging (breakpoints, stack frames, variables, and protocol integration via `lib/flashdebugger.jar`) and runtime debugging instrumentation (SWF debug code injection, loader interception, and SWD generation).

For details on session management, breakpoints, and UI panels, see [ActionScript Debugging](#6.1).
For details on SWF instrumentation, debug.swf sources, and script pack injection, see [Debug Injection and debug.swf](#6.2).

## Architecture Overview

The debugging architecture spans across the FFDec Swing GUI, backend session handlers (`DebuggerHandler` and `DebuggerSession`), and injected ActionScript components running inside the Flash player runtime.

```mermaid
graph TB
    subgraph "FFDec Core & GUI"
        DH["DebuggerHandler<br/>src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java"]
        DS["DebuggerSession<br/>src/com/jpexs/decompiler/flash/gui/DebuggerSession.java"]
        DP["DebugPanel<br/>src/com/jpexs/decompiler/flash/gui/DebugPanel.java"]
        DSP["DebugStackPanel<br/>src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java"]
    end
    
    subgraph "Debugger Protocol Library"
        FD["flashdebugger.jar<br/>com.jpexs.debugger.flash.*"]
    end
    
    subgraph "Injected Runtime & SWF"
        DT["DebuggerTools<br/>src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java"]
        DSWF["debug.swf / libsrc/debugswf"]
    end

    DH --> DS
    DS --> FD
    DP --> DS
    DSP --> DS
    DT --> DSWF
```
Sources: [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:1-203](), [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java:1-185](), [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:1-174](), [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-94](), [lib/flashdebugger.jar:1-10]()

---

## 6.1. ActionScript Debugging

ActionScript debugging in FFDec revolves around `DebuggerHandler` and `DebuggerSession`, which manage active debug connections, execution pausing, step controls, and breakpoint synchronization. The GUI integrates these capabilities through `DebugPanel` (locals, registers, watches, scope chain, and constant pool tables) and `DebugStackPanel` (call stack inspection), communicating via the bundled `lib/flashdebugger.jar` library.

For detailed information on session handling, breakpoint toggling in editors (`DebuggableEditorPane`), variable inspection, and flashdebugger integration, see [ActionScript Debugging](#6.1).

Sources: [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:42-203](), [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java:84-185](), [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:72-174](), [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-176](), [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java:36-115]()

---

## 6.2. Debug Injection and debug.swf

To debug SWF files at runtime, FFDec provides instrumentation tools via `DebuggerTools` and associated utilities. This subsystem injects debugging stubs, replaces loader and trace references, packages runtime components from `libsrc/debugswf`, and generates SWD (SWF Debug) metadata and script pack debug information necessary for the Flash player to map bytecode instructions back to source lines.

For detailed information on SWF instrumentation, the `libsrc/debugswf` ActionScript source tree, debug info injection into `ScriptPacks`, and SWD file generation, see [Debug Injection and debug.swf](#6.2).

Sources: [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java:19-65](), [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java:17-43](), [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java:17-40]()

---

# Page: ActionScript Debugging

# ActionScript Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/flashdebugger.jar](lib/flashdebugger.jar)
- [libsrc/ffdec_lib/lib/flashdebugger.jar](libsrc/ffdec_lib/lib/flashdebugger.jar)
- [src/com/jpexs/decompiler/flash/gui/DebugPanel.java](src/com/jpexs/decompiler/flash/gui/DebugPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java](src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java](src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java](src/com/jpexs/decompiler/flash/gui/DebuggerSession.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java](src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java](src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java)
- [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java](src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)
- [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java](src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java)

</details>



The ActionScript debugging system in JPEXS Free Flash Decompiler (FFDec) provides a comprehensive runtime debugging environment for ActionScript 2 (AS2) and ActionScript 3 (AS3) SWF files. It bridges the decompiled source editors (`DecompiledEditorPane`, `ASMSourceEditorPane`) with the external flash debugger backend (`lib/flashdebugger.jar`), allowing developers to set breakpoints, inspect variables, evaluate registers, navigate call stacks, and control execution flow in real-time.

---

## 1. Debugger Handler and Session Architecture

The core runtime state of the debugging system is managed by `DebuggerHandler`, which acts as a central registry and connection listener for active debugging sessions represented by `DebuggerSession` instances [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:42-46](). 

`DebuggerHandler` implements various listener interfaces (`ConnectionListener`, `BreakListener`, `TraceListener`, `ErrorListener`, `FrameChangeListener`, `SessionSelectionListener`) to broadcast debugging events across the UI [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:74-106](). Each `DebuggerSession` maintains the protocol-level connection to an instrumented SWF instance running inside a Flash Player environment equipped with debugging hooks.

```mermaid
graph TB
    subgraph "Natural Language: Debugger Manager & State"
        Handler["DebuggerHandler Registry"]
        Session["DebuggerSession State"]
    end

    subgraph "Code Entity Space: com.jpexs.decompiler.flash.gui"
        DH["DebuggerHandler.java"] -->|Manages list of| DS["DebuggerSession.java"]
        DH -->|Notifies| BL["DebuggerHandler.BreakListener"]
        DH -->|Notifies| CL["DebuggerHandler.ConnectionListener"]
        DH -->|Notifies| FCL["DebuggerHandler.FrameChangeListener"]
        DS -->|Wraps connection| DC["com.jpexs.debugger.flash.DebuggerConnection"]
    end

    Handler --- DH
    Session --- DS
```
*Diagram 1: Bridging Debugger Concepts to Code Entities (`DebuggerHandler` and `DebuggerSession`)*

Sources: [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:42-108](), [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java:84-154]()

---

## 2. Breakpoints and Execution Flow Control

Breakpoints are managed hierarchically across SWF containers, scripts, and line numbers. When a user toggles a breakpoint inside a `DebuggableEditorPane` (or its subclass `DecompiledEditorPane`), the editor interacts directly with `Main` and the active `DebuggerSession` to register or unregister the breakpoint.

```mermaid
graph TD
    subgraph "Natural Language: Breakpoint Workflow"
        UserAction["User Clicks Ruler in Editor"]
        Validation["Verify Line against ABC / Bytecode"]
        Communication["Transmit Breakpoint to Debugger Session"]
    end

    subgraph "Code Entity Space: Editor & Debugger Classes"
        DEP["DebuggableEditorPane.java"] -->|toggled(int line)| MainToggle["Main.toggleBreakPoint()"]
        MainToggle -->|Checks Validity| CheckVal["Main.isBreakPointValid()"]
        CheckVal -->|Adds Marker| Marker["DebuggableEditorPane.BREAKPOINT_MARKER"]
        DS["DebuggerSession.java"] -->|InSetBreakpoint / InBreakAtExt| FlashRuntime["Flash Player Debugger Protocol"]
    end

    UserAction --- DEP
    Validation --- CheckVal
    Communication --- DS
```
*Diagram 2: Breakpoint Interaction Flow (`DebuggableEditorPane` to `DebuggerSession`)*

`DebuggableEditorPane` handles visual markers such as `BREAKPOINT_MARKER`, `IP_MARKER` (Instruction Pointer), `INVALID_BREAKPOINT_MARKER`, and `STACK_MARKER` to paint lines in the editor gutter and text area [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java:36-73]().

Sources: [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java:36-165]()

---

## 3. Variables, Registers, and Call Stack Panels

When execution pauses at a breakpoint, the UI panels populate with runtime data retrieved from the debug session:
- **`DebugPanel`**: Houses tabbed interfaces for local variables, registers, watches, scope chains, constant pools, and trace logs [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:72-110](). It utilizes `ABCPanel.VariablesTableModel` to render hierarchical variable trees with type flags and values [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:178-181]().
- **`DebugStackPanel`**: Listens to `FrameChangeListener` and `BreakListener` events to render the current call stack [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-94](). Double-clicking a row in the stack table navigates the editor to the corresponding file, line, and SWF context [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:161-171]().

Sources: [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:72-110](), [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-94]()

---

## 4. Flashdebugger Library Integration

FFDec relies on the bundled `lib/flashdebugger.jar` library to implement the lower-level socket server and message parsing protocol required to communicate with Adobe Flash Player's debugging interface [libsrc/flashdebugger.jar:1-9]().

```mermaid
graph LR
    subgraph "Flash Debugger Integration"
        JAR["lib/flashdebugger.jar"] -->|Main Class| Dbg["com.jpexs.debugger.flash.Debugger"]
        Dbg -->|Handles Connections| Conn["DebuggerConnection"]
        Conn -->|Inbound Messages| InMsgs["com.jpexs.debugger.flash.messages.in.*"]
        Conn -->|Outbound Messages| OutMsgs["com.jpexs.debugger.flash.messages.out.*"]
    end
```

Sources: [libsrc/flashdebugger.jar:1-74]()

---

# Page: Debug Injection and debug.swf

# Debug Injection and debug.swf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugByteArrayLoadedEvent.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugByteArrayLoadedEvent.as)
- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugConnection.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugConnection.as)
- [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugLoader.as](libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugLoader.as)
- [libsrc/debugswf/debug/DOMDocument.xml](libsrc/debugswf/debug/DOMDocument.xml)
- [libsrc/debugswf/debug/META-INF/metadata.xml](libsrc/debugswf/debug/META-INF/metadata.xml)
- [libsrc/debugswf/debug/PublishSettings.xml](libsrc/debugswf/debug/PublishSettings.xml)
- [libsrc/debugswf/debug/bin/SymDepend.cache](libsrc/debugswf/debug/bin/SymDepend.cache)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ScriptInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/ScriptInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebugAdapter.java](src/com/jpexs/decompiler/flash/gui/debugger/DebugAdapter.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebugListener.java](src/com/jpexs/decompiler/flash/gui/debugger/DebugListener.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java](src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java](src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java)
- [src/com/jpexs/decompiler/flash/gui/debugger/debug.swf](src/com/jpexs/decompiler/flash/gui/debugger/debug.swf)

</details>



## Purpose and Scope

This page documents the runtime debugging and debug injection subsystem of JPEXS Free Flash Decompiler. It covers the server-side management provided by `DebuggerTools` and `Debugger`, the client-side ActionScript payload bundled in `libsrc/debugswf` (`DebugLoader.as`, `DebugConnection.as`), and how debug metadata and class overrides are injected into Flash SWF binaries and ABC (ActionScript Bytecode) structures to enable live inspection and interception.

Sources: [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:43-48](), [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java:39-43]()

---

## 1. Debugger Architecture and `DebuggerTools`

The `DebuggerTools` class serves as the central manager for detecting, validating, and injecting debugging routines into a target `SWF` container [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:43-69](). 

### Script Pack Inspection

The decompiler identifies whether a SWF already contains debugging infrastructure by scanning all ABC container tags for the reserved debugger package namespace `com.jpexs.decompiler.flash.debugger` [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:47-69](). 

- `getDebuggerScriptPack(SWF swf)`: Iterates over all `ABCContainerTag` items in the `SWF`, retrieves their `ABC` structures, and queries `getScriptPacks()` to locate classes matching the debugger package pattern [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:51-65]().
- `hasDebugger(SWF swf)`: Returns a boolean indicating whether a valid debugger script pack is present [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:67-69]().

### Debug Loader Injection (`injectDebugLoader`)

When debugging is initiated, `injectDebugLoader(SWF swf)` mutates the constant pool and multinames of all non-debugger ABC blocks in the SWF [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:90-156](). It reroutes standard runtime calls (such as `flash.display.Loader` and utility reflection methods) to point to the injected debugger replacements (`DebugLoader`, `debugGetDefinitionByName`, etc.) [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:90-156]().

```mermaid
graph TD
    SWFContainer[SWF] --> ABCList[ABCContainerTag List]
    ABCList --> ScanABC["ABC.getScriptPacks()"]
    ScanABC --> CheckPkg{Is com.jpexs.decompiler.flash.debugger?}
    CheckPkg -- Yes --> FoundDebugger[ScriptPack found]
    CheckPkg -- No --> NormalABC[Standard ABC Block]
    FoundDebugger --> Inject["DebuggerTools.injectDebugLoader()"]
    NormalABC --> MutateConstantPool["Rewrite QName/Multiname targets to DebugLoader"]
```
*Sources: [src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java:51-156]()*

---

## 2. ActionScript Side: `libsrc/debugswf`

The runtime component of the debugging system resides in `libsrc/debugswf`, containing ActionScript 3 source files compiled into `debug.swf`. 

### Key Components

- `DebugLoader.as`: Replaces standard `flash.display.Loader` instances at runtime. It intercepts loaded SWF/asset bytes, allowing the decompiler to inspect, log, or modify incoming code and media dynamically.
- `DebugConnection.as`: Manages the TCP/socket connection back to the decompiler's debug server, transmitting runtime events, variable dumps, and byte arrays according to the debug wire protocol.

Sources: [libsrc/debugswf/com/jpexs/decompiler/flash/debugger/DebugLoader.as:1-1](), [src/com/jpexs/debugswf/com/jpexs/decompiler/flash/debugger/DebugConnection.as:1-1]()

---

## 3. Server-Side Socket Communication (`Debugger.java`)

The `Debugger` class implements a background server handler that listens for incoming socket connections from the injected `debug.swf` running inside the Flash Player [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java:39-82]().

### Message Protocol Types

The `DebugHandler` inner thread parses incoming byte streams from the Flash Player client and processes distinct protocol message types [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java:41-54,73-185]().

| Constant ID | Value Name | Description |
| :--- | :--- | :--- |
| `0` | `MSG_STRING` | General string logging and console output |
| `1` | `MSG_LOADER_URL` | Notification of a URL being loaded by the application |
| `2` | `MSG_LOADER_BYTES` | Raw byte array transmission of a loaded SWF/asset |
| `3` | `MSG_DUMP_BYTEARRAY` | Dumps content of a requested `ByteArray` object |
| `4` | `MSG_REQUEST_BYTEARRAY` | Requests specific byte data from the debug server |
| `5` | `MSG_LOADER_URL_INFO` | Extended metadata about URL loading operations |
| `6` | `MSG_LOADER_MODIFY_BYTES` | Interception hook to modify asset bytes on the fly |

```mermaid
graph TD
    FlashPlayer["Flash Player (debug.swf)"] -->|"TCP Socket (Socket/ServerSocket)"| DebugHandler["Debugger.DebugHandler"]
    DebugHandler --> ReadType["readType(InputStream is)"]
    ReadType --> SwitchType{Message Type ID}
    SwitchType -->|0: MSG_STRING| HandleString["Process Log String"]
    SwitchType -->|2: MSG_LOADER_BYTES| HandleBytes["Read Loader Bytes"]
    SwitchType -->|6: MSG_LOADER_MODIFY_BYTES| HandleModify["Intercept & Modify Payload"]
    HandleBytes --> NotifyListeners["Dispatch to DebugListener / DebugAdapter"]
```
*Sources: [src/com/jpexs/decompiler/flash/gui/debugger/Debugger.java:41-162]()*

---

## 4. Debug Info Injection and SWD Generation

In addition to socket communication and loader redirection, the decompiler interacts with ABC instruction streams to support line numbers and breakpoints.

### Instruction Model Integration

During compilation and decompilation, AVM2 bytecode structures utilize specific debug instructions [libsrc/ffdec_lib_src/com/jpexs/decompiler/flash/abc/ScriptPack.java:25-27]():
- `DebugIns`: Specifies variable names and slot associations for local registers.
- `DebugFileIns`: Sets the current source file path string for stack traces.
- `DebugLineIns`: Maps instruction offsets to source line numbers.

These structures allow `ScriptPack` and method bodies to maintain source-level correlation when interacting with external debuggers or generating SWD (Flash Debug) symbols.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java:25-27]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [build.properties](build.properties)
- [build.xml](build.xml)
- [cicd_scripts/format_release_info.php](cicd_scripts/format_release_info.php)
- [cicd_scripts/update_changelog.php](cicd_scripts/update_changelog.php)
- [lib/ddsreader.jar](lib/ddsreader.jar)
- [libsrc/ddsreader/build.xml](libsrc/ddsreader/build.xml)
- [libsrc/ddsreader/nbproject/build-impl.xml](libsrc/ddsreader/nbproject/build-impl.xml)
- [libsrc/ddsreader/nbproject/genfiles.properties](libsrc/ddsreader/nbproject/genfiles.properties)
- [libsrc/ddsreader/nbproject/project.properties](libsrc/ddsreader/nbproject/project.properties)
- [libsrc/ddsreader/nbproject/project.xml](libsrc/ddsreader/nbproject/project.xml)
- [libsrc/ddsreader/src/net/npe/dds/DDSReader.java](libsrc/ddsreader/src/net/npe/dds/DDSReader.java)
- [libsrc/ffdec_cli/build.properties](libsrc/ffdec_cli/build.properties)
- [libsrc/ffdec_cli/build.xml](libsrc/ffdec_cli/build.xml)
- [libsrc/ffdec_cli/nbproject/project.xml](libsrc/ffdec_cli/nbproject/project.xml)
- [libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java](libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java)
- [libsrc/ffdec_lib/build.properties](libsrc/ffdec_lib/build.properties)
- [libsrc/ffdec_lib/build.xml](libsrc/ffdec_lib/build.xml)
- [libsrc/ffdec_lib/lib/ddsreader.jar](libsrc/ffdec_lib/lib/ddsreader.jar)
- [libsrc/ffdec_lib/nbproject/ide-file-targets.xml](libsrc/ffdec_lib/nbproject/ide-file-targets.xml)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java)
- [nbproject/ide-file-targets.xml](nbproject/ide-file-targets.xml)
- [nbproject/ide-targets.xml](nbproject/ide-targets.xml)

</details>



This document provides high-level information for developers contributing to JPEXS Free Flash Decompiler (FFDec). It outlines project structure, configuration files, and the overarching development lifecycle. For deep dives into specific subsystems, refer to the child pages covering the build system, packaging, and testing infrastructure.

## Project Architecture and Components

The FFDec codebase is partitioned into a main GUI application, a core decompilation library (`ffdec_lib`), and a command-line interface project (`ffdec_cli`). These components are orchestrated by Apache Ant build scripts (`build.xml`, `libsrc/ffdec_lib/build.xml`, and `libsrc/ffdec_cli/build.xml`) [build.xml:1-126](), [libsrc/ffdec_lib/build.xml:1-51](), [libsrc/ffdec_cli/build.xml:1-42]().

```mermaid
graph TD
    subgraph "Build System Space"
        BuildXML["build.xml"]
        LibBuild["libsrc/ffdec_lib/build.xml"]
        CliBuild["libsrc/ffdec_cli/build.xml"]
    end
    
    subgraph "Code Entity Space"
        MainClass["com.jpexs.decompiler.flash.gui.Main"]
        CLIClass["com.jpexs.decompiler.flash.cli.CommandlineInterface.java"]
        CoreLib["libsrc/ffdec_lib/src/"]
    end
    
    BuildXML --> LibBuild
    BuildXML --> CliBuild
    LibBuild --> CoreLib
    MainClass --> CoreLib
    CLIClass --> CoreLib
```
Sources: [build.xml:1-126](), [libsrc/ffdec_lib/build.xml:1-51](), [libsrc/ffdec_cli/build.xml:1-42](), [build.properties:16]()

## Build System and CI/CD Overview

The build system relies on Apache Ant targets configured via `build.properties` and `build.xml`. Continuous integration is managed through GitHub Actions workflows [build.xml:1-55](), [build.properties:1-30](), [.github/workflows/build.yml:1-56](). Build-time utilities such as `ChangelogUpdater` and `update_changelog.php` dynamically compute version metadata and format release logs during pipeline execution [.github/workflows/build.yml:104-114](), [cicd_scripts/update_changelog.php:1-45]().

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Workflow[".github/workflows/build.yml"] --> Script["cicd_scripts/update_changelog.php"]
    end
    
    subgraph "Java Build Tools"
        Script --> Updater["com.jpexs.build.ChangelogUpdater"]
        Updater --> Ant["build.xml"]
        Ant --> TestTask["org.testng.TestNGAntTask"]
    end
```
Sources: [.github/workflows/build.yml:1-114](), [cicd_scripts/update_changelog.php:1-45](), [build.xml:1-25]()

For details on Ant properties, antlib tasks, NetBeans project configurations, GitHub Actions jobs, and build-time code generators, see [Build System and CI/CD](#7.1).

Sources: [build.xml:1-126](), [.github/workflows/build.yml:1-114](), [build.properties:1-35]()

## Packaging and Distribution Overview

Packaging workflows bundle compiled JARs, launcher scripts, configuration properties, and runtime dependencies into platform-specific artifacts [build.properties:50-56](), [build.xml:180-270](). Installation scripts target Windows installers via NSIS, Debian packages via `ant_deb_task`, and macOS application bundles [build.xml:17-25](), [.gitignore:18-24]().

For details on NSIS installer scripts, WiX/MSI configurations, Debian/macOS bundles, launcher scripts (`ffdec.sh` / `ffdec.bat`), graphics resources, and code sign utilities (`altsigner`), see [Packaging and Distribution](#7.2).

Sources: [build.xml:17-25](), [build.properties:50-56](), [.gitignore:18-24]()

## Testing Infrastructure Overview

The testing framework uses TestNG integrated with JaCoCo for code coverage analysis [build.xml:19-23](), [libsrc/ffdec_lib/build.xml:112-147](). Test suites reside in `ffdec_lib/test` and `test/`, utilizing `testdata` fixtures to validate decompilation, recompilation, P-code assembly, and asset export correctness [build.properties:89-91](), [.gitignore:26-27]().

For details on TestNG suites, test fixtures, execution pipelines, `AS3Generator`, and Flash player validation tests, see [Testing Infrastructure](#7.3).

Sources: [build.xml:19-23](), [libsrc/ffdec_lib/build.xml:112-147](), [build.properties:89-91]()

## Development Workflow and Guidelines

Developers should branch from `dev`, implement features or bug fixes adhering to the project's Checkstyle rules (`checkstyle.xml`), execute local test suites, and submit pull requests [build.xml:83-95](), [.github/workflows/build.yml:5-11](), [README.md:78-94]().

Sources: [build.xml:83-95](), [.github/workflows/build.yml:5-11]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/spelling/advice.md](.github/actions/spelling/advice.md)
- [.github/actions/spelling/allow.txt](.github/actions/spelling/allow.txt)
- [.github/actions/spelling/block-delimiters.list](.github/actions/spelling/block-delimiters.list)
- [.github/actions/spelling/candidate.patterns](.github/actions/spelling/candidate.patterns)
- [.github/actions/spelling/excludes.txt](.github/actions/spelling/excludes.txt)
- [.github/actions/spelling/expect.txt](.github/actions/spelling/expect.txt)
- [.github/actions/spelling/line_forbidden.patterns](.github/actions/spelling/line_forbidden.patterns)
- [.github/actions/spelling/patterns.txt](.github/actions/spelling/patterns.txt)
- [.github/actions/spelling/reject.txt](.github/actions/spelling/reject.txt)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/spelling.yml](.github/workflows/spelling.yml)
- [Dockerfile](Dockerfile)
- [build.properties](build.properties)
- [build.xml](build.xml)
- [cicd_scripts/format_release_info.php](cicd_scripts/format_release_info.php)
- [cicd_scripts/update_changelog.php](cicd_scripts/update_changelog.php)
- [graphics/splash3.png](graphics/splash3.png)
- [graphics/splash3.svg](graphics/splash3.svg)
- [libsrc/ffdec_cli/build.properties](libsrc/ffdec_cli/build.properties)
- [libsrc/ffdec_cli/build.xml](libsrc/ffdec_cli/build.xml)
- [libsrc/ffdec_cli/nbproject/project.xml](libsrc/ffdec_cli/nbproject/project.xml)
- [libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java](libsrc/ffdec_cli/src/com/jpexs/decompiler/flash/cli/CommandlineInterface.java)
- [libsrc/ffdec_lib/build.properties](libsrc/ffdec_lib/build.properties)
- [libsrc/ffdec_lib/build.xml](libsrc/ffdec_lib/build.xml)
- [libsrc/ffdec_lib/nbproject/ide-file-targets.xml](libsrc/ffdec_lib/nbproject/ide-file-targets.xml)
- [libsrc/ffdec_lib/nbproject/project.xml](libsrc/ffdec_lib/nbproject/project.xml)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/ExportScriptTask.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasTools.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasTools.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasedBitmapExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasedBitmapExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToExeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/SpriteImporter.java)
- [libsrc/ffdec_lib/src/natorder/NaturalOrderComparator.java](libsrc/ffdec_lib/src/natorder/NaturalOrderComparator.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SpriteImporterTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SpriteImporterTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyImportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyImportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyTimelineTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyTimelineTest.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle.properties](libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle.properties)
- [nbproject/ide-file-targets.xml](nbproject/ide-file-targets.xml)
- [nbproject/ide-targets.xml](nbproject/ide-targets.xml)
- [nbproject/project.xml](nbproject/project.xml)
- [resources/com.jpexs.decompiler.flash.metainfo.xml](resources/com.jpexs.decompiler.flash.metainfo.xml)
- [src/com/jpexs/build/ChangelogUpdater.java](src/com/jpexs/build/ChangelogUpdater.java)
- [src/com/jpexs/build/LicenseUpdater.java](src/com/jpexs/build/LicenseUpdater.java)
- [src/com/jpexs/build/LocaleConverter.java](src/com/jpexs/build/LocaleConverter.java)
- [src/com/jpexs/build/MetainfoUpdater.java](src/com/jpexs/build/MetainfoUpdater.java)
- [src/com/jpexs/build/SplashScreenGenerator.java](src/com/jpexs/build/SplashScreenGenerator.java)
- [src/com/jpexs/decompiler/flash/gui/locales/translator/Translator.properties](src/com/jpexs/decompiler/flash/gui/locales/translator/Translator.properties)
- [src/com/jpexs/decompiler/flash/gui/translator/Translator.java](src/com/jpexs/decompiler/flash/gui/translator/Translator.java)

</details>



This document covers the Ant-based build system, NetBeans integration, GitHub Actions CI/CD pipeline, spell-check action, and build-time code generators for JPEXS Free Flash Decompiler. The build system handles compilation, testing, quality checks, packaging, and distribution across multiple platforms (Windows, Linux, macOS).

For information about development environment setup and source code structure, see other sections in the Development Guide.

## Build System Architecture

The FFDec project uses Apache Ant as its primary build system (`build.xml`), configured via properties files (`build.properties`), with a modular architecture that separates the core library (`libsrc/ffdec_lib/build.xml`) from the GUI application and CLI components.

### Build System Overview

```mermaid
graph TB
    subgraph "Main Build System"
        BuildXml["build.xml"]
        BuildProps["build.properties"]
    end
    
    subgraph "Library Build System"
        LibBuildXml["libsrc/ffdec_lib/build.xml"]
        LibBuildProps["libsrc/ffdec_lib/build.properties"]
    end
    
    subgraph "Antlib Tasks"
        AntLib["antlib/ (*.jar)"]
        TaskDef1["mkbom / xar / cpio"]
        TaskDef2["testng / checkstyle / nsis"]
        TaskDef3["deb / desktopentry / jacoco"]
    end
    
    subgraph "Build Outputs"
        JAR["ffdec.jar"]
        LibJAR["ffdec_lib.jar"]
        Installer["Setup.exe"]
        ZIP["Archive.zip"]
        DEB["Package.deb"]
    end
    
    BuildXml --> LibBuildXml
    BuildXml --> AntLib
    BuildProps --> BuildXml
    LibBuildProps --> LibBuildXml
    
    AntLib --> TaskDef1
    AntLib --> TaskDef2
    AntLib --> TaskDef3
    
    BuildXml --> JAR
    LibBuildXml --> LibJAR
    BuildXml --> Installer
    BuildXml --> ZIP
    BuildXml --> DEB
```

Sources: [build.xml:1-26](), [build.properties:1-106](), [libsrc/ffdec_lib/build.xml:1-25]()

### Antlib Tasks and Extensions

The build files leverage various third-party Ant tasks loaded from the `antlib/` directory using `<taskdef>` declarations [build.xml:17-25]() and [libsrc/ffdec_lib/build.xml:10-16]():

| Task Name | Classname / URI | Purpose |
|-----------|-----------------|---------|
| `mkbom` | `com.jpexs.jbomutils.ant.MkBomTask` | Creates Bill of Materials (BOM) files for macOS installers |
| `xar` | `com.jpexs.xar.ant.XarTask` | Creates XAR archives |
| `jacoco` | `antlib:org.jacoco.ant` | Code coverage execution and reporting |
| `cpio` | `org.apache.ant.compress.taskdefs.Cpio` | CPIO archive creation |
| `deb` | `com.googlecode.ant_deb_task.Deb` | Packages Debian `.deb` binaries |
| `desktopentry` | `com.googlecode.ant_deb_task.DesktopEntry` | Generates Linux `.desktop` files |
| `testng` | `org.testng.TestNGAntTask` | Executes TestNG test suites |
| `nsis` | `com.danielreese.nsisant.Task` | Compiles Windows Nullsoft Scriptable Install System scripts (`.nsi`) |
| `checkstyle` | `com.puppycrawl.tools.checkstyle.ant.CheckstyleAntTask` | Enforces code style rules via `checkstyle.xml` |

Sources: [build.xml:17-25](), [libsrc/ffdec_lib/build.xml:10-16]()

### Core Build Targets

The main build script defines several key targets that form the build pipeline:

| Target | Purpose | Dependencies |
|--------|---------|-------------|
| `compile` | Compiles Java source code with release flags | `build_lib`, `-copy-lib` [build.xml:97]() |
| `build` | Creates JAR and prepares distribution | `compile`, `res` |
| `test` | Runs TestNG tests with JaCoCo coverage | `compile`, `compile-tests` |
| `release` | Creates all distribution packages | `library`, `archive`, `deb`, `osx-app-archive`, `installer` |
| `all` | Complete build, checkstyle, and test pipeline | `checkstyle`, `clean`, `build`, `test`, `release` |
| `clean` | Removes all build artifacts | `clean_lib` |

Sources: [build.xml:83-122](), [libsrc/ffdec_lib/build.xml:51-78]()

## NetBeans Project Files

For developers utilizing NetBeans, the repository includes Ant-based freeform project definitions in `nbproject/project.xml` and `libsrc/ffdec_lib/nbproject/project.xml`. These project files map out source folders, test directories, and bind IDE actions directly to Ant targets.

### NetBeans Project Mapping

```mermaid
graph LR
    subgraph "NetBeans Freeform Project"
        ProjXml["nbproject/project.xml"]
        SrcFolder["src (Java)"]
        TestFolder["test (Java)"]
        LibSrc["libsrc/ffdec_lib/src"]
        CliSrc["libsrc/ffdec_cli/src"]
    end
    
    subgraph "IDE Actions"
        ActionBuild["build -> target: build"]
        ActionClean["clean -> target: clean"]
        ActionTest["test -> target: test"]
        ActionRun["run -> target: run"]
    end
    
    ProjXml --> SrcFolder
    ProjXml --> TestFolder
    ProjXml --> LibSrc
    ProjXml --> CliSrc
    
    ProjXml --> ActionBuild
    ProjXml --> ActionClean
    ProjXml --> ActionTest
    ProjXml --> ActionRun
```

Sources: [nbproject/project.xml:1-60](), [libsrc/ffdec_lib/nbproject/project.xml:1-40]()

## Build-Time Generators

The codebase includes utility generators located under `src/com/jpexs/build/` that execute during the build or CI process to update metadata, splash screens, and changelogs.

### Build-Time Generators Architecture

```mermaid
graph TD
    subgraph "Generators Package (src/com/jpexs/build/)"
        MetaUpdater["MetainfoUpdater.java"]
        ChangelogUpd["ChangelogUpdater.java"]
        SplashGen["SplashScreenGenerator.java"]
    end
    
    subgraph "Inputs & Outputs"
        MetaXML["com.jpexs.decompiler.flash.metainfo.xml"]
        ChangeMD["CHANGELOG.md"]
        SplashSVG["graphics/splash3.svg"]
        SplashPNG["graphics/splash3.png"]
    end
    
    MetaUpdater --> MetaXML
    ChangelogUpd --> ChangeMD
    SplashGen --> SplashSVG
    SplashGen --> SplashPNG
```

Sources: [resources/com.jpexs.decompiler.flash.metainfo.xml:1-100](), [build.properties:85-88](), [.github/workflows/build.yml:105-114]()

- **`MetainfoUpdater.java`**: Synchronizes application metadata, version entries, and release history between `CHANGELOG.md` and desktop component metainfo XML files [resources/com.jpexs.decompiler.flash.metainfo.xml:1-120]().
- **`ChangelogUpdater.java`**: Parses and updates release notes and changelog structures during CI execution [ .github/workflows/build.yml:112-113]() [build.properties:85]().
- **`SplashScreenGenerator.java`**: Renders or updates splash screen graphics (such as `graphics/splash3.png` from SVG sources) used during application startup.

## CI/CD Pipeline and GitHub Actions

The project uses GitHub Actions (`.github/workflows/build.yml`) for continuous integration and deployment, managing stable releases and nightly builds automatically.

### CI/CD Workflow Overview

```mermaid
graph TD
    subgraph "Triggers"
        PushDev["Push to dev branch"]
        PushMaster["Push to master branch"]
        PullRequest["Pull Request"]
    end
    
    subgraph "GitHub Actions Job: compute-version"
        Checkout["Checkout repository (fetch-depth: 0)"]
        SetupJava["Setup JDK 23"]
        SetupPHP["Setup PHP 8.3"]
        ComputeVars["Compute variables & version via PowerShell"]
        RunChangelog["Run ChangelogUpdater / PHP scripts"]
    end
    
    subgraph "Outputs & Artifacts"
        SetOutput["Set job outputs (doRelease, verLong, etc.)"]
        BuildArtifacts["Run Ant Build & Test Suites"]
    end
    
    PushDev --> Checkout
    PushMaster --> Checkout
    PullRequest --> Checkout
    
    Checkout --> SetupJava
    SetupJava --> SetupPHP
    SetupPHP --> ComputeVars
    ComputeVars --> RunChangelog
    RunChangelog --> SetOutput
    SetOutput --> BuildArtifacts
```

Sources: [.github/workflows/build.yml:1-114]()

### Spell-Check Action

Quality control includes a dedicated spell-checking workflow (`.github/workflows/spelling.yml`) that validates source files, documentation, and property bundles against exclusion and expectation lists.

- **`expect.txt`**: Contains accepted technical jargon, abbreviations, and codebase-specific symbols (e.g., `abcasm`, `abcreplace`, `asasm`, `amf`, `avm`) [.github/actions/spelling/expect.txt:1-50]().
- **`excludes.txt`**: Defines file path patterns, binary formats (`.swf`, `.abc`, `.class`, `.jar`), and third-party directories ignored by the spellchecker [.github/actions/spelling/excludes.txt:1-137]().

Sources: [.github/workflows/spelling.yml:1-50](), [.github/actions/spelling/expect.txt:1-50](), [.github/actions/spelling/excludes.txt:1-137]()

## Testing and Quality Assurance

The build system includes comprehensive testing via TestNG and code quality enforcement via Checkstyle and JaCoCo coverage reports.

### Testing Pipeline

```mermaid
graph TD
    subgraph "Quality Checks"
        CheckStyle["checkstyle target"]
        CheckStyleXml["checkstyle.xml"]
    end
    
    subgraph "Test Compilation"
        CompileTests["compile-tests target"]
        TestDir["test/ and libsrc/ffdec_lib/test/"]
    end
    
    subgraph "Test Execution & Coverage"
        TestNG["TestNG execution"]
        Jacoco["JaCoCo coverage execution"]
        Reports["reports/tests/ and reports/coverage/"]
    end
    
    CheckStyleXml --> CheckStyle
    TestDir --> CompileTests
    CompileTests --> TestNG
    TestNG --> Jacoco
    Jacoco --> Reports
```

Sources: [build.xml:83-95](), [libsrc/ffdec_lib/build.xml:80-147]()

## Platform-Specific Builds

The build system supports multiple target platforms with specialized packaging targets defined in `build.xml`.

| Platform | Format | Build Target | Tools Required |
|----------|--------|-------------|----------------|
| Windows | `.exe` installer | `installer` | NSIS [build.xml:24-25]() |
| Windows/Linux/macOS | `.zip` archive | `archive` | Built-in Ant |
| Linux | `.deb` package | `deb` | ant-deb-task [build.xml:21-22]() |
| macOS | `.app` bundle / `.pkg` | `osx-app-installer` | Built-in Ant / `mkbom` / `xar` [build.xml:17-18]() |

Sources: [build.xml:17-25](), [build.xml:190-265]()

## Development Workflow

For local development, the most commonly used Ant targets are:

```bash
# Basic compilation
ant compile

# Run application
ant run

# Full build with tests
ant build test

# Clean build
ant clean build

# Create release packages
ant release
```

Sources: [build.xml:555-565](), [build.properties:1-25]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/spelling/advice.md](.github/actions/spelling/advice.md)
- [.github/actions/spelling/allow.txt](.github/actions/spelling/allow.txt)
- [.github/actions/spelling/block-delimiters.list](.github/actions/spelling/block-delimiters.list)
- [.github/actions/spelling/candidate.patterns](.github/actions/spelling/candidate.patterns)
- [.github/actions/spelling/excludes.txt](.github/actions/spelling/excludes.txt)
- [.github/actions/spelling/expect.txt](.github/actions/spelling/expect.txt)
- [.github/actions/spelling/line_forbidden.patterns](.github/actions/spelling/line_forbidden.patterns)
- [.github/actions/spelling/patterns.txt](.github/actions/spelling/patterns.txt)
- [.github/actions/spelling/reject.txt](.github/actions/spelling/reject.txt)
- [.github/workflows/spelling.yml](.github/workflows/spelling.yml)
- [Dockerfile](Dockerfile)
- [graphics/logo2.svg](graphics/logo2.svg)
- [installer.nsi](installer.nsi)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasTools.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasTools.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasedBitmapExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/shape/aa/AntialiasedBitmapExporter.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyImportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyImportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyTimelineTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/iggy/IggyTimelineTest.java)
- [libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle.properties](libsrc/jsyntaxpane/jsyntaxpane/src/main/resources/jsyntaxpane/actions/gui/Bundle.properties)
- [nsis_locales/Catalan.nsh](nsis_locales/Catalan.nsh)
- [nsis_locales/Czech.nsh](nsis_locales/Czech.nsh)
- [nsis_locales/Dutch.nsh](nsis_locales/Dutch.nsh)
- [nsis_locales/English.nsh](nsis_locales/English.nsh)
- [nsis_locales/French.nsh](nsis_locales/French.nsh)
- [nsis_locales/German.nsh](nsis_locales/German.nsh)
- [nsis_locales/Hungarian.nsh](nsis_locales/Hungarian.nsh)
- [nsis_locales/Polish.nsh](nsis_locales/Polish.nsh)
- [nsis_locales/Portuguese.nsh](nsis_locales/Portuguese.nsh)
- [nsis_locales/PortugueseBR.nsh](nsis_locales/PortugueseBR.nsh)
- [nsis_locales/Russian.nsh](nsis_locales/Russian.nsh)
- [resources/Icon.icns](resources/Icon.icns)
- [resources/com.jpexs.decompiler.flash.metainfo.xml](resources/com.jpexs.decompiler.flash.metainfo.xml)
- [resources/ffdec](resources/ffdec)
- [resources/ffdec.bat](resources/ffdec.bat)
- [resources/ffdec.sh](resources/ffdec.sh)
- [resources/icon.ico](resources/icon.ico)
- [resources/icon.png](resources/icon.png)
- [resources/soleditor.bat](resources/soleditor.bat)
- [resources/soleditor.sh](resources/soleditor.sh)
- [resources/translator.sh](resources/translator.sh)
- [src/com/jpexs/decompiler/flash/console/ContextMenuTools.java](src/com/jpexs/decompiler/flash/console/ContextMenuTools.java)
- [src/com/jpexs/decompiler/flash/gui/locales/translator/Translator.properties](src/com/jpexs/decompiler/flash/gui/locales/translator/Translator.properties)
- [src/com/jpexs/decompiler/flash/gui/translator/Translator.java](src/com/jpexs/decompiler/flash/gui/translator/Translator.java)

</details>



## Purpose and Scope
This page details the packaging, installer configuration, containerization, and distribution mechanisms for JPEXS Free Flash Decompiler (FFDec). It covers the NSIS Windows installer script and localized strings, multi-platform shell/batch launcher scripts, container deployment via Docker, desktop metadata, icons, and code signing tools.

---

## 1. Windows Installer Architecture (NSIS)
The Windows installation package is built using Nullsoft Scriptable Install System (NSIS) via `installer.nsi`. It utilizes the Modern UI 2 (`MUI2.nsh`) framework, solid LZMA compression, and checks for administrative execution privileges (`RequestExecutionLevel admin`).

Key installer configuration steps include:
- Defining application metadata (`APP_NAME`, `APP_VER`, `APP_EXENAME`).
- Managing component selection via custom sections (Application GUI, JRE check/download, Flash ActiveX control installation, and context menu integration).
- Integrating localized strings from the `nsis_locales/` directory supporting multi-language installations (e.g., English, French, German, Hungarian, Czech).

```mermaid
graph TD
    A["NSIS Script installer.nsi"] --> B["Modern UI 2 MUI2.nsh"]
    B --> C["Language Include nsis_locales/*.nsh"]
    C --> D["Component Selection & Validation"]
    D --> E["JRE & Flash ActiveX Check"]
    E --> F["Registry & Shortcut Setup"]

    sub5["Code Entities"]
    installer.nsi --> sub5
    nsis_locales/Hungarian.nsh --> sub5
    nsis_locales/French.nsh --> sub5
```
*Sources:* `installer.nsi:1-286`, `nsis_locales/Hungarian.nsh:1-64`, `nsis_locales/French.nsh:1-63`

---

## 2. Launcher Scripts and Environment Configuration
Cross-platform execution is supported via standard launcher shell scripts (`resources/ffdec.sh`) and batch files (`resources/ffdec.bat`). These scripts handle Java runtime discovery, memory tuning options, and VM parameters.

### Launcher Script Properties
- **Memory Management**: Configurable via `FFDEC_MEMORY` (defaulting to `1024m`) and `FFDEC_STACK_SIZE` environment variables.
- **Java Lookup**: `resources/ffdec.sh` scans standard directories (`/usr/lib/jvm/*`, `/opt/java*`, `/opt/jre*`) to locate compatible Java 8 or newer runtime engines.
- **JVM Flags**: Enforces compatibility flags such as `-Djava.net.preferIPv4Stack=true`, `-Djna.nosys=true`, and macOS-specific dock styling (`-Xdock:name=FFDec`).

```mermaid
graph TD
    A["User Execution"] --> B{"Platform Type"}
    B -->|Windows| C["resources/ffdec.bat"]
    B -->|Linux/macOS| D["resources/ffdec.sh"]
    
    C --> E["Set MEMORY_PARAM & STACK_SIZE_PARAM"]
    D --> F["search_jar_file & check_java_version"]
    
    E --> G["java -jar ffdec.jar"]
    F --> G

    sub6["Code Entities"]
    resources/ffdec.sh --> sub6
    resources/ffdec.bat --> sub6
```
*Sources:* `resources/ffdec.sh:1-139`, `resources/ffdec.bat:1-26`

---

## 3. Docker Containerization
For headless batch processing, containerized environments, and isolated execution, FFDec provides a container image configured via `Dockerfile`. 

- **Base Image**: Uses `eclipse-temurin:21-jre` as the execution runtime.
- **Dependencies**: Installs runtime utilities including `unzip`, `xvfb` (for headless Swing GUI operations), and X11 rendering libraries (`libxrender1`, `libxtst6`, `libxi6`).
- **Artifact Retrieval**: Downloads and extracts release packages directly into `/opt/ffdec`.
- **Entrypoint**: Automatically targets `/opt/ffdec/ffdec.jar` for command-line argument passing.

```mermaid
graph TD
    A["eclipse-temurin:21-jre"] --> B["Install apt-get: unzip, xvfb, libs"]
    B --> C["Download & Unzip ffdec release zip"]
    C --> D["Set WORKDIR /work"]
    D --> E["ENTRYPOINT java -jar /opt/ffdec/ffdec.jar"]

    sub7["Code Entities"]
    Dockerfile --> sub7
```
*Sources:* `Dockerfile:1-20`

---

## 4. Desktop Integration, Metadata, and Graphics Resources
Linux desktop integration relies on AppStream metadata files and desktop entries, while macOS and Windows platforms utilize dedicated icon resource bundles.

- **Linux AppStream Metadata**: `resources/com.jpexs.decompiler.flash.metainfo.xml` provides descriptive component identifiers (`com.jpexs.decompiler.flash`), URLs, screenshot indexes, and release history logs.
- **Graphics Resources**: 
  - `resources/icon.png` / `resources/icon.ico`: Standard application icons for runtime frames and OS shortcuts.
  - `resources/Icon.icns`: macOS bundle icon container.
  - `graphics/logo2.svg`: Scalable vector graphics source for branding and documentation.

```mermaid
graph TD
    A["Desktop Package Bundle"] --> B["Linux AppStream Metadata com.jpexs.decompiler.flash.metainfo.xml"]
    A --> C["Windows Executable Icons icon.ico"]
    A --> D["macOS Bundle Container Icon.icns"]
    
    sub8["Code Entities"]
    resources/com.jpexs.decompiler.flash.metainfo.xml --> sub8
    resources/icon.png --> sub8
    resources/Icon.icns --> sub8
```
*Sources:* `resources/com.jpexs.decompiler.flash.metainfo.xml:1-118`, `resources/Icon.icns`, `resources/icon.png`

---

## 5. Code Signing and MSI Packaging Utilities
- **`altsigner`**: Used during Windows build workflows for signing executable binaries and installer packages with Authenticode certificates.
- **WiX Toolset (`wix/`)**: Alternative Windows installer pipeline generating native `.msi` packages for enterprise deployments and silent group policy installations.

*Sources:* `.github/actions/spelling/expect.txt:125`, `.github/actions/spelling/excludes.txt:129`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABCMethodIndexing.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ABCMethodIndexing.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/OffsetUpdater.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/OffsetUpdater.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionScriptFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionScriptFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionScriptObject.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionScriptObject.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/DepthStateObjectAdapter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/DepthStateObjectAdapter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/DisplayObject.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/DisplayObject.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/LocalDataArea.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/LocalDataArea.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Stage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/Stage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionCall.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionCall.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionCloneSprite.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionCloneSprite.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionRemoveSprite.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionRemoveSprite.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetTarget2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionSetTarget2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionTrace.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf4/ActionTrace.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionCallFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionCallFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDelete.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionDelete.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionNewMethod.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionNewMethod.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionNewObject.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/swf5/ActionNewObject.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Point.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/Point.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/DependencyParser.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/LinkReportExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/script/LinkReportExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToSwcExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/swf/SwfToSwcExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcAs3ScriptReplacer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcAs3ScriptReplacer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcRunner.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/flexsdk/MxmlcRunner.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS2ScriptImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS2ScriptImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS3ScriptImporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/AS3ScriptImporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplaceException.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplaceException.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplacerInterface.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/As3ScriptReplacerInterface.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/importers/FFDecAs3ScriptReplacer.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPartEdge.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPartEdge.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/GotoItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/GotoItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/LabelItem.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/model/LabelItem.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/stat/Statistics.java](libsrc/ffdec_lib/src/com/jpexs/helpers/stat/Statistics.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2DeobfuscatorTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2DeobfuscatorTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ParserTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2ParserTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2Test.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2Test.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DecompileTestBase.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DecompileTestBase.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3ExecuteTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3ExecuteTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ExportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ExportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileTestBase.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/FileTestBase.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfXmlExportImportTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SwfXmlExportImportTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3AssembledDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3AssembledDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3CrossCompileDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3CrossCompileDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3CrossCompileSwfToolsDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3CrossCompileSwfToolsDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/flexsdk/As3ScriptReplacerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/flexsdk/As3ScriptReplacerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/generators/AS3Generator.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/generators/AS3Generator.java)
- [libsrc/ffdec_lib/testdata/as2/as2.swf](libsrc/ffdec_lib/testdata/as2/as2.swf)
- [libsrc/ffdec_lib/testdata/as2/as2/DOMDocument.xml](libsrc/ffdec_lib/testdata/as2/as2/DOMDocument.xml)
- [libsrc/ffdec_lib/testdata/as2/as2/LIBRARY/NineSlice.xml](libsrc/ffdec_lib/testdata/as2/as2/LIBRARY/NineSlice.xml)
- [libsrc/ffdec_lib/testdata/as2/as2/LIBRARY/blue.xml](libsrc/ffdec_lib/testdata/as2/as2/LIBRARY/blue.xml)
- [libsrc/ffdec_lib/testdata/as2/as2/META-INF/metadata.xml](libsrc/ffdec_lib/testdata/as2/as2/META-INF/metadata.xml)
- [libsrc/ffdec_lib/testdata/as2/as2/bin/SymDepend.cache](libsrc/ffdec_lib/testdata/as2/as2/bin/SymDepend.cache)
- [libsrc/ffdec_lib/testdata/as3/as3.fla](libsrc/ffdec_lib/testdata/as3/as3.fla)
- [libsrc/ffdec_lib/testdata/as3/as3.swf](libsrc/ffdec_lib/testdata/as3/as3.swf)
- [libsrc/ffdec_lib/testdata/as3/classes/MoreClass.as](libsrc/ffdec_lib/testdata/as3/classes/MoreClass.as)
- [libsrc/ffdec_lib/testdata/as3/classes/Test.as](libsrc/ffdec_lib/testdata/as3/classes/Test.as)
- [libsrc/ffdec_lib/testdata/as3/classes/TestNs.as](libsrc/ffdec_lib/testdata/as3/classes/TestNs.as)
- [libsrc/ffdec_lib/testdata/as3/classes/testPkgFunc.as](libsrc/ffdec_lib/testdata/as3/classes/testPkgFunc.as)
- [libsrc/ffdec_lib/testdata/as3_assembled/abc/as3_assembled-0/as3_assembled-0.main.abc](libsrc/ffdec_lib/testdata/as3_assembled/abc/as3_assembled-0/as3_assembled-0.main.abc)
- [libsrc/ffdec_lib/testdata/as3_assembled/abc/as3_assembled-0/as3_assembled-0.main.asasm](libsrc/ffdec_lib/testdata/as3_assembled/abc/as3_assembled-0/as3_assembled-0.main.asasm)
- [libsrc/ffdec_lib/testdata/as3_assembled/bin/as3_assembled.swf](libsrc/ffdec_lib/testdata/as3_assembled/bin/as3_assembled.swf)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.air.swf](libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.air.swf)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.flex.swf](libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.flex.swf)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.flex_apache.swf](libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.flex_apache.swf)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.swftools.swf](libsrc/ffdec_lib/testdata/as3_cross_compile/bin/as3_cross_compile.swftools.swf)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/obj/as3_cross_compileConfig.old](libsrc/ffdec_lib/testdata/as3_cross_compile/obj/as3_cross_compileConfig.old)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/obj/as3_cross_compileConfig.xml](libsrc/ffdec_lib/testdata/as3_cross_compile/obj/as3_cross_compileConfig.xml)
- [libsrc/ffdec_lib/testdata/as3_cross_compile/src/Main.as](libsrc/ffdec_lib/testdata/as3_cross_compile/src/Main.as)
- [libsrc/ffdec_lib/testdata/graphics/graphics.swd](libsrc/ffdec_lib/testdata/graphics/graphics.swd)
- [libsrc/ffdec_lib/testdata/graphics/graphics.swf](libsrc/ffdec_lib/testdata/graphics/graphics.swf)
- [libsrc/ffdec_lib/testdata/graphics/graphics/DOMDocument.xml](libsrc/ffdec_lib/testdata/graphics/graphics/DOMDocument.xml)
- [libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/ScaledRect.xml](libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/ScaledRect.xml)
- [libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/Sprite1.xml](libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/Sprite1.xml)
- [libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/grid.xml](libsrc/ffdec_lib/testdata/graphics/graphics/LIBRARY/grid.xml)
- [libsrc/ffdec_lib/testdata/graphics/graphics/META-INF/metadata.xml](libsrc/ffdec_lib/testdata/graphics/graphics/META-INF/metadata.xml)
- [libsrc/ffdec_lib/testdata/graphics/graphics/bin/SymDepend.cache](libsrc/ffdec_lib/testdata/graphics/graphics/bin/SymDepend.cache)
- [src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_it.properties](src/com/jpexs/decompiler/flash/gui/locales/abc/NewTraitDialog_it.properties)
- [test/com/jpexs/decompiler/flash/gui/AdobeFlashExecutor.java](test/com/jpexs/decompiler/flash/gui/AdobeFlashExecutor.java)
- [test/com/jpexs/decompiler/flash/gui/FlashPlayerTest.java](test/com/jpexs/decompiler/flash/gui/FlashPlayerTest.java)

</details>



## Purpose and Scope
The testing infrastructure of JPEXS Free Flash Decompiler (FFDec) is built on the **TestNG** framework, utilizing test suites located within `libsrc/ffdec_lib/test/` and root `test/` directories [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java:1-62](). It validates SWF binary integrity, tag parsing, ActionScript 1/2 and ActionScript 3 (AVM2) decompilation accuracy, bytecode assembly/disassembly, round-trip recompilation, direct script editing, and headless Flash Player execution behavior against structured file fixtures (`testdata/` and `testexpected/`) [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:39-107]().

Sources: `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java:1-62`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:39-107`

---

## Test Suite Architecture and Base Frameworks
Test suites inherit from specialized base classes that manage common setup routines, configuration properties, and file data providers. For instance, file-based tests extend `FileTestBase` to recursively discover SWF fixtures in designated directories, while ActionScript decompilation tests extend `ActionScript3DecompileTestBase` or `ActionScript2TestBase`.

```mermaid
classDiagram
    class FileTestBase {
        +provideFiles() Object[][]
        +getTestDataDirs() String[]
    }
    class RecompileTest {
        +init() void
        +testAS3InstructionParsing(String filePath) void
        +testRecompile(String filePath) void
        +testTagEditing(String filePath) void
    }
    class DirectEditingTest {
        +init() void
        +testDirectEditing(String filePath) void
    }
    class ActionScript3AssembledDecompileTest {
        +init() void
        +testActivationProps() void
        +testAlwaysBreak() void
    }
    class ActionScript2Test {
        +init() void
        +frame23_Test() void
    }

    FileTestBase <|-- RecompileTest
    FileTestBase <|-- DirectEditingTest
    ActionScript3DecompileTestBase <|-- ActionScript3AssembledDecompileTest
    ActionScript2TestBase <|-- ActionScript2Test
```
*Figure 1: Test class hierarchy bridging test specifications to base utilities.*

Sources: `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:39-107`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java:52-63`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3AssembledDecompileTest.java:28-33`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2Test.java:41-54`

---

## Recompile, Round-Trip, and Direct Editing Tests
Round-trip recompilation tests verify that parsing a SWF file, traversing its tag and ABC structures, and serializing it back to byte streams preserves binary or semantic equivalence. 

`RecompileTest` executes three primary checks per discovered fixture [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:49-101]:
1. **Instruction Parsing (`testAS3InstructionParsing`)**: Iterates through all `ABCContainerTag` items, parsing method bodies into `AVM2Code` structures [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:50-67].
2. **Recompilation (`testRecompile`)**: Instantiates an `SWF` object, enables debug copy flags (`Configuration._debugCopy.set(true)`), and serializes the container to a `ByteArrayOutputStream` [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:69-83].
3. **Tag Editing (`testTagEditing`)**: Clones every non-stub tag using `tag.cloneTag()` to ensure clone factories and binary writers function without data corruption [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:85-101].

`DirectEditingTest` validates script replacement workflows by decompiling script packs into source strings, feeding them back through `As3ScriptReplacerFactory`, and asserting that modifications do not trigger compilation exceptions [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java:64-103].

```mermaid
sequenceDiagram
    participant Test as RecompileTest
    participant SWFReader as SWF
    participant ABC as ABCContainerTag
    participant Body as MethodBody

    Test->>SWFReader: new SWF(FileInputStream, false)
    SWFReader->>ABC: getAbcList()
    loop For each MethodBody
        ABC->>Body: getCode() -> AVM2Code
    end
    Test->>SWFReader: swf.saveTo(ByteArrayOutputStream)
    SWFReader-->>Test: Serialized Binary Stream Match
```
*Figure 2: Data flow during round-trip instruction parsing and recompile tests.*

Sources: `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/RecompileTest.java:39-107`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/DirectEditingTest.java:52-136`

---

## ActionScript Decompilation and Assembler Tests
Decompilation accuracy is tested by comparing generated source outputs against expected string fragments or evaluating assembler round-trips (`ASM3Parser`, `ActionScript3Parser`, `ASMParser`) [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java:84-170, libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2DeobfuscatorTest.java:60-83].

- **`ActionScript3AssembledDecompileTest`**: Uses pre-compiled AS3 fixtures (`testdata/as3_assembled/`) to test individual method decompilation output strings (e.g., `testAlwaysBreak`, `testForEach`) [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3AssembledDecompileTest.java:28-62].
- **`ActionScript2Test`**: Parses ActionScript 2 bytecode from specific frame indices (e.g., `compareSrc(23, ...)`), converting actions via `Action.actionsToSource()` and matching against expected syntax structures [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2Test.java:55-69].
- **`ActionScript3DeobfuscatorTest`**: Compiles raw P-code strings via `ASM3Parser.parse()`, constructs mock `MethodBody` and `ABC` instances, applies deobfuscation rules, and verifies resulting AST source representations [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java:84-170].
- **`AS3Generator`**: Acts as a test stub generator (`AS3Generator`), scanning compiled SWF packages and automatically scaffolding TestNG test classes for `ActionScript3Test` [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/generators/AS3Generator.java:54-150].

Sources: `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3AssembledDecompileTest.java:28-201`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2Test.java:41-95`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript3DeobfuscatorTest.java:67-170`, `libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/generators/AS3Generator.java:54-150`

---

## Runtime Execution and Flash Player Testing
Runtime verification is handled by `FlashPlayerTest` in conjunction with `AdobeFlashExecutor` [test/com/jpexs/decompiler/flash/gui/FlashPlayerTest.java:101-146]. 

This infrastructure supports headless or external execution testing of AVM2 bytecode instructions (`AVM2Runtime`, `AVM2Code`, `MethodBody`) against official Adobe Flash Player runtimes or internal interpreter simulators (`AS3ExecuteTask`), verifying that generated or decompiled execution paths produce identical stack and variable states [test/com/jpexs/decompiler/flash/gui/FlashPlayerTest.java:101-146].

Sources: `test/com/jpexs/decompiler/flash/gui/FlashPlayerTest.java:101-146`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/ScriptPack.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/instructions/construction/NewFunctionIns.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/NewFunctionAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitClass.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitFunction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitMethodGetterSetter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/TraitSlotConst.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Traits.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/SVGExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/commonshape/SVGExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineEditTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineEditTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSpriteTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineText2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineText2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DrawableTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/DrawableTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/FontTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/FontTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ImageTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ImageTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/MorphShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/MorphShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/StaticTextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/StaticTextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/TextTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/TextTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml)
- [libsrc/ffdec_lib/testdata/as3_new/src/Main.as](libsrc/ffdec_lib/testdata/as3_new/src/Main.as)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



## Purpose and Scope
This page defines domain-specific terms, abbreviations, file formats, and codebase-specific jargon used throughout the JPEXS Free Flash Decompiler (FFDec) project. Each entry connects high-level concepts to their corresponding classes, modules, and data structures within the codebase.

---

## 1. SWF and Container Formats

* **SWF (Shockwave Flash / Small Web Format)**: The primary file format parsed and edited by FFDec. It contains compressed or uncompressed binary data structures made of headers and sequential tags.
  * *Code Entity*: `com.jpexs.decompiler.flash.SWF` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()
* **Projector**: A standalone executable file that bundles a SWF file with a Flash Player runtime viewer. FFDec supports exporting SWF files to projectors via export modes.
  * *Code Entity*: `com.jpexs.decompiler.flash.exporters.modes.ExeExportMode` [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-119]()
* **FLA / XFL**: Adobe Flash authoring document formats. FLA is a binary container (ZIP archive containing XFL XML files), while XFL is the uncompressed XML representation.
  * *Code Entity*: `com.jpexs.decompiler.flash.xfl.XFLConverter` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java:1-125]()
* **Iggy**: A proprietary binary UI format (Scaleform Iggy) supported for conversion and inspection.
  * *Code Entity*: `com.jpexs.decompiler.flash.iggy.IggyFile` [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-119]()

```mermaid
graph TD
    SWF[SWFContainer] -->|parsed by| SWFClass["com.jpexs.decompiler.flash.SWF"]
    SWFClass -->|contains| Tags["com.jpexs.decompiler.flash.tags.Tag"]
    SWFClass -->|contains| ABC["com.jpexs.decompiler.flash.abc.ABC"]
    XFL[XFLDocument] -->|converted by| XFLConverter["com.jpexs.decompiler.flash.xfl.XFLConverter"]
    Iggy[IggyFile] -->|parsed by| IggyBundle["com.jpexs.decompiler.flash.iggy.conversion.IggySwfBundle"]
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java:1-125]()

---

## 2. ActionScript and Bytecode Concepts

* **ABC (ActionScript Bytecode)**: The compiled bytecode format used by ActionScript 3 (AVM2). It includes constant pools, method information, metadata, and script definitions.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.ABC` [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-118]()
* **AVM1 / AVM2**: ActionScript Virtual Machine versions 1 & 2. AVM1 uses action records and stack-based execution for AS1/AS2. AVM2 uses stack-and-register execution based on ABC bytecode.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.avm2.AVM2Code` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()
* **P-code (Pseudo-code)**: A human-readable textual assembly representation of AVM1 actions or AVM2 instructions used in debugging and manual editing.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.avm2.parser.pcode.ASM3Parser` [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-119]()
* **Trait**: Named entities defined within an ABC file, such as slots, constants, functions, classes, and getter/setter methods.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.types.traits.Trait` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/traits/Trait.java]()
* **Multiname**: A reference structure in AVM2 that represents a qualified or unqualified name associated with one or more namespaces.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.types.Multiname` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()
* **ScriptPack**: A logical grouping in an ABC file that associates a script record with its primary class or top-level definitions.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.ScriptPack` [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-118]()

```mermaid
graph TD
    ABCContainer["ABCContainerTag"] -->|extracts| ABC["com.jpexs.decompiler.flash.abc.ABC"]
    ABC -->|contains| ScriptPack["com.jpexs.decompiler.flash.abc.ScriptPack"]
    ABC -->|contains| Traits["com.jpexs.decompiler.flash.abc.types.traits.Traits"]
    Traits -->|has| Trait["com.jpexs.decompiler.flash.abc.types.traits.Trait"]
    Trait -->|references| Multiname["com.jpexs.decompiler.flash.abc.types.Multiname"]
```
Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-118](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()

---

## 3. Decompilation and Control Flow Architecture

* **Graph / GraphPart**: The core control-flow analysis framework. Bytecode instructions are mapped into basic blocks (`GraphPart`) and assembled into a control-flow graph (`Graph`) to reconstruct high-level AST constructs (loops, conditionals, try-finally blocks).
  * *Code Entity*: `com.jpexs.decompiler.graph.Graph` [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:1-188](), `com.jpexs.decompiler.graph.GraphPart` [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java]()
* **Deobfuscation**: An automated transformation process applied during decompilation to clean up obfuscated identifiers, dead code, flattening patterns, and synthetic jump structures.
  * *Code Entity*: `com.jpexs.decompiler.flash.abc.avm2.deobfuscation.DeobfuscationLevel` [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-118]()

```mermaid
graph TD
    GraphSourceCode["GraphSource"] -->|parsed into| GraphPart["com.jpexs.decompiler.graph.GraphPart"]
    GraphPart -->|managed by| Graph["com.jpexs.decompiler.graph.Graph"]
    Graph -->|translates to| AST["com.jpexs.decompiler.graph.GraphTargetItem"]
    Deobfuscator["AbcMultiNameCollisionFixer"] -->|cleans| ABC["com.jpexs.decompiler.flash.abc.ABC"]
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:1-188](), [src/com/jpexs/decompiler/flash/gui/MainPanel.java:1-118]()

---

## 4. Storage and Data Exchange Formats

* **SOL / AMF**: SOL files represent Flash Local Shared Objects (cookies), while AMF0 and AMF3 (Action Message Format) are serialization protocols used for data exchange and SOL internal storage.
  * *Code Entity*: `com.jpexs.decompiler.flash.sol.SolFile` [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:1-156](), `com.jpexs.decompiler.flash.amf.amf3.Amf3Value` [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java:1-119]()
* **Tag**: The atomic unit of data inside a SWF file header block. Tags define shapes, sounds, sprites, ActionScript bytecode (`DoABC`), and timeline markers (`ShowFrame`).
  * *Code Entity*: `com.jpexs.decompiler.flash.tags.Tag` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()

Sources: [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:1-156](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:1-123]()