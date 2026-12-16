<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 3 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/RefreshDeferrer.cpp](src/common/RefreshDeferrer.cpp)
- [src/common/RefreshDeferrer.h](src/common/RefreshDeferrer.h)
- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/CutterDockWidget.cpp](src/widgets/CutterDockWidget.cpp)
- [src/widgets/CutterDockWidget.h](src/widgets/CutterDockWidget.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)
- [src/widgets/MemoryDockWidget.cpp](src/widgets/MemoryDockWidget.cpp)
- [src/widgets/MemoryDockWidget.h](src/widgets/MemoryDockWidget.h)

</details>



This document provides a comprehensive overview of Cutter's user interface components, explaining their architecture, relationships, and core functionality. It covers the widget hierarchy, primary UI components, memory-related widgets, and how these elements interact to create a cohesive reverse engineering interface.

For information on the core architecture including the CutterCore class that bridges the UI with rizin, see [Core Architecture](#2).

## Widget Hierarchy

Cutter's UI is built on a hierarchical widget system based on Qt's docking framework, allowing for a flexible and customizable interface. Understanding this hierarchy is essential for working with the UI components.

```mermaid
classDiagram
    class QDockWidget{
        +setWidget()
        +toggleViewAction()
    }
    class CutterDockWidget{
        +isVisibleToUser()
        +widgetToFocusOnRaise()
        +setTransient()
        +createRefreshDeferrer()
        +raiseMemoryWidget()
    }
    class AddressableDockWidget{
        +getSeekable()
        +updateWindowTitle()
    }
    class MemoryDockWidget{
        +getType()
        +tryRaiseMemoryWidget()
    }
    class DisassemblyWidget{
        +refreshDisasm()
        +highlightCurrentLine()
        +highlightPCLine()
    }
    class HexdumpWidget{
        +refresh()
        +updateParseWindow()
    }
    class GraphWidget{
        // Graph view implementation
    }
    class DecompilerWidget{
        // Decompiled code view
    }
    
    QDockWidget <|-- CutterDockWidget
    CutterDockWidget <|-- AddressableDockWidget
    AddressableDockWidget <|-- MemoryDockWidget
    MemoryDockWidget <|-- DisassemblyWidget
    MemoryDockWidget <|-- HexdumpWidget
    MemoryDockWidget <|-- GraphWidget
    MemoryDockWidget <|-- DecompilerWidget
```

The class hierarchy starts with Qt's `QDockWidget` as the base, with Cutter extending it with specialized behavior:

- `CutterDockWidget`: Base class for all dockable widgets in Cutter, providing common functionality like visibility tracking and refresh deferring
- `AddressableDockWidget`: Adds addressing capabilities for widgets that operate on memory locations
- `MemoryDockWidget`: Specialized for displaying memory contents in different formats
- Specific view implementations: `DisassemblyWidget`, `HexdumpWidget`, `GraphWidget`, `DecompilerWidget`

Sources: [src/widgets/CutterDockWidget.h:11-127](), [src/widgets/MemoryDockWidget.h:1-28](), [src/widgets/DisassemblyWidget.h:22-106](), [src/widgets/HexdumpWidget.h:28-86]()

## Main Window and UI Layout

The MainWindow class serves as the container for all UI components, managing the overall layout and coordination between widgets.

```mermaid
graph TD
    subgraph "Main Window"
        MainWin["MainWindow"]
        MenuBar["Menu Bar"]
        ToolBar["Main Toolbar"]
        VisNav["Visual Navigation Bar"]
        CentArea["Central Area"]
        
        subgraph "Dockable Widgets"
            MemWidgets["Memory Widgets<br>(Disassembly, Hex, Graph)"]
            InfoWidgets["Information Widgets<br>(Functions, Strings, etc.)"]
            DebugWidgets["Debug Widgets<br>(Stack, Registers, etc.)"]
        end
    end
    
    MainWin --> MenuBar
    MainWin --> ToolBar
    MainWin --> VisNav
    MainWin --> CentArea
    CentArea --> MemWidgets
    CentArea --> InfoWidgets
    CentArea --> DebugWidgets
```

### Key Components of the Main UI

1. **Menu Bar**: Contains application menus (File, Edit, View, Windows, Debug, Help)
2. **Main Toolbar**: Features navigation buttons, address input (Omnibar), and plugin tools
3. **Visual Navigation Bar**: Provides visual navigation through binary sections
4. **Docking Area**: Hosts all dockable widgets in configurable layouts
   - Memory Widgets (primary focus for analysis)
   - Information Widgets (metadata about the binary)
   - Debug Widgets (for interactive debugging)

The MainWindow manages the instantiation and layout of all these components through the `initUI()`, `initToolBar()`, and `initDocks()` methods.

Sources: [src/core/MainWindow.h:64-319](), [src/core/MainWindow.cpp:131-361](), [src/core/MainWindow.ui:1-171]()

## Memory View Widgets

Memory view widgets are specialized dock widgets that display binary content in different representations. These widgets share common functionality through the `MemoryDockWidget` base class.

```mermaid
graph TD
    subgraph "Memory Widget Architecture"
        MDW["MemoryDockWidget"]
        DisasmW["DisassemblyWidget"]
        HexW["HexdumpWidget"]
        GraphW["GraphWidget"]
        DecompW["DecompilerWidget"]
        
        MDW --> DisasmW
        MDW --> HexW
        MDW --> GraphW
        MDW --> DecompW
        
        DisasmContext["DisassemblyContextMenu"]
        DisasmEdit["DisassemblyTextEdit"]
        DisasmLeftPanel["DisassemblyLeftPanel"]
        
        DisasmW --- DisasmContext
        DisasmW --- DisasmEdit
        DisasmW --- DisasmLeftPanel
        
        HexTextView["HexWidget"]
        ParseWindow["Parse Window"]
        InfoTab["Information Tab"]
        
        HexW --- HexTextView
        HexW --- ParseWindow
        HexW --- InfoTab
    end
```

### Types of Memory Widgets

1. **DisassemblyWidget**: Displays disassembled code with syntax highlighting and jump arrows
2. **HexdumpWidget**: Shows binary data in hexadecimal format with interpretation options
3. **GraphWidget**: Visualizes control flow of functions
4. **DecompilerWidget**: Shows decompiled C-like code when available

### Common Memory Widget Features

Memory widgets share these key features through their base classes:

- **Seeking**: Navigate to specific addresses in the binary
- **Synchronization**: Optionally sync positions between different views
- **Refresh Deferring**: Optimize performance by deferring updates when not visible
- **Context Menus**: Right-click menus with context-specific actions

Sources: [src/widgets/DisassemblyWidget.cpp:26-146](), [src/widgets/HexdumpWidget.cpp:20-103](), [src/widgets/MemoryDockWidget.cpp:9-37]()

### Disassembly Widget Details

The DisassemblyWidget is a key component for reverse engineering, showing assembly instructions with rich interactive features:

1. **Main Components**:
   - `DisassemblyTextEdit`: Displays formatted assembly instructions
   - `DisassemblyLeftPanel`: Shows jump arrows and breakpoints
   - `DisassemblyContextMenu`: Provides context-specific operations

2. **Key Features**:
   - Syntax highlighting for assembly code
   - Jump visualization with arrows
   - Current line highlighting
   - PC (Program Counter) highlighting during debugging
   - In-place commenting and annotation

3. **Refresh Mechanism**: 
   - Uses deferred refreshing via `refreshDisasm()` method
   - Highlights current instruction via `highlightCurrentLine()`
   - Updates display based on cursor position and navigation

Sources: [src/widgets/DisassemblyWidget.cpp:235-323](), [src/widgets/DisassemblyWidget.h:22-106]()

### Hexdump Widget Details

The HexdumpWidget provides hexadecimal view of binary data:

1. **Main Components**:
   - `HexWidget`: Core component for displaying hex data
   - Side panel with parsing and information tabs

2. **Key Features**:
   - Multiple data interpretation modes (assembly, strings, etc.)
   - Cryptographic hash calculation (MD5, SHA1, SHA256, etc.)
   - Entropy calculation
   - Configurable endianness and architecture settings

3. **Parsing Options**:
   - Disassembly view of selected bytes
   - String interpretation
   - Various data type interpretations (bytes, words, etc.)

Sources: [src/widgets/HexdumpWidget.cpp:125-277](), [src/widgets/HexdumpWidget.h:28-86](), [src/widgets/HexdumpWidget.ui:1-375]()

## Context Menus

Context menus provide access to operations relevant to the current selection or cursor position. The most complex is the DisassemblyContextMenu.

```mermaid
graph TD
    subgraph "DisassemblyContextMenu Structure"
        ContextMenu["DisassemblyContextMenu"]
        
        subgraph "Main Menu Sections"
            Copy["Copy Options"]
            Edit["Edit Menu"]
            Add["Add Menu"]
            Set["Set As Menu"]
            Debug["Debug Menu"]
            BP["Breakpoint Menu"]
        end
        
        ContextMenu --> Copy
        ContextMenu --> Edit
        ContextMenu --> Add
        ContextMenu --> Set
        ContextMenu --> Debug
        ContextMenu --> BP
        
        subgraph "Edit Operations"
            EditInst["Edit Instruction"]
            NopInst["NOP Instruction"]
            EditBytes["Edit Bytes"]
            JmpRev["Reverse Jump"]
        end
        
        subgraph "Set As Operations"
            SetCode["Set To Code"]
            SetString["Set As String"]
            SetData["Set To Data"]
        end
        
        Edit --> EditInst
        Edit --> NopInst
        Edit --> EditBytes
        Edit --> JmpRev
        
        Set --> SetCode
        Set --> SetString
        Set --> SetData
    end
```

### DisassemblyContextMenu Features

1. **Copy Operations**:
   - Copy selected text
   - Copy address
   - Copy instruction bytes

2. **Edit Operations**:
   - Edit instructions in-place
   - Replace with NOP instructions
   - Edit raw bytes
   - Reverse conditional jumps

3. **Analysis Operations**:
   - Add/edit comments
   - Define/undefine functions
   - Rename symbols and functions
   - Change data representation

4. **Debug Operations**:
   - Set/remove breakpoints
   - Run until current position
   - Set program counter

5. **Type and Base Conversion**:
   - Change number base (hex, decimal, etc.)
   - Set processor architecture bits
   - Apply structure offset templates

Sources: [src/menus/DisassemblyContextMenu.cpp:23-166](), [src/menus/DisassemblyContextMenu.h:11-259]()

## Widget Coordination and Refresh Mechanism

Cutter employs sophisticated mechanisms to manage UI updates efficiently and coordinate between widgets.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant Widget as CutterDockWidget
    participant RefreshDeferrer
    participant CutterCore
    
    User->>MainWindow: Interact with UI
    MainWindow->>CutterCore: Request data/operation
    CutterCore-->>MainWindow: Data changed signal
    MainWindow->>Widget: Signal to refresh
    Widget->>RefreshDeferrer: attemptRefresh()
    
    alt Widget is visible
        RefreshDeferrer-->>Widget: Return true
        Widget->>Widget: Update immediately
    else Widget is not visible
        RefreshDeferrer-->>Widget: Return false
        RefreshDeferrer->>RefreshDeferrer: Store params
        Note over RefreshDeferrer: Widget becomes visible later
        RefreshDeferrer->>Widget: emit refreshNow()
        Widget->>Widget: Update with stored params
    end
```

### RefreshDeferrer System

The `RefreshDeferrer` class provides an optimization mechanism that defers UI updates when widgets are not visible:

1. **Purpose**: Avoid unnecessary processing when widgets are hidden
2. **Mechanism**:
   - Widgets call `attemptRefresh()` before performing updates
   - When visible, updates happen immediately
   - When not visible, updates are deferred until widget becomes visible
   - Parameters can be accumulated using `RefreshDeferrerAccumulator`

3. **Implementation**:
   - Each widget creates a `RefreshDeferrer` instance
   - Signals connect visibility changes to refresh events
   - Parameterized refreshes use template-based accumulators

Sources: [src/common/RefreshDeferrer.h:10-148](), [src/common/RefreshDeferrer.cpp:5-44](), [src/widgets/CutterDockWidget.h:34-64]()

## Dockable Widget System

Cutter's UI is built around a docking system that allows flexible arrangement of components:

### Key Features of CutterDockWidget

1. **Visibility Tracking**:
   - Tracks whether widget is actually visible to user
   - Optimizes refreshes based on visibility
   - Emits signals when visibility changes

2. **Focus Management**:
   - Defines which sub-widget should receive focus when raised
   - Provides navigation between widgets

3. **Transient Widgets**:
   - Option for widgets that should be deleted when closed
   - Used for temporary/additional views

4. **View Properties**:
   - Serialization of widget-specific properties
   - Allows layouts to be saved and restored

Sources: [src/widgets/CutterDockWidget.cpp:9-105](), [src/widgets/CutterDockWidget.h:11-127]()

### Memory Widget Specialization

`MemoryDockWidget` extends the base docking system with memory-specific features:

1. **Widget Type Identification**:
   - Identifies as Disassembly, Graph, Hexdump, or Decompiler
   - Used for navigation and specialized behavior

2. **Raise Mechanism**:
   - Conditional display based on content availability
   - Handles special cases like empty graphs

3. **Main Window Integration**:
   - Registers with MainWindow as current memory widget
   - Coordinates with other memory views

Sources: [src/widgets/MemoryDockWidget.h:9-28](), [src/widgets/MemoryDockWidget.cpp:9-37]()

## Data Structures for UI Components

Cutter defines several data structures to represent information displayed in UI components:

| Structure Type | Purpose | Key Fields |
|----------------|---------|------------|
| `DisassemblyLine` | Represents a line in disassembly view | `offset`, `text`, `arrow` |
| `FunctionDescription` | Information about a function | `offset`, `name`, `size`, etc. |
| `StringDescription` | Information about strings | `vaddr`, `string`, `type` |
| `FlagDescription` | Binary flags | `offset`, `size`, `name` |
| `BreakpointDescription` | Debugging breakpoints | `addr`, `type`, `enabled` |

These structures are used to pass data between the core and the UI components, providing a clean interface for displaying information.

Sources: [src/core/CutterDescriptions.h:1-370]()

## Summary

Cutter's UI components form a comprehensive and flexible interface for reverse engineering tasks through:

1. A hierarchical widget system built on Qt's docking framework
2. Specialized memory views for disassembly, hexdump, graphs, and decompiled code
3. Context-sensitive menus with rich functionality
4. Efficient refresh mechanisms that optimize performance
5. Coordinated navigation and synchronization between views

This architecture allows users to customize their workspace while providing a coherent and responsive interface for analyzing binary files.

---

