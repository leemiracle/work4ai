<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 5 User Interface System · fetched 2026-11-16 -->

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/more.png](docs/img/more.png)
- [ui/action.h](ui/action.h)
- [ui/commands.h](ui/commands.h)
- [ui/disassemblyview.h](ui/disassemblyview.h)
- [ui/flowgraphwidget.h](ui/flowgraphwidget.h)
- [ui/globalarea.h](ui/globalarea.h)
- [ui/linearview.h](ui/linearview.h)
- [ui/qfileaccessor.h](ui/qfileaccessor.h)
- [ui/searchresult.h](ui/searchresult.h)
- [ui/sidebar.h](ui/sidebar.h)
- [ui/sidebarcontainer.h](ui/sidebarcontainer.h)
- [ui/sidebaricons.h](ui/sidebaricons.h)
- [ui/sidebarwidget.h](ui/sidebarwidget.h)
- [ui/stackview.h](ui/stackview.h)
- [ui/tabwidget.h](ui/tabwidget.h)
- [ui/theme.h](ui/theme.h)
- [ui/tokenizedtextview.h](ui/tokenizedtextview.h)
- [ui/uitypes.h](ui/uitypes.h)
- [ui/util.h](ui/util.h)
- [ui/variablelist.h](ui/variablelist.h)
- [ui/viewframe.h](ui/viewframe.h)

</details>



The User Interface System provides the Qt-based graphical framework for Binary Ninja, including views for displaying binary data, action handling for commands, layout management for flexible workspaces, and rendering infrastructure for consistent visual presentation. This system is implemented entirely in C++ using Qt 6 and provides extension points for plugins to add custom views, sidebars, and UI actions.

For information about:
- The core analysis engine that powers these views, see [Core Analysis Engine](#2)
- Plugin development for extending the UI, see [Plugin and Extension System](#6)
- Python and C++ API details for UI development, see [Language API Reference](#7)

## Architecture Overview

The UI system is organized into several major subsystems that work together to provide the Binary Ninja user experience. At the foundation is Qt 6, which provides windowing, event handling, and widget primitives. On top of this, Binary Ninja implements a view system, action handling framework, layout management, and rendering infrastructure.

### Core UI Components and Relationships

```mermaid
graph TB
    subgraph "Window Layer"
        MainWindow["MainWindow<br/>QMainWindow"]
        UIContext["UIContext<br/>Context Management"]
    end
    
    subgraph "View Management"
        ViewFrame["ViewFrame<br/>QWidget"]
        ViewType["ViewType<br/>Factory Pattern"]
        View["View<br/>Base Interface"]
    end
    
    subgraph "Concrete Views"
        LinearView["LinearView<br/>QAbstractScrollArea"]
        FlowGraphWidget["FlowGraphWidget<br/>QAbstractScrollArea"]
        HexEditor["HexEditor<br/>QAbstractScrollArea"]
        DisassemblyView["DisassemblyView<br/>extends FlowGraphWidget"]
        TokenizedTextView["TokenizedTextView<br/>QAbstractScrollArea"]
    end
    
    subgraph "Layout System"
        Pane["Pane<br/>QWidget"]
        ViewPane["ViewPane<br/>extends Pane"]
        SplitPaneContainer["SplitPaneContainer<br/>QWidget"]
        Splitter["Splitter<br/>Custom Layout"]
    end
    
    subgraph "Action System"
        UIAction["UIAction<br/>Command Definition"]
        UIActionHandler["UIActionHandler<br/>Command Dispatcher"]
        Menu["Menu<br/>Menu Builder"]
        MenuInstance["MenuInstance<br/>QMenu Wrapper"]
    end
    
    subgraph "Rendering"
        RenderContext["RenderContext<br/>Font & Theme"]
        BinaryDataNotification["BinaryDataNotification<br/>Update Events"]
    end
    
    MainWindow --> UIContext
    UIContext --> ViewFrame
    ViewFrame --> View
    ViewFrame --> UIActionHandler
    
    ViewType --> LinearView
    ViewType --> FlowGraphWidget
    ViewType --> HexEditor
    
    LinearView -.implements.-> View
    FlowGraphWidget -.implements.-> View
    HexEditor -.implements.-> View
    DisassemblyView --> FlowGraphWidget
    TokenizedTextView -.implements.-> View
    
    ViewPane --> ViewFrame
    Pane --> SplitPaneContainer
    SplitPaneContainer --> Splitter
    
    UIActionHandler --> UIAction
    UIActionHandler --> Menu
    Menu --> MenuInstance
    
    View --> RenderContext
    View -.implements.-> BinaryDataNotification
    
    style View fill:#f9f9f9
    style ViewFrame fill:#f9f9f9
    style UIActionHandler fill:#f9f9f9
```

**Key Components:**

- **ViewFrame**: Container that manages view instances, history navigation, and coordinates with sidebars. [ui/viewframe.h:361-538]()
- **View**: Abstract interface that all view types implement, providing navigation and data access APIs. [ui/viewframe.h:119-261]()
- **ViewType**: Factory pattern for creating view instances based on priority scores. [ui/viewframe.h:608-617]()
- **Pane**: Widget container that wraps views and provides split/close functionality. [ui/pane.h:30-83]()
- **UIActionHandler**: Dispatches commands to views and manages keyboard shortcuts. [ui/action.h:211-305]()
- **RenderContext**: Manages fonts, colors, and drawing primitives for consistent rendering. [ui/render.h:1-200]()

**Sources:** [ui/viewframe.h:361-538](), [ui/linearview.h:159-262](), [ui/flowgraphwidget.h:71-413](), [ui/action.h:211-305](), [ui/pane.h:30-83]()

## View Framework

The view framework provides the foundation for all visual components in Binary Ninja. Views are registered through a factory pattern, instantiated on demand, and managed by `ViewFrame` containers.

For details, see [View Framework](#5.1).

### View Base Class and Interface

The `View` class ([ui/viewframe.h:119-261]()) defines the core interface that all views must implement:

**Essential Methods:**
- `getData()`: Returns the `BinaryViewRef` being displayed. [ui/viewframe.h:168]()
- `getCurrentOffset()`: Returns the current address or offset. [ui/viewframe.h:169]()
- `getSelectionOffsets()`: Returns the selected address range. [ui/viewframe.h:170]()
- `setSelectionOffsets()`: Sets the selected address range. [ui/viewframe.h:172]()
- `navigate(uint64_t offset)`: Navigates to a specific address. [ui/viewframe.h:173]()
- `getHistoryEntry()`: Serializes current view state for history. [ui/viewframe.h:203]()
- `navigateToHistoryEntry()`: Restores view state from history. [ui/viewframe.h:204]()

**Optional Capabilities:**
- `canAssemble()` / `canCompile()`: Indicates support for assembly/compilation. [ui/viewframe.h:145-146]()
- `canCut()` / `canCopy()` / `canPaste()`: Clipboard operation support. [ui/viewframe.h:194-199]()
- `getCurrentFunction()`: Returns function at current location. [ui/viewframe.h:215]()
- `getILViewType()`: Returns current IL representation being displayed. [ui/viewframe.h:225]()

### ViewFrame Management

```mermaid
graph LR
    FileContext["FileContext<br/>File Metadata"] --> ViewFrame
    ViewFrame["ViewFrame<br/>Tab Container"] --> ViewCache["m_viewCache<br/>Map<QString, QWidget*>"]
    ViewFrame --> History["Navigation History<br/>m_back/m_forward"]
    ViewFrame --> CurrentView["m_view<br/>QWidget*"]
    
    CurrentView --> ViewWidget["Concrete View<br/>LinearView/FlowGraph/etc"]
    ViewWidget -.implements.-> ViewInterface["View Interface"]
    
    ViewFrame --> Sidebar["Sidebar<br/>Cross-refs, Symbols"]
    ViewFrame --> ActionHandler["UIActionHandler<br/>Commands"]
    
    History --> HistoryEntry["HistoryEntry<br/>Serializable State"]
    
    ViewCache --> CachedViews["Cached View Instances<br/>for Fast Switching"]
```

**ViewFrame Responsibilities:**
- **View Caching**: Maintains instances of different view types for the same binary to enable fast switching. [ui/viewframe.h:376]()
- **History Management**: Tracks navigation history with back/forward stacks. [ui/viewframe.h:377]()
- **View Type Selection**: Chooses appropriate view based on user preference and priority scores. [ui/viewframe.h:378-379]()
- **Sidebar Coordination**: Manages sidebar widget visibility and updates. [ui/viewframe.h:433]()
- **Action Context**: Provides context for command execution. [ui/viewframe.h:507]()

**Sources:** [ui/viewframe.h:119-538](), [ui/linearview.h:608-617](), [ui/hexeditor.h:263-274]()

## View Components

Binary Ninja includes several built-in view types that display binary data in different formats. Each view specializes in a particular representation and interaction model.

For details, see [View Components](#5.2).

### LinearView - Disassembly View

`LinearView` ([ui/linearview.h:159-602]()) provides a linear, scrollable disassembly view that displays the binary in address order.

**Key Features:**
- **Linear Display**: Uses `LinearViewCursor` to traverse the binary sequentially. [ui/linearview.h:241]()
- **Multiple IL Levels**: Supports switching between disassembly, LLIL, MLIL, and HLIL. [ui/linearview.h:232-233]()
- **Sticky Header**: Shows function header at top when scrolling. [ui/linearview.h:125-152]()

### FlowGraphWidget - Graph View

`FlowGraphWidget` ([ui/flowgraphwidget.h:71-413]()) displays functions as control flow graphs with interactive nodes and edges.

**Key Features:**
- **Graph Layout**: Uses `FlowGraphLayoutRequest` for automatic layout. [ui/flowgraphwidget.h:98-100]()
- **Node Selection**: Interactive node and edge selection. [ui/flowgraphwidget.h:124-127]()
- **Block Highlighting**: Visual highlighting of related blocks. [ui/flowgraphwidget.h:131-132]()

### HexEditor - Raw Data View

`HexEditor` ([ui/hexeditor.h:24-274]()) provides direct access to the raw bytes of the binary with hex and ASCII display.

**Key Features:**
- **Dual Display**: Shows hex bytes and ASCII/Unicode representation. [ui/hexeditor.h:110-115]()
- **Direct Editing**: Allows typing hex digits or ASCII characters. [ui/hexeditor.h:152-153]()

**Sources:** [ui/linearview.h:159-602](), [ui/flowgraphwidget.h:71-413](), [ui/hexeditor.h:24-274](), [ui/disassemblyview.h:49-271]()

## Sidebar Widgets

The sidebar system provides secondary views that complement the primary data display, such as symbol lists, cross-references, and the feature map.

For details, see [Sidebar Widgets](#5.3).

**Key Sidebar Components:**
- **VariableList**: Displays local and data variables for the current function. [ui/variablelist.h:182-240]()
- **StackView**: Visualizes the stack frame and local variables. [ui/stackview.h:185-255]()
- **SidebarWidget**: Base class for all sidebar components. [ui/sidebarwidget.h:1-100]()

**Sources:** [ui/variablelist.h:182-240](), [ui/stackview.h:185-255](), [ui/sidebar.h:1-100]()

## Action and Menu System

The action system provides a flexible framework for defining commands, binding them to keyboard shortcuts, and organizing them into menus.

For details, see [Action and Menu System](#5.4).

### UIAction and Registration

```mermaid
graph TB
    subgraph "Action Registration"
        RegisterAction["UIAction::registerAction()<br/>name + default keybinding"]
        ActionRegistry["Global Action Registry<br/>name -> keybinding mapping"]
    end
    
    subgraph "Action Binding"
        UIActionHandler1["UIActionHandler<br/>View/Widget Scope"]
        BindAction["bindAction(name, UIAction)<br/>Associate handler"]
    end
    
    subgraph "Action Execution"
        UserInput["Keyboard/Menu Input"]
        ExecuteAction["executeAction(name, context)"]
        IsValid["isValid() check"]
        Activate["activate() callback"]
    end
    
    RegisterAction --> ActionRegistry
    BindAction --> UIActionHandler1
    UserInput --> ExecuteAction
    ExecuteAction --> UIActionHandler1
    ExecuteAction --> IsValid
    IsValid -->|valid| Activate
```

**Action Definition** ([ui/action.h:82-127]()):
- **UIAction**: Struct containing `activate` and `isValid` callbacks. [ui/action.h:82-96]()
- **UIActionContext**: Context object passed to actions containing current view, address, and function. [ui/action.h:58-77]()

**Sources:** [ui/action.h:58-391](), [ui/commands.h:14-117]()

## User Interaction and Forms

The UI system includes specialized handlers for user interaction, including dialogs for renaming symbols, defining types, and editing instructions.

For details, see [User Interaction and Forms](#5.5).

**Common Interactions:**
- **Renaming**: `inputNameForAddress` and `inputNameForLocalVariable`. [ui/commands.h:18-20]()
- **Type Definition**: `askForNewType` and `inputNewType`. [ui/commands.h:25-28]()
- **Instruction Editing**: `InstructionEdit` widget for assembly modification. [ui/instructionedit.h:1-100]()

**Sources:** [ui/commands.h:14-117](), [ui/commentdialog.h:1-50]()

## FlowGraph Rendering

Binary Ninja uses a custom asynchronous layout and rendering engine for flow graphs, supporting multiple architectures and IL levels.

For details, see [FlowGraph Rendering](#5.6).

**Core Rendering Classes:**
- **FlowGraphLayoutRequest**: Handles asynchronous calculation of node positions. [ui/flowgraphwidget.h:99-100]()
- **GraphLayoutCompleteEvent**: Signal sent when layout finishes. [ui/flowgraphwidget.h:24-31]()
- **RenderContext**: Used for drawing tokens and nodes. [ui/render.h:1-200]()

**Sources:** [ui/flowgraphwidget.h:24-413](), [ui/render.h:1-200]()

## Pane and Layout Management

The pane system enables flexible workspace layouts with splits, tabs, and independent view instances.

For details, see [Pane and Layout Management](#5.7).

### Pane Hierarchy

```mermaid
graph TB
    subgraph "Pane Container Structure"
        SplitPaneWidget["SplitPaneWidget<br/>Top-level container"]
        SplitPaneContainer["SplitPaneContainer<br/>Recursive split container"]
        Pane1["Pane<br/>Widget wrapper"]
        ViewPane1["ViewPane<br/>ViewFrame wrapper"]
        Splitter["Splitter<br/>Draggable divider"]
    end
    
    SplitPaneWidget --> SplitPaneContainer
    SplitPaneContainer --> Splitter
    SplitPaneContainer --> Pane1
    Pane1 -.implements.-> ViewPane1
```

**Key Layout Classes:**
- **SplitPaneContainer**: Manages recursive splits. [ui/pane.h:323-403]()
- **Splitter**: Custom widget for draggable dividers. [ui/splitter.h:57-143]()
- **ViewPane**: Integrates `ViewFrame` into the split system. [ui/pane.h:195-223]()

**Sources:** [ui/pane.h:30-403](), [ui/splitter.h:57-143](), [ui/theme.h:1-86]()

---

