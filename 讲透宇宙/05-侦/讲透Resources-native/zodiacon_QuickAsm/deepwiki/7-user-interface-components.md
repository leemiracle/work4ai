<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 7 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexView/HexViewDraw.cpp](HexView/HexViewDraw.cpp)
- [QuickAsm/AssemblyEditCtrl.cpp](QuickAsm/AssemblyEditCtrl.cpp)
- [QuickAsm/HexViewPanel.cpp](QuickAsm/HexViewPanel.cpp)
- [QuickAsm/HexViewPanel.h](QuickAsm/HexViewPanel.h)
- [QuickAsm/wxHexView.cpp](QuickAsm/wxHexView.cpp)

</details>



This section covers the specialized graphical user interface controls that provide assembly development functionality in QuickAsm. These custom UI components extend the basic wxWidgets framework with domain-specific features for assembly code editing, hex data visualization, and visual resource management.

For information about the overall application framework and window orchestration, see [Main Window Orchestration](#4.2). For details about the underlying Win32 HexView control implementation, see [HexView Library](#8.1).

## Component Overview

QuickAsm's user interface is built around three primary custom components that extend standard wxWidgets controls with assembly-specific functionality:

| Component | Base Class | Primary Purpose | Key Features |
|-----------|------------|-----------------|--------------|
| `AssemblyEditCtrl` | `wxStyledTextCtrl` | Assembly code editing | Syntax highlighting, breakpoint management |
| `wxHexView` | `wxControl` | Binary data visualization | Hex/ASCII display, memory editing |
| `HexViewPanel` | `wxPanel` | Hex view hosting | Notification handling, focus management |

## Component Architecture

```mermaid
graph TB
    subgraph "wxWidgets Framework"
        wxStyledTextCtrl["wxStyledTextCtrl"]
        wxControl["wxControl"]  
        wxPanel["wxPanel"]
    end
    
    subgraph "QuickAsm UI Components"
        AssemblyEditCtrl["AssemblyEditCtrl<br/>Assembly Code Editor"]
        wxHexView["wxHexView<br/>Hex Data Wrapper"]
        HexViewPanel["HexViewPanel<br/>Container Panel"]
    end
    
    subgraph "Win32 Native"
        HexViewControl["HexView Control<br/>Native Win32 Implementation"]
    end
    
    subgraph "Interfaces"
        IHexViewNotify["IHexViewNotify<br/>Notification Interface"]
    end
    
    AssemblyEditCtrl --> wxStyledTextCtrl
    wxHexView --> wxControl
    HexViewPanel --> wxPanel
    
    wxHexView --> HexViewControl
    HexViewPanel --> wxHexView
    HexViewPanel --> IHexViewNotify
    
    style AssemblyEditCtrl fill:#e1f5fe
    style wxHexView fill:#e8f5e8
    style HexViewPanel fill:#fff3e0
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:1-177](), [QuickAsm/wxHexView.cpp:1-207](), [QuickAsm/HexViewPanel.h:1-23]()

## Data Flow and Integration

```mermaid
flowchart TD
    MainFrame["MainFrame<br/>Central Coordinator"]
    
    subgraph "Assembly Editing"
        AssemblyEditCtrl["AssemblyEditCtrl"]
        SyntaxHighlighting["Syntax Highlighting<br/>Keywords & Registers"]
        BreakpointSystem["Breakpoint Management<br/>MarkerAdd/MarkerDelete"]
    end
    
    subgraph "Hex Data Display"
        HexViewPanel["HexViewPanel<br/>Container"]
        wxHexView["wxHexView<br/>wxWidgets Wrapper"]
        HexViewWin32["HexView Control<br/>Win32 Native"]
        BufferData["Shared Buffer<br/>Memory Data"]
    end
    
    subgraph "Event Handling"
        EditEvents["Edit Commands<br/>Cut/Copy/Paste/Undo"]
        HexEvents["Hex View Events<br/>Selection/Navigation"]
        Notifications["MSWOnNotify<br/>Win32 Messages"]
    end
    
    MainFrame --> AssemblyEditCtrl
    MainFrame --> HexViewPanel
    
    AssemblyEditCtrl --> SyntaxHighlighting
    AssemblyEditCtrl --> BreakpointSystem
    AssemblyEditCtrl --> EditEvents
    
    HexViewPanel --> wxHexView
    wxHexView --> HexViewWin32
    wxHexView --> BufferData
    HexViewPanel --> Notifications
    wxHexView --> HexEvents
    
    EditEvents --> MainFrame
    HexEvents --> MainFrame
    Notifications --> MainFrame
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:88-95](), [QuickAsm/wxHexView.cpp:21-33](), [QuickAsm/HexViewPanel.cpp:12-18]()

## Assembly Editor Features

The `AssemblyEditCtrl` extends `wxStyledTextCtrl` with assembly-specific functionality:

### Syntax Highlighting System

The editor supports comprehensive x86/x64 assembly syntax highlighting with multiple keyword categories:

| Category | Examples | Style Properties |
|----------|----------|------------------|
| CPU Instructions | `mov`, `add`, `jmp`, `call` | Bold, colored based on theme |
| Registers | `eax`, `rbx`, `xmm0`, `ymm1` | Bold formatting |
| Directives | `%define`, `.data`, `section` | Directive-specific coloring |
| Numbers | Hex, decimal, binary values | Distinct numeric styling |
| Comments | `;` and `#` style comments | Muted color scheme |

The keyword definitions are stored in static arrays within the source code at [QuickAsm/AssemblyEditCtrl.cpp:7-86]().

### Breakpoint Management

Breakpoints are implemented using Scintilla markers:

```cpp
bool AssemblyEditCtrl::ToggleBreakpoint(int line) {
    if (MarkerGet(line) & BreakpointMarker) {
        MarkerDelete(line, 1);
        return false;
    }
    MarkerAdd(line, 1);
    return true;
}
```

The breakpoint system uses marker ID 1 with circular visual indicators and configurable colors based on the current theme.

Sources: [QuickAsm/AssemblyEditCtrl.cpp:133-140](), [QuickAsm/AssemblyEditCtrl.cpp:104-107]()

## Hex View System Architecture

The hex viewing system consists of multiple layers that bridge wxWidgets with a native Win32 control:

### Component Layers

```mermaid
graph TB
    subgraph "Application Layer"
        MainFrameHex["MainFrame Integration"]
    end
    
    subgraph "wxWidgets Layer"
        HexViewPanel["HexViewPanel<br/>wxPanel Container"]
        wxHexView["wxHexView<br/>wxControl Wrapper"]
    end
    
    subgraph "Win32 Layer"
        HexViewHWND["HWND m_hWnd<br/>Native Window Handle"]
        HexViewFunctions["HexView_* Functions<br/>C API Interface"]
    end
    
    subgraph "Data Layer"
        SharedBuffer["Shared Buffer<br/>uint8_t* memory"]
        DisplayParams["Display Parameters<br/>Colors, Fonts, Grouping"]
    end
    
    MainFrameHex --> HexViewPanel
    HexViewPanel --> wxHexView
    wxHexView --> HexViewHWND
    wxHexView --> HexViewFunctions
    
    HexViewFunctions --> SharedBuffer
    HexViewFunctions --> DisplayParams
    
    HexViewPanel -.-> "IHexViewNotify<br/>Event Interface"
```

Sources: [QuickAsm/wxHexView.cpp:10-19](), [QuickAsm/HexViewPanel.cpp:8-10]()

### Memory Buffer Integration

The hex view operates on shared memory buffers provided by the application:

```cpp
bool wxHexView::InitSharedBuffer(uint8_t* p, size_t size) {
    return HexView_InitBufShared(m_hWnd, p, size);
}
```

This allows the hex view to display memory contents directly from the emulation engine or assembled code without copying data.

### Display Customization

The hex view supports extensive display customization through various parameters:

| Feature | Method | Description |
|---------|--------|-------------|
| Line Length | `SetLineLength()` | Bytes per display line |
| Grouping | `SetGrouping()` | Byte grouping (1,2,4,8) |
| Colors | `SetColor()` | Foreground/background colors |
| Font | `SetFont()` | Display font configuration |
| Edit Mode | `SetEditMode()` | ReadOnly/Insert/Overwrite |

Sources: [QuickAsm/wxHexView.cpp:52-78](), [QuickAsm/wxHexView.cpp:123-125]()

## Event Processing System

### Edit Command Processing

Both components implement standard edit commands through a unified interface:

```mermaid
flowchart LR
    Commands["Edit Commands<br/>Copy/Cut/Paste/Undo"]
    
    subgraph "AssemblyEditCtrl"
        AsmHandlers["OnEditCopy<br/>OnEditCut<br/>OnEditPaste<br/>OnEditUndo"]
        AsmCapabilities["CanCopy<br/>CanCut<br/>CanPaste<br/>CanUndo"]
    end
    
    subgraph "wxHexView"
        HexProcessor["ProcessCommand"]
        HexOperations["Copy/Cut/Paste<br/>Delete/Undo/Redo"]
    end
    
    Commands --> AsmHandlers
    Commands --> HexProcessor
    
    AsmHandlers --> AsmCapabilities
    HexProcessor --> HexOperations
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:144-172](), [QuickAsm/wxHexView.cpp:145-199]()

### Win32 Message Handling

The `HexViewPanel` bridges Win32 messages from the native hex view control to the wxWidgets event system:

```cpp
bool HexViewPanel::MSWOnNotify(int idCtrl, WXLPARAM lParam, WXLPARAM* result) {
    auto hdr = (LPNMHDR)lParam;
    if (hdr->hwndFrom == m_pHexView->GetHWND() && m_pNotify) {
        return m_pNotify->OnHexViewNotify(m_pHexView, idCtrl, hdr, result);
    }
    return wxPanel::MSWOnNotify(idCtrl, lParam, result);
}
```

This allows the main application to receive notifications about selection changes, data modifications, and navigation events from the native control.

Sources: [QuickAsm/HexViewPanel.cpp:12-18](), [QuickAsm/HexViewPanel.h:5-7]()

The detailed implementation of each component is covered in the following subsections: [Assembly Code Editor](#7.1), [Hex Data Viewer](#7.2), and [Visual Resources and Icons](#7.3).

---

