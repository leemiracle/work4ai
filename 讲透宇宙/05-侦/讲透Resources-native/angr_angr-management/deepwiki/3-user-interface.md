<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr-management · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/logic/disassembly/info_dock.py](angrmanagement/logic/disassembly/info_dock.py)
- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/views/disassembly_view.py](angrmanagement/ui/views/disassembly_view.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qblock.py](angrmanagement/ui/widgets/qblock.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)
- [angrmanagement/ui/widgets/qdisasm_base_control.py](angrmanagement/ui/widgets/qdisasm_base_control.py)
- [angrmanagement/ui/widgets/qdisasm_graph.py](angrmanagement/ui/widgets/qdisasm_graph.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/widgets/qgraph.py](angrmanagement/ui/widgets/qgraph.py)
- [angrmanagement/ui/widgets/qgraph_object.py](angrmanagement/ui/widgets/qgraph_object.py)
- [angrmanagement/ui/widgets/qinstruction.py](angrmanagement/ui/widgets/qinstruction.py)
- [angrmanagement/ui/widgets/qlinear_viewer.py](angrmanagement/ui/widgets/qlinear_viewer.py)
- [angrmanagement/ui/widgets/qoperand.py](angrmanagement/ui/widgets/qoperand.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)

</details>



This page provides a comprehensive overview of the angr-management user interface system, its architecture, and key components. It covers the main UI elements, their organization, and interaction patterns. For information about specific UI-related features such as plugins, see [Plugin System](#2.5), and for theming details, see [Styling and Theming](#3.9).

## UI Architecture Overview

The angr-management UI is built using PySide6 (Qt for Python) and follows a modular, extensible design that separates the UI components from the underlying analysis engine. The UI architecture is organized around several key concepts:

```mermaid
flowchart TD
    subgraph "UI Layer"
        MainWindow["MainWindow<br>Main application window"]
        Workspace["Workspace<br>Manages views & state"]
        ViewManager["ViewManager<br>Manages UI views"]
        Views["Views<br>Specialized UI panels"]
        Widgets["Widgets<br>UI components"]

        MainWindow --> Workspace
        Workspace --> ViewManager
        ViewManager --> Views
        Views --> Widgets
    end

    subgraph "Data Layer"
        Instance["Instance<br>Data container"]
        Project["angr.Project<br>Analysis project"]
        KB["KnowledgeBase<br>Analysis results"]
    end

    Workspace --> Instance
    Instance --> Project
    Project --> KB

    subgraph "Integration Layer"
        Plugins["Plugins<br>UI extensions"]
        Commands["Commands<br>User actions"]
        Jobs["Jobs<br>Background tasks"]
    end

    MainWindow --> Commands
    Workspace --> Jobs
    Workspace --> Plugins
```

The UI system is organized into three main layers:
1. **UI Layer**: Visual components for user interaction
2. **Data Layer**: Storage and management of analysis data
3. **Integration Layer**: Connects UI to analysis capabilities and extensions

Sources: [angrmanagement/ui/main_window.py:137-969](angrmanagement/ui/main_window.py:137-969), [angrmanagement/ui/workspace.py:91-145](angrmanagement/ui/workspace.py:91-145)

## Main UI Components

### Main Window

The `MainWindow` class serves as the primary container for the entire application. It creates and maintains the menu system, toolbars, workspace, and provides methods for user actions like opening files, saving databases, and triggering analyses.

```mermaid
classDiagram
    class MainWindow {
        +Workspace workspace
        +QDockManager dock_manager
        +ToolbarManager toolbar_manager
        +load_file(file_path)
        +run_analysis()
        +open_file_button()
        +show_command_palette()
        +show_goto_palette()
    }
    
    MainWindow --> Workspace: contains
    MainWindow --> FileMenu: has
    MainWindow --> AnalyzeMenu: has
    MainWindow --> ViewMenu: has
    MainWindow --> HelpMenu: has
    MainWindow --> PluginMenu: has
    
    class FileMenu {
        +load_file()
        +save_database()
    }
    
    class ViewMenu {
        +show_disassembly()
        +show_functions()
    }
```

The main window handles:
- File operations (open, save)
- Menu and toolbar management
- Command registration and execution
- Global event propagation
- Dock widget organization

Sources: [angrmanagement/ui/main_window.py:137-200](angrmanagement/ui/main_window.py:137-200), [angrmanagement/ui/main_window.py:495-543](angrmanagement/ui/main_window.py:495-543)

### Workspace

The `Workspace` class is the central coordinator of the application. It manages:
- The `Instance` that holds all data and analysis results
- Views and their lifecycle
- Background jobs through the `JobManager`
- Plugin integration
- User navigation and history

The workspace is responsible for coordinating between views, so that when a function is selected in the Functions View, it can be displayed in the Disassembly View and Code View.

```mermaid
classDiagram
    class Workspace {
        +Instance main_instance
        +ViewManager view_manager
        +JobManager job_manager
        +PluginManager plugins
        +CommandManager command_manager
        +on_function_selected(func)
        +run_analysis()
        +decompile_function(func)
        +jump_to(addr)
        +add_view(view)
    }
    
    Workspace --> Instance: manages
    Workspace --> ViewManager: contains
    Workspace --> JobManager: contains
    Workspace --> PluginManager: contains
    
    class Instance {
        +Project project
        +KnowledgeBase kb
        +cfg
        +cfb
    }
    
    class ViewManager {
        +add_view(view)
        +remove_view(view)
        +first_view_in_category(category)
    }
    
    class JobManager {
        +add_job(job)
        +interrupt_current_job()
    }
```

Sources: [angrmanagement/ui/workspace.py:91-758](angrmanagement/ui/workspace.py:91-758)

### View Manager

The `ViewManager` organizes all views in the application, categorizes them, and handles their lifecycle. It allows for:
- Adding and removing views
- Finding views by category or type
- Showing, hiding, and focusing views
- Handling dock widgets through Qt Advanced Docking System

Sources: [angrmanagement/ui/workspace.py:53-77](angrmanagement/ui/workspace.py:53-77)

## View System

Views are specialized UI panels that provide different ways to interact with the binary being analyzed. Each view is a Qt widget that extends a base view class and specializes in displaying a particular type of information.

```mermaid
classDiagram
    class BaseView {
        +String category
        +Workspace workspace
        +Instance instance
        +reload()
        +refresh()
    }
    
    class FunctionView {
        +Function function
    }
    
    class DisassemblyView {
        +QDisassemblyGraph _flow_graph
        +QLinearDisassembly _linear_viewer
        +InfoDock infodock
        +toggle_disasm_view()
        +jump_to(addr)
    }
    
    class CodeView {
        +QCCodeEdit _textedit
        +QCodeDocument _doc
        +QDecompilationOptions _options
        +decompile()
        +jump_to(addr)
    }
    
    class FunctionsView {
        +QFunctionTable _function_table
    }
    
    BaseView <|-- FunctionView
    FunctionView <|-- DisassemblyView
    FunctionView <|-- CodeView
    BaseView <|-- FunctionsView
```

### Disassembly View

The `DisassemblyView` shows the assembly code of the binary in either a graph or linear representation. It allows users to:
- Navigate the control flow graph
- Inspect instructions and operands
- Add comments and rename labels
- Toggle between graph and linear views
- Change the level of disassembly (machine code, lifter IR, or AIL)

```mermaid
flowchart TD
    DisassemblyView["DisassemblyView"] --> FlowGraph["QDisassemblyGraph<br>Graph representation"]
    DisassemblyView --> LinearViewer["QLinearDisassembly<br>Linear representation"]
    DisassemblyView --> InfoDock["InfoDock<br>Selection state"]
    
    FlowGraph --> QBlock["QBlock<br>Basic block"]
    QBlock --> QInstruction["QInstruction<br>Assembly instruction"]
    QInstruction --> QOperand["QOperand<br>Instruction operand"]
    
    LinearViewer --> QLinearBlock["QLinearBlock<br>Linear basic block"]
    QLinearBlock --> QInstruction2["QInstruction<br>Assembly instruction"]
```

The Disassembly View integrates with the rest of the system by:
- Subscribing to function selection events from the Functions View
- Exposing selected instructions to other views
- Allowing navigation to referenced addresses
- Supporting context menu actions defined by plugins

Sources: [angrmanagement/ui/views/disassembly_view.py:60-280](angrmanagement/ui/views/disassembly_view.py:60-280), [angrmanagement/ui/widgets/qdisasm_graph.py:61-141](angrmanagement/ui/widgets/qdisasm_graph.py:61-141)

### Code View (Decompiler)

The `CodeView` displays decompiled C-like code generated from the binary. It offers:
- Syntax highlighting
- Navigation to source code locations
- Variable renaming and retyping
- Cross-references
- Adjustable decompilation options

The Code View uses several specialized components:
- `QCCodeEdit`: A custom code editor for the decompiled code
- `QCodeDocument`: A document class that maps positions to AST nodes
- `QDecompilationOptions`: UI for configuring decompilation parameters

Sources: [angrmanagement/ui/views/code_view.py:52-472](angrmanagement/ui/views/code_view.py:52-472), [angrmanagement/ui/widgets/qccode_edit.py:54-182](angrmanagement/ui/widgets/qccode_edit.py:54-182)

### Functions View

The `FunctionsView` displays a list of all functions in the binary. It includes:
- Sortable columns (name, address, size, etc.)
- Filtering capabilities
- Function selection that propagates to other views
- Visual indicators for special function types (syscalls, PLT stubs, etc.)

The main component of this view is the `QFunctionTable` widget, which displays function information in a tabular format and handles user interactions.

Sources: [angrmanagement/ui/views/functions_view.py:16-86](angrmanagement/ui/views/functions_view.py:16-86), [angrmanagement/ui/widgets/qfunction_table.py:39-304](angrmanagement/ui/widgets/qfunction_table.py:39-304)

### Other Views

The angr-management UI includes several other specialized views:
- `SymexecView`: For symbolic execution and state inspection
- `HexView`: For examining raw binary data
- `StringsView`: For viewing and navigating string data
- `ConsoleView`: An interactive Python console
- `LogView`: Displays log messages
- `ProximityView`: Shows function relationships

Views can be added, removed, and rearranged through the Qt Advanced Docking System, which provides a flexible layout.

Sources: [angrmanagement/ui/workspace.py:118-132](angrmanagement/ui/workspace.py:118-132)

## UI Widgets

The UI is built using a variety of custom widgets that render specific types of data and handle user interactions.

### Disassembly Graph

The `QDisassemblyGraph` widget renders assembly code as a control flow graph. It features:
- Interactive graph nodes representing basic blocks
- Edges showing control flow
- Zooming and panning capabilities
- Minimap for navigation
- Highlighted selection
- Multiple disassembly levels (machine code, lifter IR, AIL)

```mermaid
flowchart TD
    QDisassemblyGraph["QDisassemblyGraph"] --> Scene["QGraphicsScene<br>Scene graph"]
    QDisassemblyGraph --> QMiniMapView["QMiniMapView<br>Navigation overview"]
    
    Scene --> QBlock1["QBlock<br>Basic block"]
    Scene --> QBlock2["QBlock<br>Basic block"]
    Scene --> QDisasmGraphArrow["QDisasmGraphArrow<br>Control flow edge"]
    
    QBlock1 --> QInstruction1["QInstruction<br>Assembly instruction"]
    QBlock1 --> QInstruction2["QInstruction<br>Assembly instruction"]
    QInstruction1 --> QOperand1["QOperand<br>Instruction operand"]
    QInstruction1 --> QOperand2["QOperand<br>Instruction operand"]
```

The graph is created by processing the control flow graph (CFG) generated by angr's analysis, and rendering each basic block as a `QBlock` widget containing `QInstruction` widgets.

Sources: [angrmanagement/ui/widgets/qdisasm_graph.py:61-371](angrmanagement/ui/widgets/qdisasm_graph.py:61-371)

### Code Editor

The `QCCodeEdit` widget is a specialized text editor for displaying decompiled code. It provides:
- Syntax highlighting
- Navigation to corresponding assembly
- Selection and highlighting of related code elements
- Context menu for code operations
- Renaming and retyping of variables and functions

```mermaid
flowchart TD
    QCCodeEdit["QCCodeEdit<br>Code editor widget"] --> QCodeDocument["QCodeDocument<br>Document model"]
    QCCodeEdit --> QCCodeHighlighter["QCCodeHighlighter<br>Syntax highlighting"]
    
    QCodeDocument --> PosToNodeMap["Position to AST node mapping"]
    QCodeDocument --> NodeToPosMap["AST node to position mapping"]
    
    QCCodeEdit --> ContextMenu["Context menu<br>Code operations"]
    ContextMenu --> Rename["Rename node"]
    ContextMenu --> Retype["Retype node"]
    ContextMenu --> XRef["Show cross-references"]
```

The code editor works closely with the `QCodeDocument` which maps text positions to AST nodes, enabling rich interactions with the decompiled code.

Sources: [angrmanagement/ui/widgets/qccode_edit.py:54-456](angrmanagement/ui/widgets/qccode_edit.py:54-456), [angrmanagement/ui/documents/qcodedocument.py:24-107](angrmanagement/ui/documents/qcodedocument.py:24-107)

### Function Table

The `QFunctionTable` widget displays function information in a tabular format. It includes:
- Sortable columns
- Filtering capabilities
- Selection handling
- Visual indications for function types
- Plugin integration for function operations

```mermaid
flowchart TD
    QFunctionTable["QFunctionTable<br>Main container"] --> QFunctionTableView["QFunctionTableView<br>Table view"]
    QFunctionTable --> QFunctionTableFilterBox["QFunctionTableFilterBox<br>Filter input"]
    QFunctionTable --> ToolbarManager["QToolbarManager<br>Toolbar actions"]
    
    QFunctionTableView --> QFunctionTableModel["QFunctionTableModel<br>Data model"]
    QFunctionTableView --> FunctionContextMenu["FunctionContextMenu<br>Context menu"]
    
    QFunctionTableModel --> Functions["Function objects"]
```

The function table uses a model-view architecture, where `QFunctionTableModel` provides data to `QFunctionTableView`, and interactions are handled through the view.

Sources: [angrmanagement/ui/widgets/qfunction_table.py:39-506](angrmanagement/ui/widgets/qfunction_table.py:39-506)

## Interaction Patterns

### Selection and Highlighting

The UI implements several selection mechanisms:
- Instruction selection in the Disassembly View
- Operand selection for cross-referencing
- Node selection in the Code View
- Function selection in the Functions View

Selection state is managed by the `InfoDock` class, which tracks:
- Selected instructions
- Selected operands
- Selected variables and labels
- Smart highlighting mode

When an element is selected, related elements are highlighted across views, providing visual cues about relationships between different parts of the code.

Sources: [angrmanagement/logic/disassembly/info_dock.py:33-232](angrmanagement/logic/disassembly/info_dock.py:33-232)

### Navigation

Navigation in angr-management follows several patterns:
- Direct address input through the "Jump To" dialog
- Clicking on cross-references, function calls, or constants
- Function selection in the Functions View
- Back/forward navigation using history
- Command palette for quick actions
- Keyboard shortcuts for common operations

```mermaid
flowchart TD
    Navigation["Navigation Methods"] 
    
    Navigation --> Direct["Direct Jump<br>(Jump To dialog)"]
    Navigation --> Clicking["Clicking references<br>(operands, calls)"]
    Navigation --> Selection["Function selection<br>(Functions View)"]
    Navigation --> History["History navigation<br>(back/forward)"]
    Navigation --> CommandPalette["Command palette<br>(Ctrl+Shift+P)"]
    Navigation --> Shortcuts["Keyboard shortcuts<br>(Tab, Alt+arrows)"]
    
    Direct --> JumpHistory["JumpHistory<br>Tracks locations"]
    Clicking --> JumpHistory
    History --> JumpHistory
```

The `JumpHistory` class maintains a navigation history for each view, allowing users to move backward and forward through previously visited locations.

Sources: [angrmanagement/ui/main_window.py:836-850](angrmanagement/ui/main_window.py:836-850), [angrmanagement/logic/disassembly/jump_history.py](angrmanagement/logic/disassembly/jump_history.py)

### Context Menus

Context menus provide contextual actions based on what element is right-clicked:
- Instruction context menu for assembly instructions
- Operand context menu for instruction operands
- Function context menu for functions in the function table
- Node context menu for nodes in the decompiled code

Context menus are extensible through the plugin system, allowing plugins to add custom actions.

Sources: [angrmanagement/ui/views/disassembly_view.py:358-437](angrmanagement/ui/views/disassembly_view.py:358-437), [angrmanagement/ui/widgets/qccode_edit.py:132-176](angrmanagement/ui/widgets/qccode_edit.py:132-176)

### Dialogs

The UI includes various dialogs for specific operations:
- `JumpTo`: Jump to an address or function
- `RenameLabel`: Rename a label
- `SetComment`: Add a comment to an instruction
- `RenameNode`: Rename a variable or function
- `RetypeNode`: Change the type of a variable or function
- `XRefDialog`: Show cross-references

These dialogs follow a consistent pattern, typically inheriting from `QDialog` and implementing specific functionality for their purpose.

Sources: [angrmanagement/ui/dialogs/rename_node.py:49-222](angrmanagement/ui/dialogs/rename_node.py:49-222), [angrmanagement/ui/dialogs/retype_node.py:22-199](angrmanagement/ui/dialogs/retype_node.py:22-199)

## Plugin Integration

The UI system integrates with plugins through the `PluginManager`, which provides hooks for plugins to:
- Add custom views and widgets
- Extend context menus
- Add toolbar and menu items
- Customize rendering of UI elements
- Define custom commands

Plugins can register callbacks that are triggered during UI events, such as when a function is selected or an instruction is rendered.

```mermaid
flowchart TD
    PluginManager["PluginManager<br>Plugin coordinator"]
    
    PluginManager --> LoadedPlugins["Loaded plugins<br>Available plugins"]
    PluginManager --> ActivePlugins["Active plugins<br>Initialized instances"]
    
    PluginManager --> UIHooks["UI integration hooks"]
    
    UIHooks --> ContextMenus["Context menu entries<br>build_context_menu_*"]
    UIHooks --> Rendering["Custom rendering<br>color_*, draw_*"]
    UIHooks --> ToolbarActions["Toolbar actions<br>build_toolbar"]
    UIHooks --> ViewAddition["Custom views<br>build_view_*"]
```

The `BasePlugin` class defines methods that plugins can override to integrate with different parts of the UI system.

Sources: [angrmanagement/plugins/plugin_manager.py:31-457](angrmanagement/plugins/plugin_manager.py:31-457), [angrmanagement/plugins/base_plugin.py:27-169](angrmanagement/plugins/base_plugin.py:27-169), [angrmanagement/plugins/sample_plugin.py:17-32](angrmanagement/plugins/sample_plugin.py:17-32)

## UI Configuration and Theming

The UI appearance is controlled through the `Conf` object, which contains settings for:
- Font styles and sizes
- Color schemes
- Layout preferences
- Feature visibility options

The configuration system supports light and dark themes, and plugins can define their own configuration entries through the configuration system.

The UI widgets use the system palette, making them compatible with system themes and accessible to users with visual impairments.

Sources: [angrmanagement/ui/widgets/qdisasm_graph.py:83-84](angrmanagement/ui/widgets/qdisasm_graph.py:83-84), [angrmanagement/ui/widgets/qccode_edit.py:312-329](angrmanagement/ui/widgets/qccode_edit.py:312-329)

## Summary

The angr-management UI system is a modular, extensible framework built on PySide6/Qt that provides a rich interface for binary analysis using angr. Its key components include:

1. The `MainWindow` which serves as the primary container
2. The `Workspace` that coordinates views and data
3. Various specialized views for different aspects of binary analysis
4. Custom widgets for rendering and interacting with analysis data
5. Interaction patterns for selection, navigation, and modification
6. Plugin integration for extending the UI

These components work together to provide a comprehensive environment for analyzing binaries, with a focus on flexibility, extensibility, and usability.

---

