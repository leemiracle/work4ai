<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document describes TreeSheets' user interface layer, which provides the visual presentation and user interaction capabilities. The UI is built using the wxWidgets framework and consists of the main window (`TSFrame`), the drawing surface (`TSCanvas`), custom widgets, and event handling systems.

This page provides an architectural overview of the UI system. For detailed information about specific subsystems:

- **Event handling** (keyboard, mouse, menu events): See [Event Handling](#4.1)
- **Canvas rendering and drawing**: See [Canvas and Drawing](#4.2)
- **Menu structure and organization**: See [Menu System](#4.3)
- **Custom widgets** (color dropdowns, image dropdowns): See [Custom Widgets and UI Components](#4.4)
- **Tab management**: See [Tab Management](#4.5)
- **User preferences and settings**: See [Configuration and Preferences](#4.6)

For information about the underlying data model, see [Grid and Cell Architecture](#3.1). For rendering implementation details, see [Rendering Pipeline](#3.5). For build configuration and platform-specific UI considerations, see [Cross-Platform Considerations](#5.5).

---

## UI Architecture Overview

TreeSheets' UI follows a Model-View-Controller pattern where `TSFrame` acts as the controller, `TSCanvas` as the view, and `Document` (see [Document Management](#2.2)) as the model.

### UI Component Hierarchy

The following diagram illustrates the relationship between the main UI classes and the underlying wxWidgets components.

```mermaid
graph TB
    subgraph "Window_Hierarchy_(Code_Entities)"
        TSFrame["TSFrame (wxFrame) [src/tsframe.h:1]"]
        AuiManager["wxAuiManager aui [src/tsframe.h:12]"]
        Notebook["wxAuiNotebook* notebook [src/tsframe.h:11]"]
        TSCanvas1["TSCanvas (wxScrolledCanvas) [src/tscanvas.h:1]"]
        StatusBar["wxStatusBar (5 Panes)"]
    end
    
    subgraph "Custom_Widgets"
        ColorDropdown["ColorDropdown* [src/tsframe.h:21-23]"]
        ImageDropdown["ImageDropdown* [src/tsframe.h:24]"]
        FilterTextCtrl["wxTextCtrl* filter [src/tsframe.h:19]"]
    end
    
    subgraph "Model_Layer"
        Document["Document* doc [src/tscanvas.h:3]"]
    end
    
    TSFrame --> AuiManager
    TSFrame --> StatusBar
    AuiManager --> Notebook
    Notebook --> TSCanvas1
    
    TSFrame --> ColorDropdown
    TSFrame --> ImageDropdown
    TSFrame --> FilterTextCtrl
    
    TSCanvas1 --> Document
```

**Sources:**
- [src/tsframe.h:1-28]()
- [src/tscanvas.h:1-18]()

---

## TSFrame: Main Window

`TSFrame` is the top-level window class that manages the application's visual interface. It inherits from `wxFrame` [src/tsframe.h:1]() and coordinates all UI components, including toolbars, menus, and the tabbed document interface.

### Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Menu Management | Creates and manages main menus with localized strings [src/tsframe.h:116-167]() |
| UI Layout | Manages `wxAuiManager` (`aui`) for docking and panes [src/tsframe.h:12,53]() |
| Tab Management | Controls `wxAuiNotebook` for multi-document interface [src/tsframe.h:11]() |
| Event Routing | Centralized event table routing for frame-level actions [src/events.h:1-19]() |
| File History | Manages recent files via `wxFileHistory` [src/tsframe.h:9,149-151]() |
| Tray Integration | Manages `wxTaskBarIcon` for system tray support [src/tsframe.h:4,88-94]() |

**Sources:**
- [src/tsframe.h:1-167]()
- [src/events.h:1-19]()

### Menu and Toolbar System

The menu bar is constructed in the `TSFrame` constructor. Menu items are assigned action IDs (e.g., `A_EXPXML`, `wxID_SAVE`) that map to logic in the event dispatch system [src/tsframe.h:117,158](). These IDs are defined in a large enumeration in `main.cpp` [src/main.cpp:41-265](). The frame also manages the `filter` and `replaces` text controls used for search and replace operations within the grid [src/tsframe.h:19-20]().

**Sources:**
- [src/tsframe.h:19-20]()
- [src/tsframe.h:116-167]()
- [src/main.cpp:41-265]()

---

## TSCanvas: Drawing Surface

`TSCanvas` is the primary drawing surface that displays the document and handles user input. It inherits from `wxScrolledCanvas` [src/tscanvas.h:1]() and maintains a pointer to the active `Document` [src/tscanvas.h:3]().

### Interaction and Rendering

`TSCanvas` translates low-level wxWidgets events into high-level document operations. It handles complex mouse interactions including drag-and-drop selection and middle-mouse scrolling. It also supports modern interaction gestures such as pinch-to-zoom [src/tscanvas.h:21,179]().

```mermaid
sequenceDiagram
    participant WX as wxWidgets
    participant TSC as TSCanvas [src/tscanvas.h:1]
    participant DOC as Document [src/tscanvas.h:3]
    participant DC as wxDC (Paint/Client)

    WX->>TSC: EVT_PAINT [src/tscanvas.h:25]
    Note right of TSC: wxAutoBufferedPaintDC [src/tscanvas.h:42]
    TSC->>DC: Create [src/tscanvas.h:42]
    TSC->>DOC: doc->Draw(dc) [src/tscanvas.h:43]
    
    WX->>TSC: EVT_LEFT_DOWN [src/tscanvas.h:27]
    TSC->>TSC: SelectClick(mx, my, false, ...) [src/tscanvas.h:95]
    TSC->>DOC: doc->SelectClick(right) [src/tscanvas.h:90]
    TSC->>TSC: Refresh() [src/tscanvas.h:92]
    
    WX->>TSC: EVT_CHAR [src/tscanvas.h:31]
    TSC->>DOC: doc->Key(unicode, keycode, ...) [src/tscanvas.h:158]
    DOC-->>TSC: Status String
    TSC->>TSC: Refresh()
```

**Sources:**
- [src/tscanvas.h:1-18]()
- [src/tscanvas.h:21-37]()
- [src/tscanvas.h:41-44]()
- [src/tscanvas.h:83-93]()
- [src/tscanvas.h:138-161]()
- [src/tscanvas.h:179-183]()

---

## Event Flow Architecture

TreeSheets uses a centralized event processing approach to route user interactions. Event handling is split between `TSFrame` for global actions and `TSCanvas` for document-specific interactions.

### Event Mapping Overview

| Event Category | Handler Class | Key Methods |
|----------------|---------------|------------|
| Application/Frame | `TSFrame` | `OnMenu`, `OnSearch`, `OnTabChange`, `OnClosing` [src/events.h:4-17]() |
| Document View | `TSCanvas` | `OnPaint`, `OnLeftDown`, `OnChar`, `OnMouseWheel` [src/tscanvas.h:23-37]() |
| Drag and Drop | `DropTarget` | `OnDragOver`, `OnData` [src/wxtools.h:17,27]() |

For details on the event processing pipeline, see [Event Handling](#4.1).

**Sources:**
- [src/tsframe.h:88-94]()
- [src/tscanvas.h:23-37]()
- [src/wxtools.h:14-37]()
- [src/events.h:1-19]()

---

## Custom UI Components

TreeSheets utilizes several custom-drawn components to handle specialized data types like colors and images within the interface, primarily defined in `src/wxtools.h`.

- **Color Selection**: `ColorDropdown` allows users to select cell, text, and border colors with visual swatches [src/tsframe.h:21-23](). It uses `wxOwnerDrawnComboBox` [src/wxtools.h:124]() and a custom `ColorPopup` for rendering [src/wxtools.h:116]().
- **Image Selection**: `ImageDropdown` provides a visual interface for selecting icons and images to insert into cells [src/tsframe.h:24](). It manages a vector of bitmaps for display [src/wxtools.h:175]().
- **Specialized Dialogs**: Classes like `ThreeChoiceDialog` [src/wxtools.h:40]() and `DateTimeRangeDialog` [src/wxtools.h:61]() provide structured user input beyond standard wxWidgets dialogs.

For details on these components, see [Custom Widgets and UI Components](#4.4).

**Sources:**
- [src/tsframe.h:21-24]()
- [src/wxtools.h:40-176]()

---

## Multi-Document Interface

The application supports multiple open documents through a tabbed interface managed by `wxAuiNotebook`.

- **Tab Management**: The `notebook` member in `TSFrame` handles the lifecycle of document tabs [src/tsframe.h:11]().
- **Layout Persistence**: The `wxAuiManager` (`aui`) manages the layout of the notebook and toolbars [src/tsframe.h:12,53]().
- **Tab Content**: Each tab contains a `TSCanvas` instance which is linked to a unique `Document` [src/tscanvas.h:1-3]().

For details, see [Tab Management](#4.5).

**Sources:**
- [src/tsframe.h:11-12]()
- [src/tscanvas.h:1-11]()

---

## Configuration and Preferences

User settings and application preferences are managed via the `wxConfig` system, accessed through the global `sys->cfg` object.

- **Persistence**: Settings are read during `TSFrame` initialization, including toolbar visibility (`showtbar`), status bar visibility (`showsbar`), and tab orientation (`lefttabs`) [src/tsframe.h:100-102]().
- **File History**: The `wxFileHistory` object [src/tsframe.h:9]() tracks recently opened files, which are populated into the menu during startup [src/tsframe.h:150-151]().

For details, see [Configuration and Preferences](#4.6).

**Sources:**
- [src/tsframe.h:9,100-102,150-151]()

---

