<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 4 GUI Layer · fetched 2026-11-16 -->

# GUI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/cross/tests/accessibility/README.md](src/cross/tests/accessibility/README.md)
- [src/cross/tests/accessibility/minidump_accessibility.py](src/cross/tests/accessibility/minidump_accessibility.py)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp](src/gui/Src/Accessible/AccessibleAbstractTableView.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.h](src/gui/Src/Accessible/AccessibleAbstractTableView.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h)
- [src/gui/Src/Accessible/AccessibleRegistersView.cpp](src/gui/Src/Accessible/AccessibleRegistersView.cpp)
- [src/gui/Src/Accessible/AccessibleStdTable.cpp](src/gui/Src/Accessible/AccessibleStdTable.cpp)
- [src/gui/Src/Accessible/AccessibleStdTable.h](src/gui/Src/Accessible/AccessibleStdTable.h)
- [src/gui/Src/BasicView/AbstractTableView.cpp](src/gui/Src/BasicView/AbstractTableView.cpp)
- [src/gui/Src/BasicView/AbstractTableView.h](src/gui/Src/BasicView/AbstractTableView.h)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/Src/Gui/TabBar.cpp](src/gui/Src/Gui/TabBar.cpp)
- [src/gui/Src/Gui/TabBar.h](src/gui/Src/Gui/TabBar.h)
- [src/gui/Src/Gui/TabWidget.cpp](src/gui/Src/Gui/TabWidget.cpp)
- [src/gui/Src/Gui/TabWidget.h](src/gui/Src/Gui/TabWidget.h)
- [src/gui/resource.qrc](src/gui/resource.qrc)

</details>



The x64dbg GUI is a multi-windowed interface built using the **Qt Framework**. It serves as the primary interaction layer for the user, communicating with the debugger engine through the [Bridge: Engine–GUI Communication Layer](#3). The GUI is designed to be highly customizable, supporting themes, flexible tab management, and various specialized views for low-level debugging.

## Core Architecture

The GUI follows a hub-and-spoke model where `MainWindow` acts as the central coordinator, bridging the gap between the C-based engine and the C++ Qt frontend.

### MainWindow: The Hub
The `MainWindow` class [src/gui/Src/Gui/MainWindow.h:43-44]() is the primary container for the application, defined via Qt Designer in `MainWindow.ui` [src/gui/Src/Gui/MainWindow.ui:4-22](). It manages the menu bar, status bar, command line, and the central tab widget. It is responsible for:
*   **Signal Routing**: Connecting `Bridge` signals to specific UI updates, such as `updateWindowTitleSlot`, `dbgStateChangedSlot`, and `addQWidgetTab` [src/gui/Src/Gui/MainWindow.cpp:90-110]().
*   **View Management**: Creating and switching between specialized views like CPU, Log, and Memory Map [src/gui/Src/Gui/MainWindow.h:158-181]().
*   **Menu API**: Providing an interface for the engine and plugins to dynamically add menus and actions via `initMenuApi` and signal connections [src/gui/Src/Gui/MainWindow.cpp:116-132]().

Sources: [src/gui/Src/Gui/MainWindow.h:43-44](), [src/gui/Src/Gui/MainWindow.ui:4-22](), [src/gui/Src/Gui/MainWindow.cpp:62-132]()

### Communication via Bridge
The GUI layer interacts with the engine through a specialized bridge mechanism defined in `Bridge` [src/gui/Src/Bridge/Bridge.h:24-26](). To maintain UI responsiveness, the GUI implements a throttling mechanism via `throttleUpdateSlot` that limits UI refreshes for heavy messages like disassembly or register updates [src/gui/Src/Bridge/Bridge.cpp:75-109](). The `MainWindow` connects to these signals during initialization [src/gui/Src/Gui/MainWindow.cpp:90-110]().

Sources: [src/gui/Src/Bridge/Bridge.h:24-26](), [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/gui/Src/Gui/MainWindow.cpp:90-110]()

### GUI Message Flow

Diagram: GUI Message Flow Architecture
```mermaid
graph TD
    subgraph "GUI_Code_Space_Qt"
        MainWindow["MainWindow (MainWindow.cpp)"]
        Bridge["Bridge Singleton (Bridge.h)"]
        MHTabWidget["MHTabWidget (TabWidget.cpp)"]
        CPUWidget["CPUWidget (CPUWidget.h)"]
    end

    subgraph "Bridge_C_API"
        BridgeInit["BridgeInit (bridgemain.cpp)"]
        GUIMSG["GUIMSG Enum (bridgemain.h)"]
    end

    BridgeInit --> Bridge
    GUIMSG --> Bridge
    Bridge -->|"updateWindowTitle"| MainWindow
    Bridge -->|"showCpu"| MainWindow
    MainWindow -->|"manages"| MHTabWidget
    MHTabWidget -->|"contains"| CPUWidget
    MainWindow -->|"dbgStateChangedSlot"| MainWindow
```
Sources: [src/gui/Src/Gui/MainWindow.cpp:90-110](), [src/gui/Src/Gui/MainWindow.h:43-181](), [src/gui/Src/Gui/TabWidget.cpp:11-26](), [src/bridge/bridgemain.cpp:167-172]()

---

## Tab and Window Management

x64dbg uses a custom tabbed interface to manage its numerous views, allowing for both docked and floating windows.
*   **MHTabWidget**: A specialized tab container [src/gui/Src/Gui/TabWidget.h]() that manages the layout of the main debugging views and handles tab history [src/gui/Src/Gui/TabWidget.cpp:11-26]().
*   **TabBar Logic**: The application supports drag-and-drop detaching via `MHTabBar` [src/gui/Src/Gui/TabBar.h]() and `DetachTab` logic which creates a `MHDetachedWindow` [src/gui/Src/Gui/TabWidget.cpp:104-145]().
*   **Dynamic Tabs**: Plugins and the engine can register their own tabs using the `addQWidgetTab` signal, which calls `MainWindow::addQWidgetTab` [src/gui/Src/Gui/MainWindow.cpp:97]().

Sources: [src/gui/Src/Gui/TabWidget.cpp:11-145](), [src/gui/Src/Gui/MainWindow.cpp:97]()

---

## Specialized Views and Base Classes

The GUI is composed of several high-level widgets, many of which inherit from a common table infrastructure.

### AbstractTableView
Most data-heavy views (Breakpoints, Symbols, Memory Map) inherit from `AbstractTableView` [src/gui/Src/BasicView/AbstractTableView.h:28-30](). This class provides:
*   **Custom Painting**: A `paintEvent` that handles row/column rendering manually via `QPainter` [src/gui/Src/BasicView/AbstractTableView.cpp:198-204]().
*   **Column Management**: Loading and saving column widths and order to the configuration [src/gui/Src/BasicView/AbstractTableView.cpp:137-168]().
*   **Accessibility**: Integrated support via `AccessibleAbstractTableView` [src/gui/Src/Accessible/AccessibleAbstractTableView.h]() [src/gui/Src/BasicView/AbstractTableView.cpp:2]().

Sources: [src/gui/Src/BasicView/AbstractTableView.h:28-30](), [src/gui/Src/BasicView/AbstractTableView.cpp:2-204]()

### View Directory and Major Sub-Topics

| View / Topic | Class / Module | Description | Child Page Link |
| :--- | :--- | :--- | :--- |
| **CPU View** | `CPUWidget` | Container for Disassembly, Dump, Stack, InfoBox, and SideBar. | [CPU View: Disassembly, Dump, and Stack](#4.1) |
| **Registers View** | `RegistersView` | Custom-painted widget for GPR, FPU, SIMD/AVX state. | [Registers View and CPU State](#4.2) |
| **Graph View** | `DisassemblerGraphView` | Control flow graph visualization with basic blocks and edges. | [Graph View: Control Flow Visualization](#4.3) |
| **Memory & Symbols** | `MemoryMapView`, `SymbolView` | Process memory map, protections, modules, and symbol tables. | [Memory Map and Symbol Views](#4.4) |
| **Trace View** | `TraceBrowser` | Execution recording browser and trace file parser. | [Trace View and Execution Recording](#4.5) |
| **Breakpoints & Watch** | `BreakpointsView`, `WatchView` | Breakpoint management, call stack, threads, and handles. | [Breakpoints, Watch, and Reference Views](#4.6) |
| **Log & Script** | `LogView`, `ScriptView` | Logging output, script execution, command line, and utilities. | [Log, Script, and Utility Views](#4.7) |
| **Configuration** | `Configuration`, Themes | Settings dialogs, appearance, and `style.ini`/`style.css` engine. | [Configuration, Appearance, and Themes](#4.8) |

Sources: [src/gui/Src/Gui/MainWindow.h:158-181]()

---

## Theming and Appearance

The appearance of x64dbg is controlled by a combination of a global configuration and CSS-based skinning.
*   **Configuration**: The `Configuration` system stores colors, fonts, and boolean settings used by widgets during UI updates [src/gui/Src/BasicView/AbstractTableView.cpp:79-96]().
*   **Theme Engine**: `MainWindow::loadSelectedTheme` [src/gui/Src/Gui/MainWindow.h:59]() handles loading CSS and updating the window palette.
*   **Resource Management**: Icons and default styles are managed via `resource.qrc` [src/gui/resource.qrc:1-165]().

For details, see [Configuration, Appearance, and Themes](#4.8).

Sources: [src/gui/Src/BasicView/AbstractTableView.cpp:79-96](), [src/gui/Src/Gui/MainWindow.h:59](), [src/gui/resource.qrc:1-165]()

---

## Accessibility and Screen Reader Support

x64dbg provides extensive accessibility support for screen readers, implementing custom `QAccessibleInterface` wrappers for complex widgets:
*   **AccessibleRegistersView**: Provides text descriptions for register values and labels [src/gui/Src/Accessible/AccessibleRegistersView.cpp:27-56]() [src/gui/Src/Gui/MainWindow.h:43-44]().
*   **AccessibleAbstractTableView**: Maps logical table coordinates to accessible objects for screen readers [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16]().
*   **Command Line**: The `CommandLineEdit` [src/gui/Src/Gui/MainWindow.h:160]() provides an interface for executing engine commands with history support.
*   **Status Bar**: Contains `DebugStatusLabel` and `LogStatusLabel` to show the current debugger state [src/gui/Src/Gui/MainWindow.h:180-181]().

Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16](), [src/gui/Src/Accessible/AccessibleRegistersView.cpp:27-56](), [src/gui/Src/Gui/MainWindow.h:43-181]()

### Accessibility Mapping

Diagram: Accessibility Architecture Mapping
```mermaid
graph LR
    subgraph "Qt_Accessibility_Framework"
        QAccessibleWidget["QAccessibleWidget"]
    end
    
    subgraph "x64dbg_Implementations"
        AccessibleAbstractTableView["AccessibleAbstractTableView (AccessibleAbstractTableView.cpp)"]
        AccessibleRegistersView["AccessibleRegistersView (AccessibleRegistersView.cpp)"]
    end
    
    subgraph "UI_Widgets"
        AbstractTableView["AbstractTableView (AbstractTableView.h)"]
        RegistersView["RegistersView (RegistersView.h)"]
    end

    QAccessibleWidget --> AccessibleAbstractTableView
    QAccessibleWidget --> AccessibleRegistersView
    AccessibleAbstractTableView -->|"wraps"| AbstractTableView
    AccessibleRegistersView -->|"wraps"| RegistersView
```
Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16](), [src/gui/Src/BasicView/AbstractTableView.h:28-30](), [src/gui/Src/Accessible/AccessibleRegistersView.cpp:191-197]()

---

