<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 1 Overview · fetched 2026-11-16 -->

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

