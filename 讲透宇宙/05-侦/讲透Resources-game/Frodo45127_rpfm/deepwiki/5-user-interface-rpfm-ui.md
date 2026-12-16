<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 5 User Interface (rpfm_ui) · fetched 2026-11-16 -->

# User Interface (rpfm_ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/English_en.ftl](locale/English_en.ftl)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)
- [rpfm_ui_common/src/icons/mod.rs](rpfm_ui_common/src/icons/mod.rs)
- [rpfm_ui_common/src/lib.rs](rpfm_ui_common/src/lib.rs)

</details>



The `rpfm_ui` crate provides a Qt6-based desktop frontend for the Rusted PackFile Manager. It utilizes a client-server architecture where the UI acts as a client to `rpfm_server`, communicating via an asynchronous IPC bridge. The interface is built using the `qt_widgets`, `qt_gui`, and `qt_core` Rust bindings, supplemented by custom C++ extensions for advanced table behaviors and performance-critical UI components.

## Architecture and Communication Bridge

RPFM UI follows a Signal/Slot architecture typical of Qt applications, but adapted for Rust's ownership model and asynchronous backend. The `AppUI` struct stores pointers to all static widgets and actions [rpfm_ui/src/app_ui/mod.rs:146-183](), while `AppUISlots` manages the logic triggered by user interactions [rpfm_ui/src/app_ui/slots.rs:97-180]().

Communication with the backend is handled by the `CentralCommand` system [rpfm_ui/src/communications/mod.rs:61-64](). Commands are sent via WebSockets to the server, and responses are processed through a `websocket_loop` that bridges the Tokio runtime with the Qt event loop [rpfm_ui/src/communications/mod.rs:64]().

### UI-Backend Entity Mapping
The following diagram illustrates how UI components map to the IPC communication layer and the underlying library entities.

```mermaid
graph TD
    subgraph "Natural Language: Frontend"
        MainWin["Main Window (QMainWindow)"]
        Tree["Pack Tree View"]
        TableEd["Table Editor"]
    end

    subgraph "Code Entity: rpfm_ui"
        AppUI["AppUI Struct"]
        CentralCmd["CENTRAL_COMMAND (CentralCommand)"]
        WSLoop["websocket_loop"]
    end

    subgraph "Code Entity: rpfm_ipc"
        IpcCmd["Command Enum"]
        IpcResp["Response Enum"]
    end

    MainWin --> AppUI
    AppUI --> CentralCmd
    CentralCmd -- "Send Message" --> IpcCmd
    IpcCmd -- "WebSocket" --> WSLoop
    WSLoop -- "Receive Message" --> IpcResp
    IpcResp --> AppUI
    Tree -- "TreeViewOperation" --> AppUI
    TableEd -- "Table References" --> CentralCmd
```
Sources: [rpfm_ui/src/app_ui/mod.rs:146-183](), [rpfm_ui/src/communications/mod.rs:28-64](), [rpfm_ui/src/app_ui/slots.rs:58-60]()

## Main Window and Application Lifecycle
The `AppUI` initializes the `QMainWindow`, sets up the complex menu hierarchy (PackFile, MyMod, View, Game Selected, Tools, About, Debug), and spawns the background Tokio runtime. It manages the global `UI_STATE` which tracks modification status and operational modes.
For details, see [Main Window and Application Lifecycle](#5.1).

## PackFile Contents Panel and Tree View
The `PackFileContentsUI` manages the primary navigation sidebar. It uses a `QTreeView` governed by the `PackTree` trait to display the virtual filesystem of open PackFiles. It handles folder-first sorting, drag-and-drop operations, and multi-pack management.
For details, see [PackFile Contents Panel and Tree View](#5.2).

## Table View Editor
The `TableView` system is the core of RPFM's data editing capabilities. It uses a `QStandardItemModel` architecture to handle DB and Loc tables. Features include foreign key lookups, "frozen" columns for easy navigation, and an undo/redo pipeline integrated with the backend.
For details, see [Table View Editor](#5.3).

## File Viewers and Editors
The `FileView` is a polymorphic container that hosts specialized editors based on the `FileType`.
| Editor Type | Description |
| :--- | :--- |
| **Text/Lua** | Syntax-highlighted code editing. |
| **RigidModel** | 3D mesh metadata and texture path editing. |
| **ESF/BMD** | Tree-based editors for nested binary structures. |
| **Image/Audio/Video** | Integrated media players and viewers. |

For details, see [File Viewers and Editors](#5.4).

## Global Search and Diagnostics
The `GlobalSearchUI` provides an interface for the `rpfm_extensions` search engine, allowing regex-based search and replace across thousands of files. The `DiagnosticsUI` displays real-time validation results (errors, warnings, info) to help modders maintain data integrity.
For details, see [Global Search UI and Diagnostics Panel](#5.5).

## Special Tools
RPFM includes high-level tools that automate complex multi-table tasks:
*   **Faction Painter**: Edits RGB values across faction-related tables.
*   **Unit Editor**: A simplified interface for editing unit stats.
*   **Translator**: Leverages DeepL/ChatGPT for automated mod localization.

For details, see [Special Tools](#5.6).

## Settings and Command Palette
The `SettingsUI` manages game paths, UI themes, and update channels. The **Command Palette** (Ctrl+Shift+P) provides a searchable overlay for quick access to all UI commands and files.
For details, see [Settings, Updates, and Command Palette](#5.7).

### UI Component Relationships
This diagram shows the ownership and signal flow between the major UI subsystems.

```mermaid
graph LR
    subgraph "UI Root"
        UI["UI Struct"]
    end

    subgraph "Panels"
        PC["PackFileContentsUI"]
        GS["GlobalSearchUI"]
        DI["DiagnosticsUI"]
        DE["DependenciesUI"]
    end

    subgraph "Editors"
        FV["FileView"]
        TV["TableView"]
    end

    UI --> PC
    UI --> GS
    UI --> DI
    UI --> DE
    PC -- "Open File" --> FV
    FV -- "Table Data" --> TV
    DI -- "Navigate" --> PC
    GS -- "Navigate" --> PC
```
Sources: [rpfm_ui/src/ui/mod.rs:81-87](), [rpfm_ui/src/ui/mod.rs:115-130](), [rpfm_ui/src/app_ui/slots.rs:172-177]()

---

