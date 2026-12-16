<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.h](Scylla/MainGui.h)
- [Scylla/MainGui.rc](Scylla/MainGui.rc)
- [Scylla/resource.h](Scylla/resource.h)

</details>



This document covers Scylla's graphical user interface system, including the main application window, dialog components, and user interaction patterns. The UI is built using the Windows Template Library (WTL) and provides interfaces for process analysis, import reconstruction, and PE file operations.

For information about the underlying import management logic, see [Import Management Interface](#4.2). For details about configuration options, see [Configuration and Options](#4.3).

## Overview

Scylla's user interface consists of a primary application window (`MainGui`) and several specialized dialogs for specific operations. The interface is designed around a workflow of attaching to processes, analyzing Import Address Tables (IAT), and reconstructing import information.

The UI system is implemented using WTL (Windows Template Library) controls with custom extensions for hex editing and multi-selection tree views. All dialogs support resizing and provide context-sensitive menus for enhanced usability.

## GUI Architecture

```mermaid
graph TB
    subgraph "Main Application"
        MainGui["MainGui<br/>CDialogImpl"]
    end
    
    subgraph "Secondary Dialogs"
        PickDllGui["PickDllGui<br/>DLL Selection"]
        OptionsGui["OptionsGui<br/>Configuration"]
        DisassemblerGui["DisassemblerGui<br/>Code Analysis"]
        DumpMemoryGui["DumpMemoryGui<br/>Memory Operations"]
        DumpSectionGui["DumpSectionGui<br/>Section Operations"]
        PickApiGui["PickApiGui<br/>API Selection"]
        AboutGui["AboutGui<br/>Information"]
    end
    
    subgraph "Control Components"
        TreeImports["CMultiSelectTreeViewCtrl<br/>Import Tree"]
        ComboProcessList["CComboBox<br/>Process List"]
        EditControls["CHexEdit Controls<br/>Address/Size Input"]
        ListLog["CListBox<br/>Log Output"]
        StatusBar["CStatusBarCtrl<br/>Status Display"]
    end
    
    MainGui --> PickDllGui
    MainGui --> OptionsGui
    MainGui --> DisassemblerGui
    MainGui --> DumpMemoryGui
    MainGui --> DumpSectionGui
    MainGui --> PickApiGui
    MainGui --> AboutGui
    
    MainGui --> TreeImports
    MainGui --> ComboProcessList
    MainGui --> EditControls
    MainGui --> ListLog
    MainGui --> StatusBar
```

Sources: [Scylla/MainGui.h:28-198](), [Scylla/MainGui.rc:103-441]()

## Main Application Window

The primary interface is implemented by the `MainGui` class, which inherits from multiple WTL base classes to provide dialog implementation, data exchange, resizing capabilities, and message filtering.

### Control Layout

```mermaid
graph TB
    subgraph "Main Window Layout"
        subgraph "Process Attachment"
            ComboProcessList["IDC_CBO_PROCESSLIST<br/>Process Selection"]
            PickDllBtn["IDC_BTN_PICKDLL<br/>Pick DLL"]
        end
        
        subgraph "Import Management"
            TreeImports["IDC_TREE_IMPORTS<br/>Import Tree View"]
            ShowInvalidBtn["IDC_BTN_INVALIDIMPORTS"]
            ShowSuspectBtn["IDC_BTN_SUSPECTIMPORTS"]
            ClearImportsBtn["IDC_BTN_CLEARIMPORTS"]
        end
        
        subgraph "IAT Information"
            EditOEP["IDC_EDIT_OEPADDRESS<br/>OEP Address"]
            EditIAT["IDC_EDIT_IATADDRESS<br/>IAT Address"]  
            EditSize["IDC_EDIT_IATSIZE<br/>IAT Size"]
            AutoSearchBtn["IDC_BTN_IATAUTOSEARCH"]
            GetImportsBtn["IDC_BTN_GETIMPORTS"]
        end
        
        subgraph "Actions"
            AutotraceBtn["IDC_BTN_AUTOTRACE"]
        end
        
        subgraph "Dump Operations"
            DumpBtn["IDC_BTN_DUMP"]
            RebuildBtn["IDC_BTN_PEREBUILD"]
            FixDumpBtn["IDC_BTN_FIXDUMP"]
        end
        
        subgraph "Logging"
            ListLog["IDC_LIST_LOG<br/>Log Output"]
        end
    end
```

Sources: [Scylla/MainGui.rc:115-164](), [Scylla/resource.h:47-85]()

### Key Controls

The main window contains several specialized controls:

| Control | Type | Purpose |
|---------|------|---------|
| `TreeImports` | `CMultiSelectTreeViewCtrl` | Displays import tree with DLLs and functions |
| `ComboProcessList` | `CComboBox` | Lists running processes for attachment |
| `EditOEPAddress` | `CHexEdit<DWORD_PTR>` | Original Entry Point address input |
| `EditIATAddress` | `CHexEdit<DWORD_PTR>` | Import Address Table location |
| `EditIATSize` | `CHexEdit<DWORD>` | Size of the IAT in bytes |
| `ListLog` | `CListBox` | Displays operation logs and messages |
| `StatusBar` | `CStatusBarCtrl` | Shows import counts and process information |

Sources: [Scylla/MainGui.h:175-181](), [Scylla/MainGui.h:183-188]()

## Dialog Data Exchange and Message Handling

The `MainGui` class uses WTL's Dialog Data Exchange (DDX) system to manage control initialization and message routing:

```mermaid
graph LR
    subgraph "Message Flow"
        WinMsg["Windows Messages"]
        MsgMap["BEGIN_MSG_MAP_EX"]
        Handlers["Message Handlers"]
        Actions["Action Methods"]
    end
    
    subgraph "DDX System"
        DDXMap["BEGIN_DDX_MAP"]
        Controls["Control Wrappers"]
        Subclass["Control Subclassing"]
    end
    
    WinMsg --> MsgMap
    MsgMap --> Handlers
    Handlers --> Actions
    
    DDXMap --> Controls
    Controls --> Subclass
```

The message map handles various types of events:
- **Window messages**: `WM_INITDIALOG`, `WM_DESTROY`, `WM_SIZE`, `WM_CONTEXTMENU`
- **Control notifications**: Tree view double-clicks, combo box selections
- **Command messages**: Button clicks, menu selections

Sources: [Scylla/MainGui.h:36-105](), [Scylla/MainGui.h:51-94]()

## Secondary Dialogs

Scylla provides several specialized dialogs for specific operations:

### Dialog Overview

| Dialog | Resource ID | Purpose |
|--------|-------------|---------|
| `PickDllGui` | `IDD_DLG_PICKDLL` | Select DLL from loaded modules |
| `OptionsGui` | `IDD_DLG_OPTIONS` | Configure application settings |
| `DisassemblerGui` | `IDD_DLG_DISASSEMBLER` | Disassemble code at specific addresses |
| `DumpMemoryGui` | `IDD_DLG_DUMPMEMORY` | Dump process memory regions |
| `DumpSectionGui` | `IDD_DLG_DUMPSECTION` | Dump specific PE sections |
| `PickApiGui` | `IDD_DLG_PICKAPI` | Select API functions with filtering |
| `AboutGui` | `IDD_DLG_ABOUT` | Application information and credits |

Sources: [Scylla/MainGui.rc:169-441](), [Scylla/resource.h:10-44]()

### Context Menu System

The interface provides context-sensitive menus for different areas:

```mermaid
graph TB
    subgraph "Context Menus"
        ImportMenu["IDR_MENU_IMPORTS<br/>Import Tree Context"]
        DisMenu["IDR_MENU_DISASSEMBLER<br/>Disassembler Context"]
        LogMenu["IDR_MENU_LOG<br/>Log Context"]
    end
    
    subgraph "Import Menu Actions"
        Invalidate["Invalidate"]
        Disassemble["Disassemble"]
        CutThunk["Cut Thunk"]
        DeleteNode["Delete Tree Node"]
        ExpandAll["Expand All Nodes"]
        CollapseAll["Collapse All Nodes"]
    end
    
    subgraph "Disassembler Menu Actions"
        Follow["Follow"]
        DisHere["Disassemble Here"]
        CopyAddr["Copy Address"]
        CopySize["Copy Size"]
        CopyOpcodes["Copy OpCodes"]
        CopyInstr["Copy Instructions"]
    end
    
    ImportMenu --> Invalidate
    ImportMenu --> Disassemble
    ImportMenu --> CutThunk
    ImportMenu --> DeleteNode
    ImportMenu --> ExpandAll
    ImportMenu --> CollapseAll
    
    DisMenu --> Follow
    DisMenu --> DisHere
    DisMenu --> CopyAddr
    DisMenu --> CopySize
    DisMenu --> CopyOpcodes
    DisMenu --> CopyInstr
```

Sources: [Scylla/MainGui.rc:733-805](), [Scylla/resource.h:245-287]()

## Window Resizing and Layout

The interface supports dynamic resizing using WTL's `CDialogResize` mixin. Controls are configured to resize, move, or stay fixed as the window changes size:

### Resize Behavior

- **Size with window**: Import tree, log list, process combo box
- **Move with window**: Action buttons, dump controls, status information
- **Fixed position**: Static labels and group boxes

The resize map ensures that the import tree remains the primary focus as it grows to fill available space, while keeping critical controls accessible.

Sources: [Scylla/MainGui.h:110-141]()

## Keyboard Shortcuts

The application provides keyboard accelerators for common operations:

| Shortcut | Action | Command ID |
|----------|---------|------------|
| `Ctrl+S` | Save Tree | `ID_IMPORTS_SAVETREE` |
| `Ctrl+O` | Load Tree | `ID_IMPORTS_LOADTREE` |
| `Ctrl+D` | Dump | `ID_FILE_DUMP` |
| `Ctrl+R` | PE Rebuild | `ID_FILE_PEREBUILD` |
| `Ctrl+F` | Fix Dump | `ID_FILE_FIXDUMP` |
| `Ctrl+T` | Autotrace | `ID_TRACE_AUTOTRACE` |
| `Ctrl+I` | IAT Autosearch | `IDC_BTN_IATAUTOSEARCH` |
| `Ctrl+G` | Get Imports | `IDC_BTN_GETIMPORTS` |

Sources: [Scylla/MainGui.rc:821-841]()

---

