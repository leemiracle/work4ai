<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the IDA ClassInformer Plugin, a reverse engineering tool that enhances analysis of Microsoft Visual C++ (MSVC) compiled binaries within the IDA Pro disassembler environment. The plugin specializes in discovering, analyzing, and presenting Run-Time Type Information (RTTI) data structures and virtual function tables (vftables) to aid in understanding C++ class hierarchies and object-oriented program structure.

For installation and basic usage instructions, see [Installation and Setup](#2.1) and [Using the Plugin](#2.2). For detailed technical architecture of individual components, see [Core Architecture](#3).

## Plugin Architecture Overview

The IDA ClassInformer Plugin operates as a native IDA Pro plugin that integrates seamlessly with the disassembler's plugin system. It consists of several interconnected systems that work together to analyze MSVC RTTI structures, validate findings, and present results through a Qt-based user interface.

### System Integration Architecture

```mermaid
graph TB
    subgraph "IDA_Pro_Environment" ["IDA Pro Environment"]
        IDA["IDA Pro Disassembler"]
        IDASDK["IDA SDK"]
        PLUGINSYS["Plugin System"]
        NETNODE["NetNode Storage"]
    end
    
    subgraph "ClassInformer_Plugin" ["ClassInformer Plugin"]
        MAIN["Main.cpp Controller"]
        RTTI["RTTI.cpp Analysis Engine"]
        VFTABLE["Vftable.cpp Scanner"]
        DIALOG["MainDialog.cpp UI Controller"]
        UTILS["Utility.cpp Helper Functions"]
    end
    
    subgraph "External_Dependencies" ["External Dependencies"]
        QT["Qt 5.15.2 Framework"]
        LIBXMP["libxmp Music Library"]
    end
    
    subgraph "Target_Binary" ["Target MSVC Binary"]
        RTTIDATA["RTTI Structures"]
        VFTDATA["Virtual Function Tables"]
        SEGMENTS[".rdata/.data Segments"]
    end
    
    IDA --> PLUGINSYS
    PLUGINSYS --> MAIN
    IDASDK --> MAIN
    MAIN --> NETNODE
    
    MAIN --> RTTI
    MAIN --> VFTABLE
    MAIN --> DIALOG
    MAIN --> UTILS
    
    QT --> DIALOG
    LIBXMP --> MAIN
    
    RTTI --> RTTIDATA
    VFTABLE --> VFTDATA
    RTTI --> SEGMENTS
    VFTABLE --> SEGMENTS
    
    DIALOG --> |"displays results"| IDA
    NETNODE --> |"persists data"| IDA
```

Sources: [README.md:1-134]()

### Core Processing Pipeline

The plugin follows a well-defined processing pipeline that begins with user activation and progresses through RTTI discovery, validation, structure placement, and result presentation.

```mermaid
flowchart TD
    START["Plugin Activation"] --> INIT["plugin_run() Entry Point"]
    INIT --> STORAGE_CHECK["Check NetNode Storage"]
    
    STORAGE_CHECK --> |"existing data"| PROMPT["Prompt Use Existing"]
    STORAGE_CHECK --> |"no data"| SHOW_DIALOG["Show MainDialog"]
    
    PROMPT --> |"use existing"| DISPLAY_RESULTS["Display RTTIChooser"]
    PROMPT --> |"scan again"| SHOW_DIALOG
    
    SHOW_DIALOG --> |"user accepts"| START_SCAN["Begin RTTI Scan"]
    SHOW_DIALOG --> |"user cancels"| END_PROCESS["Cleanup and Exit"]
    
    START_SCAN --> SCAN_STATIC["scanSegment4StaticCtor()"]
    SCAN_STATIC --> GATHER_RTTI["doRTTI_Scan()"]
    GATHER_RTTI --> SCAN_COLS["Scan Complete Object Locators"]
    SCAN_COLS --> SCAN_VFT["scanSegment4Vftables()"]
    
    SCAN_VFT --> VALIDATE["Validate RTTI Structures"]
    VALIDATE --> PLACE_STRUCTS["Place IDA Structures"]
    PLACE_STRUCTS --> STORE_RESULTS["Store in NetNode"]
    
    STORE_RESULTS --> DISPLAY_RESULTS
    DISPLAY_RESULTS --> USER_INTERACT["User Navigation"]
    USER_INTERACT --> |"double-click"| JUMP_IDA["jumpto() in IDA"]
    USER_INTERACT --> |"close"| END_PROCESS
    
    JUMP_IDA --> USER_INTERACT
```

Sources: [README.md:67-99]()

## Core Functionality

### RTTI Analysis Engine

The plugin's primary capability revolves around analyzing Microsoft Visual C++ Run-Time Type Information structures. These structures include Complete Object Locators (`RTTICompleteObjectLocator`), Type Descriptors (`RTTITypeDescriptor`), Class Hierarchy Descriptors (`RTTIClassHierarchyDescriptor`), and Base Class Descriptors (`RTTIBaseClassDescriptor`).

The analysis engine performs several key operations:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| Structure Discovery | Locate RTTI data in binary segments | `doRTTI_Scan()` function |
| Validation | Verify structure integrity and relationships | Architecture-specific validation routines |
| Name Resolution | Extract and demangle C++ class names | `type_info.name` processing |
| Hierarchy Mapping | Build inheritance relationships | `RTTIClassHierarchyDescriptor` analysis |

### Virtual Function Table Detection

The `Vftable.cpp` component implements virtual function table discovery by scanning for patterns that indicate the presence of vftables and their associated RTTI data. The scanner identifies vftables through their relationship to Complete Object Locators and validates them through structure analysis.

### Data Persistence and Caching

Results are stored using IDA Pro's NetNode system, which provides persistent storage across IDA database sessions. This allows users to avoid re-scanning large binaries and enables incremental analysis workflows.

Sources: [README.md:43-49](), [README.md:18-21]()

## User Interface System

### Qt-Based Interface Architecture

```mermaid
graph LR
    subgraph "Qt_Framework" ["Qt 5.15.2 Framework"]
        QTCORE["Qt5Core"]
        QTGUI["Qt5Gui"]
        QTWIDGETS["Qt5Widgets"]
    end
    
    subgraph "Dialog_System" ["Configuration System"]
        MAINDIALOG["MainDialog Class"]
        DIALOG_UI["dialog.ui Form"]
        OPTIONS["Configuration Options"]
        SEGMENTS["Segment Selection"]
    end
    
    subgraph "Results_Display" ["Results Presentation"]
        CHOOSER["RTTIChooser Window"]
        RESULTS_TABLE["QTableWidget Results"]
        NAVIGATION["Jump-to Navigation"]
    end
    
    subgraph "Resources" ["Visual Resources"]
        QRC["ClassInformerRes.qrc"]
        STYLES["Material Design QSS"]
        AUDIO["OGG Audio Files"]
        IMAGES["PNG Graphics"]
    end
    
    QTCORE --> MAINDIALOG
    QTGUI --> MAINDIALOG
    QTWIDGETS --> MAINDIALOG
    
    MAINDIALOG --> DIALOG_UI
    MAINDIALOG --> OPTIONS
    MAINDIALOG --> SEGMENTS
    
    MAINDIALOG --> |"on success"| CHOOSER
    CHOOSER --> RESULTS_TABLE
    RESULTS_TABLE --> NAVIGATION
    
    QRC --> STYLES
    QRC --> AUDIO
    QRC --> IMAGES
    
    STYLES --> MAINDIALOG
    STYLES --> CHOOSER
    
    NAVIGATION --> |"jumpto()"| IDA_VIEW["IDA Pro Disassembly View"]
```

Sources: [README.md:74-81]()

The user interface consists of two primary components:

1. **Configuration Dialog (`MainDialog`)**: Presents options for structure placement, static initializer processing, and audio notifications
2. **Results Chooser (`RTTIChooser`)**: Displays discovered vftables in a sortable, navigable table format

### Special Features

The plugin includes a unique "Plug-intro" system that presents an animated banner with music when launched. This feature can be configured through IDA's `plugins.cfg` file with different modes:

- Normal mode (default): Full intro with music
- Silent mode: Intro without music  
- Disabled mode: No intro

Sources: [README.md:22-38]()

## Key Systems Integration

The plugin integrates multiple specialized systems to deliver its functionality:

| System | Primary Files | Purpose |
|--------|---------------|---------|
| Plugin Controller | `Main.cpp` | Entry point, lifecycle management, coordination |
| RTTI Analysis | `RTTI.cpp` | Structure discovery, validation, processing |
| VFTable Scanning | `Vftable.cpp` | Virtual function table detection |
| User Interface | `MainDialog.cpp` | Configuration and results presentation |
| Utility Functions | `Utility.cpp` | Helper functions, name demangling, formatting |

The plugin's architecture enables it to complement IDA Pro's built-in RTTI analysis while providing enhanced visualization and additional discovery capabilities for complex C++ class hierarchies.

Sources: [README.md:1-134]()

---

