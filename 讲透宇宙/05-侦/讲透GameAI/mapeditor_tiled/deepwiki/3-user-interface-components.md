<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 3 User Interface Components · fetched 2026-11-12 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/documentmanager.cpp
- src/tiled/documentmanager.h
- src/tiled/listedit.cpp
- src/tiled/listedit.h
- src/tiled/mainwindow.cpp
- src/tiled/mainwindow.h
- src/tiled/mainwindow.ui
- src/tiled/mapeditor.cpp
- src/tiled/mapeditor.h
- src/tiled/mapview.cpp
- src/tiled/mapview.h
- src/tiled/preferences.cpp
- src/tiled/preferences.h
- src/tiled/preferencesdialog.cpp
- src/tiled/preferencesdialog.h
- src/tiled/preferencesdialog.ui
- src/tiled/propertiesview.cpp
- src/tiled/propertiesview.h
- src/tiled/propertieswidget.cpp
- src/tiled/propertieswidget.h
- src/tiled/propertyeditorwidgets.cpp
- src/tiled/propertyeditorwidgets.h
- src/tiled/propertytypeseditor.cpp
- src/tiled/propertytypeseditor.h
- src/tiled/tilecollisiondock.cpp
- src/tiled/tilecollisiondock.h
- src/tiled/tilesetdock.cpp
- src/tiled/tilesetdock.h
- src/tiled/tileseteditor.cpp
- src/tiled/tileseteditor.h
- src/tiled/tilesetview.cpp
- src/tiled/tilesetview.h
- src/tiled/variantmapproperty.cpp
- src/tiled/variantmapproperty.h

</details>



This page provides a structural overview of Tiled's major UI subsystems and acts as an index to the detailed sub-pages for each. It covers the top-level window shell, the document/editor switching mechanism, the two concrete editors (`MapEditor` and `TilesetEditor`), and the dock widgets, property panels, and preference dialogs that compose the full application UI.

- For the underlying document and undo/redo model, see [Map Document System](#2.2).
- For how the canvas renders map data, see [Rendering System](#5).
- For how tools receive input and operate on the map, see [Tool System](#6).

---

## Architecture Overview

Tiled's UI is layered. `MainWindow` owns a `DocumentManager` as its central widget. `DocumentManager` holds a tab bar for open documents and a stacked editor layout that switches between a `MapEditor` and a `TilesetEditor` depending on the active document type.

Each `Editor` subclass owns an internal `QMainWindow` that provides independent dock layout management. This means the map editor and tileset editor each have their own dockable panel arrangements, saved separately.

**Top-level UI component structure:**

```mermaid
graph TD
    MainWindow["MainWindow"] -->|"setCentralWidget"| DM_Widget["DocumentManager::widget()"]
    MainWindow -->|"setEditor(MapDocumentType)"| MapEditor["MapEditor"]
    MainWindow -->|"setEditor(TilesetDocumentType)"| TilesetEditor["TilesetEditor"]
    MainWindow --> ProjectDock["ProjectDock"]
    MainWindow --> ConsoleDock["ConsoleDock"]
    MainWindow --> IssuesDock["IssuesDock"]
    DM_Widget --> TabBar["QTabBar (document tabs)"]
    DM_Widget --> EditorStack["QStackedLayout (editors)"]
    EditorStack --> ME_Widget["MapEditor::editorWidget()"]
    EditorStack --> TE_Widget["TilesetEditor::editorWidget()"]
```

Sources: [src/tiled/mainwindow.cpp:322-405](), [src/tiled/documentmanager.cpp:85-317]()

---

## MainWindow Shell

`MainWindow` ([src/tiled/mainwindow.h:76-277]()) is the singleton top-level `QMainWindow`. It is responsible for:

- Registering all menu actions with `ActionManager` (see `ActionManager::registerAction` calls at [src/tiled/mainwindow.cpp:249-383]())
- Instantiating `DocumentManager`, `MapEditor`, and `TilesetEditor`
- Hosting the globally visible docks: `ProjectDock` (left sidebar), `ConsoleDock`, and `IssuesDock` (both docked at the bottom, tabified)
- Wiring menu actions to document operations via `MapDocumentActionHandler`
- Holding a `PropertyTypesEditor` dialog instance accessible from the View menu
- Managing the status bar, including `NewsButton` and `IssuesCounter`

The `MainWindow` constructor [src/tiled/mainwindow.cpp:223-795]() first registers all `QAction` objects before constructing `DocumentManager`, because the `NoEditorWidget` shown when no document is open uses some of those actions.

**Global docks owned by MainWindow:**

| Dock | Class | Default Position |
|------|-------|-----------------|
| Project explorer | `ProjectDock` | Left |
| Script console | `ConsoleDock` | Bottom (tabbed) |
| Issues list | `IssuesDock` | Bottom (tabbed) |

Sources: [src/tiled/mainwindow.cpp:384-405](), [src/tiled/mainwindow.h:237-276]()

---

## DocumentManager and Editor Switching

`DocumentManager` ([src/tiled/documentmanager.h:61-]()) is a singleton that manages all open documents and owns the central widget. It contains:

- `mTabBar` — a `TabBar` (custom `QTabBar`) listing all open documents
- `mEditorStack` — a `QStackedLayout` containing each registered `Editor`'s widget
- `mFileChangedWarning` — a `FileChangedWarning` banner shown when a file is modified on disk
- `mBrokenLinksWidget` — a `BrokenLinksWidget` shown when assets have broken paths

The key method `setEditor(Document::DocumentType, Editor*)` [src/tiled/documentmanager.cpp:309-317]() adds the editor's widget to `mEditorStack` and stores it keyed by document type. When the active tab changes, `currentIndexChanged()` activates the matching editor and calls `editor->setCurrentDocument(doc)`.

**Document → Editor dispatch:**

```mermaid
sequenceDiagram
    participant User
    participant TabBar
    participant DocumentManager
    participant MapEditor
    participant TilesetEditor
    User ->> TabBar: "clicks tab"
    TabBar ->> DocumentManager: "currentIndexChanged()"
    DocumentManager ->> DocumentManager: "doc = mDocuments[index]"
    alt "doc->type() == MapDocumentType"
        DocumentManager ->> MapEditor: "setCurrentDocument(doc)"
        DocumentManager ->> MapEditor: "editorWidget() -> show"
    else "doc->type() == TilesetDocumentType"
        DocumentManager ->> TilesetEditor: "setCurrentDocument(doc)"
        DocumentManager ->> TilesetEditor: "editorWidget() -> show"
    end
```

Sources: [src/tiled/documentmanager.cpp:309-356](), [src/tiled/documentmanager.h:79-92]()

---

## Map Editing Interface

`MapEditor` ([src/tiled/mapeditor.h]()) handles all `MapDocument` instances. It creates a `MapView`/`MapScene` pair for each opened map, stored in `mWidgetForMap`. The map editor uses an internal `QMainWindow` (`mMainWindow`) to support independent dock arrangement.

**Dock panels within MapEditor:**

| Dock | Class | Default Area |
|------|-------|-------------|
| Layers | `LayerDock` | Right |
| Objects | `ObjectsDock` | Right |
| Properties | `PropertiesDock` | Right |
| Tilesets | `TilesetDock` | Bottom-right |
| Wang (terrain) | `WangDock` | Right |
| Templates | `TemplatesDock` | Right |
| Tile stamps | `TileStampsDock` | Right |
| Mini-map | `MiniMapDock` | Left |
| Undo history | `UndoDock` | Right |

The `ToolManager` is created inside `MapEditor` and all built-in tools are registered here [src/tiled/mapeditor.cpp:173-214](). A tools toolbar (`mToolsToolBar`) and a tool-specific toolbar (`mToolSpecificToolBar`) are added to the internal `QMainWindow`.

For full details on `MapEditor`, `MapView`, `MapScene`, and `MapItem`, see [Map Editing Interface](#3.1).

Sources: [src/tiled/mapeditor.cpp:139-311](), [src/tiled/mapeditor.h]()

---

## Tileset Editor

`TilesetEditor` ([src/tiled/tileseteditor.h]()) handles `TilesetDocument` instances. Like `MapEditor`, it has an internal `QMainWindow` (`mMainWindow`) to support independent docking, and manages a `QStackedWidget` of `TilesetView` instances — one per open tileset document.

**Dock panels within TilesetEditor:**

| Dock | Class | Notes |
|------|-------|-------|
| Properties | `PropertiesDock` | Shared class with MapEditor |
| Tile Collision | `TileCollisionDock` | Edit per-tile object groups |
| Wang (terrain) | `WangDock` | Shared class with MapEditor |
| Templates | `TemplatesDock` | Shared class with MapEditor |
| Undo history | `UndoDock` | Shared class with MapEditor |

The tileset editor also adds a toolbar with actions for adding/removing tiles, editing tileset parameters, toggling the animation editor, and toggling dynamic tile wrapping [src/tiled/tileseteditor.cpp:131-165]().

For full details on `TilesetEditor`, `TilesetDock`, `TilesetView`, and `TileCollisionDock`, see [Tileset Management](#3.2).

Sources: [src/tiled/tileseteditor.cpp:131-310](), [src/tiled/tileseteditor.h]()

---

## Tileset Dock

`TilesetDock` ([src/tiled/tilesetdock.h:64-]()) is a `QDockWidget` embedded in the `MapEditor`. It displays the tilesets used by the current map using:

- `TabBar` — one tab per tileset document
- `QStackedWidget` (the view stack) — one `TilesetView` per tileset
- `TilesetMenuButton` — a dropdown for selecting tilesets by name when there are too many tabs
- `FilterEdit` — an optional filter bar for narrowing the tab list

Tile selection in `TilesetDock` drives the active stamp for painting tools. The method `selectTilesInStamp()` [src/tiled/tilesetdock.cpp:375-388]() synchronizes the tile selection in the dock back to any stamp change that originated from the canvas.

`TilesetView` ([src/tiled/tilesetview.h]()) is a `QTableView` with a custom `TileDelegate` that renders tile images, film-strip overlays for animated tiles, selection highlighting, and Wang set overlays [src/tiled/tilesetview.cpp:83-279]().

Sources: [src/tiled/tilesetdock.cpp:179-327](), [src/tiled/tilesetview.cpp:83-338]()

---

## Property Editing Interface

`PropertiesWidget` ([src/tiled/propertieswidget.h]()) is hosted in `PropertiesDock` inside both `MapEditor` and `TilesetEditor`. It displays properties for the currently selected object and is backed by a tree of `Property` subclass instances rendered by `PropertiesView`.

**Property class hierarchy (code entities):**

```mermaid
graph TD
    Property["Property (base class)"] --> GroupProperty["GroupProperty"]
    Property --> StringProperty["StringProperty"]
    Property --> IntProperty["IntProperty"]
    Property --> BoolProperty["BoolProperty"]
    Property --> ColorProperty["ColorProperty"]
    Property --> EnumPropertyBase["EnumProperty<T>"]
    Property --> SizeProperty["SizeProperty"]
    Property --> PointFProperty["PointFProperty"]
    GroupProperty --> ObjectProperties["ObjectProperties"]
    ObjectProperties --> MapProperties["MapProperties"]
    ObjectProperties --> LayerProperties["LayerProperties (subclasses)"]
    ObjectProperties --> MapObjectProperties["MapObjectProperties"]
    ObjectProperties --> TilesetProperties["TilesetProperties"]
    ObjectProperties --> TileProperties["TileProperties"]
    GroupProperty --> VariantMapProperty["VariantMapProperty (custom props)"]
    GroupProperty --> VariantListProperty["VariantListProperty"]
```

`PropertiesWidget` constructs the appropriate `GroupProperty` tree based on the active document's `currentObject()`. Each object type (`Map`, `Layer`, `MapObject`, `Tile`, `Tileset`, `WangSet`, `WangColor`) has a dedicated `ObjectProperties` subclass defined in [src/tiled/propertieswidget.cpp]().

`PropertiesView` ([src/tiled/propertiesview.cpp]()) iterates the `Property` tree and creates inline editor widgets. Each `Property` subclass implements `createEditor(QWidget*)` to supply the appropriate widget (spin boxes, color pickers, combo boxes, etc.).

`VariantMapProperty` ([src/tiled/variantmapproperty.h]()) handles the user-defined custom properties section. It reads from `Object::properties()` and provides add/remove/rename operations backed by undo commands.

`PropertyTypesEditor` ([src/tiled/propertytypeseditor.h]()) is a separate top-level dialog (opened from the View menu) for managing project-level `ClassPropertyType` and `EnumPropertyType` definitions.

For full details, see [Property Editing Interface](#3.3).

Sources: [src/tiled/propertieswidget.cpp:480-730](), [src/tiled/propertiesview.cpp](), [src/tiled/variantmapproperty.cpp]()

---

## Preferences System

Application-wide settings are stored in and read from `Preferences` ([src/tiled/preferences.h:42-]()). `Preferences` is a singleton subclassing `QSettings`. Individual settings are accessed through typed getter/setter pairs and emit change signals that UI components subscribe to.

**Key preference categories:**

| Category | Example Keys | Used By |
|----------|-------------|---------|
| Grid display | `showGrid`, `gridColor`, `gridFine`, `gridMajor` | `MapScene`, `TilesetView` |
| Object labels | `objectLabelVisibility`, `labelForHoveredObject` | `MapScene` |
| Snapping | `snapToGrid`, `snapToFineGrid`, `snapToPixels` | Tools |
| Visual style | `applicationStyle`, `baseColor`, `selectionColor` | `TiledProxyStyle` |
| Storage | `layerDataFormat`, `safeSavingEnabled` | Serialization |
| Plugins | `Plugins/Enabled`, `Plugins/Disabled` | `PluginManager` |

The `Preference<T>` template class (used throughout the codebase) wraps a settings key with a typed default value and supports `onChange()` callbacks for reactive binding. `SessionOption<T>` similarly wraps per-session values.

`PreferencesDialog` ([src/tiled/preferencesdialog.cpp]()) is a `QDialog` opened via `Edit → Preferences`. It reads from `Preferences` on open and writes back immediately on change. Its UI is defined in [src/tiled/preferencesdialog.ui]() and covers tabs for: General, Interface, Plugins, and Export options.

For full details, see [Preferences System](#3.4).

Sources: [src/tiled/preferences.cpp:82-137](), [src/tiled/preferences.h:42-200](), [src/tiled/preferencesdialog.cpp:41-]()

---

## UI Styling

Tiled uses a custom `QProxyStyle` subclass (`TiledProxyStyle`) to override specific style behaviors. The `StyleHelper` singleton manages the base color and selection color theme, applying palette changes application-wide. Visual utilities shared across components live in the `Utils` namespace (`src/tiled/utils.h`), including DPI-scaled size helpers (`dpiScaled`, `smallIconSize`) and `setThemeIcon`.

`ColorButton` is a specialized `QToolButton` for color selection, used in the `PropertyTypesEditor` and `PropertiesWidget` for color properties.

For full details, see [UI Styling](#3.5).

Sources: [src/tiled/preferences.h:89-95](), [src/tiled/mainwindow.cpp:719-748]()

---

## Component Relationship Summary

**Code entities by subsystem:**

```mermaid
graph LR
    subgraph "src/tiled/mainwindow"
        MainWindow["MainWindow"]
    end
    subgraph "src/tiled/documentmanager"
        DocumentManager["DocumentManager"]
    end
    subgraph "src/tiled/mapeditor"
        MapEditor["MapEditor"]
        MapView["MapView"]
        MapScene["MapScene"]
        ToolManager["ToolManager"]
    end
    subgraph "src/tiled/tileseteditor"
        TilesetEditor["TilesetEditor"]
        TilesetView["TilesetView"]
        TileCollisionDock["TileCollisionDock"]
    end
    subgraph "src/tiled/propertieswidget"
        PropertiesDock["PropertiesDock"]
        PropertiesWidget["PropertiesWidget"]
        PropertiesView["PropertiesView"]
    end
    subgraph "src/tiled/tilesetdock"
        TilesetDock["TilesetDock"]
    end
    subgraph "src/tiled/preferences"
        Preferences["Preferences"]
        PreferencesDialog["PreferencesDialog"]
    end
    MainWindow --> DocumentManager
    MainWindow --> MapEditor
    MainWindow --> TilesetEditor
    MapEditor --> MapView
    MapEditor --> MapScene
    MapEditor --> ToolManager
    MapEditor --> TilesetDock
    MapEditor --> PropertiesDock
    TilesetEditor --> TilesetView
    TilesetEditor --> TileCollisionDock
    TilesetEditor --> PropertiesDock
    PropertiesDock --> PropertiesWidget
    PropertiesWidget --> PropertiesView
    MainWindow --> Preferences
    MainWindow --> PreferencesDialog
```

Sources: [src/tiled/mainwindow.cpp:223-405](), [src/tiled/mapeditor.cpp:139-311](), [src/tiled/tileseteditor.cpp:131-300](), [src/tiled/documentmanager.cpp:85-288]()

---

