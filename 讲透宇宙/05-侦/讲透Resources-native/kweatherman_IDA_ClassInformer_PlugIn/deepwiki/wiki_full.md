# Page: Overview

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

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing, configuring, and using the IDA ClassInformer Plugin. The plugin analyzes Microsoft Visual C++ (MSVC) compiled binaries to locate and process Run-Time Type Information (RTTI) data and virtual function tables (vftables).

For technical details about the plugin's internal architecture and processing algorithms, see [Core Architecture](#3). For information about building and modifying the plugin, see [Development Guide](#5).

## Plugin Overview

The IDA ClassInformer Plugin enhances reverse engineering of MSVC-compiled binaries by automatically:

- Scanning for virtual function tables with associated RTTI data
- Placing structures, names, labels, and comments for vftables
- Defining known RTTI data structures in IDA
- Generating a browsable list of discovered classes with inheritance information
- Processing static initializers and terminators (constructors/destructors)

```mermaid
flowchart TD
    START["User Activates Plugin"] --> STORAGE{"Existing Storage?"}
    STORAGE -->|"Yes"| ASK{"Use Existing Data?"}
    STORAGE -->|"No"| CONFIG["Show Configuration Dialog"]
    
    ASK -->|"Yes"| DISPLAY["Display Results Chooser"]
    ASK -->|"No"| CONFIG
    
    CONFIG --> OPTIONS["Configure Processing Options"]
    OPTIONS --> SEGMENTS["Select Segments to Scan"]
    SEGMENTS --> VALIDATE{"User Accepts?"}
    
    VALIDATE -->|"Cancel"| END["End"]
    VALIDATE -->|"OK"| PROCESS["Start Processing"]
    
    PROCESS --> WAITBOX["Show Progress Dialog"]
    WAITBOX --> RTTI["Process RTTI Data"]
    RTTI --> VFTABLE["Scan for VFTables"]
    VFTABLE --> STORE["Store Results in NetNode"]
    
    STORE --> DISPLAY
    DISPLAY --> INTERACT["User Interaction"]
    INTERACT --> NAVIGATE["Navigate to IDA Address"]
    NAVIGATE --> INTERACT
    
    INTERACT --> CLOSE["Close Window"]
    CLOSE --> END
```

Sources: [Main.cpp:352-521](), [README.md:67-98]()

## Installation and Setup

### Prerequisites

- IDA Pro (version 7.0 or later recommended)
- Target binary compiled with Microsoft Visual C++
- Qt 5.15.2 framework (typically included with IDA Pro)

### Installation Steps

1. **Copy Plugin File**: Place `IDA_ClassInformer.dll` in your IDA Pro plugins directory (typically `<IDA_DIR>/plugins/`)

2. **Configure Hotkey**: Edit the `plugins.cfg` file in your IDA Pro directory to assign a hotkey:

```
; ClassInformer plugin configuration
IDA_ClassInformer IDA_ClassInformer_PlugIn Alt-2 0 WIN
```

3. **Optional Hotkey Variants**: Different startup modes can be configured:
   - `Alt-2 0`: Normal mode with intro music
   - `Alt-2 1`: Normal mode without music  
   - `Alt-2 2`: Skip intro entirely

### Hotkey Conflicts

If using `Alt-2`, you may need to edit `idagui.cfg` to free up the hotkey:

```
"WindowActivate2": [0], //["Alt-2"],
```

Sources: [README.md:52-63](), [README.md:25-37]()

## Configuration Dialog

### Accessing the Plugin

Launch ClassInformer via:
- Assigned hotkey (e.g., `Alt-2`)
- IDA Pro menu: **Edit → Plugins → Class Informer**
- Plugin window if available

```mermaid
graph TD
    LAUNCH["Launch Plugin"] --> COMPILER{"Compiler Check"}
    COMPILER -->|"MSVC"| STORAGE["Check Existing Storage"]
    COMPILER -->|"Other"| WARNING["Show Compiler Warning"]
    WARNING --> CONTINUE{"Continue Anyway?"}
    CONTINUE -->|"Yes"| STORAGE
    CONTINUE -->|"No"| ABORT["Abort"]
    
    STORAGE -->|"Found"| REUSE{"Reuse Existing?"}
    STORAGE -->|"None"| DIALOG["Show MainDialog"]
    REUSE -->|"Yes"| RESULTS["Display Results"]
    REUSE -->|"No"| DIALOG
    
    DIALOG --> OPTIONS["Configure Options"]
    OPTIONS --> SEGMENTS["Select Segments"]
    SEGMENTS --> ACCEPT{"User Accepts?"}
    ACCEPT -->|"Yes"| PROCESS["Start Processing"]
    ACCEPT -->|"No"| ABORT
```

Sources: [Main.cpp:403-440](), [Main.cpp:420-431]()

### Configuration Options

The main configuration dialog (`MainDialog`) provides three key options:

| Option | Description | Code Reference |
|--------|-------------|----------------|
| **Place structures** | Define RTTI data structures in IDA; disable for comments-only mode | `g_optionPlaceStructs` |
| **Process static initializers & terminators** | Process constructor/destructor tables | `g_optionProcessStatic` | 
| **Audio on completion** | Play sound notification when scanning completes | `g_optionAudioOnDone` |

### Segment Selection

The dialog includes a segment selector (`SegSelect`) allowing users to:

- Choose specific segments to scan for RTTI data
- Select all segments for comprehensive analysis  
- Exclude segments known to not contain relevant data

```mermaid
graph LR
    DIALOG["MainDialog"] --> CHECKBOX1["g_optionPlaceStructs"]
    DIALOG --> CHECKBOX2["g_optionProcessStatic"]
    DIALOG --> CHECKBOX3["g_optionAudioOnDone"] 
    DIALOG --> SEGSELECT["SegSelect Widget"]
    
    SEGSELECT --> SEGMENTS["User Selected Segments"]
    SEGMENTS --> VALIDATION["Segment Validation"]
    
    CHECKBOX1 --> OPTIONS["Processing Options"]
    CHECKBOX2 --> OPTIONS
    CHECKBOX3 --> OPTIONS
    
    OPTIONS --> PROCESS["gatherRttiDataSet()"]
    VALIDATION --> PROCESS
```

Sources: [Main.cpp:73-75](), [Main.cpp:434-440]()

## Processing Workflow

### Analysis Pipeline

Once configuration is complete, the plugin executes the following processing pipeline:

```mermaid
flowchart TD
    START["Processing Started"] --> WAITBOX["WaitBox::show()"]
    WAITBOX --> CACHE["cacheSegments()"]
    CACHE --> STATIC{"g_optionProcessStatic?"}
    
    STATIC -->|"Yes"| CTORDTOR["processStaticTables()"]
    STATIC -->|"No"| RTTI["gatherRttiDataSet()"]
    CTORDTOR --> RTTI
    
    RTTI --> GATHER["RTTI::gatherKnownRttiData()"]
    GATHER --> FINDCOLS["findCols()"]
    FINDCOLS --> FINDVFT["findVftables()"]
    FINDVFT --> STORE["Store Results"]
    
    STORE --> AUDIO{"g_optionAudioOnDone?"}
    AUDIO -->|"Yes"| SOUND["OggPlay::playFromMemory()"]
    AUDIO -->|"No"| STATS["showEndStats()"]
    SOUND --> STATS
    
    STATS --> RESULTS["Display Results Chooser"]
```

Sources: [Main.cpp:446-506](), [Main.cpp:581-613]()

### Storage System

Results are persisted using IDA's netnode system with the following structure:

| Storage Element | Purpose | Code Reference |
|----------------|---------|----------------|
| `NETNODE_NAME` | Node identifier: `"$ClassInformer_node"` | [Main.cpp:14]() |
| `NN_DATA_TAG` | Metadata storage (version, count) | [Main.cpp:15]() |
| `NN_TABLE_TAG` | Table entries (RTTI results) | [Main.cpp:16]() |
| `TBLENTRY` | Individual result structure | [Main.cpp:27-35]() |

Sources: [Main.cpp:133-150](), [Main.cpp:27-36]()

## Results Display and Navigation

### Results Chooser Window

The plugin displays discovered RTTI data in a specialized chooser window (`rtti_chooser`) with the following columns:

| Column | Description | Format |
|--------|-------------|--------|
| **Vftable** | Virtual function table address | Hexadecimal address |
| **Methods** | Number of methods in vftable | Decimal count |
| **Flags** | Inheritance type flags | M (Multiple), V (Virtual), A (Ambiguous) |
| **Type** | Class type name | Extracted from mangled name |
| **Hierarchy** | Class inheritance chain | Parent:Child relationships |

```mermaid
graph TD
    CHOOSER["rtti_chooser"] --> COLUMNS["Column Data Generation"]
    COLUMNS --> ADDRESS["Format Address"]
    COLUMNS --> METHODS["Method Count"]
    COLUMNS --> FLAGS["Inheritance Flags"]
    COLUMNS --> TYPE["Class Type Name"]
    COLUMNS --> HIERARCHY["Inheritance Chain"]
    
    ADDRESS --> FORMAT["addressFormat String"]
    FLAGS --> CHD_FLAGS["RTTI::CHD_MULTINH<br/>RTTI::CHD_VIRTINH<br/>RTTI::CHD_AMBIGUOUS"]
    
    CHOOSER --> INTERACT["User Interaction"]
    INTERACT --> ENTER["enter() Method"]
    ENTER --> JUMPTO["jumpto() to Address"]
    
    CHOOSER --> STYLING["customizeChooseWindow()"]
    STYLING --> QSS["view-style.qss"]
    STYLING --> SORT["Sort by Type Column"]
```

Sources: [Main.cpp:185-295](), [Main.cpp:312-349]()

### Navigation Features

- **Double-click navigation**: Click any row to jump to the corresponding vftable address in IDA
- **Color coding**: Non-parent classes in inheritance hierarchies are displayed with gray background
- **Sorting**: Results are automatically sorted by type name in descending order
- **Column sizing**: Columns resize to content with the hierarchy column expanding to show full inheritance chains

### Window Customization

The chooser window applies custom styling through:

- Qt stylesheet from `view-style.qss` resource
- Custom row heights (24 pixels)
- Automatic column resizing with `ResizeToContents` mode
- Custom icon loaded from `icon.png` resource

Sources: [Main.cpp:312-349](), [Main.cpp:322-324]()

## Audio Feedback

### Completion Notification

When `g_optionAudioOnDone` is enabled and processing takes longer than 2.4 seconds, the plugin plays a completion sound:

- **Audio file**: `completed.ogg` from embedded resources
- **Playback**: Uses `OggPlay` system for audio playback
- **Format**: OGG Vorbis audio loaded into memory and played

Sources: [Main.cpp:478-491](), [Main.cpp:114]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| No results found | Non-MSVC compiled binary | Verify binary was compiled with Visual C++ |
| Plugin won't load | Missing dependencies | Ensure Qt libraries are available |
| Hotkey conflicts | IDA default bindings | Modify `idagui.cfg` to free hotkey |
| Processing hangs | Large binary analysis | Use segment selection to limit scope |

### Error Messages

- **"Must wait for IDA to finish processing"**: IDA analysis is still running; wait for completion
- **"Storage version mismatch, must rescan"**: Stored data format has changed; rescan required
- **"Bad input address range"**: Invalid memory addresses detected during processing

Sources: [Main.cpp:358-362](), [Main.cpp:405-410]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDA_ClassInformer_PlugIn.vcxproj](IDA_ClassInformer_PlugIn.vcxproj)
- [README.md](README.md)

</details>



This document covers the installation and configuration of the IDA ClassInformer Plugin for end users and developers. It includes binary installation for immediate use, plugin configuration options, and build setup for development work.

For information about using the plugin after installation, see [Using the Plugin](#2.2). For detailed build system information including project structure and dependencies, see [Build System and Dependencies](#5.1).

## Prerequisites

The IDA ClassInformer Plugin requires the following components to function properly:

| Component | Version | Purpose |
|-----------|---------|---------|
| IDA Pro | 7.0+ | Host disassembler environment |
| Windows | 10+ | Operating system (x64) |
| Qt Framework | 5.15.2 | User interface (runtime) |
| Visual Studio | 2019+ | Build tools (development only) |

```mermaid
graph TB
    subgraph "Runtime Environment"
        IDA["IDA Pro 7.0+"]
        QTRUNTIME["Qt 5.15.2 Runtime"]
        PLUGIN["IDA_ClassInformer.dll"]
        CONFIG["plugins.cfg"]
    end
    
    subgraph "Target Binaries"
        MSVC["MSVC Compiled Binaries"]
        RTTI["RTTI Data Structures"]
    end
    
    IDA --> CONFIG
    CONFIG --> PLUGIN
    PLUGIN --> QTRUNTIME
    PLUGIN --> MSVC
    MSVC --> RTTI
    
    style PLUGIN fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Installation Prerequisites Diagram**

Sources: [README.md:6-8](), [IDA_ClassInformer_PlugIn.vcxproj:47-48]()

## Binary Installation

For end users who want to use the pre-built plugin without compiling from source:

### Step 1: Obtain Plugin Binary

Download or build the `IDA_ClassInformer.dll` plugin file. The plugin supports three build configurations:

- **Release**: Standard production build
- **Debug**: Development build with debugging symbols  
- **SPECIAL_EDITION**: Enhanced build with additional features including plug-intro system

### Step 2: Copy Plugin File

Copy the plugin DLL to your IDA Pro plugins directory:

```
<IDA_Installation_Directory>\plugins\IDA_ClassInformer.dll
```

The build system automatically performs this copy operation via the post-build event defined in the project file.

### Step 3: Configure Plugin Hotkey

Edit the `plugins.cfg` file in your IDA Pro installation directory to assign a hotkey for the plugin:

```text
; ClassInformer RTTI analysis plugin
IDA_ClassInformer IDA_ClassInformer Alt-2 0 WIN
```

The configuration format follows IDA's plugin configuration syntax:
- Plugin name: `IDA_ClassInformer`
- Display name: `IDA_ClassInformer` 
- Hotkey: `Alt-2` (customizable)
- Argument: `0` (controls intro mode)
- Platform: `WIN`

Sources: [README.md:54-63](), [IDA_ClassInformer_PlugIn.vcxproj:201](), [IDA_ClassInformer_PlugIn.vcxproj:286]()

## Plugin Configuration Options

The plugin supports different operational modes controlled by the argument parameter in `plugins.cfg`:

```mermaid
flowchart TD
    CONFIG["plugins.cfg Entry"] --> ARG0["Argument: 0"]
    CONFIG --> ARG1["Argument: 1"] 
    CONFIG --> ARG2["Argument: 2"]
    
    ARG0 --> FULL["Full Experience"]
    ARG1 --> NOMUSIC["No MOD Music"]
    ARG2 --> NOINTRO["No Intro"]
    
    FULL --> PLUGINTRO["Plug-intro with Music"]
    FULL --> ANALYSIS["RTTI Analysis"]
    
    NOMUSIC --> PLUGINTRO_SILENT["Plug-intro without Music"] 
    NOMUSIC --> ANALYSIS
    
    NOINTRO --> ANALYSIS
    
    style CONFIG fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ANALYSIS fill:#e8f5e8,stroke:#333,stroke-width:2px
```

**Plugin Configuration Modes**

### Hotkey Configuration

If using `Alt-2` as the hotkey, you may need to modify your `idagui.cfg` file to free up the key binding:

```text
"WindowActivate2": [0], //["Alt-2"],
```

This disables IDA's default `Alt-2` binding to allow the plugin to use it.

Sources: [README.md:23-37]()

## Development Build Setup

For developers who want to build the plugin from source:

### Environment Variables

Set up the following environment variables for the build system:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `_IDADIR` | IDA Pro installation path | `C:\IDA` |
| `IDASUPPORT` | Support libraries path | `C:\IDA_Support` |

### Required Dependencies

The build system expects these dependency directories:

```mermaid
graph TB
    subgraph "IDA SDK Structure"
        IDASDK["$(_IDADIR)/idasdk"]
        SDKINC["include/"]
        SDKLIB64["lib/x64_win_vc_64/"]
        SDKLIBQT["lib/x64_win_qt/"]
    end
    
    subgraph "Support Libraries"
        SUPPORT["$(IDASUPPORT)"]
        UTILITY["Utility/"]
        WAITEX["IDA_WaitEx/"]
        OGGPLAYER["IDA_OggPlayer/"] 
        SEGSELECT["IDA_SegmentSelect/"]
    end
    
    subgraph "Qt Framework"
        QT["Qt 5.15.2"]
        QTCORE["Qt5Core.lib"]
        QTGUI["Qt5Gui.lib"]
        QTWIDGETS["Qt5Widgets.lib"]
    end
    
    IDASDK --> SDKINC
    IDASDK --> SDKLIB64
    IDASDK --> SDKLIBQT
    
    SUPPORT --> UTILITY
    SUPPORT --> WAITEX
    SUPPORT --> OGGPLAYER
    SUPPORT --> SEGSELECT
    
    QT --> QTCORE
    QT --> QTGUI
    QT --> QTWIDGETS
    
    style IDASDK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SUPPORT fill:#e8f5e8,stroke:#333,stroke-width:2px
    style QT fill:#fff3e0,stroke:#333,stroke-width:2px
```

**Build Dependencies Structure**

### Build Configurations

The Visual Studio project supports three configurations:

1. **Debug|x64**: Development build with debugging information
2. **Release|x64**: Optimized production build
3. **SPECIAL_EDITION|x64**: Enhanced build with `SPECIAL_EDITION` preprocessor definition

Each configuration automatically copies the built DLL to the IDA plugins directory via post-build events.

Sources: [IDA_ClassInformer_PlugIn.vcxproj:3-15](), [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:249](), [IDA_ClassInformer_PlugIn.vcxproj:334](), [IDA_ClassInformer_PlugIn.vcxproj:186-187](), [IDA_ClassInformer_PlugIn.vcxproj:268-269](), [IDA_ClassInformer_PlugIn.vcxproj:353-354]()

## Plugin Loading Verification

After installation, verify the plugin loads correctly by:

1. Starting IDA Pro
2. Checking the Edit → Plugins menu for "IDA_ClassInformer"  
3. Testing the assigned hotkey (e.g., `Alt-2`)
4. Confirming no error messages appear in IDA's output window

The plugin will display its configuration dialog when successfully activated, indicating proper installation and dependency resolution.

Sources: [README.md:69-73]()

---

# Page: Using the Plugin

# Using the Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [MainDialog.cpp](MainDialog.cpp)
- [README.md](README.md)

</details>



This document provides a step-by-step guide for running the IDA ClassInformer Plugin and interpreting its results. It covers the plugin activation process, configuration options, analysis workflow, and how to navigate the generated output.

For information about installing the plugin, see [Installation and Setup](#2.1). For technical details about the underlying analysis systems, see [Core Architecture](#3).

## Plugin Activation

The ClassInformer plugin can be activated through multiple methods once properly configured:

| Method | Description |
|--------|-------------|
| **Hotkey** | Use the assigned hotkey (e.g., `Alt-2`) as configured in `plugins.cfg` |
| **Menu Navigation** | Access via IDA Pro's **Edit** → **Plugins** menu |
| **Command Line** | Execute through IDA's plugin system |

Upon activation, the plugin performs initial checks and determines whether to use existing analysis data or perform a new scan.

**User Workflow Overview**

```mermaid
flowchart TD
    USER[User Activates Plugin] --> CHECK{Existing Data?}
    CHECK -->|Yes| ASK{Use Stored Results?}
    CHECK -->|No| CONFIG["Show MainDialog"]
    
    ASK -->|Yes| CHOOSER["Display rtti_chooser"]
    ASK -->|No| CONFIG
    
    CONFIG --> VALIDATE{User Input Valid?}
    VALIDATE -->|Cancel| END[End]
    VALIDATE -->|Continue| PROCESS["Execute Analysis Pipeline"]
    
    PROCESS --> COMPLETE{Analysis Complete?}
    COMPLETE -->|Success| CHOOSER
    COMPLETE -->|Aborted| END
    
    CHOOSER --> INTERACT["User Navigates Results"]
    INTERACT --> JUMP["jumpto(ea_t vft)"]
    JUMP --> INTERACT
    
    INTERACT --> CLOSE["chooser closed()"]
    CLOSE --> CLEANUP["freeWorkingData()"]
    CLEANUP --> END
    
    style CONFIG fill:#e8f5e8
    style CHOOSER fill:#e1f5fe
    style PROCESS fill:#fff3e0
```

Sources: [Main.cpp:352-521](), [README.md:69-72]()

## Configuration Dialog

When new analysis is required, the plugin displays the `MainDialog` configuration interface with several key options:

### Dialog Options

The configuration dialog (`MainDialog`) presents three primary checkbox options:

| Option | Purpose | Default State |
|--------|---------|---------------|
| **Place structures** | Enable RTTI data structure definitions in IDA | Checked |
| **Process static initializers & terminators** | Analyze constructor/destructor tables | Checked |
| **Audio on completion** | Play notification sound when analysis finishes | Checked |

**Configuration Dialog Flow**

```mermaid
flowchart LR
    MAINDLG["MainDialog::MainDialog()"] --> SETUP["setupUi(this)"]
    SETUP --> STYLE["setStyleSheet(QSS)"]
    STYLE --> SEGMENTS["segmentSelect() option"]
    
    SEGMENTS --> VALIDATE{User Action}
    VALIDATE -->|CONTINUE| ACCEPT["QDialogButtonBox::AcceptRole"]
    VALIDATE -->|CANCEL| REJECT["QDialogButtonBox::RejectRole"]
    VALIDATE -->|Choose Segments| SEGSELECT["SegSelect::select()"]
    
    ACCEPT --> RETURN["Return options to run()"]
    REJECT --> CANCEL["User Canceled"]
    SEGSELECT --> SEGMENTS
    
    style MAINDLG fill:#e8f5e8
    style SEGSELECT fill:#f3e5f5
```

Sources: [MainDialog.cpp:12-62](), [MainDialog.cpp:71-86]()

### Segment Selection

The dialog includes an optional **Choose Segments** feature that allows users to specify which memory segments to analyze. This is handled by the `SegSelect::select()` function with hints for data and read-only data segments.

```mermaid
flowchart TD
    BUTTON["Choose Segments Button"] --> SEGSELECT["SegSelect::select()"]
    SEGSELECT --> FILTER["Filter with DATA_HINT | RDATA_HINT"]
    FILTER --> DISPLAY["Present segment list dialog"]
    DISPLAY --> USER_SELECT["User selects segments"]
    USER_SELECT --> STORE["Store in SegSelect::segments"]
    STORE --> RETURN["Return to MainDialog"]
    
    style SEGSELECT fill:#f3e5f5
    style STORE fill:#e1f5fe
```

Sources: [MainDialog.cpp:65-68]()

## Analysis Processing

When the user continues with analysis, the plugin executes a multi-stage processing pipeline:

### Processing Stages

1. **Data Caching** - Cache segment information via `cacheSegments()`
2. **Static Table Processing** - Analyze constructor/destructor tables if enabled
3. **RTTI Data Gathering** - Execute `gatherRttiDataSet()` pipeline
4. **Result Storage** - Store findings in netnode persistent storage

**Analysis Pipeline Code Flow**

```mermaid
flowchart TD
    START["run() function entry"] --> CACHE["cacheSegments()"]
    CACHE --> STATIC{Process Static Tables?}
    
    STATIC -->|Yes| PROCTABLES["processStaticTables()"]
    STATIC -->|No| GATHER["gatherRttiDataSet()"]
    PROCTABLES --> GATHER
    
    GATHER --> RTTIKNOWN["RTTI::gatherKnownRttiData()"]
    RTTIKNOWN --> FINDCOLS["findCols(segments)"]
    FINDCOLS --> SCANVFT["findVftables(segments)"]
    SCANVFT --> STORE["Store to netNode"]
    
    STORE --> AUDIO{Audio Enabled?}
    AUDIO -->|Yes| PLAYSOUND["OggPlay::playFromMemory()"]
    AUDIO -->|No| STATS["showEndStats()"]
    PLAYSOUND --> STATS
    
    STATS --> CHOOSER["new rtti_chooser()"]
    
    style GATHER fill:#fff3e0
    style CHOOSER fill:#e1f5fe
    style STORE fill:#f3e5f5
```

Sources: [Main.cpp:442-506](), [Main.cpp:1582-1613]()

## Results Display and Navigation

Upon successful analysis, the plugin presents results in the `rtti_chooser` window - a specialized IDA chooser interface.

### Results Table Format

The results are displayed in a five-column table:

| Column | Format | Description |
|--------|--------|-------------|
| **Vftable** | Hexadecimal Address | Memory address of the virtual function table |
| **Methods** | Decimal Count | Number of virtual methods in the table |
| **Flags** | Letter Codes | `M`=Multiple Inheritance, `V`=Virtual Inheritance, `A`=Ambiguous |
| **Type** | Class Name | The class type name (extracted from RTTI) |
| **Hierarchy** | Inheritance Chain | Complete class hierarchy showing inheritance relationships |

### Result Entry Example

```
Vftable   Methods Flags Type    Hierarchy
0046769C  077     -     CEdit   CEdit:CWnd, CCmdTarget, CObject; (SI)
```

This indicates:
- VFTable at address `0x0046769C`
- Contains 77 virtual methods  
- Single Inheritance (SI) pattern
- Class hierarchy: `CEdit` inherits from `CWnd`, which inherits from `CCmdTarget`, which inherits from `CObject`

**Chooser Window Implementation**

```mermaid
flowchart LR
    CHOOSER["rtti_chooser"] --> GETROW["get_row()"]
    GETROW --> NETNODE["getTableEntry(TBLENTRY)"]
    NETNODE --> FORMAT["Format table columns"]
    
    FORMAT --> DISPLAY["Display in IDA chooser"]
    DISPLAY --> USER["User Interaction"]
    
    USER --> DOUBLECLICK["enter() callback"]
    DOUBLECLICK --> JUMPTO["jumpto(e.vft)"]
    JUMPTO --> IDAVIEW["Navigate to address in IDA"]
    
    USER --> CLOSE["closed() callback"]
    CLOSE --> CLEANUP["freeWorkingData()"]
    
    style NETNODE fill:#f3e5f5
    style JUMPTO fill:#e1f5fe
```

Sources: [Main.cpp:185-295](), [Main.cpp:508-516]()

### Interactive Navigation

The results window supports several interaction modes:

- **Double-click any row**: Navigates to the corresponding vftable address in IDA's disassembly view
- **Column sorting**: Click column headers to sort results by vftable address, method count, type name, etc.
- **Visual indicators**: Non-parent classes in inheritance hierarchies are displayed with grayed background

### Data Persistence

Results are automatically stored in IDA's netnode system for quick retrieval:

- **Storage Key**: `"$ClassInformer_node"`
- **Version Tracking**: Format version `MAKEWORD(6, 0)` ensures compatibility
- **Incremental Updates**: Subsequent runs can reuse existing analysis data

```mermaid
flowchart TD
    NETNODE["netnode(NETNODE_NAME)"] --> VERSION["getStoreVersion()"]
    VERSION --> COUNT["getTableCount()"]
    COUNT --> ENTRIES["getTableEntry() for each"]
    
    ENTRIES --> DISPLAY["Populate rtti_chooser"]
    
    NEWDATA["New Analysis Results"] --> STORE["setTableEntry()"]
    STORE --> UPDATE["setTableCount()"]
    UPDATE --> PERSIST["IDA Database Storage"]
    
    style NETNODE fill:#f3e5f5
    style PERSIST fill:#e1f5fe
```

Sources: [Main.cpp:133-151](), [Main.cpp:152-169]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [RTTI.cpp](RTTI.cpp)
- [Vftable.cpp](Vftable.cpp)

</details>



This document provides a technical overview of the IDA ClassInformer plugin's core system architecture and the interaction between its major components. It covers the plugin lifecycle, data processing pipeline, RTTI analysis engine, storage mechanisms, and the relationship between different analysis subsystems.

For information about building and compiling the plugin, see [Build System and Dependencies](#5.1). For details about the user interface components, see [User Interface](#4).

## Plugin Lifecycle and Control Flow

The ClassInformer plugin follows IDA Pro's standard plugin architecture with three main entry points that manage the plugin's lifecycle:

```mermaid
flowchart TD
    IDA["IDA Pro"] --> init["init()"]
    init --> term["term()"]
    init --> run["run()"]
    
    init --> InitCheck{"Platform Check"}
    InitCheck -->|"metapc"| KeepPlugin["PLUGIN_KEEP"]
    InitCheck -->|"other"| SkipPlugin["PLUGIN_SKIP"]
    
    run --> ConfigDialog["Configuration Dialog"]
    ConfigDialog --> ProcessingPipeline["Processing Pipeline"]
    ProcessingPipeline --> ResultsChooser["Results Chooser"]
    
    term --> Cleanup["Resource Cleanup"]
    term --> AudioStop["OggPlay::endPlay()"]
```

**Plugin Lifecycle Management**

Sources: [Main.cpp:96-106](), [Main.cpp:110-130](), [Main.cpp:352-521]()

The plugin implements IDA's standard lifecycle through three key functions:
- `init()` - Validates the target platform (x86/x64 only) and performs module handle setup
- `run()` - Main processing entry point that orchestrates the entire analysis pipeline  
- `term()` - Cleanup function that handles resource deallocation and audio system shutdown

## Data Processing Pipeline

The core processing pipeline follows a multi-stage approach that systematically analyzes different aspects of the target binary:

```mermaid
flowchart TD
    Start["Plugin Activation"] --> StorageCheck{"Existing Storage?"}
    StorageCheck -->|"Yes"| UseExisting["Use Cached Results"]
    StorageCheck -->|"No"| NewAnalysis["New Analysis"]
    
    NewAnalysis --> SegmentCache["cacheSegments()"]
    SegmentCache --> StaticTables["processStaticTables()"]
    StaticTables --> RTTIGather["gatherRttiDataSet()"]
    
    RTTIGather --> FindCOLs["findCols()"]
    FindCOLs --> FindVftables["findVftables()"]
    FindVftables --> ProcessResults["Process & Store Results"]
    
    ProcessResults --> ResultsDisplay["Display Results Chooser"]
    UseExisting --> ResultsDisplay
```

**Processing Pipeline Components**

Sources: [Main.cpp:416-506](), [Main.cpp:581-613](), [Main.cpp:917-964]()

The pipeline consists of several distinct phases:
1. **Segment Caching** - `cacheSegments()` builds a fast lookup table of code and data segments
2. **Static Table Processing** - `processStaticTables()` identifies C/C++ constructor and destructor tables  
3. **RTTI Data Gathering** - `gatherRttiDataSet()` orchestrates the main RTTI analysis phases
4. **COL Discovery** - `findCols()` scans segments for Complete Object Locators
5. **VFTable Analysis** - `findVftables()` identifies and processes virtual function tables

## RTTI Analysis Engine Architecture

The RTTI analysis system is built around Microsoft Visual C++ RTTI structures and follows a hierarchical validation approach:

```mermaid
graph TD
    subgraph "RTTI Structure Hierarchy"
        COL["_RTTICompleteObjectLocator"]
        TD["type_info (TypeDescriptor)"]
        CHD["_RTTIClassHierarchyDescriptor"]
        BCD["_RTTIBaseClassDescriptor"]
        PMD["PMD (Displacement Data)"]
    end
    
    subgraph "Validation Functions"
        COLValid["_RTTICompleteObjectLocator::isValid()"]
        TDValid["type_info::isValid()"]
        CHDValid["_RTTIClassHierarchyDescriptor::isValid()"]
        BCDValid["_RTTIBaseClassDescriptor::isValid()"]
    end
    
    subgraph "Structure Placement"
        TryStruct["tryStructRTTI()"]
        PlaceTD["type_info::tryStruct()"]
        PlaceCHD["_RTTIClassHierarchyDescriptor::tryStruct()"]
        PlaceBCD["_RTTIBaseClassDescriptor::tryStruct()"]
    end
    
    COL --> TD
    COL --> CHD
    CHD --> BCD
    BCD --> TD
    BCD --> PMD
    
    COLValid --> TDValid
    COLValid --> CHDValid
    CHDValid --> BCDValid
    BCDValid --> TDValid
    
    TryStruct --> PlaceTD
    TryStruct --> PlaceCHD
    TryStruct --> PlaceBCD
```

**RTTI Structure Management**

Sources: [RTTI.cpp:734-802](), [RTTI.cpp:901-934](), [RTTI.cpp:1069-1132](), [RTTI.cpp:387-592]()

The RTTI engine provides:
- **Structure Validation** - Each RTTI type has an `isValid()` method that performs integrity checks
- **Automatic Structure Placement** - `tryStruct()` functions place IDA structures at validated addresses
- **Name Generation** - Structures are automatically named using Microsoft's mangling conventions
- **Cross-Reference Handling** - The system maintains address sets (`colSet`, `bcdSet`, etc.) to avoid duplicate processing

## Virtual Function Table Analysis

The VFTable analysis works in conjunction with the RTTI system to identify and process virtual function tables:

```mermaid
flowchart LR
    subgraph "VFTable Detection"
        VFTScan["scanSeg4Vftables()"]
        COLPtr["COL Pointer Detection"]
        VFTValidate["vftable::getTableInfo()"]
    end
    
    subgraph "VFTable Processing"
        ProcessVFT["RTTI::processVftable()"]
        HierarchyBuild["Build Class Hierarchy"]
        NameGeneration["Generate Names"]
    end
    
    subgraph "Integration"
        RTTIData["RTTI Structure Data"]
        TableEntry["addTableEntry()"]
        ResultsStorage["NetNode Storage"]
    end
    
    VFTScan --> COLPtr
    COLPtr --> VFTValidate
    VFTValidate --> ProcessVFT
    
    ProcessVFT --> HierarchyBuild
    HierarchyBuild --> NameGeneration
    NameGeneration --> TableEntry
    
    RTTIData --> ProcessVFT
    TableEntry --> ResultsStorage
```

**VFTable Processing System**

Sources: [Main.cpp:1479-1537](), [Main.cpp:1539-1576](), [Vftable.cpp:11-107](), [RTTI.cpp:1429-1722]()

The VFTable analysis provides:
- **Table Identification** - `vftable::getTableInfo()` validates and measures virtual function tables
- **COL Association** - VFTables are linked to their associated Complete Object Locators
- **Method Counting** - Automatic detection of virtual function table boundaries
- **Hierarchy Construction** - Integration with RTTI data to build complete class hierarchies

## Data Storage and Persistence System

The plugin uses IDA's netnode system for persistent storage of analysis results:

```mermaid
graph TD
    subgraph "NetNode Structure"
        NN["netnode NETNODE_NAME"]
        DataTag["NN_DATA_TAG"]
        TableTag["NN_TABLE_TAG"]
    end
    
    subgraph "Data Storage"
        Version["NIDX_VERSION"]
        Count["NIDX_COUNT"]
        Entries["TBLENTRY structures"]
    end
    
    subgraph "Storage Operations"
        GetEntry["getTableEntry()"]
        SetEntry["setTableEntry()"]
        AddEntry["addTableEntry()"]
    end
    
    NN --> DataTag
    NN --> TableTag
    DataTag --> Version
    DataTag --> Count
    TableTag --> Entries
    
    GetEntry --> Entries
    SetEntry --> Entries
    AddEntry --> Entries
```

**Storage Architecture**

Sources: [Main.cpp:13-36](), [Main.cpp:134-151](), [Main.cpp:152-169](), [Main.cpp:390-395]()

The storage system provides:
- **Persistent Storage** - Results survive IDA session restarts using netnode `$ClassInformer_node`
- **Versioning** - Storage format versioning prevents compatibility issues (`DB_FORMAT_VERSION`)
- **Efficient Access** - Direct indexing into table entries with `TBLENTRY` structures
- **Metadata Management** - Tracks entry count and format version in dedicated indices

## Analysis Result Integration

The system integrates all analysis results into a unified data structure for presentation:

```mermaid
graph TD
    subgraph "Result Collection"
        VFTResults["VFTable Analysis Results"]
        RTTIData["RTTI Structure Information"]  
        HierarchyInfo["Class Hierarchy Data"]
    end
    
    subgraph "TBLENTRY Structure"
        VFTAddr["ea_t vft"]
        MethodCount["WORD methods"]
        Flags["WORD flags"]
        Description["char str[]"]
    end
    
    subgraph "Result Presentation"
        ChooserWindow["rtti_chooser"]
        TableDisplay["Results Table"]
        Navigation["IDA Navigation"]
    end
    
    VFTResults --> VFTAddr
    RTTIData --> Flags
    HierarchyInfo --> Description
    
    VFTAddr --> ChooserWindow
    MethodCount --> ChooserWindow
    Flags --> ChooserWindow
    Description --> ChooserWindow
    
    ChooserWindow --> TableDisplay
    TableDisplay --> Navigation
```

**Result Integration System**

Sources: [Main.cpp:25-36](), [Main.cpp:152-169](), [Main.cpp:185-296](), [RTTI.cpp:1684-1698]()

The integration system provides:
- **Unified Storage** - All analysis results are stored in `TBLENTRY` structures within the netnode
- **Rich Metadata** - Each entry includes VFTable address, method count, inheritance flags, and hierarchy description
- **Interactive Navigation** - Results are presented in a sortable, searchable chooser window with direct IDA navigation
- **Flag System** - Inheritance attributes (`CHD_MULTINH`, `CHD_VIRTINH`, `IS_TOP_LEVEL`) provide classification

## Cross-System Communication

The plugin's subsystems communicate through a well-defined set of global data structures and function interfaces:

```mermaid
graph LR
    subgraph "Global State"
        ColSet["eaSet colSet"]
        VftSet["eaSet vftSet"] 
        SuperSet["eaSet superSet"]
        SegmentCache["segmentCache"]
    end
    
    subgraph "Main Controller"
        RunFunc["run()"]
        ProcessStatic["processStaticTables()"]
        GatherRTTI["gatherRttiDataSet()"]
    end
    
    subgraph "RTTI Engine"
        RTTIProcess["RTTI::processVftable()"]
        StructPlace["tryStructRTTI()"]
        KnownGather["gatherKnownRttiData()"]
    end
    
    subgraph "VFTable Engine"  
        VFTAnalyze["vftable::getTableInfo()"]
        VFTScan["scanSeg4Vftables()"]
    end
    
    RunFunc --> ProcessStatic
    RunFunc --> GatherRTTI
    GatherRTTI --> KnownGather
    GatherRTTI --> VFTScan
    
    VFTScan --> RTTIProcess
    RTTIProcess --> VFTAnalyze
    RTTIProcess --> StructPlace
    
    ColSet -.-> VFTScan
    VftSet -.-> RTTIProcess  
    SuperSet -.-> KnownGather
    SegmentCache -.-> VFTScan
```

**Inter-System Communication**

Sources: [Main.cpp:48-63](), [RTTI.cpp:44-53](), [Main.cpp:581-613](), [RTTI.cpp:1729-1795]()

The communication architecture provides:
- **Shared Address Sets** - Global `eaSet` collections track discovered structures across all subsystems
- **Segment Caching** - Centralized `segmentCache` provides fast address-to-segment lookups
- **Function Interfaces** - Well-defined function signatures enable clean separation between analysis engines
- **State Management** - Global options (`g_optionPlaceStructs`, `g_optionProcessStatic`) coordinate behavior across systems

---

# Page: Plugin System and Main Controller

# Plugin System and Main Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [Main.h](Main.h)

</details>



This document covers the IDA Pro plugin integration layer and the main controller that orchestrates all ClassInformer operations. This includes the plugin lifecycle, entry points, configuration management, data storage, and coordination between the RTTI analysis engine, VFTable analysis, and user interface components.

For information about the actual RTTI structure analysis, see [RTTI Analysis Engine](#3.2). For VFTable detection and processing details, see [Virtual Function Table Analysis](#3.3). For data persistence mechanisms, see [Data Storage and Persistence](#3.4).

## Plugin Integration and Lifecycle

The ClassInformer plugin integrates with IDA Pro through the standard plugin interface, implementing the required entry points and maintaining plugin state throughout the analysis session.

### Plugin Entry Points

```mermaid
graph TD
    IDA["IDA Pro Core"] --> INIT["init()"]
    INIT --> CHECK["Check Processor Type"]
    CHECK -->|"metapc"| KEEP["PLUGIN_KEEP"]
    CHECK -->|"other"| SKIP["PLUGIN_SKIP"]
    
    KEEP --> RESIDENT["Plugin Stays Resident"]
    RESIDENT --> RUN["run()"]
    RUN --> ANALYSIS["Main Analysis Pipeline"]
    
    RESIDENT --> TERM["term()"]
    TERM --> CLEANUP["Resource Cleanup"]
    CLEANUP --> END["Plugin Unloaded"]
    
    style INIT fill:#e1f5fe
    style RUN fill:#f3e5f5
    style ANALYSIS fill:#e8f5e8
```

The plugin lifecycle is managed through three main functions in the `PLUGIN` descriptor structure:

| Function | Purpose | Return Behavior |
|----------|---------|----------------|
| `init()` | Initialize plugin, verify target architecture | `PLUGIN_KEEP` for x86/x64, `PLUGIN_SKIP` otherwise |
| `run()` | Execute main analysis pipeline | Always returns `TRUE` |
| `term()` | Cleanup resources on plugin unload | Frees working data and resources |

Sources: [Main.cpp:96-106](), [Main.cpp:109-130](), [Main.cpp:352-521](), [Main.cpp:1623-1634]()

### Plugin Descriptor Structure

The plugin registers itself with IDA through the `PLUGIN` export structure that defines its interface and capabilities:

```mermaid
graph LR
    PLUGIN["PLUGIN Structure"] --> VERSION["IDP_INTERFACE_VERSION"]
    PLUGIN --> FLAGS["PLUGIN_FIX"]
    PLUGIN --> INIT["init function pointer"]
    PLUGIN --> TERM["term function pointer"] 
    PLUGIN --> RUN["run function pointer"]
    PLUGIN --> META["Plugin metadata"]
    
    META --> COMMENT["Plugin description"]
    META --> HELP["Help text"]
    META --> NAME["'Class Informer'"]
    META --> HOTKEY["NULL (no hotkey)"]
```

Sources: [Main.cpp:1623-1634]()

## Main Controller Architecture

The main controller in the `run()` function orchestrates the entire analysis pipeline, managing configuration, data storage, processing coordination, and results presentation.

### Controller Flow Overview

```mermaid
flowchart TD
    START["run() Entry"] --> VERSION["Display Version Info"]
    VERSION --> AUTOCHECK["Check IDA Auto Analysis"]
    AUTOCHECK -->|"Not Ready"| ABORT1["Abort with Message"]
    AUTOCHECK -->|"Ready"| PLATCONF["Configure Platform"]
    
    PLATCONF --> RESOURCES["Initialize Resources"]
    RESOURCES --> NETNODE["Create NetNode Storage"]
    NETNODE --> EXISTING["Check Existing Storage"]
    
    EXISTING -->|"Found & Valid"| ASK["Ask User: Use Existing?"]
    EXISTING -->|"None/Invalid"| NEWSTORE["Create New Storage"]
    
    ASK -->|"Yes"| DISPLAY["Display Results"]
    ASK -->|"No"| NEWSTORE
    
    NEWSTORE --> COMPILER["Check Compiler Type"]
    COMPILER -->|"Not MSVC"| WARN["Warn User"]
    WARN --> DIALOG["Show Configuration Dialog"]
    COMPILER -->|"MSVC"| DIALOG
    
    DIALOG -->|"Cancel"| ABORT2["Abort"]
    DIALOG -->|"OK"| WAITBOX["Show Wait Box"]
    
    WAITBOX --> STRUCTS["Add RTTI Structures"]
    STRUCTS --> CACHE["Cache Segments"]
    CACHE --> STATIC["Process Static Tables"]
    STATIC --> GATHER["Gather RTTI Data"]
    GATHER --> STATS["Show End Stats"]
    STATS --> DISPLAY
    
    DISPLAY --> CUSTOMIZE["Customize Chooser Window"]
    CUSTOMIZE --> END["End"]
    
    ABORT1 --> END
    ABORT2 --> END
```

Sources: [Main.cpp:352-521]()

### Configuration and Storage Management

The main controller manages plugin configuration through global option variables and persists analysis results using IDA's netnode system:

```mermaid
graph TD
    subgraph "Configuration Options"
        PLACE["g_optionPlaceStructs"]
        STATIC_OPT["g_optionProcessStatic"]
        AUDIO["g_optionAudioOnDone"]
    end
    
    subgraph "NetNode Storage System"
        NETNODE["netnode *netNode"]
        VERSION_TAG["NIDX_VERSION"]
        COUNT_TAG["NIDX_COUNT"]
        DATA_TAG["NN_DATA_TAG ('A')"]
        TABLE_TAG["NN_TABLE_TAG ('S')"]
    end
    
    subgraph "Storage Functions"
        GET_VER["getStoreVersion()"]
        GET_COUNT["getTableCount()"]
        SET_COUNT["setTableCount()"]
        GET_ENTRY["getTableEntry()"]
        SET_ENTRY["setTableEntry()"]
    end
    
    NETNODE --> VERSION_TAG
    NETNODE --> COUNT_TAG
    NETNODE --> DATA_TAG
    NETNODE --> TABLE_TAG
    
    GET_VER --> VERSION_TAG
    GET_COUNT --> COUNT_TAG
    SET_COUNT --> COUNT_TAG
    GET_ENTRY --> TABLE_TAG
    SET_ENTRY --> TABLE_TAG
```

Sources: [Main.cpp:72-76](), [Main.cpp:13-23](), [Main.cpp:133-150]()

### Table Entry Management

The plugin stores analysis results in a structured format using the `TBLENTRY` structure within the netnode system:

| Field | Type | Purpose |
|-------|------|---------|
| `vft` | `ea_t` | Virtual function table address |
| `methods` | `WORD` | Number of methods in the table |
| `flags` | `WORD` | RTTI flags (multiple inheritance, virtual inheritance, etc.) |
| `strSize` | `WORD` | Size of the class name string |
| `str` | `char[]` | Class hierarchy string |

Sources: [Main.cpp:25-36](), [Main.cpp:152-169]()

## Results Display System

The main controller integrates with a Qt-based chooser window to display analysis results and provide navigation capabilities.

### RTTI Chooser Integration

```mermaid
graph TD
    CONTROLLER["Main Controller"] --> CREATE["new rtti_chooser()"]
    CREATE --> CHOOSER["rtti_chooser Class"]
    
    CHOOSER --> INHERIT["Inherits chooser_multi_t"]
    CHOOSER --> DISPLAY["Display Table Results"]
    CHOOSER --> NAVIGATE["Handle Navigation"]
    
    DISPLAY --> COLUMNS["5 Columns"]
    COLUMNS --> COL1["Vftable Address"]
    COLUMNS --> COL2["Method Count"]
    COLUMNS --> COL3["Flags (M/V/A)"]
    COLUMNS --> COL4["Type Name"]
    COLUMNS --> COL5["Hierarchy String"]
    
    NAVIGATE --> ENTER["enter() - Jump to Address"]
    NAVIGATE --> CLOSED["closed() - Free Working Data"]
    
    CHOOSER --> CUSTOMIZE["customizeChooseWindow()"]
    CUSTOMIZE --> STYLE["Apply QSS Styling"]
    CUSTOMIZE --> SORT["Sort by Type Name"]
    CUSTOMIZE --> RESIZE["Resize Columns"]
```

Sources: [Main.cpp:172-295](), [Main.cpp:312-349]()

### UI Customization and Styling

The main controller applies custom styling and behavior to the results chooser window through Qt integration:

```mermaid
graph LR
    CUSTOMIZE["customizeChooseWindow()"] --> FIND["Find TChooser Widget"]
    FIND --> APPLY["Apply view-style.qss"]
    APPLY --> TABLE["Find tchooser_table_widget_t"]
    TABLE --> SORT["Set Sort Column (3)"]
    SORT --> RESIZE["Resize to Contents"]
    RESIZE --> HEIGHT["Set Row Heights (24px)"]
```

Sources: [Main.cpp:312-349]()

## Processing Pipeline Coordination

The main controller coordinates between multiple analysis subsystems while managing user feedback and cancellation.

### Subsystem Coordination

```mermaid
graph TD
    CONTROLLER["Main Controller run()"] --> SEGCACHE["cacheSegments()"]
    CONTROLLER --> STATIC_PROC["processStaticTables()"]
    CONTROLLER --> RTTI_GATHER["gatherRttiDataSet()"]
    
    SEGCACHE --> SEGMENT["Segment Cache System"]
    STATIC_PROC --> CTOR["C++ Constructor Tables"]
    STATIC_PROC --> DTOR["C++ Destructor Tables"]
    STATIC_PROC --> INITTERM["_initterm Processing"]
    
    RTTI_GATHER --> KNOWN["RTTI::gatherKnownRttiData()"]
    RTTI_GATHER --> COLS["findCols() - COL Discovery"]
    RTTI_GATHER --> VFTS["findVftables() - VFT Discovery"]
    
    KNOWN --> EXISTING["Existing RTTI Types"]
    COLS --> COL_LIST["colList Container"]
    VFTS --> VFT_SET["vftSet Container"]
    
    COL_LIST --> PROCESS["RTTI Processing"]
    VFT_SET --> PROCESS
```

Sources: [Main.cpp:446-495](), [Main.cpp:581-613]()

### Wait Box and User Feedback

The controller integrates with a custom wait box system to provide user feedback during long-running operations:

```mermaid
graph LR
    WAITBOX["WaitBox System"] --> SHOW["WaitBox::show()"]
    SHOW --> UPDATE["WaitBox::updateAndCancelCheck()"]
    UPDATE --> EVENTS["WaitBox::processIdaEvents()"]
    UPDATE --> CANCEL["User Cancellation Check"]
    EVENTS --> RESPONSIVE["Keep UI Responsive"]
    CANCEL --> ABORT["Early Termination"]
```

Sources: [Main.cpp:442-443](), [Main.cpp:466-467]()

## Global State Management

The main controller manages several global state variables and containers that coordinate between different plugin subsystems:

| Variable | Type | Purpose |
|----------|------|---------|
| `s_startTime` | `TIMESTAMP` | Processing start time for performance tracking |
| `netNode` | `netnode*` | Persistent storage interface |
| `segmentCache` | `std::vector<SEGMENT>` | Cached segment information |
| `colList` | `eaList` | Temporary list of discovered COLs |
| `superSet`, `colSet`, `vftSet` | `eaSet` | Global address sets for deduplication |

Sources: [Main.cpp:49-60](), [Main.cpp:77-93]()

---

# Page: RTTI Analysis Engine

# RTTI Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RTTI.cpp](RTTI.cpp)
- [RTTI.h](RTTI.h)

</details>



The RTTI Analysis Engine is the core component responsible for detecting, validating, and processing Run-Time Type Information structures in MSVC-compiled binaries. This system analyzes Complete Object Locators (COLs), Class Hierarchy Descriptors (CHDs), Base Class Descriptors (BCDs), and Type Descriptors to reconstruct C++ class inheritance hierarchies and virtual function table relationships.

For information about Virtual Function Table analysis specifically, see [Virtual Function Table Analysis](#3.3). For data persistence mechanisms, see [Data Storage and Persistence](#3.4).

## Core RTTI Structure Hierarchy

The RTTI system processes a hierarchical set of interconnected structures that Microsoft Visual C++ embeds in compiled binaries to support dynamic casting and type identification.

```mermaid
graph TD
    subgraph "RTTI Structure Types"
        COL["_RTTICompleteObjectLocator"]
        CHD["_RTTIClassHierarchyDescriptor"] 
        BCA["Base Class Array"]
        BCD["_RTTIBaseClassDescriptor"]
        TD["type_info (Type Descriptor)"]
        PMD["PMD (Pointer Member Data)"]
        VFT["vftable"]
    end
    
    subgraph "Architecture Variants"
        COL32["_RTTICompleteObjectLocator_32"]
        COL64["_RTTICompleteObjectLocator_64"]
        TD32["type_info_32"]
        TD64["type_info_64"]
    end
    
    VFT --> |"references"| COL
    COL --> COL32
    COL --> COL64
    COL --> |"typeDescriptor"| TD
    COL --> |"classDescriptor"| CHD
    CHD --> |"baseClassArray"| BCA
    BCA --> |"array of"| BCD
    BCD --> |"typeDescriptor"| TD
    BCD --> |"pmd"| PMD
    BCD --> |"classDescriptor"| CHD
    TD --> TD32
    TD --> TD64
```

**Sources:** [RTTI.h:10-116](), [RTTI.cpp:33-58]()

## RTTI Analysis Workflow

The analysis engine follows a systematic approach to discover and validate RTTI structures, building from known IDA-identified structures to complete hierarchies.

```mermaid
flowchart TD
    START["gatherKnownRttiData()"] --> PATTERNS["Search for RTTI name patterns"]
    PATTERNS --> |"??_R0, ??_R1, ??_R3, ??_R4, ??_7"| CACHE["Populate structure caches"]
    
    subgraph "Structure Sets"
        CACHE --> TDSET["tdSet (Type Descriptors)"]
        CACHE --> BCDSET["bcdSet (Base Class Descriptors)"]  
        CACHE --> CHDSET["chdSet (Class Hierarchy Descriptors)"]
        CACHE --> COLSET["colSet (Complete Object Locators)"]
        CACHE --> VFTSET["vftSet (Virtual Function Tables)"]
    end
    
    CACHE --> SUPERSET["superSet (Combined)"]
    SUPERSET --> VALIDATE["Structure Validation"]
    
    subgraph "Validation Methods"
        VALIDATE --> COLVALID["_RTTICompleteObjectLocator::isValid()"]
        VALIDATE --> CHDVALID["_RTTIClassHierarchyDescriptor::isValid()"]
        VALIDATE --> BCDVALID["_RTTIBaseClassDescriptor::isValid()"]
        VALIDATE --> TDVALID["type_info::isValid()"]
    end
    
    VALIDATE --> PLACE["Structure Placement"]
    
    subgraph "Placement Methods"
        PLACE --> COLPLACE["_RTTICompleteObjectLocator::tryStruct()"]
        PLACE --> CHDPLACE["_RTTIClassHierarchyDescriptor::tryStruct()"]
        PLACE --> BCDPLACE["_RTTIBaseClassDescriptor::tryStruct()"]
        PLACE --> TDPLACE["type_info::tryStruct()"]
    end
    
    PLACE --> PROCESS["processVftable()"]
    PROCESS --> NAMES["Generate Names & Comments"]
    NAMES --> STORE["Store Results"]
```

**Sources:** [RTTI.cpp:1729-1795](), [RTTI.cpp:828-895](), [RTTI.cpp:1429-1722]()

## Structure Validation System

Each RTTI structure type has specific validation logic to ensure data integrity before processing. The validation system uses signature checking, reference validation, and structural consistency checks.

| Structure Type | Validation Method | Key Checks |
|----------------|-------------------|------------|
| Complete Object Locator | `_RTTICompleteObjectLocator::isValid()` | Signature (0 for 32-bit, 1 for 64-bit), valid type_info, valid CHD |
| Class Hierarchy Descriptor | `_RTTIClassHierarchyDescriptor::isValid()` | Signature = 0, attributes in valid range, numBaseClasses ≥ 1 |
| Base Class Descriptor | `_RTTIBaseClassDescriptor::isValid()` | Attributes in lower byte only, valid type_info reference |
| Type Descriptor | `type_info::isValid()` | Valid vftable pointer, NULL _M_data, valid type name |

```mermaid
flowchart LR
    subgraph "32-bit Validation"
        COL32["COL signature == 0"] --> TD32CHECK["Direct typeDescriptor address"]
        TD32CHECK --> CHD32CHECK["Direct classDescriptor address"]
        CHD32CHECK --> BCD32CHECK["Direct BCD addresses"]
    end
    
    subgraph "64-bit Validation" 
        COL64["COL signature == 1"] --> OBJBASE["objectBase offset != 0"]
        OBJBASE --> TD64CHECK["typeDescriptor offset + objectBase"]
        TD64CHECK --> CHD64CHECK["classDescriptor offset + objectBase"]  
        CHD64CHECK --> BCD64CHECK["BCD offsets + objectBase"]
    end
    
    subgraph "Type Name Validation"
        TYPENAME["type_info::isTypeName()"] --> PERIOD["Starts with '.'"]
        PERIOD --> DEMANGLE["__unDName() succeeds"]
        DEMANGLE --> VALID["Valid type name"]
    end
    
    TD32CHECK --> TYPENAME
    TD64CHECK --> TYPENAME
```

**Sources:** [RTTI.cpp:734-802](), [RTTI.cpp:1068-1132](), [RTTI.cpp:901-934](), [RTTI.cpp:653-697]()

## Architecture-Specific Processing

The engine handles both 32-bit and 64-bit MSVC RTTI formats, which differ significantly in their addressing schemes.

```mermaid
graph TB
    subgraph "32-bit RTTI Format"
        COL32STRUCT["_RTTICompleteObjectLocator_32<br/>signature: 0<br/>offset: UINT32<br/>cdOffset: UINT32<br/>typeDescriptor: void*<br/>classDescriptor: void*"]
        
        COL32STRUCT --> |"direct pointer"| TD32["type_info_32"]
        COL32STRUCT --> |"direct pointer"| CHD32["CHD_32"] 
    end
    
    subgraph "64-bit RTTI Format"
        COL64STRUCT["_RTTICompleteObjectLocator_64<br/>signature: 1<br/>offset: UINT32<br/>cdOffset: UINT32<br/>typeDescriptor: int<br/>classDescriptor: int<br/>objectBase: int"]
        
        COL64STRUCT --> |"objectBase offset"| COLBASE["COL Base Address"]
        COLBASE --> |"+ typeDescriptor offset"| TD64["type_info_64"]
        COLBASE --> |"+ classDescriptor offset"| CHD64["CHD_64"]
    end
    
    subgraph "Common Processing"
        PROCESS["processVftable()"] --> ARCH32["32-bit path"]
        PROCESS --> ARCH64["64-bit path"]
        ARCH32 --> NAMES["Name Generation"]
        ARCH64 --> NAMES
    end
```

**Sources:** [RTTI.h:107-115](), [RTTI.cpp:765-797](), [RTTI.cpp:1434-1450]()

## Caching and Performance Optimization

The analysis engine employs multiple caching mechanisms to avoid redundant processing and improve performance during large-scale analysis.

```mermaid
graph LR
    subgraph "Cache Types"
        STRCACHE["stringCache<br/>map<ea_t, qstring>"]
        TDCACHE["tdSet<br/>eaSet"]
        CHDCACHE["chdSet<br/>eaSet"] 
        BCDCACHE["bcdSet<br/>eaSet"]
        COLCACHE["colSet<br/>eaSet"]
        VFTCACHE["vftSet<br/>eaSet"]
        SUPERCACHE["superSet<br/>eaSet"]
    end
    
    subgraph "Cache Operations"
        READ["getIdaString()"] --> |"check"| STRCACHE
        STRCACHE --> |"cache miss"| IDA["Read from IDA"]
        IDA --> |"store"| STRCACHE
        
        VALIDATE["Structure Validation"] --> |"check"| TDCACHE
        VALIDATE --> |"check"| CHDCACHE
        VALIDATE --> |"check"| BCDCACHE
    end
    
    subgraph "Cache Management"
        INIT["freeWorkingData()"] --> CLEAR["Clear all caches"]
        GATHER["gatherKnownRttiData()"] --> POPULATE["Populate from IDA names"]
        POPULATE --> MERGE["Merge into superSet"]
    end
```

**Sources:** [RTTI.cpp:42-52](), [RTTI.cpp:60-69](), [RTTI.cpp:596-640](), [RTTI.cpp:1787-1791]()

## IDA Pro Integration and Structure Definition

The engine integrates with IDA Pro's type system by creating proper structure definitions and applying them to discovered RTTI data.

```mermaid
flowchart TD
    subgraph "IDA Type System Integration"
        DEFS["addDefinitionsToIda()"] --> SEARCH["GetKnownTypeID()"]
        SEARCH --> |"not found"| CREATE["parse_decls()"]
        CREATE --> TIDS["Store tid_t IDs"]
        TIDS --> APPLY["tryStructRTTI()"]
    end
    
    subgraph "Structure Definitions Created"
        TYPEINFO["type_info struct"]
        PMD_STRUCT["PMD struct"] 
        CHD_STRUCT["_RTTIClassHierarchyDescriptor"]
        BCD_STRUCT["_RTTIBaseClassDescriptor"]
        COL_STRUCT["_RTTICompleteObjectLocator"]
    end
    
    subgraph "Structure Application"
        APPLY --> |"s_type_info_ID"| PLACE_TD["Place type_info"]
        APPLY --> |"s_PMD_ID"| PLACE_PMD["Place PMD"]
        APPLY --> |"s_ClassHierarchyDescriptor_ID"| PLACE_CHD["Place CHD"]
        APPLY --> |"s_BaseClassDescriptor_ID"| PLACE_BCD["Place BCD"]
        APPLY --> |"s_CompleteObjectLocator_ID"| PLACE_COL["Place COL"]
    end
    
    CREATE --> TYPEINFO
    CREATE --> PMD_STRUCT
    CREATE --> CHD_STRUCT 
    CREATE --> BCD_STRUCT
    CREATE --> COL_STRUCT
```

**Sources:** [RTTI.cpp:177-382](), [RTTI.cpp:387-592](), [RTTI.cpp:149-175]()

## Name Generation and Mangling

The engine generates properly mangled names for RTTI structures following Microsoft's naming conventions, enabling seamless integration with existing toolchains.

| Name Format | Pattern | Example |
|-------------|---------|---------|
| Type Descriptor | `??_R0?%s@8` | `??_R0?AVCMyClass@@8` |
| Base Class Descriptor | `??_R1%s%s%s%s%s8` | `??_R1A@?0A@EA@A@?AVCMyClass@@8` |
| Base Class Array | `??_R2%s8` | `??_R2CMyClass@@8` |
| Class Hierarchy Descriptor | `??_R3%s8` | `??_R3CMyClass@@8` |
| Complete Object Locator | `??_R4%s6B@` | `??_R4CMyClass@@6B@` |
| VFTable | `??_7%s6B@` | `??_7CMyClass@@6B@` |

**Sources:** [RTTI.cpp:10-27](), [RTTI.cpp:72-118](), [RTTI.cpp:1047-1058](), [RTTI.cpp:1281-1283]()

---

# Page: Virtual Function Table Analysis

# Virtual Function Table Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Vftable.cpp](Vftable.cpp)
- [Vftable.h](Vftable.h)

</details>



The Virtual Function Table (VFTable) Analysis system is responsible for detecting, validating, and extracting information from virtual function tables in MSVC-compiled binaries. This system works in conjunction with the RTTI Analysis Engine to provide comprehensive C++ class structure analysis.

For information about RTTI structure analysis, see [RTTI Analysis Engine](#3.2). For details on data storage and caching, see [Data Storage and Persistence](#3.4).

## VFTable Detection and Validation

The VFTable analysis system uses a combination of structural patterns and cross-reference analysis to identify valid virtual function tables within the binary. The core validation logic is implemented in the `vftable::getTableInfo()` function, which performs several key checks to determine if a given address contains a valid VFTable.

### Validation Process

```mermaid
flowchart TD
    START["vftable::getTableInfo()"] --> CHECK_FLAGS["Check address flags"]
    CHECK_FLAGS --> XREF_CHECK{"Has cross-reference?"}
    XREF_CHECK -->|No| INVALID[["Return FALSE"]]
    XREF_CHECK -->|Yes| NAME_CHECK{"Has name?"}
    NAME_CHECK -->|No| INVALID
    NAME_CHECK -->|Yes| PTR_CHECK{"Valid pointer size?"}
    PTR_CHECK -->|No| INVALID
    PTR_CHECK -->|Yes| INIT_INFO["Initialize vtinfo structure"]
    
    INIT_INFO --> START_SCAN["Begin method scanning"]
    START_SCAN --> SCAN_ENTRY["Check current entry"]
    SCAN_ENTRY --> ENTRY_FLAGS{"Valid entry flags?"}
    ENTRY_FLAGS -->|No| END_SCAN["End of table reached"]
    ENTRY_FLAGS -->|Yes| GET_PTR["Get method pointer"]
    GET_PTR --> PTR_VALID{"Valid method pointer?"}
    PTR_VALID -->|No| HANDLE_ZERO{"Zero pointer?"}
    HANDLE_ZERO -->|Yes| FIX_EA["fixEa()"]
    HANDLE_ZERO -->|No| END_SCAN
    PTR_VALID -->|Yes| CHECK_CODE{"Points to code?"}
    CHECK_CODE -->|No| CHECK_SEGMENT["Check code segment"]
    CHECK_SEGMENT -->|Valid| CONTINUE
    CHECK_SEGMENT -->|Invalid| END_SCAN
    CHECK_CODE -->|Yes| CONTINUE["Continue analysis"]
    
    CONTINUE --> CHECK_XREF_AFTER{"Has xref after first?"}
    CHECK_XREF_AFTER -->|Yes| END_SCAN
    CHECK_XREF_AFTER -->|No| CHECK_COL{"Complete Object Locator?"}
    CHECK_COL -->|Yes| END_SCAN
    CHECK_COL -->|No| FIX_FUNCTION["fixFunction()"]
    FIX_EA --> NEXT_ENTRY
    FIX_FUNCTION --> NEXT_ENTRY["Move to next entry"]
    NEXT_ENTRY --> SCAN_ENTRY
    
    END_SCAN --> CALC_COUNT["Calculate method count"]
    CALC_COUNT --> COUNT_CHECK{"Method count > 0?"}
    COUNT_CHECK -->|Yes| SUCCESS[["Return TRUE with info"]]
    COUNT_CHECK -->|No| INVALID
    
    style START fill:#e1f5fe
    style SUCCESS fill:#e8f5e8
    style INVALID fill:#ffebee
```

Sources: [Vftable.cpp:11-107]()

### Flag Validation Logic

The system validates VFTable entries by examining IDA Pro flags at each address. The validation checks for:

| Flag Type | Purpose | Code Reference |
|-----------|---------|----------------|
| `has_xref(flags)` | Ensures the VFTable start has cross-references | [Vftable.cpp:17]() |
| `has_any_name(flags)` | Verifies the address has a name (auto-generated or user-defined) | [Vftable.cpp:17]() |
| `plat.isEa(flags)` | Checks if the address contains a valid pointer-sized value | [Vftable.cpp:17,34]() |
| `is_unknown(flags)` | Allows for unanalyzed but potentially valid entries | [Vftable.cpp:17,34]() |

Sources: [Vftable.cpp:16-38]()

## Method Count Determination

The VFTable analysis system determines the number of virtual methods in a table by scanning forward from the table start until it encounters a termination condition. This process handles various edge cases common in MSVC-compiled binaries.

### Scanning Algorithm

```mermaid
flowchart LR
    subgraph "VFTable Structure"
        START["Table Start"] --> M1["Method 1 Ptr"]
        M1 --> M2["Method 2 Ptr"]
        M2 --> M3["Method 3 Ptr"]
        M3 --> DOTS["..."]
        DOTS --> MN["Method N Ptr"]
        MN --> END["Table End"]
    end
    
    subgraph "Validation at Each Entry"
        ENTRY["Entry Address"] --> FLAGS["Check Flags"]
        FLAGS --> PTR["Extract Pointer"]
        PTR --> TARGET["Validate Target"]
        TARGET --> FIXES["Apply Fixes"]
    end
    
    subgraph "Termination Conditions"
        XREF_FOUND["Cross-reference Found"]
        COL_FOUND["Complete Object Locator"]
        INVALID_PTR["Invalid Pointer"]
        INVALID_CODE["Invalid Code Target"]
    end
    
    START -.-> ENTRY
    M1 -.-> ENTRY
    M2 -.-> ENTRY
    
    FIXES --> XREF_FOUND
    FIXES --> COL_FOUND
    TARGET --> INVALID_PTR
    TARGET --> INVALID_CODE
```

Sources: [Vftable.cpp:28-94]()

### Edge Case Handling

The analysis system handles several common scenarios found in MSVC binaries:

**Zero Pointer Handling**: When a zero pointer is encountered, the system applies the `fixEa()` function to correct the addressing before continuing the scan.

**Unresolved Code**: The system performs a secondary validation for method pointers that don't initially appear to point to code by checking if they target a code segment.

**Alignment Entries**: Trailing zero pointers used for alignment are detected and handled appropriately.

Sources: [Vftable.cpp:44-71]()

## VFTable Information Structure

The analysis results are stored in the `vtinfo` structure, which encapsulates all relevant information about a discovered virtual function table.

### vtinfo Structure

```mermaid
classDiagram
    class vtinfo {
        +ea_t start
        +ea_t end
        +int methodCount
    }
    
    class "Analysis Functions" {
        +getTableInfo(ea_t, vtinfo&) BOOL
        +isValid(LPCSTR) BOOL
    }
    
    vtinfo --> "Analysis Functions" : populated by
    
    note for vtinfo "start: Beginning address of VFTable\nend: Address after last method pointer\nmethodCount: Total number of virtual methods"
```

Sources: [Vftable.h:8-13]()

The structure provides:
- **start**: The beginning address of the VFTable
- **end**: The address immediately following the last method pointer
- **methodCount**: The total number of virtual methods in the table

## Integration with RTTI System

The VFTable analysis system works closely with the RTTI analysis engine to provide comprehensive class structure information. The integration occurs at several key points:

### Complete Object Locator Detection

During VFTable scanning, the system checks for Complete Object Locators (COLs) to determine table boundaries:

```mermaid
sequenceDiagram
    participant VFT as "VFTable Scanner"
    participant RTTI as "RTTI System"
    participant COL as "Complete Object Locator"
    
    VFT->>RTTI: Check if pointer is COL
    RTTI->>COL: _RTTICompleteObjectLocator::isValid()
    COL-->>RTTI: Validation result
    RTTI-->>VFT: Boolean response
    
    alt COL detected
        VFT->>VFT: Terminate table scanning
        Note over VFT: Found start of next VFTable
    else No COL
        VFT->>VFT: Continue scanning
    end
```

Sources: [Vftable.cpp:83-87]()

### Name Validation

The system includes a utility function to validate VFTable names based on MSVC mangling conventions:

The `vftable::isValid()` function checks for the MSVC VFTable name prefix `"??_7"` to confirm that a mangled name represents a virtual function table.

Sources: [Vftable.h:17]()

## Function Fixing and Repair

The VFTable analysis system includes automatic repair capabilities to handle incomplete or corrupted IDA Pro analysis:

### Repair Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Address Fixing | `fixEa(ea)` | Ensures proper pointer-sized addressing |
| Function Creation | `fixFunction(memberPtr)` | Creates function definitions for method pointers |
| Code Analysis | Segment validation | Verifies method pointers target code segments |

These repair operations ensure that the VFTable analysis can proceed even when the IDA Pro database contains incomplete analysis artifacts.

Sources: [Vftable.cpp:46,92]()

---

# Page: Data Storage and Persistence

# Data Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [Main.h](Main.h)

</details>



This section covers how the IDA ClassInformer plugin stores and retrieves analysis results using IDA Pro's netnode system, manages cached data for performance optimization, and handles version compatibility across plugin updates.

For information about the RTTI analysis process that generates the stored data, see [RTTI Analysis Engine](#3.2). For details about the user interface that displays stored results, see [Results Display and Navigation](#4.2).

## Storage Architecture

The plugin employs a multi-layered storage architecture combining IDA Pro's persistent netnode system with in-memory caches for optimal performance during analysis and result retrieval.

```mermaid
graph TD
    subgraph "Persistent Storage Layer"
        NETNODE["netnode: $ClassInformer_node"]
        DATA_TAG["NN_DATA_TAG: 'A'<br/>Version & Count Info"]
        TABLE_TAG["NN_TABLE_TAG: 'S'<br/>TBLENTRY Records"]
    end
    
    subgraph "In-Memory Cache Layer"
        SEGCACHE["segmentCache<br/>std::vector<SEGMENT>"]
        COLLIST["colList<br/>eaList"]
        COLSET["colSet<br/>eaSet"]
        VFTSET["vftSet<br/>eaSet"]
    end
    
    subgraph "Data Structures"
        TBLENTRY["TBLENTRY struct<br/>VFTable Records"]
        SEGMENT["SEGMENT struct<br/>Cached Segments"]
    end
    
    subgraph "Analysis Results"
        VFTABLES["Virtual Function Tables"]
        RTTI_DATA["RTTI Structures"]
        HIERARCHY["Class Hierarchies"]
    end
    
    NETNODE --> DATA_TAG
    NETNODE --> TABLE_TAG
    TABLE_TAG --> TBLENTRY
    SEGCACHE --> SEGMENT
    
    VFTABLES --> TBLENTRY
    RTTI_DATA --> TBLENTRY
    HIERARCHY --> TBLENTRY
    
    COLLIST --> COLSET
    COLSET --> ANALYSIS["Analysis Processing"]
    VFTSET --> ANALYSIS
```

Sources: [Main.cpp:13-16](), [Main.cpp:19-36](), [Main.cpp:56-58](), [Main.cpp:918-993]()

## Netnode Storage System

The plugin uses IDA Pro's netnode system as its primary persistent storage mechanism. The netnode provides a key-value database that persists with the IDA database file.

### Storage Configuration

```mermaid
graph LR
    subgraph "Netnode Structure"
        NAME["NETNODE_NAME<br/>$ClassInformer_node"]
        
        subgraph "Data Tags"
            DATA_TAG["NN_DATA_TAG: 'A'"]
            TABLE_TAG["NN_TABLE_TAG: 'S'"]
        end
        
        subgraph "Data Indexes"
            VERSION_IDX["NIDX_VERSION<br/>Plugin Version"]
            COUNT_IDX["NIDX_COUNT<br/>Entry Count"]
        end
        
        subgraph "Table Entries"
            ENTRY0["Entry 0: TBLENTRY"]
            ENTRY1["Entry 1: TBLENTRY"]
            ENTRYN["Entry N: TBLENTRY"]
        end
    end
    
    NAME --> DATA_TAG
    NAME --> TABLE_TAG
    
    DATA_TAG --> VERSION_IDX
    DATA_TAG --> COUNT_IDX
    
    TABLE_TAG --> ENTRY0
    TABLE_TAG --> ENTRY1
    TABLE_TAG --> ENTRYN
```

The netnode uses two distinct tags for organizing different types of data:
- `NN_DATA_TAG ('A')`: Stores metadata including version and entry count
- `NN_TABLE_TAG ('S')`: Stores individual table entries containing analysis results

Sources: [Main.cpp:13-23](), [Main.cpp:133-151]()

### Data Structure Format

The `TBLENTRY` structure is the primary unit of stored data, designed to fit within IDA's `MAXSPECSIZE` limit:

| Field | Type | Purpose |
|-------|------|---------|
| `vft` | `ea_t` | Virtual function table address |
| `methods` | `WORD` | Number of methods in the table |
| `flags` | `WORD` | RTTI flags (inheritance, virtual, ambiguous) |
| `strSize` | `WORD` | Size of the class hierarchy string |
| `str` | `char[]` | Class name and hierarchy information |

The structure uses packed alignment and is statically asserted to match `MAXSPECSIZE` exactly.

Sources: [Main.cpp:25-36](), [Main.cpp:152-169]()

## Storage Lifecycle Management

### Initialization and Version Checking

The plugin implements a comprehensive initialization process that handles both new installations and upgrades:

```mermaid
flowchart TD
    START["Plugin Execution"] --> CREATE_NETNODE["Create netnode instance"]
    CREATE_NETNODE --> CHECK_EXISTING["Check existing storage"]
    
    CHECK_EXISTING --> HAS_DATA{{"Storage exists?"}}
    HAS_DATA -->|No| NEW_STORE["newNetnodeStore()"]
    HAS_DATA -->|Yes| CHECK_VERSION["getStoreVersion()"]
    
    CHECK_VERSION --> VERSION_MATCH{{"Version compatible?"}}
    VERSION_MATCH -->|No| FORCE_RESCAN["Force rescan<br/>Clear existing data"]
    VERSION_MATCH -->|Yes| ASK_USER["Ask user preference"]
    
    ASK_USER --> USE_EXISTING{{"Use existing?"}}
    USE_EXISTING -->|Yes| DISPLAY["Display stored results"]
    USE_EXISTING -->|No| NEW_STORE
    
    NEW_STORE --> CLEAR_DATA["altdel_all() & supdel_all()"]
    CLEAR_DATA --> SET_DEFAULTS["Set version & count"]
    SET_DEFAULTS --> PROCESS["Begin analysis"]
    
    FORCE_RESCAN --> NEW_STORE
    PROCESS --> STORE_RESULTS["Store analysis results"]
    STORE_RESULTS --> DISPLAY
```

Version management uses `DB_FORMAT_VERSION` constant to ensure compatibility. When version mismatches occur, the plugin automatically clears existing data and forces a rescan.

Sources: [Main.cpp:390-413](), [Main.cpp:133-144](), [Main.cpp:406-410]()

### Data Storage Operations

The plugin provides a clean API for netnode operations through dedicated accessor functions:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `getStoreVersion()` | Retrieve format version | `netNode->altval_idx8(NIDX_VERSION, NN_DATA_TAG)` |
| `getTableCount()` | Get number of entries | `netNode->altval_idx8(NIDX_COUNT, NN_DATA_TAG)` |
| `setTableCount()` | Update entry count | `netNode->altset_idx8(NIDX_COUNT, count, NN_DATA_TAG)` |
| `getTableEntry()` | Read specific entry | `netNode->supval(index, &entry, sizeof(TBLENTRY), NN_TABLE_TAG)` |
| `setTableEntry()` | Write specific entry | `netNode->supset(index, &entry, size, NN_TABLE_TAG)` |

The `addTableEntry()` function provides a high-level interface for storing analysis results with automatic count management and variable-length string handling.

Sources: [Main.cpp:146-151](), [Main.cpp:152-169]()

## Caching System Architecture

The plugin implements multiple cache layers to optimize performance during analysis and result display:

### Segment Cache

```mermaid
graph TD
    subgraph "Segment Cache Lifecycle"
        CACHE_INIT["cacheSegments()"]
        SEGMENT_SCAN["Scan IDA segments"]
        TYPE_CLASSIFY["Classify segment types"]
        SORT_CACHE["Sort by address"]
        BINARY_SEARCH["Binary search lookup"]
    end
    
    subgraph "SEGMENT Structure"
        START_END["start, end: ea_t"]
        TYPE_FLAGS["type: UINT32<br/>_CODE_SEG | _DATA_SEG"]
        NAME_FIELD["name: char[9]<br/>PE format limit"]
    end
    
    subgraph "Performance Benefits"
        FAST_LOOKUP["O(log n) lookups"]
        REDUCED_IDA_CALLS["Fewer IDA API calls"]
        BATCH_PROCESSING["Batch segment analysis"]
    end
    
    CACHE_INIT --> SEGMENT_SCAN
    SEGMENT_SCAN --> TYPE_CLASSIFY
    TYPE_CLASSIFY --> SORT_CACHE
    SORT_CACHE --> BINARY_SEARCH
    
    TYPE_CLASSIFY --> START_END
    TYPE_CLASSIFY --> TYPE_FLAGS
    TYPE_CLASSIFY --> NAME_FIELD
    
    BINARY_SEARCH --> FAST_LOOKUP
    FAST_LOOKUP --> REDUCED_IDA_CALLS
    REDUCED_IDA_CALLS --> BATCH_PROCESSING
```

The segment cache provides O(log n) address-to-segment lookups using binary search, significantly improving performance during large-scale analysis operations.

Sources: [Main.cpp:918-993](), [Main.cpp:42-48]()

### Analysis Result Caches

The plugin maintains several in-memory data structures to track discovered RTTI elements:

| Cache | Type | Purpose |
|-------|------|---------|
| `colList` | `eaList` | Temporary storage for discovered COLs |
| `colSet` | `eaSet` | Fast lookup for known COL addresses |
| `vftSet` | `eaSet` | Fast lookup for known VFTable addresses |
| `superSet` | `eaSet` | Optimization set for avoiding duplicate scans |

These caches work together to prevent redundant analysis and enable efficient cross-referencing during the discovery process.

Sources: [Main.cpp:58-62](), [Main.cpp:468-471]()

## Memory Management

The plugin implements comprehensive cleanup procedures to prevent memory leaks and ensure proper resource management:

```mermaid
graph LR
    subgraph "Cleanup Triggers"
        TERM["Plugin termination"]
        ABORT["User abort"]
        CHOOSER_CLOSE["Chooser window close"]
        ERROR["Exception handling"]
    end
    
    subgraph "freeWorkingData()"
        RTTI_FREE["RTTI::freeWorkingData()"]
        COLLIST_CLEAR["colList.clear()"]
        SEGCACHE_CLEAR["segmentCache.clear()"]
        PATTERNS_CLEAR["initTermArgPatterns.clear()"]
        NETNODE_DELETE["delete netNode"]
    end
    
    subgraph "Resource Cleanup"
        CUSTOM_ICONS["free_custom_icon()"]
        QT_RESOURCES["Q_CLEANUP_RESOURCE()"]
        AUDIO_STOP["OggPlay::endPlay()"]
    end
    
    TERM --> RTTI_FREE
    ABORT --> RTTI_FREE
    CHOOSER_CLOSE --> RTTI_FREE
    ERROR --> RTTI_FREE
    
    RTTI_FREE --> COLLIST_CLEAR
    COLLIST_CLEAR --> SEGCACHE_CLEAR
    SEGCACHE_CLEAR --> PATTERNS_CLEAR
    PATTERNS_CLEAR --> NETNODE_DELETE
    
    TERM --> CUSTOM_ICONS
    CUSTOM_ICONS --> QT_RESOURCES
    QT_RESOURCES --> AUDIO_STOP
```

The cleanup system ensures proper resource deallocation across all major execution paths, including normal termination, user cancellation, and error conditions.

Sources: [Main.cpp:77-93](), [Main.cpp:288-291](), [Main.cpp:110-130]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MainDialog.cpp](MainDialog.cpp)
- [dialog.ui](dialog.ui)
- [res/dialog.png](res/dialog.png)
- [res/view.png](res/view.png)

</details>



This document covers the Qt-based user interface components of the IDA ClassInformer Plugin, including the main configuration dialog, results display windows, styling system, and user interaction patterns. For information about the underlying RTTI analysis logic, see [Core Architecture](#3). For build configuration and Qt dependencies, see [Build System and Dependencies](#5.1).

## Overview

The ClassInformer plugin uses Qt 5.15.2 to provide a modern, styled user interface within the IDA Pro environment. The UI system consists of two main components: a configuration dialog for setting analysis options, and a results chooser window for displaying and navigating discovered RTTI structures.

```mermaid
graph TD
    IDA[IDA Pro Environment] --> PLUGIN[Plugin Entry Point]
    PLUGIN --> MAINDIALOG[MainDialog]
    MAINDIALOG --> UI[dialog.ui]
    MAINDIALOG --> STYLE[style.qss]
    MAINDIALOG --> SEGSELECT[SegSelect::select]
    
    PLUGIN --> RESULTSUI[Results Chooser Window]
    RESULTSUI --> NAVIGATION[IDA Navigation]
    
    STYLE --> MATERIAL[Material Design Elements]
    
    subgraph "Special Edition"
        MAINDIALOG --> ANIMBANNER[AnimBannerWidget]
        ANIMBANNER --> MUSIC[XMP Music Player]
    end
    
    subgraph "Configuration Options"
        UI --> CB1[checkBox1 - Place Structures]
        UI --> CB2[checkBox2 - Process Static]
        UI --> CB3[checkBox3 - Audio on Done]
        UI --> SEGBTN[pushButton1 - Select Segments]
    end
```

Sources: [MainDialog.cpp:1-86](), [dialog.ui:1-263]()

## Main Configuration Dialog Architecture

The `MainDialog` class serves as the primary user interface entry point, built using Qt's Designer framework with the UI definition stored in `dialog.ui`.

```mermaid
graph LR
    subgraph "MainDialog Implementation"
        MAINDIALOG[MainDialog] --> SETUPUI[setupUi]
        SETUPUI --> CHECKBOXES["checkBox1, checkBox2, checkBox3"]
        SETUPUI --> BUTTONBOX[buttonBox]
        SETUPUI --> SEGBUTTON[pushButton1]
        
        MAINDIALOG --> BANNER[Banner Widget Area]
        BANNER --> STATICBANNER[QLabel with banner.png]
        BANNER --> ANIMBANNER[AnimBannerWidget]
        
        MAINDIALOG --> STYLESHEET[Style Sheet Loading]
        STYLESHEET --> STYLEQSS[style.qss]
    end
    
    subgraph "User Actions"
        CHECKBOXES --> OPTIONS[Configuration Options]
        SEGBUTTON --> SEGSELECT[SegSelect::select]
        BUTTONBOX --> CONTINUE[Continue Processing]
        BUTTONBOX --> CANCEL[Cancel Dialog]
    end
```

The dialog has a fixed size of 292×311 pixels and includes:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `checkBox1` | Enable/disable structure placement | [dialog.ui:63-84]() |
| `checkBox2` | Process static initializers and terminators | [dialog.ui:85-106]() |
| `checkBox3` | Enable audio notification on completion | [dialog.ui:107-128]() |
| `pushButton1` | Open segment selection dialog | [dialog.ui:179-203]() |
| `buttonBox` | Continue/Cancel actions | [dialog.ui:44-62]() |

Sources: [MainDialog.cpp:12-62](), [dialog.ui:4-43]()

## Dialog Configuration and State Management

The `MainDialog` constructor takes configuration parameters by reference and initializes the UI state accordingly:

```mermaid
flowchart TD
    CONSTRUCTOR[MainDialog Constructor] --> SETUPUI[setupUi this]
    SETUPUI --> WINDOWFLAGS[Remove Help Button]
    WINDOWFLAGS --> BUTTONS[Add CONTINUE/CANCEL buttons]
    BUTTONS --> INITSTATE[Initialize checkbox states]
    
    INITSTATE --> CB1STATE[checkBox1 from optionPlaceStructs]
    INITSTATE --> CB2STATE[checkBox2 from optionProcessStatic] 
    INITSTATE --> CB3STATE[checkBox3 from optionAudioOnDone]
    
    INITSTATE --> LOADSTYLE[Load style.qss]
    LOADSTYLE --> SETTITLE[Set window title with version]
    SETTITLE --> CREATEBANNER[Create banner widget]
    
    CREATEBANNER --> SPECIALCHECK{SPECIAL_EDITION?}
    SPECIALCHECK -->|Yes| ANIMCHECK{animSwitch != 2?}
    SPECIALCHECK -->|No| STATICBANNER[Create QLabel with banner.png]
    ANIMCHECK -->|Yes| ANIMBANNER[Create AnimBannerWidget]
    ANIMCHECK -->|No| STATICBANNER
```

The `INITSTATE` macro efficiently maps boolean configuration values to Qt checkbox states:

```cpp
#define INITSTATE(obj,state) obj->setCheckState((state == TRUE) ? Qt::Checked : Qt::Unchecked);
```

Sources: [MainDialog.cpp:12-62]()

## Segment Selection Integration

The dialog integrates with the `SegSelect` system to allow users to choose which binary segments to analyze:

The `segmentSelect()` method is connected to `pushButton1` and opens a segment selection dialog with data and read-only data segments pre-selected as hints.

Sources: [MainDialog.cpp:65-68](), [dialog.ui:242-257]()

## Results Display System

While the main results display implementation is handled by IDA's chooser system (documented in [Results Display and Navigation](#4.2)), the UI infrastructure provides the foundation for user interaction with analysis results.

## Visual Design and Styling

The dialog applies a custom Qt stylesheet loaded from `style.qss` to achieve a consistent visual design:

```mermaid
graph TD
    STYLELOAD[QFile style.qss] --> FILEOPEN[Open ReadOnly | Text]
    FILEOPEN --> READALL[QTextStream readAll]
    READALL --> APPLYSTYLE[setStyleSheet]
    
    APPLYSTYLE --> MATERIAL[Material Design Elements]
    MATERIAL --> COLORS[Custom Color Scheme]
    MATERIAL --> FONTS[Noto Sans Font Family]
    MATERIAL --> ANIMATIONS[Transition Effects]
```

The UI uses the Noto Sans font family at 10pt size for consistency across all text elements.

Sources: [MainDialog.cpp:25-28](), [dialog.ui:72-76]()

## Special Edition Features

The `SPECIAL_EDITION` build configuration enables enhanced UI features including animated banner widgets and integrated music playback:

```mermaid
graph LR
    SPECIALBUILD[SPECIAL_EDITION Build] --> ANIMSWITCH{animSwitch Value}
    ANIMSWITCH -->|0| ANIMBANNEROFF[AnimBannerWidget no music]
    ANIMSWITCH -->|1| ANIMBANNERON[AnimBannerWidget with music] 
    ANIMSWITCH -->|2| STATICBANNER[Static QLabel banner]
    
    ANIMBANNERON --> XMPPLAYER[XMP Music Player Integration]
    ANIMBANNEROFF --> VISUALANIM[Visual Animation Only]
```

When special edition features are disabled, the system falls back to a static banner image loaded from the Qt resource system.

Sources: [MainDialog.cpp:40-61]()

## Dialog Lifecycle and Return Values

The `doMainDialog` function manages the complete dialog lifecycle and returns configuration state:

```mermaid
flowchart TD
    DOMAINSTART[doMainDialog] --> CREATEDLG[new MainDialog]
    CREATEDLG --> EXECRESULT{dlg->exec}
    EXECRESULT -->|Accepted| SAVEOPTIONS[Save checkbox states]
    EXECRESULT -->|Rejected| CLEANUP[delete dlg]
    
    SAVEOPTIONS --> CHECKSTATE1[optionPlaceStructs = checkBox1]
    SAVEOPTIONS --> CHECKSTATE2[optionProcessStatic = checkBox2] 
    SAVEOPTIONS --> CHECKSTATE3[optionAudioOnDone = checkBox3]
    CHECKSTATE3 --> RETURNFALSE[return FALSE - continue]
    
    CLEANUP --> RETURNTRUE[return TRUE - canceled]
```

The function returns `TRUE` if the user canceled the dialog, `FALSE` if they chose to continue with analysis.

Sources: [MainDialog.cpp:71-86]()

---

# Page: Configuration Dialog

# Configuration Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MainDialog.cpp](MainDialog.cpp)
- [MainDialog.h](MainDialog.h)
- [dialog.ui](dialog.ui)

</details>



The Configuration Dialog is the primary user interface for configuring plugin options before running RTTI and VFTable analysis. This modal dialog allows users to set processing options, select target segments, and initiate the analysis process. The dialog is implemented using Qt widgets and integrates with IDA Pro's windowing system.

For information about displaying analysis results, see [Results Display and Navigation](#4.2). For details about the underlying analysis engines, see [RTTI Analysis Engine](#3.2) and [Virtual Function Table Analysis](#3.3).

## Dialog Architecture

The configuration dialog is built around the `MainDialog` class which inherits from both `QDialog` and the auto-generated UI class `Ui::MainCIDialog`. This provides both the Qt dialog functionality and access to the UI components defined in the `.ui` file.

```mermaid
graph TD
    subgraph "Qt Framework"
        QDialog["QDialog"]
        QApplication["QApplication"]
    end
    
    subgraph "UI Definition"
        UI_FILE["dialog.ui"]
        UI_CLASS["Ui::MainCIDialog"]
    end
    
    subgraph "Implementation"
        MAINDLG["MainDialog class"]
        CONSTRUCTOR["MainDialog constructor"]
        SEGMENT_SELECT["segmentSelect()"]
        DO_MAIN_DIALOG["doMainDialog()"]
    end
    
    subgraph "Configuration Data"
        OPTIONS["Configuration Options"]
        SEGMENTS["SegSelect::segments"]
    end
    
    UI_FILE --> UI_CLASS
    QDialog --> MAINDLG
    UI_CLASS --> MAINDLG
    QApplication --> MAINDLG
    
    MAINDLG --> CONSTRUCTOR
    MAINDLG --> SEGMENT_SELECT
    DO_MAIN_DIALOG --> MAINDLG
    
    CONSTRUCTOR --> OPTIONS
    SEGMENT_SELECT --> SEGMENTS
    
    MAINDLG --> |"reads/writes"| OPTIONS
    SEGMENT_SELECT --> |"modifies"| SEGMENTS
```

**Dialog Component Mapping**
| UI Component | Code Entity | Purpose |
|--------------|-------------|---------|
| checkBox1 | `optionPlaceStructs` | Enable structure placement in IDA database |
| checkBox2 | `optionProcessStatic` | Enable static initializer/terminator processing |
| checkBox3 | `optionAudioOnDone` | Enable completion sound notification |
| pushButton1 | `segmentSelect()` | Open segment selection dialog |
| buttonBox | Accept/Reject buttons | Confirm or cancel configuration |

Sources: [MainDialog.cpp:12-86](), [MainDialog.h:11-25](), [dialog.ui:1-262]()

## Configuration Options

The dialog presents three main configuration checkboxes that control different aspects of the analysis process. These options are passed by reference to the dialog constructor and updated when the user accepts the configuration.

```mermaid
flowchart LR
    subgraph "Configuration State Management"
        INIT["INITSTATE macro"]
        CHECKSTATE["CHECKSTATE macro"]
    end
    
    subgraph "UI Components"
        CB1["checkBox1<br/>Place structures"]
        CB2["checkBox2<br/>Process static"]
        CB3["checkBox3<br/>Audio on done"]
    end
    
    subgraph "Configuration Variables"
        OPT1["optionPlaceStructs"]
        OPT2["optionProcessStatic"] 
        OPT3["optionAudioOnDone"]
    end
    
    INIT --> |"reads state"| OPT1
    INIT --> |"reads state"| OPT2
    INIT --> |"reads state"| OPT3
    
    INIT --> |"sets checkbox"| CB1
    INIT --> |"sets checkbox"| CB2
    INIT --> |"sets checkbox"| CB3
    
    CB1 --> |"user changes"| CB1
    CB2 --> |"user changes"| CB2
    CB3 --> |"user changes"| CB3
    
    CHECKSTATE --> |"reads checkbox"| CB1
    CHECKSTATE --> |"reads checkbox"| CB2
    CHECKSTATE --> |"reads checkbox"| CB3
    
    CHECKSTATE --> |"updates"| OPT1
    CHECKSTATE --> |"updates"| OPT2
    CHECKSTATE --> |"updates"| OPT3
```

**Configuration Option Details**
| Option | Variable | Default | Description |
|--------|----------|---------|-------------|
| Place structures | `optionPlaceStructs` | Checked | Creates IDA structures for detected RTTI data |
| Process static initializers & terminators | `optionProcessStatic` | Checked | Analyzes static constructor/destructor functions |
| Audio on completion | `optionAudioOnDone` | Unchecked | Plays notification sound when analysis completes |

The state management uses preprocessor macros to streamline the bidirectional data binding between UI checkboxes and configuration variables.

Sources: [MainDialog.cpp:19-23](), [MainDialog.cpp:77-81](), [dialog.ui:63-128]()

## Segment Selection Integration

The dialog integrates with the `SegSelect` system to allow users to choose which segments of the binary will be scanned for RTTI structures. This is accessed through the "SELECT SEGMENTS" button which opens a separate segment selection dialog.

```mermaid
sequenceDiagram
    participant USER as "User"
    participant MAINDLG as "MainDialog"
    participant SEGSELECT as "SegSelect::select()"
    participant SEGMENTS as "segments collection"
    
    USER->>MAINDLG: "Click SELECT SEGMENTS"
    MAINDLG->>MAINDLG: "segmentSelect() called"
    MAINDLG->>SEGSELECT: "select(segs, hints, title)"
    Note over SEGSELECT: DATA_HINT | RDATA_HINT
    SEGSELECT->>USER: "Show segment chooser"
    USER->>SEGSELECT: "Select segments"
    SEGSELECT->>SEGMENTS: "Update selection"
    SEGMENTS-->>MAINDLG: "Modified segments"
    MAINDLG-->>USER: "Return to main dialog"
```

The segment selection uses predefined hints (`DATA_HINT | RDATA_HINT`) to suggest typical segments that contain RTTI data, such as `.data` and `.rdata` sections where MSVC typically places type information.

Sources: [MainDialog.cpp:65-68](), [MainDialog.h:17-21](), [dialog.ui:179-203]()

## Visual Design and Branding

The dialog incorporates visual branding through a banner area at the top and applies custom styling via Qt stylesheets. The banner can be either static or animated depending on the build configuration.

```mermaid
graph TB
    subgraph "Banner System"
        BANNER_GEOM["bannerGeometry<br/>QRect(0,0,292,74)"]
        BANNER_WIDGET["bannerWidget"]
    end
    
    subgraph "Static Banner"
        QLABEL["QLabel"]
        BANNER_PNG["banner.png"]
    end
    
    subgraph "Animated Banner (Special Edition)"
        ANIM_BANNER["AnimBannerWidget"]
        ANIM_SWITCH["animSwitch parameter"]
    end
    
    subgraph "Styling"
        QSS_FILE["style.qss"]
        NOTO_FONT["Noto Sans font"]
    end
    
    BANNER_GEOM --> BANNER_WIDGET
    
    BANNER_WIDGET --> QLABEL
    BANNER_WIDGET --> ANIM_BANNER
    
    QLABEL --> BANNER_PNG
    ANIM_BANNER --> ANIM_SWITCH
    
    QSS_FILE --> |"applies to dialog"| BANNER_WIDGET
    NOTO_FONT --> |"used by checkboxes"| BANNER_WIDGET
```

The dialog also includes a branded link to the project's GitHub repository and uses consistent typography with the Noto Sans font family across all text elements.

**Visual Elements**
| Element | Implementation | Purpose |
|---------|---------------|---------|
| Banner | Static QLabel or AnimBannerWidget | Project branding and visual appeal |
| Font | Noto Sans 10pt | Consistent typography |
| Styling | External style.qss file | Material design appearance |
| Icon | icon.png resource | Window icon and taskbar representation |

Sources: [MainDialog.cpp:36-61](), [MainDialog.cpp:25-28](), [dialog.ui:34-36](), [dialog.ui:129-156]()

## Dialog Lifecycle and Integration

The dialog follows a standard modal workflow where it's created, displayed, and the results are processed before cleanup. The main entry point is the `doMainDialog()` function which handles the complete lifecycle.

```mermaid
flowchart TD
    START["Plugin needs configuration"] --> CREATE["new MainDialog()"]
    CREATE --> SETUP["Constructor setup"]
    
    SETUP --> INIT_UI["setupUi()"]
    SETUP --> SET_FLAGS["Set window flags"]
    SETUP --> ADD_BUTTONS["Add CONTINUE/CANCEL"]
    SETUP --> INIT_CHECKBOXES["Initialize checkboxes"]
    SETUP --> APPLY_STYLE["Apply style.qss"]
    SETUP --> CREATE_BANNER["Create banner widget"]
    
    CREATE_BANNER --> SHOW["dlg->exec()"]
    SHOW --> USER_CHOICE{"User choice"}
    
    USER_CHOICE --> |"CONTINUE"| SAVE_OPTIONS["Save checkbox states"]
    USER_CHOICE --> |"CANCEL"| CANCELED["Return TRUE (canceled)"]
    USER_CHOICE --> |"Segment Select"| SEG_SELECT["Show SegSelect dialog"]
    
    SEG_SELECT --> SHOW
    
    SAVE_OPTIONS --> SUCCESS["Return FALSE (success)"]
    
    SUCCESS --> CLEANUP["delete dlg"]
    CANCELED --> CLEANUP
    
    CLEANUP --> END["Continue with plugin"]
```

The function returns a boolean indicating whether the user canceled the operation, following the Windows convention where TRUE indicates cancellation and FALSE indicates success.

Sources: [MainDialog.cpp:71-86](), [MainDialog.cpp:12-62]()

## Special Edition Features

When compiled with the `SPECIAL_EDITION` flag, the dialog can display an animated banner widget instead of the static image. This is controlled by the `animSwitch` parameter passed to the constructor.

| animSwitch Value | Banner Type | Description |
|------------------|-------------|-------------|
| 0 | AnimBannerWidget (no music) | Animated banner without audio |
| 1 | AnimBannerWidget (with music) | Animated banner with background music |
| 2 | Static QLabel | Traditional static banner image |

The special edition features are conditionally compiled and provide enhanced visual appeal for private builds while maintaining the standard appearance for public releases.

Sources: [MainDialog.cpp:40-48](), [MainDialog.cpp:5-6]()

---

# Page: Results Display and Navigation

# Results Display and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [res/dialog.png](res/dialog.png)
- [res/view.png](res/view.png)

</details>



This document covers how the IDA ClassInformer plugin presents RTTI analysis results to users through a custom chooser window and provides navigation capabilities to jump directly to relevant addresses in the IDA disassembly view. The results display system transforms the raw RTTI data discovered during analysis into an organized, sortable table that allows users to explore class hierarchies and virtual function tables interactively.

For information about the underlying RTTI analysis that generates these results, see [RTTI Analysis Engine](#3.2). For details about the configuration options that control what gets displayed, see [Configuration Dialog](#4.1).

## Results Storage Architecture

The plugin uses IDA's netnode system to persistently store analysis results between sessions. The storage system centers around the `TBLENTRY` structure and associated netnode operations.

```mermaid
graph TD
    subgraph "Storage Layer"
        NETNODE["netNode<br/>(NETNODE_NAME)"]
        DATA_TAG["NN_DATA_TAG<br/>('A')"]
        TABLE_TAG["NN_TABLE_TAG<br/>('S')"]
    end
    
    subgraph "Data Structure"
        TBLENTRY["TBLENTRY struct<br/>- vft: ea_t<br/>- methods: WORD<br/>- flags: WORD<br/>- strSize: WORD<br/>- str: char[]"]
    end
    
    subgraph "Access Functions"
        GET_COUNT["getTableCount()"]
        SET_COUNT["setTableCount()"]
        GET_ENTRY["getTableEntry()"]
        SET_ENTRY["setTableEntry()"]
        ADD_ENTRY["addTableEntry()"]
    end
    
    NETNODE --> DATA_TAG
    NETNODE --> TABLE_TAG
    DATA_TAG --> GET_COUNT
    DATA_TAG --> SET_COUNT
    TABLE_TAG --> GET_ENTRY
    TABLE_TAG --> SET_ENTRY
    TBLENTRY --> SET_ENTRY
    TBLENTRY --> GET_ENTRY
    ADD_ENTRY --> SET_ENTRY
    ADD_ENTRY --> SET_COUNT
```

**Sources:** [Main.cpp:13-36](), [Main.cpp:146-170]()

The `TBLENTRY` structure is carefully sized to fit within IDA's `MAXSPECSIZE` limit and contains all necessary information for displaying a single table row. The netnode storage allows results to persist across IDA sessions, enabling users to reload previous analysis without reprocessing.

## Chooser Window Implementation

The core of the results display is the `rtti_chooser` class, which extends IDA's `chooser_multi_t` to create a custom table view.

```mermaid
graph TD
    subgraph "IDA SDK"
        CHOOSER_MULTI["chooser_multi_t"]
    end
    
    subgraph "Class Informer Implementation"
        RTTI_CHOOSER["rtti_chooser"]
        CONSTRUCTOR["rtti_chooser()"]
        GET_COUNT["get_count()"]
        GET_ROW["get_row()"]
        ENTER["enter()"]
        CLOSED["closed()"]
    end
    
    subgraph "Table Configuration"
        LBCOLUMNCOUNT["LBCOLUMNCOUNT = 5"]
        LBWIDTHS["LBWIDTHS[]"]
        LBHEADER["LBHEADER[]"]
        LBTITLE["LBTITLE"]
    end
    
    subgraph "Data Formatting"
        ADDRESS_FORMAT["addressFormat"]
        FLAGS_FORMAT["flags formatting"]
        HIERARCHY_SPLIT["hierarchy parsing"]
    end
    
    CHOOSER_MULTI --> RTTI_CHOOSER
    RTTI_CHOOSER --> CONSTRUCTOR
    RTTI_CHOOSER --> GET_COUNT
    RTTI_CHOOSER --> GET_ROW
    RTTI_CHOOSER --> ENTER
    RTTI_CHOOSER --> CLOSED
    
    LBCOLUMNCOUNT --> CONSTRUCTOR
    LBWIDTHS --> CONSTRUCTOR
    LBHEADER --> CONSTRUCTOR
    LBTITLE --> CONSTRUCTOR
    
    GET_ROW --> ADDRESS_FORMAT
    GET_ROW --> FLAGS_FORMAT
    GET_ROW --> HIERARCHY_SPLIT
```

**Sources:** [Main.cpp:172-295]()

The chooser implementation handles dynamic address formatting based on the largest address in the dataset, ensures proper flag display using character codes (M=Multiple Inheritance, V=Virtual Inheritance, A=Ambiguous), and splits class hierarchy information for optimal display.

## Table Structure and Columns

The results table displays RTTI information across five carefully designed columns:

| Column | Width | Type | Content | Purpose |
|--------|-------|------|---------|---------|
| Vftable | 8 \| CHCOL_HEX | Hexadecimal Address | Virtual function table address | Primary navigation target |
| Methods | 4 \| CHCOL_DEC | Decimal Count | Number of methods in vftable | Size indicator |
| Flags | 3 | Character Codes | M/V/A inheritance flags | Inheritance type |
| Type | 19 | Class Name | Demangled class name | Class identification |
| Hierarchy | 500 | Full Hierarchy | Complete inheritance chain | Relationship context |

```mermaid
graph LR
    subgraph "Column Generation Process"
        TBLENTRY_STR["TBLENTRY.str<br/>'ClassName@FullHierarchy'"]
        TAG_SPLIT["strchr(str, '@')"]
        TYPE_COL["Type Column<br/>(before @)"]
        HIERARCHY_COL["Hierarchy Column<br/>(after @)"]
    end
    
    subgraph "Flag Processing"
        FLAG_BITS["TBLENTRY.flags"]
        CHD_MULTINH["CHD_MULTINH → 'M'"]
        CHD_VIRTINH["CHD_VIRTINH → 'V'"]
        CHD_AMBIGUOUS["CHD_AMBIGUOUS → 'A'"]
    end
    
    TBLENTRY_STR --> TAG_SPLIT
    TAG_SPLIT --> TYPE_COL
    TAG_SPLIT --> HIERARCHY_COL
    
    FLAG_BITS --> CHD_MULTINH
    FLAG_BITS --> CHD_VIRTINH
    FLAG_BITS --> CHD_AMBIGUOUS
```

**Sources:** [Main.cpp:174-183](), [Main.cpp:234-264]()

The table uses visual cues to distinguish top-level classes from inherited classes through background coloring, with non-parent classes displayed using a gray background defined by `NOT_PARENT_COLOR`.

## Navigation Features

The primary navigation mechanism allows users to double-click any row to jump directly to the corresponding virtual function table address in IDA's disassembly view.

```mermaid
graph TD
    subgraph "User Interaction"
        DOUBLE_CLICK["Double-click on row"]
        SINGLE_SELECT["Single selection"]
        MULTI_SELECT["Multiple selection"]
    end
    
    subgraph "Navigation Logic"
        ENTER_METHOD["enter() method"]
        SIZE_CHECK["n < get_count()"]
        GET_ENTRY["getTableEntry(e, n)"]
        JUMPTO["jumpto(e.vft)"]
    end
    
    subgraph "IDA Integration"
        IDA_VIEW["IDA Disassembly View"]
        ADDRESS_HIGHLIGHT["Address highlighting"]
        CONTEXT_UPDATE["Context update"]
    end
    
    DOUBLE_CLICK --> ENTER_METHOD
    ENTER_METHOD --> SIZE_CHECK
    SIZE_CHECK --> GET_ENTRY
    GET_ENTRY --> JUMPTO
    JUMPTO --> IDA_VIEW
    IDA_VIEW --> ADDRESS_HIGHLIGHT
    IDA_VIEW --> CONTEXT_UPDATE
```

**Sources:** [Main.cpp:276-286]()

The navigation system validates the selection bounds, retrieves the corresponding table entry, and uses IDA's `jumpto()` function to navigate to the virtual function table address. This provides immediate context for examining the actual memory structures discovered during analysis.

## Window Customization System

The plugin extensively customizes the chooser window appearance and behavior through the `customizeChooseWindow()` function.

```mermaid
graph TD
    subgraph "Qt Widget Hierarchy"
        ACTIVE_WINDOW["QApplication::activeWindow()"]
        TCHOOSER["TChooser widget"]
        TABLE_WIDGET["tchooser_table_widget_t"]
        HEADER_VIEW["QHeaderView"]
    end
    
    subgraph "Customization Operations"
        FIND_CHILDREN["findChildren by title"]
        APPLY_STYLESHEET["setStyleSheet()"]
        SORT_CONFIG["sortByColumn(3, Qt::DescendingOrder)"]
        RESIZE_COLUMNS["resizeColumnsToContents()"]
        ROW_HEIGHT["setRowHeight(row, 24)"]
    end
    
    subgraph "Style Resources"
        QSS_FILE["view-style.qss"]
        QT_RES_PATH["Qt resource path"]
    end
    
    ACTIVE_WINDOW --> FIND_CHILDREN
    FIND_CHILDREN --> TCHOOSER
    FIND_CHILDREN --> TABLE_WIDGET
    
    QSS_FILE --> APPLY_STYLESHEET
    TCHOOSER --> APPLY_STYLESHEET
    
    TABLE_WIDGET --> SORT_CONFIG
    TABLE_WIDGET --> RESIZE_COLUMNS
    TABLE_WIDGET --> ROW_HEIGHT
    TABLE_WIDGET --> HEADER_VIEW
```

**Sources:** [Main.cpp:312-349]()

The customization process locates the chooser widgets by class name, applies custom stylesheets for visual theming, configures default sorting by type name in descending order, and optimizes column sizing for content visibility.

## Results Population Flow

The system populates results through a coordinated process that transforms analysis data into displayable entries.

```mermaid
graph TD
    subgraph "Analysis Results"
        RTTI_ANALYSIS["RTTI Analysis"]
        VFTABLE_DATA["VFTable Discovery"]
        TYPE_INFO["Type Information"]
    end
    
    subgraph "Entry Creation"
        ADD_TABLE_ENTRY["addTableEntry()"]
        FORMAT_STRING["vsnprintf_s formatting"]
        SIZE_CALC["strSize calculation"]
        COUNT_UPDATE["table count increment"]
    end
    
    subgraph "Storage Operations"
        SET_TABLE_ENTRY["setTableEntry()"]
        SET_TABLE_COUNT["setTableCount()"]
        NETNODE_STORE["netnode storage"]
    end
    
    subgraph "Display Refresh"
        CHOOSER_CREATE["rtti_chooser creation"]
        CHOOSER_SHOW["chooser->choose()"]
        WINDOW_CUSTOM["customizeChooseWindow()"]
    end
    
    RTTI_ANALYSIS --> ADD_TABLE_ENTRY
    VFTABLE_DATA --> ADD_TABLE_ENTRY
    TYPE_INFO --> ADD_TABLE_ENTRY
    
    ADD_TABLE_ENTRY --> FORMAT_STRING
    FORMAT_STRING --> SIZE_CALC
    SIZE_CALC --> COUNT_UPDATE
    
    COUNT_UPDATE --> SET_TABLE_ENTRY
    SET_TABLE_ENTRY --> SET_TABLE_COUNT
    SET_TABLE_COUNT --> NETNODE_STORE
    
    NETNODE_STORE --> CHOOSER_CREATE
    CHOOSER_CREATE --> CHOOSER_SHOW
    CHOOSER_SHOW --> WINDOW_CUSTOM
```

**Sources:** [Main.cpp:153-169](), [Main.cpp:508-516]()

The flow ensures that analysis results are properly formatted, stored persistently, and immediately available for user interaction through the customized chooser interface.

## Cleanup and Resource Management

The system implements proper cleanup procedures to manage resources when the chooser window is closed.

```mermaid
graph TD
    subgraph "Window Lifecycle"
        WINDOW_OPEN["Chooser window open"]
        USER_CLOSE["User closes window"]
        CLOSED_EVENT["closed() callback"]
    end
    
    subgraph "Cleanup Operations"
        FREE_WORKING["freeWorkingData()"]
        RTTI_FREE["RTTI::freeWorkingData()"]
        COL_LIST_CLEAR["colList.clear()"]
        SEGMENT_CLEAR["segmentCache.clear()"]
        PATTERNS_CLEAR["initTermArgPatterns.clear()"]
        NETNODE_DELETE["delete netNode"]
    end
    
    WINDOW_OPEN --> USER_CLOSE
    USER_CLOSE --> CLOSED_EVENT
    CLOSED_EVENT --> FREE_WORKING
    
    FREE_WORKING --> RTTI_FREE
    FREE_WORKING --> COL_LIST_CLEAR
    FREE_WORKING --> SEGMENT_CLEAR
    FREE_WORKING --> PATTERNS_CLEAR
    FREE_WORKING --> NETNODE_DELETE
```

**Sources:** [Main.cpp:288-291](), [Main.cpp:77-93]()

The cleanup process ensures that all working data structures are properly released and the netnode handle is deleted, preventing memory leaks and maintaining system stability across multiple plugin execution cycles.

---

# Page: Styling and Visual Design

# Styling and Visual Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/progress-style.qss](res/progress-style.qss)
- [res/style.qss](res/style.qss)
- [res/view-style.qss](res/view-style.qss)

</details>



This page documents the Qt stylesheet system and visual design elements used throughout the IDA ClassInformer Plugin's user interface. It covers the QSS (Qt Style Sheets) files, Material Design implementation, dark theme styling, and widget-specific customizations.

For information about the functional aspects of UI dialogs, see [Configuration Dialog](#4.1). For details about results presentation mechanics, see [Results Display and Navigation](#4.2).

## Stylesheet Architecture

The plugin uses a hierarchical stylesheet system with three specialized QSS files that provide different levels of styling for various UI contexts.

```mermaid
graph TD
    subgraph "Qt Application"
        QtWidgets["QWidget Base Classes"]
        MainDialog["MainDialog"]
        ProgressDialog["Progress Dialog"]
        ResultsChooser["Results Chooser Window"]
    end
    
    subgraph "Stylesheet Files"
        MainStyle["style.qss"]
        ProgressStyle["progress-style.qss"] 
        ViewStyle["view-style.qss"]
    end
    
    subgraph "Design System"
        MaterialDesign["Material Design Elements"]
        DarkTheme["Dark Theme Palette"]
        Typography["Noto Sans Typography"]
    end
    
    MainStyle --> MainDialog
    MainStyle --> QtWidgets
    ProgressStyle --> ProgressDialog
    ViewStyle --> ResultsChooser
    
    MaterialDesign --> MainStyle
    DarkTheme --> MainStyle
    DarkTheme --> ProgressStyle
    Typography --> MainStyle
    Typography --> ViewStyle
    
    MainDialog --> |"QPushButton styling"| MainStyle
    MainDialog --> |"QCheckBox styling"| MainStyle
    ResultsChooser --> |"QTableView styling"| ViewStyle
    ProgressDialog --> |"QProgressBar styling"| ProgressStyle
```

Sources: [res/style.qss:1-140](), [res/progress-style.qss:1-41](), [res/view-style.qss:1-26]()

## Material Design Elements

The main stylesheet implements Google Material Design principles through flat button styling, specific color palettes, and hover interactions.

### Button Styling Implementation

The plugin implements Material Design flat buttons with specific hover states and focus handling:

| Element | Property | Value | Material Design Principle |
|---------|----------|-------|---------------------------|
| `QPushButton` | `border-style` | `none` | Flat design, no borders |
| `QPushButton` | `color` | `#FFF176` | Material yellow accent |
| `QPushButton:hover` | `background-color` | `#4A4A4A` | Subtle hover feedback |
| `QPushButton:pressed` | `background-color` | `#595959` | Touch ripple simulation |

### Dialog Button Layout

Material Design typically places the cancel/reject button first, implemented through:

```mermaid
graph LR
    QDialogButtonBox --> |"button-layout: 1"| MaterialLayout["Material Design Layout"]
    MaterialLayout --> CancelButton["Cancel Button (First)"]
    MaterialLayout --> AcceptButton["Accept Button (Second)"]
```

Sources: [res/style.qss:17-38](), [res/style.qss:55-59]()

## Dark Theme Implementation

The plugin uses a consistent dark theme across all UI components with a carefully selected color palette.

### Base Color Scheme

| Component | Selector | Background | Foreground | Purpose |
|-----------|----------|------------|------------|---------|
| Base Widget | `QWidget` | `#303030` | `#E0E0E0` | Primary dark background |
| Button Hover | `QPushButton:hover` | `#4A4A4A` | - | Interactive feedback |
| Option Button | `QPushButton#pushButton1` | `#3F3F3D` | `#CE93D8` | Special action styling |
| Version Label | `QLabel#versionLabel` | `transparent` | `#AB47BC` | Accent information |

### Checkbox Styling

The checkbox implementation uses custom styling with Material Design-inspired colors:

```mermaid
graph TD
    CheckboxBase["QCheckBox::indicator"] --> |"background: #303030"| DarkBase["Dark Background"]
    CheckboxBase --> |"border: 2px solid #E4E4E4"| DefaultBorder["Default Border"]
    
    CheckedState["QCheckBox::indicator:checked"] --> |"border: 2px solid #CE93D8"| AccentBorder["Purple Accent Border"]
    CheckedState --> |"image: url(:/res/checkbox-checked.png)"| CheckIcon["Custom Check Icon"]
    
    HoverState["QCheckBox::hover"] --> |"background: #4A4A4A"| HoverFeedback["Hover Background"]
```

Sources: [res/style.qss:6-15](), [res/style.qss:81-106]()

## Widget-Specific Styling

### Table and Header Styling

The results display uses specialized styling for data presentation:

```mermaid
graph TD
    subgraph "Table Components"
        QHeaderView --> HeaderSection["QHeaderView::section"]
        QTableView --> TableItems["QTableWidget::item"]
        QStatusBar --> StatusStyling["Status Bar Styling"]
    end
    
    subgraph "Style Properties"
        HeaderSection --> |"background: #9575CD"| PurpleHeader["Purple Header Background"]
        HeaderSection --> |"color: #FFFFFF"| WhiteText["White Header Text"]
        HeaderSection --> |"font-weight: bold"| BoldFont["Bold Typography"]
        
        TableItems --> |"border-bottom: 1px solid #EEEEEE"| SeparatorLine["Row Separators"]
        TableItems --> |"background: #FDFDFD"| LightBackground["Light Table Background"]
        
        StatusStyling --> |"background: #9575CD"| StatusPurple["Purple Status Background"]
        StatusStyling --> |"color: #FAFAFA"| StatusText["Light Status Text"]
    end
```

Sources: [res/style.qss:109-140](), [res/view-style.qss:1-26]()

### Progress Dialog Styling

The progress dialog uses a simplified version of the main theme:

| Widget | Property | Main Theme | Progress Theme |
|--------|----------|------------|----------------|
| `QWidget` | `color` | `#E0E0E0` | `#C0C0C0` |
| `QProgressBar` | `background-color` | - | `#4E4E4E` |
| `QProgressBar::chunk` | `background-color` | - | `#AB47BC` |

The progress bar chunk uses the same purple accent (`#AB47BC`) found in version labels and other accent elements.

Sources: [res/progress-style.qss:1-41]()

## Typography System

The plugin uses a consistent font hierarchy across all interfaces:

```mermaid
graph TD
    subgraph "Font Families"
        Primary["Noto Sans (Primary)"]
        Fallback["Tahoma (Fallback)"]
        Monospace["Consolas (Tables)"]
    end
    
    subgraph "Font Applications"
        BaseUI["Base UI Elements"]
        TableHeaders["QHeaderView"]
        TableContent["QTableView"]
        StatusBar["QStatusBar"]
    end
    
    subgraph "Font Weights"
        Normal["font-weight: normal"]
        Bold["font-weight: bold"]
        Light["font-weight: 100/300"]
    end
    
    Primary --> BaseUI
    Fallback --> BaseUI
    Primary --> TableHeaders
    Monospace --> TableHeaders
    Primary --> TableContent
    Monospace --> TableContent
    
    Bold --> BaseUI
    Normal --> BaseUI
    Light --> TableHeaders
    Light --> TableContent
```

### Font Size Hierarchy

| Context | Size | Weight | Usage |
|---------|------|--------|-------|
| Base UI | `13px` | `normal` | General interface text |
| Version Label | `10px` | `normal` | Secondary information |
| Table Headers | `12px` | `100` | Column headers |
| Table Content | `14px` | `100` | Data display |
| Status Bar | `12px` | `300` | Status information |

Sources: [res/style.qss:7-14](), [res/style.qss:62-67](), [res/view-style.qss:3-25]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDA_ClassInformer_PlugIn.vcxproj](IDA_ClassInformer_PlugIn.vcxproj)
- [IDA_ClassInformer_PlugIn.vcxproj.filters](IDA_ClassInformer_PlugIn.vcxproj.filters)

</details>



This document provides technical information for developers who want to build, modify, or extend the IDA ClassInformer Plugin. It covers the Visual Studio project structure, dependencies, build configurations, and development workflow.

For information about the plugin's core functionality, see [Core Architecture](#3). For user installation instructions, see [Installation and Setup](#2.1). For details about the Special Edition enhanced features, see [Special Edition Features](#5.3).

## Build System Overview

The IDA ClassInformer Plugin uses a Visual Studio-based build system with MSBuild and Qt integration. The project is configured as a dynamic link library (DLL) that integrates with IDA Pro's plugin system.

```mermaid
flowchart TD
    subgraph "Visual Studio Project"
        VCXPROJ["IDA_ClassInformer_PlugIn.vcxproj"]
        FILTERS["IDA_ClassInformer_PlugIn.vcxproj.filters"] 
        SLN["Solution File"]
    end
    
    subgraph "Build Tools"
        MSBUILD["MSBuild"]
        QTMOC["Qt MOC"]
        QTUIC["Qt UIC"] 
        QTRCC["Qt RCC"]
    end
    
    subgraph "Dependencies"
        IDASDK["IDA SDK"]
        QT515["Qt 5.15.2"]
        IDASUPPORT["IDA Support Libraries"]
        LIBXMP["libxmp Music Library"]
    end
    
    subgraph "Build Outputs"
        DLL["IDA_ClassInformer.dll"]
        IDAPLUGINS["IDA Plugins Directory"]
    end
    
    VCXPROJ --> MSBUILD
    FILTERS --> MSBUILD
    QTMOC --> MSBUILD
    QTUIC --> MSBUILD  
    QTRCC --> MSBUILD
    
    IDASDK --> MSBUILD
    QT515 --> MSBUILD
    IDASUPPORT --> MSBUILD
    LIBXMP --> MSBUILD
    
    MSBUILD --> DLL
    DLL --> IDAPLUGINS
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:1-559](), [IDA_ClassInformer_PlugIn.vcxproj.filters:1-119]()

## Build Configurations

The project defines three build configurations, each targeting x64 architecture with Visual Studio 2022 toolset (v143):

| Configuration | Purpose | Key Features |
|--------------|---------|--------------|
| **Debug** | Development builds | Debug symbols, disabled optimizations, MultiThreadedDebugDLL runtime |
| **Release** | Production builds | Full optimization, link-time code generation, optimized for speed |
| **SPECIAL_EDITION** | Enhanced builds | Same as Release plus `SPECIAL_EDITION` preprocessor define and libxmp integration |

### Configuration Differences

```mermaid
flowchart LR
    subgraph "Debug Configuration"
        DEBUG_OPT["Optimization: Disabled"]
        DEBUG_RT["Runtime: MultiThreadedDebugDLL"]
        DEBUG_DEF["Defines: _DEBUG"]
    end
    
    subgraph "Release Configuration" 
        REL_OPT["Optimization: Full"]
        REL_RT["Runtime: MultiThreaded"]
        REL_DEF["Defines: NDEBUG"]
        REL_LTO["Link Time Optimization"]
    end
    
    subgraph "Special Edition Configuration"
        SE_OPT["Optimization: Full"]
        SE_RT["Runtime: MultiThreaded"] 
        SE_DEF["Defines: NDEBUG + SPECIAL_EDITION"]
        SE_LTO["Link Time Optimization"]
        SE_LIBXMP["libxmp Integration"]
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:25-43](), [IDA_ClassInformer_PlugIn.vcxproj:159-407]()

## Dependencies and Environment Setup

### Required Environment Variables

The build system expects these environment variables to be configured:

| Variable | Purpose | Example |
|----------|---------|---------|
| `_IDADIR` | IDA Pro installation directory | `C:\Program Files\IDA Pro 7.7` |
| `IDASUPPORT` | IDA support libraries base path | `C:\Dev\IDA_Support` |

### Core Dependencies

```mermaid
graph TD
    subgraph "IDA SDK Dependencies"
        IDASDK_INC["$(_IDADIR)\idasdk\include"]
        IDASDK_LIB64["$(_IDADIR)\idasdk\lib\x64_win_vc_64"] 
        IDASDK_QTLIB["$(_IDADIR)\idasdk\lib\x64_win_qt"]
        IDA_LIB["ida.lib"]
    end
    
    subgraph "Qt 5.15.2 Dependencies"
        QT5CORE["Qt5Core.lib"]
        QT5GUI["Qt5Gui.lib"]
        QT5WIDGETS["Qt5Widgets.lib"]
        QTMODS["Qt Modules: core;gui;widgets"]
    end
    
    subgraph "Support Libraries"
        UTILITY["$(IDASUPPORT)\Utility"]
        WAITEX["$(IDASUPPORT)\IDA_WaitEx"]
        OGGPLAYER["$(IDASUPPORT)\IDA_OggPlayer"] 
        SEGSELECT["$(IDASUPPORT)\IDA_SegmentSelect"]
    end
    
    subgraph "Special Edition Only"
        LIBXMP_INC["LocalData\libxmp-master\include"]
        LIBXMP_LIB["LocalData\libxmp-master\LIB"]
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:187](), [IDA_ClassInformer_PlugIn.vcxproj:249](), [IDA_ClassInformer_PlugIn.vcxproj:334]()

### Preprocessor Definitions

All configurations use these common defines:

- `__EA64__`, `__X64__` - 64-bit architecture flags
- `_WINDOWS`, `_USRDLL` - Windows DLL flags  
- `__NT__`, `__IDP__`, `__VC__` - IDA Pro integration flags
- `QT_NO_DEBUG`, `QT_NAMESPACE=QT` - Qt configuration
- `_CRT_SECURE_NO_WARNINGS` - Disable CRT warnings
- `MATERIAL_DESIGN_STYLE` - Enable Material Design UI styling
- `LIBXMP_STATIC` - Static linking for libxmp

The Special Edition adds: `SPECIAL_EDITION`

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:170](), [IDA_ClassInformer_PlugIn.vcxproj:250](), [IDA_ClassInformer_PlugIn.vcxproj:335]()

## Project File Organization

The project uses Visual Studio filters to organize source files logically:

```mermaid
graph TD
    subgraph "Project Structure"
        ROOT["IDA_ClassInformer_PlugIn"]
        
        subgraph "Core Source Files"
            MAIN_CPP["Main.cpp"]
            RTTI_CPP["RTTI.cpp"] 
            VFTABLE_CPP["Vftable.cpp"]
            MAINDIALOG_CPP["MainDialog.cpp"]
        end
        
        subgraph "Headers"
            MAIN_H["Main.h"]
            RTTI_H["RTTI.h"]
            VFTABLE_H["Vftable.h"]
            MAINDIALOG_H["MainDialog.h"]
            STDAFX_H["StdAfx.h"]
        end
        
        subgraph "Qt Resources"
            DIALOG_UI["dialog.ui"]
            QRC["ClassInformerRes.qrc"]
        end
        
        subgraph "Support Filter"
            UTILITY_CPP["Utility.cpp"]
            UTILITY_H["Utility.h"] 
            UNDNAME_H["undname.h"]
            SEGSELECTH["SegSelect.h"]
            IDAOGG_H["IdaOgg.h"]
        end
        
        subgraph "Special Edition Filter"
            ANIMBANNER_H["AnimBannerWidget.h"]
            
            subgraph "xmplib Subfilter"
                XMP_H["xmp.h"]
            end
        end
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:3-26](), [IDA_ClassInformer_PlugIn.vcxproj.filters:27-118]()

## Qt Integration and Resource Compilation

The project uses Qt's build tools for UI and resource compilation:

### Qt Build Tool Configuration

- **MOC (Meta-Object Compiler)**: Processes `MainDialog.h` and `AnimBannerWidget.h` for Qt's signal/slot mechanism
- **UIC (User Interface Compiler)**: Converts `dialog.ui` to `ui_dialog.h` header
- **RCC (Resource Compiler)**: Compiles `ClassInformerRes.qrc` into embedded resources

### Build Tool Pipeline

```mermaid
flowchart LR
    subgraph "Qt Source Files"
        DIALOG_UI["dialog.ui"]
        MAINDIALOG_H["MainDialog.h"]
        QRC_FILE["ClassInformerRes.qrc"]
    end
    
    subgraph "Qt Build Tools"
        UIC["Qt UIC"]
        MOC["Qt MOC"] 
        RCC["Qt RCC"]
    end
    
    subgraph "Generated Files"
        UI_DIALOG_H["ui_dialog.h"]
        MOC_MAINDIALOG["moc_MainDialog.cpp"]
        QRC_RESOURCES["qrc_ClassInformerRes.cpp"]
    end
    
    DIALOG_UI --> UIC
    MAINDIALOG_H --> MOC
    QRC_FILE --> RCC
    
    UIC --> UI_DIALOG_H
    MOC --> MOC_MAINDIALOG  
    RCC --> QRC_RESOURCES
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:510](), [IDA_ClassInformer_PlugIn.vcxproj:525](), [IDA_ClassInformer_PlugIn.vcxproj:528](), [IDA_ClassInformer_PlugIn.vcxproj:231-236]()

## Build Process and Deployment

### Automatic Plugin Deployment

All configurations include a post-build event that automatically copies the compiled DLL to IDA Pro's plugins directory:

```
copy "$(OutDir)$(TargetFileName)" "$(_IDADIR)\plugins"
```

### Build Output Locations

- **Intermediate files**: `$(SolutionDir)$(Platform)\$(Configuration)\build\`
- **Output DLL**: `IDA_ClassInformer.dll` 
- **Final deployment**: `$(_IDADIR)\plugins\IDA_ClassInformer.dll`

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:201](), [IDA_ClassInformer_PlugIn.vcxproj:286](), [IDA_ClassInformer_PlugIn.vcxproj:371](), [IDA_ClassInformer_PlugIn.vcxproj:144-157]()

## Development Workflow

### Setting Up the Development Environment

1. **Install Prerequisites**:
   - Visual Studio 2022 with C++ toolset
   - Qt 5.15.2 (specifically `5.15.2_msvc2019_64` installation)
   - IDA Pro with SDK

2. **Configure Environment Variables**:
   - Set `_IDADIR` to your IDA Pro installation path
   - Set `IDASUPPORT` to your IDA support libraries path

3. **Obtain Support Libraries**:
   - IDA_WaitEx library
   - IDA_OggPlayer library  
   - IDA_SegmentSelect library
   - Utility library

### Building the Plugin

1. Open `IDA_ClassInformer_PlugIn.vcxproj` in Visual Studio
2. Select desired configuration (Debug/Release/SPECIAL_EDITION)
3. Build the project - the DLL will automatically deploy to IDA Pro

### Debugging

For debugging, the Debug configuration provides:
- Full debug symbols
- Disabled optimizations
- Debug runtime libraries
- Enhanced error checking

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:159-237]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDA_ClassInformer.sln](IDA_ClassInformer.sln)
- [IDA_ClassInformer_PlugIn.vcxproj](IDA_ClassInformer_PlugIn.vcxproj)
- [StdAfx.h](StdAfx.h)

</details>



This document describes the Visual Studio-based build system, external dependencies, and build configurations for the IDA ClassInformer Plugin. It covers the project structure, compilation settings, and library requirements needed to build the plugin from source.

For information about the project file organization and source code structure, see [Project Structure](#5.2). For details about the Special Edition build configuration and its enhanced features, see [Special Edition Features](#5.3).

## Build System Overview

The plugin uses a Microsoft Visual Studio solution with MSBuild project files. The build system is configured specifically for 64-bit Windows targets and integrates with both the IDA SDK and Qt framework build tools.

```mermaid
graph TD
    SLN["IDA_ClassInformer.sln"] --> VCXPROJ["IDA_ClassInformer_PlugIn.vcxproj"]
    VCXPROJ --> CONFIG_DEBUG["Debug|x64"]
    VCXPROJ --> CONFIG_RELEASE["Release|x64"] 
    VCXPROJ --> CONFIG_SPECIAL["SPECIAL_EDITION|x64"]
    
    CONFIG_DEBUG --> BUILD_DEBUG["Debug Build Process"]
    CONFIG_RELEASE --> BUILD_RELEASE["Release Build Process"]
    CONFIG_SPECIAL --> BUILD_SPECIAL["Special Edition Build Process"]
    
    BUILD_DEBUG --> OUTPUT_DEBUG["IDA_ClassInformer.dll (Debug)"]
    BUILD_RELEASE --> OUTPUT_RELEASE["IDA_ClassInformer.dll (Release)"]
    BUILD_SPECIAL --> OUTPUT_SPECIAL["IDA_ClassInformer.dll (Special)"]
    
    OUTPUT_DEBUG --> DEPLOY["IDA Plugins Directory"]
    OUTPUT_RELEASE --> DEPLOY
    OUTPUT_SPECIAL --> DEPLOY
```

Sources: [IDA_ClassInformer.sln:1-30](), [IDA_ClassInformer_PlugIn.vcxproj:1-559]()

## Build Configurations

The project supports three build configurations, each with specific optimization and feature settings:

| Configuration | Target | Optimization | Special Features | Preprocessor Defines |
|--------------|--------|--------------|------------------|---------------------|
| Debug | x64 | Disabled | Full debugging | `_DEBUG`, `__EA64__`, `__X64__` |
| Release | x64 | Full | Link-time optimization | `NDEBUG`, `__EA64__`, `__X64__` |
| SPECIAL_EDITION | x64 | Full | Music support, enhanced UI | `SPECIAL_EDITION`, `NDEBUG` |

All configurations use:
- Platform Toolset: `v143` (Visual Studio 2022)
- Windows Target Platform: `10.0`
- Configuration Type: `DynamicLibrary`
- Language Standard: `stdcpp17`

Sources: [IDA_ClassInformer_PlugIn.vcxproj:25-43](), [IDA_ClassInformer_PlugIn.vcxproj:170-346]()

## External Dependencies

The plugin requires several external libraries and frameworks to compile and run properly.

```mermaid
graph TD
    subgraph "Core Dependencies"
        IDA_SDK["IDA SDK"]
        QT_FRAMEWORK["Qt 5.15.2 Framework"]
        MSVC_RUNTIME["MSVC Runtime (v143)"]
    end
    
    subgraph "IDA Support Libraries"
        UTILITY["IDA_Support/Utility"]
        WAITEX["IDA_Support/IDA_WaitEx"]
        OGGPLAYER["IDA_Support/IDA_OggPlayer"] 
        SEGSELECT["IDA_Support/IDA_SegmentSelect"]
    end
    
    subgraph "Special Edition Only"
        LIBXMP["libxmp-master"]
    end
    
    subgraph "System Libraries"
        WINMM["Winmm.lib"]
        KERNEL32["Kernel32.lib"]
    end
    
    VCXPROJ["IDA_ClassInformer_PlugIn.vcxproj"] --> IDA_SDK
    VCXPROJ --> QT_FRAMEWORK
    VCXPROJ --> MSVC_RUNTIME
    VCXPROJ --> UTILITY
    VCXPROJ --> WAITEX
    VCXPROJ --> OGGPLAYER
    VCXPROJ --> SEGSELECT
    VCXPROJ --> WINMM
    VCXPROJ --> KERNEL32
    
    CONFIG_SPECIAL["SPECIAL_EDITION Config"] --> LIBXMP
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:169-189](), [IDA_ClassInformer_PlugIn.vcxproj:249-269](), [StdAfx.h:19-51]()

## IDA SDK Integration

The plugin integrates deeply with the IDA Pro SDK, requiring specific include paths and library configurations.

### IDA SDK Requirements

- **Environment Variable**: `$(_IDADIR)` must point to IDA Pro installation
- **Include Path**: `$(_IDADIR)\idasdk\include`
- **Library Paths**: 
  - `$(_IDADIR)\idasdk\lib\x64_win_vc_64`
  - `$(_IDADIR)\idasdk\lib\x64_win_qt`
- **Required Library**: `ida.lib`

### IDA-Specific Preprocessor Definitions

```cpp
#define __EA64__        // 64-bit effective addresses
#define __X64__         // x64 architecture
#define __NT__          // Windows NT platform
#define __IDP__         // IDA processor module
#define __VC__          // Visual C++ compiler
#define USE_DANGEROUS_FUNCTIONS
#define USE_STANDARD_FILE_FUNCTIONS
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:187](), [StdAfx.h:19-32]()

## Qt Framework Integration

The plugin uses Qt 5.15.2 for its user interface components and requires integration with Qt's build tools.

### Qt Configuration

- **Version**: Qt 5.15.2_msvc2019_64
- **Modules**: `core`, `gui`, `widgets`
- **Build Tools**: MOC (Meta-Object Compiler), UIC (User Interface Compiler), RCC (Resource Compiler)

### Qt Build Tool Configuration

```mermaid
graph LR
    subgraph "Qt Build Tools"
        MOC["Qt MOC"]
        UIC["Qt UIC"] 
        RCC["Qt RCC"]
    end
    
    subgraph "Input Files"
        HEADERS["MainDialog.h"]
        UI_FILES["dialog.ui"]
        QRC_FILES["ClassInformerRes.qrc"]
    end
    
    subgraph "Generated Files"
        MOC_CPP["moc_MainDialog.cpp"]
        UI_HEADER["ui_dialog.h"]
        RCC_CPP["qrc_ClassInformerRes.cpp"]
    end
    
    HEADERS --> MOC
    UI_FILES --> UIC
    QRC_FILES --> RCC
    
    MOC --> MOC_CPP
    UIC --> UI_HEADER
    RCC --> RCC_CPP
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:203-236](), [IDA_ClassInformer_PlugIn.vcxproj:510-529]()

## Compilation Settings

### Compiler Configuration

The project uses specific compiler settings optimized for IDA plugin development:

| Setting | Debug | Release/Special |
|---------|-------|-----------------|
| Optimization | Disabled | Full |
| Runtime Library | MultiThreadedDebugDLL | MultiThreaded |
| Exception Handling | Async | Async |
| Floating Point Model | Fast | Fast |
| Warning Level | Level3 | Level3 |
| Multiprocessor Compilation | Enabled | Enabled |

### Preprocessor Definitions by Configuration

**All Configurations:**
```cpp
__EA64__; __X64__; _WINDOWS; _USRDLL; __NT__; __IDP__; __VC__;
QT_NO_DEBUG; QT_NAMESPACE=QT; _CRT_SECURE_NO_WARNINGS;
MATERIAL_DESIGN_STYLE; LIBXMP_STATIC
```

**Debug Only:**
```cpp
_DEBUG
```

**Release/Special Edition:**
```cpp
NDEBUG
```

**Special Edition Only:**
```cpp
SPECIAL_EDITION
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:170](), [IDA_ClassInformer_PlugIn.vcxproj:250](), [IDA_ClassInformer_PlugIn.vcxproj:335]()

## Build Process Flow

```mermaid
flowchart TD
    START["Build Initiated"] --> PREPROCESS["Preprocessing"]
    PREPROCESS --> QT_TOOLS["Qt Build Tools"]
    
    subgraph "Qt Processing"
        QT_TOOLS --> MOC_PROC["MOC Processing"]
        QT_TOOLS --> UIC_PROC["UIC Processing"]  
        QT_TOOLS --> RCC_PROC["RCC Processing"]
    end
    
    MOC_PROC --> COMPILE["C++ Compilation"]
    UIC_PROC --> COMPILE
    RCC_PROC --> COMPILE
    
    COMPILE --> LINK["Linking"]
    
    subgraph "Linking Phase"
        LINK --> IDA_LIBS["Link IDA SDK"]
        LINK --> QT_LIBS["Link Qt Libraries"]
        LINK --> SUPPORT_LIBS["Link Support Libraries"]
        LINK --> SYSTEM_LIBS["Link System Libraries"]
    end
    
    IDA_LIBS --> DLL_OUTPUT["IDA_ClassInformer.dll"]
    QT_LIBS --> DLL_OUTPUT
    SUPPORT_LIBS --> DLL_OUTPUT
    SYSTEM_LIBS --> DLL_OUTPUT
    
    DLL_OUTPUT --> POST_BUILD["Post-Build Events"]
    POST_BUILD --> DEPLOY_STEP["Copy to IDA Plugins"]
    DEPLOY_STEP --> COMPLETE["Build Complete"]
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:200-202](), [IDA_ClassInformer_PlugIn.vcxproj:285-287]()

## Library Dependencies Detail

### Core Libraries

| Library | Purpose | Configuration |
|---------|---------|---------------|
| `ida.lib` | IDA SDK core functionality | All |
| `Qt5Core.lib` | Qt core classes | All |
| `Qt5Gui.lib` | Qt GUI components | All |
| `Qt5Widgets.lib` | Qt widget classes | All |
| `Winmm.lib` | Windows multimedia API | All |

### Support Libraries

The plugin uses several custom IDA support libraries:

- **Utility**: Common utility functions and helpers
- **IDA_WaitEx**: Enhanced wait dialogs for IDA
- **IDA_OggPlayer**: OGG audio playback functionality
- **IDA_SegmentSelect**: Segment selection UI components

### Special Edition Dependencies

The `SPECIAL_EDITION` configuration includes additional dependencies:

- **libxmp**: Static library for XMP music file playback
- Located at: `LocalData\libxmp-master\`

Sources: [IDA_ClassInformer_PlugIn.vcxproj:186-187](), [IDA_ClassInformer_PlugIn.vcxproj:513-515](), [IDA_ClassInformer_PlugIn.vcxproj:520-523]()

## Environment Setup Requirements

### Required Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `_IDADIR` | IDA Pro installation directory | `C:\Program Files\IDA Pro 8.0` |
| `IDASUPPORT` | IDA support libraries base path | `C:\Projects\IDA_Support` |

### Directory Structure Requirements

The build system expects specific directory structures for dependencies:

```
Project Root/
├── IDA_ClassInformer_PlugIn.vcxproj
├── LocalData/
│   └── libxmp-master/
│       ├── include/
│       └── LIB/
└── ../IDA_Support/
    ├── Utility/
    ├── IDA_WaitEx/
    ├── IDA_OggPlayer/
    └── IDA_SegmentSelect/
```

Sources: [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:503]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [IDA_ClassInformer_PlugIn.vcxproj.filters](IDA_ClassInformer_PlugIn.vcxproj.filters)

</details>



This document describes the organization of source files, headers, and resources within the IDA ClassInformer Plugin project. It covers the directory layout, file groupings, and relationships between different components of the codebase.

For information about building the project and managing dependencies, see [Build System and Dependencies](#5.1). For details about special edition features, see [Special Edition Features](#5.3).

## Directory Organization

The project follows a structured layout that separates core functionality, user interface components, support libraries, and resources into logical groupings.

```mermaid
graph TD
    ROOT["Project Root"]
    
    subgraph "Core Sources"
        MAIN_CPP["Main.cpp"]
        MAIN_H["Main.h"] 
        RTTI_CPP["RTTI.cpp"]
        RTTI_H["RTTI.h"]
        VFTABLE_CPP["Vftable.cpp"]
        VFTABLE_H["Vftable.h"]
        STDAFX["StdAfx.h"]
    end
    
    subgraph "UI Components"
        DIALOG_CPP["MainDialog.cpp"]
        DIALOG_H["MainDialog.h"]
        DIALOG_UI["dialog.ui"]
        ANIM_BANNER["AnimBannerWidget.h"]
    end
    
    subgraph "Resources"
        QRC["ClassInformerRes.qrc"]
        RES_DIR["res/"]
        BANNER_PNG["res/banner.png"]
        ICON_PNG["res/icon.png"]
        CHECKBOX_PNG["res/checkbox-checked.png"]
        AUDIO_OGG["res/completed.ogg"]
        STYLE_QSS["res/style.qss"]
        PROGRESS_QSS["res/progress-style.qss"]
        VIEW_QSS["res/view-style.qss"]
    end
    
    subgraph "External Support"
        UTILITY_CPP["../IDA_Support/Utility/Utility.cpp"]
        UTILITY_H["../IDA_Support/Utility/Utility.h"]
        UNDNAME_H["undname.h"]
        SEGSELECT_H["../IDA_Support/IDA_SegmentSelect/include/SegSelect.h"]
        IDAOGG_H["../IDA_Support/IDA_OggPlayer/IdaOgg.h"]
    end
    
    subgraph "Special Edition"
        XMP_H["LocalData/libxmp-master/include/xmp.h"]
    end
    
    subgraph "Documentation"
        DOC_DIR["LocalData/Doc/"]
        CLASSES_TXT["LocalData/Doc/classes.txt"]
        NOTES_TXT["LocalData/Doc/Notes.txt"]
        TODO_TXT["LocalData/Doc/Update TODO.txt"]
    end
    
    ROOT --> MAIN_CPP
    ROOT --> RTTI_CPP
    ROOT --> VFTABLE_CPP
    ROOT --> DIALOG_CPP
    ROOT --> QRC
    ROOT --> RES_DIR
    
    QRC --> BANNER_PNG
    QRC --> ICON_PNG
    QRC --> CHECKBOX_PNG
    QRC --> AUDIO_OGG
    QRC --> STYLE_QSS
    
    MAIN_CPP --> MAIN_H
    RTTI_CPP --> RTTI_H
    VFTABLE_CPP --> VFTABLE_H
    DIALOG_CPP --> DIALOG_H
    DIALOG_H --> DIALOG_UI
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:1-119](), [.gitignore:1-20]()

## Visual Studio Project Organization

The project uses Visual Studio's filter system to organize files into logical categories. This organization is defined in the project filters file and provides a structured view within the Visual Studio IDE.

| Filter Category | Purpose | File Types |
|-----------------|---------|------------|
| **Core Sources** | Main plugin functionality | `.cpp`, `.h` files for core analysis |
| **Support** | External utilities and libraries | Files from `IDA_Support` directory |
| **Forms** | Qt UI forms | `.ui` files processed by Qt UIC |
| **Resource Files** | Qt resources and assets | `.qrc`, images, stylesheets, audio |
| **SpecialEdition** | Enhanced features | Music library and animation components |
| **Doc** | Development documentation | `.txt` files with notes and references |

```mermaid
graph LR
    subgraph "Project Filters"
        CORE_FILTER["Core Sources"]
        SUPPORT_FILTER["Support"]
        FORMS_FILTER["Forms"]
        RESOURCE_FILTER["Resource Files"]
        SPECIAL_FILTER["SpecialEdition"]
        DOC_FILTER["Doc"]
        XMPLIB_FILTER["SpecialEdition/xmplib"]
    end
    
    subgraph "Source Files"
        MAIN_CPP_FILE["Main.cpp"]
        RTTI_CPP_FILE["RTTI.cpp"]
        VFTABLE_CPP_FILE["Vftable.cpp"]
        MAINDIALOG_CPP_FILE["MainDialog.cpp"]
        UTILITY_CPP_FILE["Utility.cpp"]
    end
    
    subgraph "Headers and Resources"
        DIALOG_UI_FILE["dialog.ui"]
        QRC_FILE["ClassInformerRes.qrc"]
        XMP_H_FILE["xmp.h"]
        SEGSELECT_H_FILE["SegSelect.h"]
        UNDNAME_H_FILE["undname.h"]
    end
    
    CORE_FILTER --> MAIN_CPP_FILE
    CORE_FILTER --> RTTI_CPP_FILE
    CORE_FILTER --> VFTABLE_CPP_FILE
    CORE_FILTER --> MAINDIALOG_CPP_FILE
    
    SUPPORT_FILTER --> UTILITY_CPP_FILE
    SUPPORT_FILTER --> SEGSELECT_H_FILE
    SUPPORT_FILTER --> UNDNAME_H_FILE
    
    FORMS_FILTER --> DIALOG_UI_FILE
    RESOURCE_FILTER --> QRC_FILE
    XMPLIB_FILTER --> XMP_H_FILE
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:3-26](), [IDA_ClassInformer_PlugIn.vcxproj.filters:27-118]()

## Core Component Files

The main functionality is implemented across several core source files, each responsible for specific aspects of the plugin's operation.

### Main Plugin Controller
- **`Main.cpp`** - Plugin entry point and orchestration logic
- **`Main.h`** - Main controller class definitions and shared declarations

### RTTI Analysis Engine
- **`RTTI.cpp`** - Run-Time Type Information processing implementation
- **`RTTI.h`** - RTTI structure definitions and analysis functions

### Virtual Function Table Analysis  
- **`Vftable.cpp`** - Virtual function table detection and processing
- **`Vftable.h`** - VFTable analysis function declarations and data structures

### User Interface Components
- **`MainDialog.cpp`** - Qt-based configuration dialog implementation  
- **`MainDialog.h`** - Dialog class definition with Qt MOC support
- **`dialog.ui`** - Qt Designer form definition for configuration dialog

### Precompiled Headers
- **`StdAfx.h`** - Precompiled header definitions for faster compilation

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:28-34](), [IDA_ClassInformer_PlugIn.vcxproj.filters:37-46](), [IDA_ClassInformer_PlugIn.vcxproj.filters:52-53]()

## External Dependencies and Support Libraries

The plugin relies on several external libraries and support modules that are maintained separately from the main plugin code.

```mermaid
graph TD
    PLUGIN["IDA ClassInformer Plugin"]
    
    subgraph "IDA_Support Libraries"
        UTILITY["Utility.cpp/h<br/>General utility functions"]
        SEGSELECT["SegSelect.h<br/>Segment selection UI"]
        IDAOGG["IdaOgg.h<br/>Audio playback system"]
        UNDNAME["undname.h<br/>Name demangling support"]
    end
    
    subgraph "Third-Party Libraries"
        XMP_LIB["libxmp<br/>xmp.h<br/>Music playback library"]
        QT_FRAMEWORK["Qt 5.15.2<br/>UI framework"]
        IDA_SDK["IDA SDK<br/>Plugin API"]
    end
    
    PLUGIN --> UTILITY
    PLUGIN --> SEGSELECT  
    PLUGIN --> IDAOGG
    PLUGIN --> UNDNAME
    PLUGIN --> XMP_LIB
    PLUGIN --> QT_FRAMEWORK
    PLUGIN --> IDA_SDK
    
    UTILITY --> |"../IDA_Support/Utility/"| PLUGIN
    SEGSELECT --> |"../IDA_Support/IDA_SegmentSelect/include/"| PLUGIN
    IDAOGG --> |"../IDA_Support/IDA_OggPlayer/"| PLUGIN
    XMP_LIB --> |"LocalData/libxmp-master/include/"| PLUGIN
```

### Support Library Locations
- **`../IDA_Support/Utility/`** - Core utility functions and helpers
- **`../IDA_Support/IDA_SegmentSelect/include/`** - Segment selection dialog components  
- **`../IDA_Support/IDA_OggPlayer/`** - Audio playback functionality
- **`LocalData/libxmp-master/include/`** - Music playback library for special edition

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:32-34](), [IDA_ClassInformer_PlugIn.vcxproj.filters:53-64](), [IDA_ClassInformer_PlugIn.vcxproj.filters:40-42]()

## Resource Management and Assets

The plugin includes various visual and audio resources managed through Qt's resource system. All resources are compiled into the plugin binary for easy deployment.

### Resource Categories

| Resource Type | Files | Purpose |
|---------------|-------|---------|
| **Images** | `banner.png`, `icon.png`, `checkbox-checked.png` | UI graphics and branding |
| **Stylesheets** | `style.qss`, `progress-style.qss`, `view-style.qss` | Qt widget styling |
| **Audio** | `completed.ogg` | Completion notification sound |
| **Qt Resource File** | `ClassInformerRes.qrc` | Resource compilation manifest |

```mermaid
graph LR
    QRC_FILE["ClassInformerRes.qrc"]
    
    subgraph "Visual Resources"
        BANNER["banner.png<br/>Plugin branding banner"]
        ICON["icon.png<br/>Plugin icon"]
        CHECKBOX["checkbox-checked.png<br/>Custom checkbox graphics"]
    end
    
    subgraph "Styling Resources"  
        MAIN_STYLE["style.qss<br/>Main dialog styling"]
        PROGRESS_STYLE["progress-style.qss<br/>Progress bar styling"]
        VIEW_STYLE["view-style.qss<br/>Results view styling"]
    end
    
    subgraph "Audio Resources"
        COMPLETED_AUDIO["completed.ogg<br/>Processing completion sound"]
    end
    
    QRC_FILE --> BANNER
    QRC_FILE --> ICON
    QRC_FILE --> CHECKBOX
    QRC_FILE --> MAIN_STYLE
    QRC_FILE --> PROGRESS_STYLE
    QRC_FILE --> VIEW_STYLE
    QRC_FILE --> COMPLETED_AUDIO
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:47-49](), [IDA_ClassInformer_PlugIn.vcxproj.filters:90-112]()

## Special Edition Components

The special edition build includes enhanced features for improved user experience, particularly focusing on visual effects and audio enhancements.

### Special Edition Files
- **`AnimBannerWidget.h`** - Animated banner widget for enhanced UI (Qt MOC processed)
- **Music Library Integration** - XMP library for background music during processing

### Build Configuration Impact
The special edition components are conditionally compiled based on build configuration, allowing for a standard version and an enhanced version of the plugin.

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:20-25](), [IDA_ClassInformer_PlugIn.vcxproj.filters:115-118](), [.gitignore:18-19]()

## Development Documentation

The project maintains comprehensive development documentation in the `LocalData/Doc/` directory, which is excluded from version control but provides valuable context for developers.

### Documentation Files
- **`classes.txt`** - Class hierarchy and structure documentation
- **`List Window Child Widgets.txt`** - UI widget relationship documentation  
- **`Notes.txt`** - Development notes and implementation details
- **`Qt Build and MOC stuff.txt`** - Qt-specific build configuration notes
- **`ScratchPad.txt`** - Temporary development notes
- **`Update TODO.txt`** - Feature requests and improvement tasks

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:67-87](), [.gitignore:5-7]()

---

# Page: Special Edition Features

# Special Edition Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDA_ClassInformer_PlugIn.vcxproj](IDA_ClassInformer_PlugIn.vcxproj)
- [MainDialog.cpp](MainDialog.cpp)
- [res/drax-building_up_and_down.xm](res/drax-building_up_and_down.xm)

</details>



This document covers the enhanced features available in the `SPECIAL_EDITION` build configuration of the IDA ClassInformer Plugin. These features provide additional visual and audio enhancements beyond the standard functionality.

For information about the standard build system and dependencies, see [Build System and Dependencies](#5.1). For details about the user interface components, see [User Interface](#4).

## Build Configuration

The Special Edition is implemented as a separate build configuration alongside the standard `Debug` and `Release` configurations. The key differences are controlled through preprocessor definitions and additional library dependencies.

### Configuration Differences

| Aspect | Standard Build | Special Edition |
|--------|---------------|-----------------|
| **Preprocessor Define** | Standard definitions | `SPECIAL_EDITION` added |
| **libxmp Library** | Not linked | Statically linked |
| **AnimBannerWidget** | Not compiled | Included and compiled |
| **Music Resources** | Not included | XM tracker modules included |
| **Audio Features** | Basic completion sounds | Enhanced music playback |

```mermaid
graph TB
    subgraph "Build Configurations"
        DEBUG["Debug Configuration"]
        RELEASE["Release Configuration"] 
        SPECIAL["SPECIAL_EDITION Configuration"]
    end
    
    subgraph "Preprocessor Definitions"
        STD_DEFS["Standard Definitions<br/>__EA64__, __X64__, etc."]
        SPECIAL_DEF["SPECIAL_EDITION<br/>definition added"]
    end
    
    subgraph "Libraries"
        STD_LIBS["Standard Libraries<br/>ida.lib, Qt5*.lib"]
        LIBXMP["libxmp Library<br/>(Music Playback)"]
    end
    
    subgraph "UI Components"
        STD_UI["Standard Dialog UI"]
        ANIM_BANNER["AnimBannerWidget<br/>(Animated Banner)"]
    end
    
    DEBUG --> STD_DEFS
    RELEASE --> STD_DEFS
    SPECIAL --> STD_DEFS
    SPECIAL --> SPECIAL_DEF
    
    DEBUG --> STD_LIBS
    RELEASE --> STD_LIBS
    SPECIAL --> STD_LIBS
    SPECIAL --> LIBXMP
    
    DEBUG --> STD_UI
    RELEASE --> STD_UI
    SPECIAL --> STD_UI
    SPECIAL --> ANIM_BANNER
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:12-15](), [IDA_ClassInformer_PlugIn.vcxproj:335](), [IDA_ClassInformer_PlugIn.vcxproj:353-354]()

## Animated Banner System

The Special Edition replaces the static banner image with an animated version controlled by the `AnimBannerWidget` class. This enhancement is conditionally compiled and instantiated based on build configuration and runtime parameters.

### Banner Widget Selection Logic

```mermaid
flowchart TD
    START["MainDialog Constructor"] --> CHECK_SPECIAL{"#ifdef SPECIAL_EDITION"}
    CHECK_SPECIAL -->|No| STATIC["Create QLabel with<br/>static banner.png"]
    CHECK_SPECIAL -->|Yes| CHECK_SWITCH{"animSwitch != 2"}
    
    CHECK_SWITCH -->|True| ANIMATED["Create AnimBannerWidget<br/>with animation enabled"]
    CHECK_SWITCH -->|False| STATIC
    
    ANIMATED --> SET_GEOM["Set banner geometry<br/>(0, 0, 292, 74)"]
    STATIC --> SET_GEOM
    SET_GEOM --> END["Banner widget ready"]
    
    subgraph "Animation Control"
        ANIM_PARAM["animSwitch parameter<br/>0: No animation<br/>1: With animation<br/>2: Force static"]
    end
    
    CHECK_SWITCH -.-> ANIM_PARAM
```

The `animSwitch` parameter provides fine-grained control over animation behavior:
- `0`: Create animated widget without animation
- `1`: Create animated widget with animation enabled  
- `2`: Force static banner (fallback to standard behavior)

**Sources:** [MainDialog.cpp:40-48](), [MainDialog.cpp:12](), [MainDialog.cpp:37]()

## Music Integration

The Special Edition incorporates music playback capabilities using the libxmp library, enabling playback of tracker module formats. The primary music asset is a classic demoscene composition.

### Audio Assets and Dependencies

```mermaid
graph LR
    subgraph "Music Resources"
        XM_FILE["drax-building_up_and_down.xm<br/>(Tracker Module)"]
        QRC_AUDIO["Audio resources in<br/>ClassInformerRes.qrc"]
    end
    
    subgraph "Library Dependencies"
        LIBXMP_LIB["libxmp-master/LIB<br/>(Static Library)"]
        LIBXMP_INCLUDE["libxmp-master/include<br/>(Headers)"]
    end
    
    subgraph "Preprocessor Control"
        LIBXMP_STATIC["LIBXMP_STATIC<br/>definition"]
        SPECIAL_FLAG["SPECIAL_EDITION<br/>definition"]
    end
    
    XM_FILE --> QRC_AUDIO
    LIBXMP_LIB --> SPECIAL_FLAG
    LIBXMP_INCLUDE --> SPECIAL_FLAG
    SPECIAL_FLAG --> LIBXMP_STATIC
```

The music file is a classic XM (Extended Module) format composition titled "Building Up and Down" by Thomas Mogensen (DRAX), originally created for the demoscene. This provides an authentic retro computing aesthetic consistent with reverse engineering tools.

**Sources:** [res/drax-building_up_and_down.xm:1-2](), [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:334](), [IDA_ClassInformer_PlugIn.vcxproj:354]()

## Development Integration

The Special Edition features are seamlessly integrated into the main plugin architecture without affecting core functionality. The implementation uses conditional compilation to maintain compatibility.

### Conditional Compilation Architecture

```mermaid
graph TB
    subgraph "Source Files"
        MAIN_DIALOG["MainDialog.cpp"]
        ANIM_HEADER["AnimBannerWidget.h"]
    end
    
    subgraph "Compilation Directives"
        IFDEF_SPECIAL["#ifdef SPECIAL_EDITION"]
        PRAGMA_MSG["#pragma message<br/>('Special edition build')"]
    end
    
    subgraph "Included Components"
        ANIM_INCLUDE["#include AnimBannerWidget.h"]
        ANIM_INSTANTIATE["new AnimBannerWidget()"]
    end
    
    subgraph "Excluded Components" 
        EXCLUDE_DEBUG["ExcludedFromBuild<br/>Debug|x64: true"]
        EXCLUDE_RELEASE["ExcludedFromBuild<br/>Release|x64: true"]
    end
    
    MAIN_DIALOG --> IFDEF_SPECIAL
    IFDEF_SPECIAL --> ANIM_INCLUDE
    IFDEF_SPECIAL --> PRAGMA_MSG
    ANIM_INCLUDE --> ANIM_INSTANTIATE
    
    ANIM_HEADER --> EXCLUDE_DEBUG
    ANIM_HEADER --> EXCLUDE_RELEASE
```

The `AnimBannerWidget.h` header is explicitly excluded from Debug and Release builds in the project configuration, ensuring it only compiles for the Special Edition.

**Sources:** [MainDialog.cpp:5-7](), [MainDialog.cpp:41](), [MainDialog.cpp:45](), [IDA_ClassInformer_PlugIn.vcxproj:517-518]()

## Runtime Behavior

During plugin execution, the Special Edition features activate based on configuration parameters passed to the dialog constructor. The enhanced features complement rather than replace standard functionality.

### Plugin Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "Main Plugin"
    participant Dialog as "MainDialog"
    participant Banner as "Banner Widget"
    participant Audio as "Audio System"
    
    Main->>Dialog: new MainDialog(options, animSwitch)
    Dialog->>Dialog: setupUi()
    
    alt Special Edition Build
        Dialog->>Dialog: Check animSwitch parameter
        alt animSwitch != 2
            Dialog->>Banner: new AnimBannerWidget(animated)
        else Force Static
            Dialog->>Banner: new QLabel(static image)
        end
    else Standard Build
        Dialog->>Banner: new QLabel(static image)
    end
    
    Dialog->>Banner: setGeometry(0, 0, 292, 74)
    Dialog->>Audio: Initialize audio subsystem
    
    Note over Dialog,Audio: Special Edition adds music<br/>playback capabilities
```

The Special Edition maintains full backward compatibility while providing enhanced user experience through visual and audio improvements.

**Sources:** [MainDialog.cpp:12](), [MainDialog.cpp:42](), [MainDialog.cpp:61]()

---

# Page: Resources and Assets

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

# Page: Visual Assets

# Visual Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/banner.png](res/banner.png)
- [res/checkbox-checked.png](res/checkbox-checked.png)
- [res/cpp_rtti_text.png](res/cpp_rtti_text.png)
- [res/icon.png](res/icon.png)

</details>



## Purpose and Scope

This document covers the visual assets used throughout the IDA ClassInformer Plugin's user interface, including images, icons, and graphical resources embedded within the plugin. These assets provide visual feedback, branding, and enhanced user experience elements for the Qt-based interface.

For information about audio files and multimedia resources, see [Audio and Media](#6.2). For details about Qt stylesheets and visual styling, see [Styling and Visual Design](#4.3).

## Asset Management System

The plugin's visual assets are managed through Qt's resource system, embedded directly into the compiled plugin binary to ensure portability and eliminate external file dependencies.

```mermaid
graph TD
    subgraph "Asset Storage"
        ResDir["res/ Directory"]
        QRC["ClassInformerRes.qrc"]
        RCC["Compiled Resource Bundle"]
    end
    
    subgraph "Asset Types"
        Banner["banner.png"]
        Checkbox["checkbox-checked.png"] 
        Logo["cpp_rtti_text.png"]
        Icon["icon.png"]
    end
    
    subgraph "UI Integration"
        MainDialog["MainDialog Class"]
        WindowIcon["Window Icon"]
        CustomWidgets["Custom UI Elements"]
        Branding["Visual Branding"]
    end
    
    ResDir --> QRC
    QRC --> RCC
    
    Banner --> QRC
    Checkbox --> QRC
    Logo --> QRC
    Icon --> QRC
    
    RCC --> MainDialog
    RCC --> WindowIcon
    RCC --> CustomWidgets
    RCC --> Branding
```

**Sources:** High-level system diagrams, Qt resource management patterns

## Core Visual Assets

### Plugin Icon (`icon.png`)

The primary plugin identifier used in IDA Pro's plugin interface and window decorations.

| Property | Value |
|----------|-------|
| Dimensions | 32x32 pixels |
| Format | PNG with transparency |
| Usage | Window icon, plugin list |
| Color Depth | 32-bit RGBA |

### Application Banner (`banner.png`)

A decorative banner image displayed in the plugin's main interface, likely used for branding or visual enhancement during plugin operation.

| Property | Value |
|----------|-------|
| Dimensions | 578x74 pixels |
| Format | PNG |
| Usage | Main dialog header/branding |
| Features | Detailed graphical content |

### RTTI Logo (`cpp_rtti_text.png`)

Text-based logo emphasizing the plugin's C++ Run-Time Type Information analysis capabilities.

| Property | Value |
|----------|-------|
| Dimensions | 155x32 pixels |
| Format | PNG with transparency |
| Content | "C++ RTTI" stylized text |
| Usage | Branding, about dialogs |

### UI Components (`checkbox-checked.png`)

Custom checkbox state indicator for enhanced visual feedback in configuration options.

| Property | Value |
|----------|-------|
| Dimensions | 10x10 pixels |
| Format | PNG with transparency |
| Usage | Custom checkbox widgets |
| State | Checked/selected state |

## Asset Integration Architecture

The visual assets integrate into the plugin's Qt-based user interface through a layered resource and styling system.

```mermaid
graph LR
    subgraph "Resource Loading"
        QResource["QResource System"]
        AssetPaths[":/resource/paths"]
        AssetCache["Runtime Asset Cache"]
    end
    
    subgraph "UI Components"
        MainDlg["MainDialog::MainDialog()"]
        WindowMgr["Window Manager"]
        StyleEngine["QSS Style Engine"]
    end
    
    subgraph "Visual Elements"
        WinIcon["setWindowIcon()"]
        BannerWidget["Banner Display"]
        CustomCheckbox["Custom Checkbox"]
        AppBranding["Application Branding"]
    end
    
    QResource --> AssetPaths
    AssetPaths --> AssetCache
    
    AssetCache --> MainDlg
    AssetCache --> WindowMgr
    AssetCache --> StyleEngine
    
    MainDlg --> WinIcon
    MainDlg --> BannerWidget
    StyleEngine --> CustomCheckbox
    WindowMgr --> AppBranding
```

**Sources:** [res/icon.png:1-5](), [res/banner.png:1-10](), Qt UI integration patterns

## Asset Usage Patterns

### Window and Dialog Integration

Visual assets are primarily integrated through Qt's standard resource mechanisms and custom widget implementations:

- **Window Icons**: Applied via `setWindowIcon()` calls using Qt resource paths
- **Banner Display**: Embedded in dialog layouts as `QLabel` with pixmap content
- **Custom Controls**: Integrated through QSS stylesheets referencing embedded resources

### Resource Path Convention

Assets follow Qt resource path conventions within the compiled binary:

```
:/images/icon.png
:/images/banner.png  
:/images/cpp_rtti_text.png
:/ui/checkbox-checked.png
```

### Memory Management

All visual assets are embedded at compile time, eliminating runtime file I/O and ensuring consistent availability across different IDA Pro installations and environments.

## Integration with Plugin Systems

The visual assets support the plugin's various operational modes and user interface states:

| Asset | Integration Point | Purpose |
|-------|------------------|---------|
| `icon.png` | Plugin registration, window decoration | Identity and recognition |
| `banner.png` | Main dialog header | Professional presentation |
| `cpp_rtti_text.png` | About dialogs, branding areas | Technical focus communication |
| `checkbox-checked.png` | Configuration UI | Enhanced user experience |

**Sources:** [res/checkbox-checked.png:1-6](), [res/cpp_rtti_text.png:1-10](), Qt resource system integration

---

# Page: Audio and Media

# Audio and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/completed.ogg](res/completed.ogg)
- [res/drax-building_up_and_down.xm](res/drax-building_up_and_down.xm)

</details>



This section covers the audio and media assets used by the IDA ClassInformer Plugin for user feedback and enhanced user experience. The plugin includes sound effects for notifications and background music capabilities in special build configurations.

For information about visual assets like images and icons, see [Visual Assets](#6.1).

## Overview

The ClassInformer plugin incorporates two types of audio assets:
- **Sound Effects**: Notification sounds for user feedback during analysis completion
- **Background Music**: Tracker music files for enhanced user experience in special builds

The audio system is primarily active in the `SPECIAL_EDITION` build configuration and integrates with the Qt-based user interface to provide auditory feedback during plugin operations.

## Audio Asset Architecture

```mermaid
flowchart TD
    subgraph "Audio Assets"
        OGG["completed.ogg<br/>Completion Sound"]
        XM["drax-building_up_and_down.xm<br/>Background Music"]
    end
    
    subgraph "Build Configurations"
        REGULAR["Regular Build"]
        SPECIAL["SPECIAL_EDITION Build"]
    end
    
    subgraph "Audio Libraries"
        QTAUDIO["Qt Audio System"]
        LIBXMP["libxmp Music Library"]
    end
    
    subgraph "UI Components"
        PLUGINTRO["Plug-intro System"]
        MAINDLG["MainDialog"]
        CHOOSER["Results Chooser"]
    end
    
    OGG --> QTAUDIO
    XM --> LIBXMP
    
    QTAUDIO --> REGULAR
    QTAUDIO --> SPECIAL
    LIBXMP --> SPECIAL
    
    QTAUDIO --> MAINDLG
    QTAUDIO --> CHOOSER
    LIBXMP --> PLUGINTRO
    
    REGULAR -.->|"excludes"| XM
    SPECIAL --> XM
    SPECIAL --> OGG
```

**Sources:** [res/completed.ogg:1-1](), [res/drax-building_up_and_down.xm:1-1]()

## Completion Sound Effect

The plugin includes a completion sound effect stored as an OGG Vorbis audio file. This sound provides immediate auditory feedback when RTTI analysis operations complete successfully.

### File Specifications

| Property | Value |
|----------|-------|
| **File** | `res/completed.ogg` |
| **Format** | OGG Vorbis |
| **Purpose** | Analysis completion notification |
| **Integration** | Qt Audio System |

The OGG file uses standard Vorbis encoding and is embedded as a Qt resource, making it accessible through the Qt resource system during runtime.

### Audio Integration Flow

```mermaid
sequenceDiagram
    participant Analysis as "RTTI Analysis Engine"
    participant UI as "MainDialog/Chooser"
    participant Qt as "Qt Audio System"
    participant Resource as "Qt Resource System"
    
    Analysis->>UI: "Analysis Complete"
    UI->>Resource: "Load completed.ogg"
    Resource->>Qt: "Audio Data"
    Qt->>UI: "Play Sound"
    Note over Qt: "Auditory feedback to user"
```

**Sources:** [res/completed.ogg:1-10]()

## Background Music System

The special edition build includes a sophisticated background music system utilizing tracker music files in XM (Extended Module) format, played through the libxmp music library.

### Music File Details

The included music file `drax-building_up_and_down.xm` contains:

| Metadata | Value |
|----------|-------|
| **Title** | "Building Up and Down" |
| **Composer** | Thomas Mogensen (DRAX) |
| **Created** | April 19, 2000 |
| **Format** | FastTracker v2.00 XM |
| **Groups** | MANIACS of NOISE, VIBRANTS |
| **Instruments** | Multiple tracked instruments |

### XM Music Architecture

```mermaid
graph TB
    subgraph "XM File Structure"
        HEADER["XM Header<br/>Metadata & Song Info"]
        PATTERNS["Pattern Data<br/>Note Sequences"]
        INSTRUMENTS["Instrument Definitions<br/>Sample Data"]
        SAMPLES["Audio Samples<br/>Waveform Data"]
    end
    
    subgraph "libxmp Processing"
        LOADER["Module Loader"]
        MIXER["Audio Mixer"]
        RENDERER["Audio Renderer"]
    end
    
    subgraph "Plugin Integration"
        PLUGINTRO["Plug-intro System"]
        SPECIAL_BUILD["SPECIAL_EDITION"]
        UI_AUDIO["UI Audio Output"]
    end
    
    HEADER --> LOADER
    PATTERNS --> LOADER
    INSTRUMENTS --> LOADER
    SAMPLES --> LOADER
    
    LOADER --> MIXER
    MIXER --> RENDERER
    RENDERER --> PLUGINTRO
    
    PLUGINTRO --> SPECIAL_BUILD
    SPECIAL_BUILD --> UI_AUDIO
```

**Sources:** [res/drax-building_up_and_down.xm:1-10](), [res/drax-building_up_and_down.xm:50-60]()

### Music Playback Integration

The background music system integrates with the plugin's user interface through the plug-intro system, which manages the playback of tracker modules during plugin initialization or special interface states.

```mermaid
flowchart LR
    subgraph "Build System"
        CMAKE["Build Configuration"]
        LIBXMP_DEP["libxmp Dependency"]
    end
    
    subgraph "Runtime Components"
        PLUGINTRO["Plug-intro System"]
        MUSIC_PLAYER["XMP Music Player"]
        AUDIO_OUTPUT["Audio Output"]
    end
    
    subgraph "User Interface"
        BANNER["Animated Banner"]
        MATERIAL["Material Design UI"]
        DIALOG["Main Dialog"]
    end
    
    CMAKE --> LIBXMP_DEP
    LIBXMP_DEP --> MUSIC_PLAYER
    MUSIC_PLAYER --> PLUGINTRO
    
    PLUGINTRO --> BANNER
    PLUGINTRO --> AUDIO_OUTPUT
    BANNER --> DIALOG
    MATERIAL --> DIALOG
```

**Sources:** [res/drax-building_up_and_down.xm:55-80]()

## Build Configuration Differences

Audio capabilities vary between build configurations:

### Regular Build
- Includes completion sound effects only
- Uses Qt's built-in audio system
- No background music capabilities
- Minimal audio resource overhead

### SPECIAL_EDITION Build  
- Full audio feature set enabled
- Includes libxmp music library integration
- Background music playback support
- Enhanced user experience features
- Plug-intro system with animated elements

```mermaid
graph LR
    subgraph "Regular Build"
        REG_QT["Qt Audio"]
        REG_OGG["completed.ogg"]
        REG_UI["Standard UI"]
    end
    
    subgraph "SPECIAL_EDITION Build"
        SPEC_QT["Qt Audio"]
        SPEC_OGG["completed.ogg"]
        SPEC_XMP["libxmp"]
        SPEC_XM["XM Music Files"]
        SPEC_INTRO["Plug-intro System"]
        SPEC_UI["Enhanced UI"]
    end
    
    REG_QT --> REG_OGG
    REG_OGG --> REG_UI
    
    SPEC_QT --> SPEC_OGG
    SPEC_XMP --> SPEC_XM
    SPEC_XM --> SPEC_INTRO
    SPEC_INTRO --> SPEC_UI
    SPEC_OGG --> SPEC_UI
```

**Sources:** [res/completed.ogg:1-1](), [res/drax-building_up_and_down.xm:1-1]()

## Resource Management

Audio assets are managed through Qt's resource system, providing:
- **Embedded Resources**: Audio files compiled into the plugin binary
- **Cross-Platform Compatibility**: Consistent audio support across Windows platforms
- **Memory Efficiency**: On-demand loading of audio resources
- **Format Support**: Native OGG Vorbis and XM module support

The resource management ensures audio assets are always available regardless of plugin installation location and provides seamless integration with the plugin's user interface components.

**Sources:** [res/completed.ogg:1-10](), [res/drax-building_up_and_down.xm:1-100]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.h](Main.h)
- [RTTI.h](RTTI.h)
- [undname.h](undname.h)

</details>



This page provides a technical reference for the key functions, data structures, and interfaces in the IDA ClassInformer Plugin. It covers the public APIs that enable RTTI analysis, virtual function table processing, and IDA Pro integration.

For implementation details about specific data structures, see [Core Data Structures](#7.1). For helper functions and common operations, see [Utility Functions](#7.2). For architectural overview of how these APIs work together, see [Core Architecture](#3).

## API Overview

The plugin exposes APIs across four main functional areas: IDA integration utilities, RTTI structure analysis, name demangling, and segment management. These APIs are designed to work with Microsoft Visual C++ compiled binaries containing RTTI information.

```mermaid
graph TB
    subgraph "IDA Integration Layer"
        setName["setName()"]
        setComment["setComment()"]
        addTableEntry["addTableEntry()"]
        fixDword["fixDword()"]
        fixEa["fixEa()"]
        fixFunction["fixFunction()"]
    end
    
    subgraph "RTTI Analysis Layer"
        COL_isValid["_RTTICompleteObjectLocator::isValid()"]
        COL_tryStruct["_RTTICompleteObjectLocator::tryStruct()"]
        TypeInfo_getName["type_info::getName()"]
        BCD_isValid["_RTTIBaseClassDescriptor::isValid()"]
        CHD_isValid["_RTTIClassHierarchyDescriptor::isValid()"]
        processVftable["processVftable()"]
    end
    
    subgraph "Name Demangling Layer"
        unDName["__unDName()"]
        getPlainTypeName["getPlainTypeName()"]
        UNDNAME_FLAGS["UNDNAME_* Constants"]
    end
    
    subgraph "Memory Management Layer"
        getVerifyEa["getVerifyEa()"]
        getVerify32["getVerify32<T>()"]
        FindCachedSegment["FindCachedSegment()"]
        SEGMENT_struct["SEGMENT struct"]
    end
    
    subgraph "Validation Layer"
        hasName["hasName()"]
        hasComment["hasComment()"]
        hasAnteriorComment["hasAnteriorComment()"]
    end
    
    COL_isValid --> BCD_isValid
    COL_isValid --> CHD_isValid
    processVftable --> COL_isValid
    processVftable --> addTableEntry
    TypeInfo_getName --> unDName
    getPlainTypeName --> unDName
    
    setName --> getVerifyEa
    setComment --> getVerifyEa
    COL_tryStruct --> setName
    COL_tryStruct --> setComment
    
    FindCachedSegment --> SEGMENT_struct
```

Sources: [Main.h:1-51](), [RTTI.h:1-126](), [undname.h:1-39]()

## Core Data Structures API

The RTTI analysis engine provides several key data structure classes that represent Microsoft Visual C++ RTTI metadata. Each structure includes validation and processing methods.

### Complete Object Locator API

The `_RTTICompleteObjectLocator` struct is the entry point for RTTI analysis, containing references to type information and class hierarchy data.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `isValid(ea_t col)` | Validates COL structure at address | `col`: Address of potential COL |
| `tryStruct(ea_t col)` | Attempts to place COL structure in IDA | `col`: Address of COL |

### Type Information API

The `type_info` struct provides access to C++ type metadata and name demangling.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `isValid(ea_t typeInfo)` | Validates type_info structure | `typeInfo`: Address of type_info |
| `isTypeName(ea_t name)` | Validates type name string | `name`: Address of type name |
| `getName(ea_t typeInfo, LPSTR buffer, int bufferSize)` | Extracts demangled type name | `typeInfo`: Address, `buffer`: Output buffer |
| `tryStruct(ea_t typeInfo)` | Places type_info structure in IDA | `typeInfo`: Address of type_info |

```mermaid
graph LR
    subgraph "RTTI_Structure_Hierarchy"
        COL["_RTTICompleteObjectLocator"]
        TypeInfo["type_info"]
        CHD["_RTTIClassHierarchyDescriptor"]
        BCD["_RTTIBaseClassDescriptor"]
        PMD["PMD"]
    end
    
    subgraph "Validation_Methods"
        COL_isValid["COL::isValid(ea_t)"]
        TypeInfo_isValid["type_info::isValid(ea_t)"]
        CHD_isValid["CHD::isValid(ea_t, INT64)"]
        BCD_isValid["BCD::isValid(ea_t, INT64)"]
    end
    
    subgraph "Processing_Methods"
        COL_tryStruct["COL::tryStruct(ea_t)"]
        TypeInfo_tryStruct["type_info::tryStruct(ea_t)"]
        CHD_tryStruct["CHD::tryStruct(ea_t, INT64)"]
        BCD_tryStruct["BCD::tryStruct(ea_t, LPSTR, INT64)"]
    end
    
    COL --> COL_isValid
    COL --> COL_tryStruct
    TypeInfo --> TypeInfo_isValid
    TypeInfo --> TypeInfo_tryStruct
    CHD --> CHD_isValid
    CHD --> CHD_tryStruct
    BCD --> BCD_isValid
    BCD --> BCD_tryStruct
    
    COL_isValid --> TypeInfo_isValid
    COL_isValid --> CHD_isValid
    CHD_isValid --> BCD_isValid
    BCD_tryStruct --> PMD
```

Sources: [RTTI.h:10-16](), [RTTI.h:54-64](), [RTTI.h:72-81](), [RTTI.h:95-105]()

## IDA Integration API

The plugin provides a comprehensive set of functions for integrating with IDA Pro's database and user interface.

### Memory Access and Validation

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getVerifyEa(ea_t ea, ea_t &rValue)` | Safely reads EA with validation | `BOOL` |
| `getVerify32<T>(ea_t eaPtr, T& rValue)` | Template for 32-bit value reading | `BOOL` |
| `hasName(ea_t ea)` | Checks if address has meaningful name | `BOOL` |
| `hasComment(ea_t ea)` | Checks if address has comment | `BOOL` |
| `hasAnteriorComment(ea_t ea)` | Checks for anterior comment | `BOOL` |

### IDA Database Modification

| Function | Purpose | Parameters |
|----------|---------|------------|
| `setName(ea_t ea, LPCSTR name)` | Sets name at address | `ea`: Address, `name`: Name string |
| `setComment(ea_t ea, LPCSTR comment, BOOL rptble)` | Sets comment | `ea`: Address, `comment`: Text, `rptble`: Repeatable flag |
| `setAnteriorComment(ea_t ea, const char *format, ...)` | Sets formatted anterior comment | `ea`: Address, `format`: Printf-style format |
| `fixDword(ea_t ea)` | Converts to DWORD data type | `ea`: Address to convert |
| `fixEa(ea_t ea)` | Converts to EA data type | `ea`: Address to convert |
| `fixFunction(ea_t eaFunc)` | Converts to function | `eaFunc`: Function start address |

### Results Management

| Function | Purpose | Parameters |
|----------|---------|------------|
| `addTableEntry(UINT32 flags, ea_t vft, int methodCount, LPCSTR format, ...)` | Adds entry to results table | `flags`: Entry flags, `vft`: VFTable address, `methodCount`: Number of methods, `format`: Description format |

Sources: [Main.h:6-18](), [Main.h:21-24](), [Main.h:27-37]()

## Name Demangling API

The plugin integrates with the Microsoft Visual C++ name demangling system to convert mangled C++ symbols to readable names.

### Primary Demangling Function

```mermaid
graph TB
    subgraph "Name_Demangling_Pipeline"
        MangledName["Mangled C++ Symbol"]
        unDName["__unDName()"]
        Flags["UNDNAME_* Flags"]
        Buffer["Output Buffer"]
        DemangledName["Demangled Name"]
    end
    
    subgraph "Flag_Constants"
        COMPLETE["UNDNAME_COMPLETE"]
        NAME_ONLY["UNDNAME_NAME_ONLY"] 
        NO_KEYWORDS["UNDNAME_NO_MS_KEYWORDS"]
        NO_RETURNS["UNDNAME_NO_FUNCTION_RETURNS"]
    end
    
    subgraph "Memory_Management"
        Allocator["_Alloc Function Pointer"]
        Free["_Free Function Pointer"]
        mallocWrap["mallocWrap()"]
    end
    
    MangledName --> unDName
    Flags --> unDName
    Buffer --> unDName
    Allocator --> unDName
    Free --> unDName
    unDName --> DemangledName
    
    COMPLETE --> Flags
    NAME_ONLY --> Flags
    NO_KEYWORDS --> Flags
    NO_RETURNS --> Flags
    
    mallocWrap --> Allocator
```

### Demangling Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `UNDNAME_COMPLETE` | 0x00000 | Enable full undecoration |
| `UNDNAME_NO_LEADING_UNDERSCORES` | 0x00001 | Remove leading underscores |
| `UNDNAME_NO_MS_KEYWORDS` | 0x00002 | Disable MS extended keywords |
| `UNDNAME_NO_FUNCTION_RETURNS` | 0x00004 | Disable return type expansion |
| `UNDNAME_NAME_ONLY` | 0x01000 | Return only the name portion |
| `UNDNAME_NO_ECSU` | 0x08000 | Suppress enum/class/struct/union |

### High-Level Demangling Wrapper

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getPlainTypeName(LPCSTR mangled, LPSTR outStr)` | Extracts plain type name from mangled symbol | `BOOL` |

Sources: [undname.h:7-29](), [undname.h:38-39](), [Main.h:9]()

## Segment Management API

The plugin maintains a cached view of executable segments for efficient processing.

### Segment Structure

The `SEGMENT` struct represents cached segment information:

```cpp
struct SEGMENT {
    ea_t start, end;        // Start and end VA of the segment
    UINT32 type;           // SEG_CODE, SEG_DATA, or both
    char name[8 + 1];      // PE header format name (8 chars max)
};
```

### Segment Type Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `_CODE_SEG` | (1 << 0) | Code segment identifier |
| `_DATA_SEG` | (1 << 1) | Data segment identifier |

### Segment Access Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `FindCachedSegment(ea_t addr)` | Finds segment containing address | `const SEGMENT*` |

Sources: [Main.h:39-48]()

## Processing Control API

The plugin provides high-level processing functions that coordinate RTTI analysis across multiple systems.

### RTTI Processing Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `gatherKnownRttiData()` | Collects existing RTTI structures | None |
| `processVftable(ea_t eaTable, ea_t col, BOOL known)` | Processes single VFTable | `eaTable`: VFTable address, `col`: COL address, `known`: Previously processed flag |
| `addDefinitionsToIda()` | Adds structure definitions to IDA | None |
| `freeWorkingData()` | Releases temporary processing data | None |

### Configuration Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `g_optionPlaceStructs` | `BOOL` | Controls whether structures are placed in IDA database |

Sources: [RTTI.h:120-124](), [Main.h:50]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.h](Main.h)
- [RTTI.h](RTTI.h)
- [Vftable.h](Vftable.h)

</details>



This page documents the fundamental data structures used throughout the IDA ClassInformer Plugin for analyzing Run-Time Type Information (RTTI) and Virtual Function Tables in MSVC-compiled binaries. These structures form the foundation for the plugin's analysis capabilities and directly mirror the RTTI structures found in target binaries.

For information about how these structures are processed and validated, see [RTTI Analysis Engine](#3.2). For details on storage and persistence of analysis results, see [Data Storage and Persistence](#3.4).

## RTTI Structure Hierarchy

The plugin defines a complete set of structures that correspond to Microsoft Visual C++ Run-Time Type Information format. These structures maintain binary compatibility with their runtime counterparts while providing validation and analysis capabilities.

```mermaid
graph TD
    COL["_RTTICompleteObjectLocator"] --> TD["type_info"]
    COL --> CHD["_RTTIClassHierarchyDescriptor"]
    CHD --> BCA["BaseClassArray"]
    BCA --> BCD["_RTTIBaseClassDescriptor"]
    BCD --> TD2["type_info"]
    BCD --> PMD["PMD"]
    BCD --> CHD2["_RTTIClassHierarchyDescriptor"]
    
    COL32["_RTTICompleteObjectLocator_32"] -.-> COL
    COL64["_RTTICompleteObjectLocator_64"] -.-> COL
    TI32["type_info_32"] -.-> TD
    TI64["type_info_64"] -.-> TD
    
    VFTABLE["VFTable"] --> COL
    VTINFO["vtinfo"] --> VFTABLE
```

*Sources: [RTTI.h:1-126](), [Vftable.h:1-19]()*

## Type Information Structures

### Base Type Information

The `type_info` class serves as the base for all type descriptors and provides methods for validation and name extraction.

| Structure | Purpose | Key Members |
|-----------|---------|-------------|
| `type_info` | Base class for type information | Static validation methods |
| `type_info_32` | 32-bit type descriptor | `vfptr`, `_M_data`, `_M_d_name[]` |
| `type_info_64` | 64-bit type descriptor | `vfptr`, `_M_data`, `_M_d_name[]` |

The structure variants handle architecture-specific pointer sizes and provide methods for:
- `isValid(ea_t typeInfo)` - Validates type descriptor at given address
- `isTypeName(ea_t name)` - Validates type name string
- `getName(ea_t typeInfo, LPSTR buffer, int bufferSize)` - Extracts demangled name
- `tryStruct(ea_t typeInfo)` - Attempts to place IDA structure

*Sources: [RTTI.h:9-33]()*

### Pointer to Member Data (PMD)

The `PMD` structure represents generalized pointer-to-member descriptors used in multiple inheritance scenarios:

```mermaid
graph LR
    PMD["PMD"] --> MDISP["mdisp: Member displacement"]
    PMD --> PDISP["pdisp: VFtable displacement"] 
    PMD --> VDISP["vdisp: VBTable index"]
```

| Field | Type | Purpose |
|-------|------|---------|
| `mdisp` | `int` | Offset of intended data within base |
| `pdisp` | `int` | Displacement to virtual base pointer |
| `vdisp` | `int` | Index within vbTable to offset of base |

*Sources: [RTTI.h:35-41]()*

## Class Hierarchy Structures

### Base Class Descriptor

The `_RTTIBaseClassDescriptor` describes individual base classes and their accessibility attributes:

```mermaid
graph TD
    BCD["_RTTIBaseClassDescriptor"] --> TD["typeDescriptor"]
    BCD --> COUNT["numContainedBases"]
    BCD --> PMD_REF["pmd: PMD"]
    BCD --> ATTR["attributes"]
    BCD --> CHD_REF["classDescriptor"]
    
    ATTR --> BCD_FLAGS["BCD_NOTVISIBLE<br/>BCD_AMBIGUOUS<br/>BCD_PRIVORPROTINCOMPOBJ<br/>BCD_PRIVORPROTBASE<br/>BCD_VBOFCONTOBJ<br/>BCD_NONPOLYMORPHIC<br/>BCD_HASPCHD"]
```

| Field | Type | Purpose |
|-------|------|---------|
| `typeDescriptor` | `int` | Image relative offset to type descriptor |
| `numContainedBases` | `UINT32` | Number of nested classes in array |
| `pmd` | `PMD` | Pointer-to-member displacement info |
| `attributes` | `UINT32` | Inheritance and visibility flags |
| `classDescriptor` | `int` | Offset to class hierarchy descriptor |

The `attributes` field uses the following flags:
- `BCD_NOTVISIBLE` (0x01) - Base class not visible
- `BCD_AMBIGUOUS` (0x02) - Ambiguous base class
- `BCD_PRIVORPROTINCOMPOBJ` (0x04) - Private/protected in complete object
- `BCD_PRIVORPROTBASE` (0x08) - Private/protected base
- `BCD_VBOFCONTOBJ` (0x10) - Virtual base of complete object
- `BCD_NONPOLYMORPHIC` (0x20) - Non-polymorphic class
- `BCD_HASPCHD` (0x40) - Has class hierarchy descriptor

*Sources: [RTTI.h:43-64]()*

### Class Hierarchy Descriptor

The `_RTTIClassHierarchyDescriptor` describes the complete inheritance hierarchy:

| Field | Type | Purpose |
|-------|------|---------|
| `signature` | `UINT32` | Runtime signature (zero until loaded) |
| `attributes` | `UINT32` | Inheritance type flags |
| `numBaseClasses` | `UINT32` | Number of base classes in array |
| `baseClassArray` | `int` | Offset to base class array |

The `attributes` field indicates inheritance patterns:
- `CHD_MULTINH` (0x01) - Multiple inheritance
- `CHD_VIRTINH` (0x02) - Virtual inheritance  
- `CHD_AMBIGUOUS` (0x04) - Ambiguous inheritance

*Sources: [RTTI.h:66-81]()*

## Complete Object Locator

The `_RTTICompleteObjectLocator` is the primary structure that connects VFTables to their complete RTTI information:

```mermaid
graph TD
    COL["_RTTICompleteObjectLocator"] --> SIG["signature"]
    COL --> OFFSET["offset"]
    COL --> CDOFFSET["cdOffset"]
    COL --> TD["typeDescriptor"]
    COL --> CHD["classDescriptor"]
    
    COL32["_RTTICompleteObjectLocator_32"] --> COL
    COL64["_RTTICompleteObjectLocator_64"] --> COL
    COL64 --> OBJBASE["objectBase"]
    
    VFT["VFTable"] --> COL
```

### Common Fields

| Field | Type | Purpose |
|-------|------|---------|
| `signature` | `UINT32` | 0 for 32-bit, 1 for 64-bit (until loaded) |
| `offset` | `UINT32` | Offset of VFTable in complete class |
| `cdOffset` | `UINT32` | Constructor displacement offset |
| `typeDescriptor` | `int` | Pointer/offset to type_info |
| `classDescriptor` | `int` | Pointer/offset to class hierarchy |

### 64-bit Extension

The 64-bit variant (`_RTTICompleteObjectLocator_64`) includes an additional field:
- `objectBase` (`int`) - Object base offset for address calculations

The plugin provides architecture-specific validation methods:
- `_RTTICompleteObjectLocator::isValid(ea_t col)` - General validation
- `_RTTICompleteObjectLocator_32::isValid2(ea_t col)` - 32-bit specific validation
- `_RTTICompleteObjectLocator::tryStruct(ea_t col)` - Structure placement

*Sources: [RTTI.h:94-116]()*

## Virtual Function Table Structures

### VFTable Information Container

The `vtinfo` structure holds processed information about virtual function tables:

```mermaid
graph LR
    VTINFO["vtinfo"] --> START["start: ea_t"]
    VTINFO --> END["end: ea_t"] 
    VTINFO --> COUNT["methodCount: int"]
    
    VFT["VFTable"] --> VTINFO
    GETINFO["getTableInfo()"] --> VTINFO
```

| Field | Type | Purpose |
|-------|------|---------|
| `start` | `ea_t` | Starting address of VFTable |
| `end` | `ea_t` | Ending address of VFTable |
| `methodCount` | `int` | Number of virtual methods |

The `vftable` namespace provides utility functions:
- `getTableInfo(ea_t ea, vtinfo &info)` - Extracts table information
- `isValid(LPCSTR name)` - Validates mangled VFTable names (checks for "??_7" prefix)

*Sources: [Vftable.h:5-18]()*

## Plugin Support Structures

### Segment Cache

The plugin maintains cached segment information for efficient address validation:

```mermaid
graph TD
    SEGMENT["SEGMENT"] --> START["start: ea_t"]
    SEGMENT --> END["end: ea_t"]
    SEGMENT --> TYPE["type: UINT32"]
    SEGMENT --> NAME["name[9]: char"]
    
    TYPE --> CODE["_CODE_SEG (1<<0)"]
    TYPE --> DATA["_DATA_SEG (1<<1)"]
    
    CACHE["FindCachedSegment()"] --> SEGMENT
```

| Field | Type | Purpose |
|-------|------|---------|
| `start` | `ea_t` | Segment start address |
| `end` | `ea_t` | Segment end address |
| `type` | `UINT32` | Segment type flags |
| `name` | `char[9]` | PE section name (8 chars + null) |

Segment types:
- `_CODE_SEG` (1<<0) - Code segment
- `_DATA_SEG` (1<<1) - Data segment

*Sources: [Main.h:39-48]()*

### Template Utilities

The plugin provides templated validation functions for safe memory access:

```mermaid
graph LR
    VERIFY["getVerify32<T>"] --> VALID["IS_VALID_ADDR()"]
    VERIFY --> READ["get_32bit()"]
    VERIFY --> RETURN["T& rValue"]
```

The `getVerify32` template safely reads 32-bit values with address validation, ensuring robust operation across different IDB states.

*Sources: [Main.h:26-37]()*

## Architecture Considerations

The plugin handles both 32-bit and 64-bit architectures through structure inheritance and conditional compilation. Key differences include:

| Architecture | Pointer Size | COL Signature | Address Calculation |
|-------------|-------------|---------------|-------------------|
| 32-bit | 4 bytes | 0 (until loaded) | Direct pointers |
| 64-bit | 8 bytes | 1 (until loaded) | Base + offset |

The 64-bit RTTI format uses image-relative offsets rather than direct pointers, requiring additional base address calculations during analysis.

*Sources: [RTTI.h:107-115]()*

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.h](Main.h)
- [undname.h](undname.h)

</details>



This document covers the collection of helper functions, data structures, and utilities that support the core analysis operations of the IDA ClassInformer Plugin. These utilities provide essential services for address validation, name processing, comment management, type demangling, and IDA database manipulation that are used throughout the plugin's RTTI and VFTable analysis systems.

For information about the core RTTI analysis algorithms that use these utilities, see [Core Data Structures](#7.1). For details about the main plugin control flow, see [Plugin System and Main Controller](#3.1).

## Overview of Utility Systems

The utility functions are organized into several functional categories that support different aspects of the plugin's operation:

```mermaid
graph TD
    subgraph "Utility Function Categories"
        ADDR_UTILS["Address & Value Validation"]
        NAME_UTILS["Name & Comment Management"] 
        TYPE_UTILS["Type Name Processing"]
        IDA_UTILS["IDA Database Manipulation"]
        SEG_UTILS["Segment Caching System"]
        DEMANGLE["C++ Name Demangling"]
    end
    
    subgraph "Core Plugin Systems"
        RTTI_ENGINE["RTTI Analysis Engine"]
        VFT_ENGINE["VFTable Analysis Engine"]
        UI_SYSTEM["User Interface System"]
        STORAGE["Data Storage System"]
    end
    
    ADDR_UTILS --> RTTI_ENGINE
    ADDR_UTILS --> VFT_ENGINE
    NAME_UTILS --> RTTI_ENGINE
    NAME_UTILS --> VFT_ENGINE
    TYPE_UTILS --> UI_SYSTEM
    IDA_UTILS --> RTTI_ENGINE
    IDA_UTILS --> VFT_ENGINE
    SEG_UTILS --> RTTI_ENGINE
    SEG_UTILS --> VFT_ENGINE
    DEMANGLE --> TYPE_UTILS
    
    NAME_UTILS --> STORAGE
    IDA_UTILS --> STORAGE
```

**Utility Function Categories and Their Core Plugin Integration**

Sources: [Main.h:1-51](), [undname.h:1-38]()

## Address and Value Validation Utilities

The plugin provides robust address and value validation functions to ensure safe memory access when analyzing RTTI structures in the target binary:

```mermaid
graph LR
    subgraph "Validation Functions"
        getVerifyEa["getVerifyEa()"]
        getVerify32["getVerify32<T>()"]
        IS_VALID_ADDR["IS_VALID_ADDR macro"]
    end
    
    subgraph "IDA SDK Functions"
        get_32bit["get_32bit()"]
        get_flags["get_flags()"]
    end
    
    subgraph "Analysis Operations"
        RTTI_SCAN["RTTI Structure Scanning"]
        VFT_SCAN["VFTable Validation"]
        PTR_DEREF["Pointer Dereferencing"]
    end
    
    getVerifyEa --> IS_VALID_ADDR
    getVerify32 --> IS_VALID_ADDR
    getVerify32 --> get_32bit
    
    getVerifyEa --> RTTI_SCAN
    getVerify32 --> RTTI_SCAN
    getVerifyEa --> VFT_SCAN
    getVerify32 --> VFT_SCAN
    getVerifyEa --> PTR_DEREF
```

**Address Validation Function Dependencies and Usage**

The `getVerifyEa` function [Main.h:6]() validates an effective address and retrieves its value, while the template function `getVerify32` [Main.h:27-37]() provides type-safe 32-bit value retrieval with existence verification. These functions are critical for preventing crashes when following RTTI structure pointers that may point to invalid memory locations.

Sources: [Main.h:6](), [Main.h:27-37]()

## Name and Comment Management System

The plugin includes a comprehensive set of functions for managing names and comments in the IDA database:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `setName` | Sets a name at an address | `ea_t ea, LPCSTR name` |
| `setComment` | Sets a comment at an address | `ea_t ea, LPCSTR comment, BOOL rptble` |
| `setAnteriorComment` | Sets a formatted comment before an address | `ea_t ea, const char *format, ...` |
| `hasName` | Checks if address has a non-default name | `ea_t ea` |
| `hasComment` | Checks if address has a comment | `ea_t ea` |
| `hasAnteriorComment` | Checks for anterior comment | `ea_t ea` |

The inline helper functions [Main.h:21-24]() use IDA's flag system to efficiently determine the presence of names and comments without requiring string retrieval:

```mermaid
graph TD
    subgraph "Comment Management Flow"
        CHECK_ANTERIOR["hasAnteriorComment()"]
        SET_ANTERIOR["setAnteriorComment()"]
        SET_COMMENT["setComment()"]
    end
    
    subgraph "Name Management Flow"  
        HAS_NAME["hasName()"]
        SET_NAME["setName()"]
        get_flags_call["get_flags()"]
        has_name_call["has_name()"]
    end
    
    subgraph "RTTI Processing Context"
        STRUCT_PLACEMENT["Structure Placement"]
        TYPE_NAMING["Type Naming"]
        DOCUMENTATION["Code Documentation"]
    end
    
    CHECK_ANTERIOR --> SET_ANTERIOR
    SET_ANTERIOR --> SET_COMMENT
    
    HAS_NAME --> get_flags_call
    get_flags_call --> has_name_call
    SET_NAME --> STRUCT_PLACEMENT
    
    SET_NAME --> TYPE_NAMING
    SET_COMMENT --> DOCUMENTATION
    SET_ANTERIOR --> DOCUMENTATION
```

**Name and Comment Management Function Relationships**

Sources: [Main.h:15-17](), [Main.h:21-24]()

## Type Name Processing and C++ Demangling

The plugin provides sophisticated type name processing capabilities, particularly for handling mangled C++ names from RTTI structures:

```mermaid
graph LR
    subgraph "Demangling System"
        getPlainTypeName["getPlainTypeName()"]
        __unDName["__unDName()"]
        mallocWrap["mallocWrap()"]
    end
    
    subgraph "Demangling Flags"
        UNDNAME_COMPLETE["UNDNAME_COMPLETE"]
        UNDNAME_NAME_ONLY["UNDNAME_NAME_ONLY"] 
        UNDNAME_NO_MS_KEYWORDS["UNDNAME_NO_MS_KEYWORDS"]
        UNDNAME_32_BIT_DECODE["UNDNAME_32_BIT_DECODE"]
    end
    
    subgraph "Input Sources"
        TYPE_DESCRIPTOR["Type Descriptor Names"]
        MANGLED_NAMES["Mangled Symbol Names"]
        RTTI_STRINGS["RTTI String Data"]
    end
    
    TYPE_DESCRIPTOR --> getPlainTypeName
    MANGLED_NAMES --> getPlainTypeName
    getPlainTypeName --> __unDName
    
    __unDName --> UNDNAME_COMPLETE
    __unDName --> UNDNAME_NAME_ONLY
    __unDName --> mallocWrap
    
    RTTI_STRINGS --> getPlainTypeName
```

**C++ Name Demangling System Architecture**

The `getPlainTypeName` function [Main.h:9]() serves as the primary interface for converting mangled C++ type names into readable strings. It utilizes the CRT's `__unDName` function [undname.h:38]() with specific flags to control the demangling behavior. The demangling flags [undname.h:10-28]() provide fine-grained control over the output format, allowing the plugin to generate clean, readable class names for display in the user interface.

Sources: [Main.h:9](), [undname.h:38](), [undname.h:10-28](), [undname.h:30]()

## IDA Database Manipulation Utilities

The plugin includes several functions for directly manipulating the IDA database to place structures and fix data types:

```mermaid
graph TD
    subgraph "Database Manipulation Functions"
        fixDword["fixDword()"]
        fixEa["fixEa()"]  
        fixFunction["fixFunction()"]
        setUnknown["setUnknown()"]
    end
    
    subgraph "IDA SDK Operations"
        del_items["del_items()"]
        DELIT_EXPAND["DELIT_EXPAND flag"]
    end
    
    subgraph "Structure Placement Context"
        RTTI_STRUCTS["RTTI Structure Placement"]
        VFT_STRUCTS["VFTable Structure Placement"] 
        TYPE_FIXING["Data Type Correction"]
        CLEANUP["Memory Layout Cleanup"]
    end
    
    fixDword --> TYPE_FIXING
    fixEa --> TYPE_FIXING
    fixFunction --> TYPE_FIXING
    setUnknown --> del_items
    setUnknown --> DELIT_EXPAND
    
    TYPE_FIXING --> RTTI_STRUCTS
    TYPE_FIXING --> VFT_STRUCTS
    setUnknown --> CLEANUP
    CLEANUP --> RTTI_STRUCTS
```

**IDA Database Manipulation Function Usage Flow**

The `setUnknown` inline function [Main.h:18]() provides a convenient wrapper for clearing existing data at an address using IDA's `del_items` function with the `DELIT_EXPAND` flag. This is essential for preparing memory locations before placing new RTTI structures.

Sources: [Main.h:11-13](), [Main.h:18]()

## Segment Caching System

The plugin implements an efficient segment caching system to optimize memory access patterns during analysis:

```mermaid
graph TB
    subgraph "Segment Cache Structure"
        SEGMENT_STRUCT["SEGMENT struct"]
        start["start: ea_t"]
        end["end: ea_t"] 
        type["type: UINT32"]
        name["name: char[9]"]
    end
    
    subgraph "Segment Type Flags"
        _CODE_SEG["_CODE_SEG (1<<0)"]
        _DATA_SEG["_DATA_SEG (1<<1)"]
    end
    
    subgraph "Cache Operations"
        FindCachedSegment["FindCachedSegment()"]
        CACHE_LOOKUP["Cached Segment Lookup"]
        ADDR_VALIDATION["Address Range Validation"]
    end
    
    subgraph "Analysis Context"
        RTTI_SCANNING["RTTI Structure Scanning"]
        VFT_SCANNING["VFTable Scanning"]
        SEG_SELECTION["Segment Selection UI"]
    end
    
    SEGMENT_STRUCT --> start
    SEGMENT_STRUCT --> end
    SEGMENT_STRUCT --> type
    SEGMENT_STRUCT --> name
    
    type --> _CODE_SEG
    type --> _DATA_SEG
    
    FindCachedSegment --> CACHE_LOOKUP
    CACHE_LOOKUP --> ADDR_VALIDATION
    
    ADDR_VALIDATION --> RTTI_SCANNING
    ADDR_VALIDATION --> VFT_SCANNING
    FindCachedSegment --> SEG_SELECTION
```

**Segment Cache Architecture and Usage**

The `SEGMENT` structure [Main.h:42-47]() caches segment information including start/end addresses, type flags, and PE-format names (8 character limit). The `FindCachedSegment` function [Main.h:48]() provides efficient address-to-segment mapping, which is crucial for determining whether addresses found during RTTI analysis are within valid memory segments.

The segment type flags [Main.h:40-41]() distinguish between code and data segments, with support for corner cases where an IDB contains only one segment that serves both purposes.

Sources: [Main.h:40-47](), [Main.h:48]()

## Table Entry Management

The plugin provides a centralized system for managing analysis results through the `addTableEntry` function:

```mermaid
graph LR
    subgraph "Table Entry Function"
        addTableEntry["addTableEntry()"]
        flags_param["UINT32 flags"]
        vft_param["ea_t vft"]
        methodCount_param["int methodCount"]
        format_param["LPCSTR format, ..."]
    end
    
    subgraph "Result Storage"
        RESULT_TABLE["Results Table"]
        CHOOSER_DATA["Chooser Window Data"]
        NETNODE_STORAGE["NetNode Persistent Storage"]
    end
    
    subgraph "Analysis Sources"
        RTTI_ANALYSIS["RTTI Analysis Results"]
        VFT_ANALYSIS["VFTable Analysis Results"]
        CLASS_INFO["Class Information"]
    end
    
    RTTI_ANALYSIS --> addTableEntry
    VFT_ANALYSIS --> addTableEntry
    CLASS_INFO --> addTableEntry
    
    addTableEntry --> flags_param
    addTableEntry --> vft_param
    addTableEntry --> methodCount_param
    addTableEntry --> format_param
    
    addTableEntry --> RESULT_TABLE
    RESULT_TABLE --> CHOOSER_DATA
    RESULT_TABLE --> NETNODE_STORAGE
```

**Table Entry Management System Flow**

The `addTableEntry` function [Main.h:8]() serves as a central collection point for analysis results from both RTTI and VFTable analysis engines. It accepts formatted strings to create human-readable descriptions of discovered classes and virtual function tables, along with metadata such as flags, virtual function table addresses, and method counts.

Sources: [Main.h:8]()

## Global Configuration Integration

The utility system integrates with the plugin's global configuration through shared variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `g_optionPlaceStructs` | `BOOL` | Controls whether structures are automatically placed in IDA database |

This configuration flag [Main.h:50]() is referenced by various utility functions to determine whether they should actively modify the IDA database or operate in a read-only analysis mode.

Sources: [Main.h:50]()