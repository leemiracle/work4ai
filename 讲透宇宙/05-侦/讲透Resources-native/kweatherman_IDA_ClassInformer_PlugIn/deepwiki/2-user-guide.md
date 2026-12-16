<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 2 User Guide · fetched 2026-11-16 -->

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

