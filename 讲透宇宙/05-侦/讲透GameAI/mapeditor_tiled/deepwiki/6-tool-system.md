<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 6 Tool System · fetched 2026-11-12 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/abstractobjecttool.cpp
- src/tiled/abstractobjecttool.h
- src/tiled/abstracttilefilltool.cpp
- src/tiled/abstracttilefilltool.h
- src/tiled/abstracttiletool.cpp
- src/tiled/abstracttiletool.h
- src/tiled/abstracttool.cpp
- src/tiled/abstracttool.h
- src/tiled/bucketfilltool.cpp
- src/tiled/bucketfilltool.h
- src/tiled/capturestamphelper.cpp
- src/tiled/capturestamphelper.h
- src/tiled/eraser.cpp
- src/tiled/eraser.h
- src/tiled/mapitem.cpp
- src/tiled/mapitem.h
- src/tiled/mapobjectitem.cpp
- src/tiled/mapobjectitem.h
- src/tiled/mapscene.cpp
- src/tiled/mapscene.h
- src/tiled/objectselectionitem.cpp
- src/tiled/objectselectionitem.h
- src/tiled/objectselectiontool.cpp
- src/tiled/objectselectiontool.h
- src/tiled/scriptedaction.cpp
- src/tiled/scriptedaction.h
- src/tiled/scriptedtool.cpp
- src/tiled/scriptedtool.h
- src/tiled/shapefilltool.cpp
- src/tiled/shapefilltool.h
- src/tiled/stampbrush.cpp
- src/tiled/stampbrush.h
- src/tiled/toolmanager.cpp
- src/tiled/toolmanager.h

</details>



The Tiled Map Editor Tool System is the core framework that manages all interactive editing tools available to users in the editor. This includes object selection, tile painting, shape filling, terrain editing, and other operations that allow users to interact with and modify maps.

This page covers the architecture and functionality of the tool system itself, not the specifics of each individual tool. For information about tile painting tools specifically, see [Painting Tools](#6.2). For automapping, see [Automapping System](#6.3).

## Architecture Overview

All tools inherit from `AbstractTool` ([src/tiled/abstracttool.h]()). Two abstract intermediate classes specialize behavior for tile-layer editing and object-layer editing respectively. Concrete tools implement the specific editing logic.

**AbstractTool class hierarchy**

```mermaid
classDiagram
    class AbstractTool {
        +Id mId
        +QString mName
        +QIcon mIcon
        +QKeySequence mShortcut
        +Layer::TypeFlag mTargetLayerType
        +activate(MapScene*)
        +deactivate(MapScene*)
        +mouseEntered()
        +mouseLeft()
        +mouseMoved(QPointF, Qt::KeyboardModifiers)
        +mousePressed(QGraphicsSceneMouseEvent*)
        +mouseReleased(QGraphicsSceneMouseEvent*)
        +mouseDoubleClicked(QGraphicsSceneMouseEvent*)
        +modifiersChanged(Qt::KeyboardModifiers)
        +keyPressed(QKeyEvent*)
        +languageChanged()
        +mapDocumentChanged(MapDocument*, MapDocument*)
        +changeEvent(ChangeEvent)
        +updateEnabledState()
        +populateToolBar(QToolBar*)
        +setStatusInfo(QString)
        +toolManager() ToolManager*
        +mapScene() MapScene*
        +mapDocument() MapDocument*
        +currentLayer() Layer*
    }

    class AbstractTileTool {
        +BrushItem* mBrushItem
        +QPoint mTilePosition
        +TilePositionMethod mTilePositionMethod
        +tilePositionChanged(QPoint)
        +brushItem() BrushItem*
        +tilePosition() QPoint
        +currentTileLayer() TileLayer*
        +updateBrushVisibility()
        +updateStatusInfo()
    }

    class AbstractObjectTool {
        +SelectionBehavior enum
        +mapObjectsAt(QPointF) QList
        +topMostMapObjectAt(QPointF) MapObject*
        +filterMapObjects(QList)
        +currentObjectGroup() ObjectGroup*
        +showContextMenu(MapObject*, QPoint)
    }

    class AbstractTileFillTool {
        +FillMethod enum
        +mFillMethod
        +mStamp TileStamp
        +mWangSet WangSet*
        +updatePreview(QRegion)
        +clearOverlay()
        +applyPreview(QString)
        +populateToolBar(QToolBar*)
    }

    class ObjectSelectionTool {
        +Action enum
        +Mode enum
        +startSelecting()
        +startMoving()
        +startMovingOrigin()
        +startRotating()
        +startResizing()
        +finishMoving()
        +finishRotating()
        +finishResizing()
        +abortCurrentAction()
        +updateHandlesAndOrigin()
    }

    class StampBrush {
        +BrushBehavior enum
        +BrushState enum
        +mStamp TileStamp
        +beginPaint()
        +doPaint()
        +beginCapture()
        +endCapture()
        +setStamp(TileStamp)
        +setRandom(bool)
        +setWangFill(bool)
        +setWangSet(WangSet*)
    }

    class WangBrush {
        +BrushMode enum
        +setWangSet(WangSet*)
    }

    class BucketFillTool {
        +makeConnections()
        +clearConnections()
    }

    class ShapeFillTool {
        +ShapeType enum
    }

    class Eraser {
        +Mode enum
        +doErase(bool)
        +eraseArea() QRect
    }

    class ScriptedTool {
        +mScriptObject QJSValue
        +setName(QString)
        +setIcon(QString)
    }

    AbstractTool <|-- AbstractTileTool
    AbstractTool <|-- AbstractObjectTool
    AbstractTileTool <|-- AbstractTileFillTool
    AbstractTileTool <|-- StampBrush
    AbstractTileTool <|-- WangBrush
    AbstractTileTool <|-- Eraser
    AbstractTileTool <|-- ScriptedTool
    AbstractObjectTool <|-- ObjectSelectionTool
    AbstractTileFillTool <|-- BucketFillTool
    AbstractTileFillTool <|-- ShapeFillTool
```

Sources:
- [src/tiled/abstracttool.h:1-150]()
- [src/tiled/abstracttiletool.h:1-100]()
- [src/tiled/abstractobjecttool.h:1-100]()
- [src/tiled/abstracttilefilltool.h:1-100]()
- [src/tiled/objectselectiontool.h:42-190]()
- [src/tiled/stampbrush.h:43-170]()
- [src/tiled/bucketfilltool.h:1-60]()
- [src/tiled/shapefilltool.h:1-80]()
- [src/tiled/eraser.h:1-60]()
- [src/tiled/scriptedtool.h:1-100]()

## ToolManager

`ToolManager` ([src/tiled/toolmanager.h]()) is the central registry for all editing tools. It owns a `QActionGroup` in which each registered tool gets a `QAction`. The action group enforces mutual exclusivity — only one tool is active at a time.

| Method | Purpose |
|---|---|
| `registerTool(AbstractTool*)` | Adds a tool, creates its `QAction`, wires signals |
| `unregisterTool(AbstractTool*)` | Removes a tool and its action |
| `selectTool(AbstractTool*)` | Activates the given tool |
| `setMapDocument(MapDocument*)` | Propagates the active document to all tools |
| `createShortcuts(QWidget*)` | Creates `QShortcut` instances parented to a widget |
| `findTool<Tool>()` | Returns the first registered tool matching the type |
| `autoSwitchTool()` | Selects the best tool for the current layer type |

**Tool registration and activation flow**

```mermaid
sequenceDiagram
    participant "MapEditor" as MapEditor
    participant "ToolManager" as ToolManager
    participant "AbstractTool" as AbstractTool
    participant "MapScene" as MapScene

    MapEditor->>ToolManager: "registerTool(tool)"
    ToolManager->>AbstractTool: "setMapDocument(mapDocument)"
    ToolManager->>AbstractTool: "updateEnabledState()"
    ToolManager-->>MapEditor: "QAction*"

    MapEditor->>ToolManager: "selectTool(tool)"
    ToolManager->>ToolManager: "setSelectedTool(tool)"
    ToolManager->>MapScene: "setSelectedTool(tool)"
    MapScene->>AbstractTool: "activate(MapScene*)"
    AbstractTool-->>MapScene: "(sets up visual items)"
    ToolManager->>ToolManager: "emit selectedToolChanged(tool)"
```

### Layer-type Auto-switching

`ToolManager` remembers the last selected tool for each layer type in `mSelectedToolForLayerType`. When the user switches the current layer, `currentLayerChanged()` is called and `scheduleAutoSwitchTool()` queues a deferred call to `autoSwitchTool()`. This selects the most recently used tool for that layer type, or the first enabled tool if none is stored.

Each tool declares its target layer type via `AbstractTool::setTargetLayerType()`. `AbstractTool::updateEnabledState()` enables/disables the tool based on whether the current layer matches the declared target type.

### Shortcut Toggle Behavior

`createShortcuts()` replaces the shortcut on each `QAction` with a `QShortcut` instance. This enables a toggle behavior: pressing a shortcut when the tool is already selected switches back to `mPreviousSelectedTool` instead of re-selecting the same tool.

Sources:
- [src/tiled/toolmanager.h:44-135]()
- [src/tiled/toolmanager.cpp:34-370]()
- [src/tiled/abstracttool.h:1-150]()

## Tool System Integration

The Tool System connects `ToolManager`, `MapScene`, `MapDocument`, and the concrete tools. `MapScene` holds a reference to the currently active tool (`mSelectedTool`) and forwards all input events to it.

**Key relationships between tool system components**

```mermaid
flowchart TD
    ToolManager["ToolManager\n(toolmanager.h)"] -->|"registerTool / selectTool"| AbstractTool["AbstractTool\n(abstracttool.h)"]
    ToolManager -->|"setSelectedTool"| MapScene["MapScene\n(mapscene.h)"]
    MapScene -->|"activate / deactivate"| AbstractTool
    AbstractTool -->|"mapDocument()"| MapDocument["MapDocument\n(mapdocument.h)"]
    AbstractTool -->|"mapScene()"| MapScene
    MapScene -->|"contains"| MapItem["MapItem\n(mapitem.h)"]
    MapItem -->|"child item"| ObjectSelectionItem["ObjectSelectionItem\n(objectselectionitem.h)"]
    MapItem -->|"child item"| TileSelectionItem["TileSelectionItem"]
    AbstractTileTool["AbstractTileTool\n(abstracttiletool.h)"] -->|"adds/removes"| BrushItem["BrushItem\n(brushitem.h)"]
    MapScene -->|"dispatches mouse/key events to"| AbstractTool
    MapDocument -->|"undoStack()"| QUndoStack["QUndoStack"]
    AbstractTool -->|"push undo commands"| QUndoStack
```

Sources:
- [src/tiled/mapscene.cpp:171-204]()
- [src/tiled/mapscene.cpp:519-553]()
- [src/tiled/mapitem.cpp:131-205]()
- [src/tiled/toolmanager.cpp:60-130]()
- [src/tiled/abstracttiletool.cpp:61-71]()

## Tool Lifecycle

Every tool follows a lifecycle managed by `MapScene::setSelectedTool()`. When switching tools, the outgoing tool's `deactivate()` is called before the incoming tool's `activate()`.

**Tool activation/deactivation lifecycle**

```mermaid
stateDiagram-v2
    [*] --> "Inactive"
    "Inactive" --> "Active": "activate(MapScene*)"
    "Active" --> "Inactive": "deactivate(MapScene*)"

    "Active" --> "Hovering": "mouseEntered()"
    "Hovering" --> "Active": "mouseLeft()"

    "Hovering" --> "Pressed": "mousePressed()"
    "Pressed" --> "Hovering": "mouseReleased()"

    "Active" --> "Active": "keyPressed()"
    "Active" --> "Active": "modifiersChanged()"
    "Active" --> "Active": "changeEvent(ChangeEvent)"
```

Lifecycle phases:

1. **`activate(MapScene*)`** — Tool adds its visual items to the scene (e.g., `ObjectSelectionTool` adds resize/rotate handles; `AbstractTileTool` adds the `BrushItem`). Connections to `MapDocument` signals are established here.
2. **Input events** — `MapScene` dispatches `mousePressed()`, `mouseReleased()`, `mouseMoved()`, `mouseDoubleClicked()`, `keyPressed()` to the active tool directly.
3. **Modifier tracking** — `MapScene::eventFilter()` detects `QEvent::KeyPress`/`KeyRelease` globally and calls `modifiersChanged()` on the tool whenever keyboard modifiers change.
4. **Document changes** — `changeEvent(ChangeEvent&)` is called on the active tool when the `MapDocument` emits `changed()`, allowing tools to react (e.g., refreshing handles when objects move).
5. **`deactivate(MapScene*)`** — Visual items are removed from the scene, connections are torn down, and any in-progress action is aborted.

Sources:
- [src/tiled/objectselectiontool.cpp:364-404]()
- [src/tiled/stampbrush.cpp:70-83]()
- [src/tiled/abstracttiletool.cpp:61-71]()
- [src/tiled/mapscene.cpp:171-198]()
- [src/tiled/mapscene.cpp:637-656]()

## Event Handling

`MapScene` is the central dispatcher for all input events. It holds `mSelectedTool` and forwards events after Qt's own scene processing. Events consumed by graphics items (e.g., `MapObjectItem`) are not forwarded.

**Event dispatch path from MapScene to AbstractTool**

```mermaid
flowchart LR
    QGS["QGraphicsScene\nevent methods"] --> MapScene["MapScene\n(mapscene.cpp)"]
    MapScene -->|"mousePressEvent → mousePressed()"| Tool["AbstractTool\n(mSelectedTool)"]
    MapScene -->|"mouseReleaseEvent → mouseReleased()"| Tool
    MapScene -->|"mouseMoveEvent → mouseMoved()"| Tool
    MapScene -->|"mouseDoubleClickEvent → mouseDoubleClicked()"| Tool
    MapScene -->|"keyPressEvent → keyPressed()"| Tool
    AppEventFilter["app-level eventFilter\n(QEvent::KeyPress/Release)"] -->|"modifiersChanged()"| Tool
    MapScene -->|"Enter/Leave events → mouseEntered() / mouseLeft()"| Tool
```

Key details:
- `MapScene::mouseMoveEvent()` always calls `toolMouseMoved()`, which also re-checks modifier state.
- `MapScene::eventFilter()` is installed on `qApp` to capture global key events for modifier tracking without requiring focus.
- Mouse position is cached in `mLastMousePos` and replayed if `mSuppressMouseMoveEvents` was set during the event.

Sources:
- [src/tiled/mapscene.cpp:483-553]()
- [src/tiled/mapscene.cpp:637-670]()
- [src/tiled/mapscene.cpp:455-483]()

## Tool Types and Specializations

### Object Tools

Object tools target `Layer::ObjectGroupType` layers (set via `setTargetLayerType()` in the constructor). `AbstractObjectTool` provides the shared right-click context menu (via `showContextMenu()`), flip/rotate actions, and the `mapObjectsAt()` / `topMostMapObjectAt()` hit-test helpers.

| Tool class | Key behavior |
|---|---|
| `ObjectSelectionTool` | Rubber-band selection, drag move, rotate/resize via handles |
| `EditPolygonTool` | Per-vertex editing of polygon/polyline objects |
| `CreateObjectTool` | Inserts new `MapObject` instances |

`ObjectSelectionTool` adds `RotateHandle`, `ResizeHandle`, and `OriginIndicator` graphics items to the scene on `activate()` and removes them on `deactivate()`. The tool's internal `Action` enum (`NoAction`, `Selecting`, `Moving`, `MovingOrigin`, `Rotating`, `Resizing`) drives which update method is called during `mouseMoved()`.

Sources:
- [src/tiled/abstractobjecttool.h:40-100]()
- [src/tiled/abstractobjecttool.cpp:87-139]()
- [src/tiled/objectselectiontool.cpp:314-354]()
- [src/tiled/objectselectiontool.cpp:364-404]()
- [src/tiled/objectselectiontool.cpp:477-533]()

### Tile Tools

Tile tools target `Layer::TileLayerType`. `AbstractTileTool` handles the `BrushItem` lifecycle and converts screen coordinates to tile coordinates in `mouseMoved()` before calling `tilePositionChanged()`.

| Tool class | Key behavior |
|---|---|
| `StampBrush` | Places tile stamp patterns; supports Line/Circle modes; right-drag captures stamp |
| `Eraser` | Clears tiles; supports rectangle erase mode |
| `BucketFillTool` | Flood-fills contiguous tile regions; extends `AbstractTileFillTool` |
| `ShapeFillTool` | Fills rectangular/elliptical/diamond regions; extends `AbstractTileFillTool` |
| `WangBrush` | Paints Wang terrain tiles with automatic neighbor-aware transitions |
| `ScriptedTool` | Wraps a JavaScript object, delegating events to script callbacks |

`AbstractTileFillTool` handles the fill-method toggle (stamp/random/Wang) and shared stamp actions (flip, rotate). Concrete fill tools only need to implement `tilePositionChanged()` and `mousePressed()`.

Sources:
- [src/tiled/abstracttiletool.cpp:37-109]()
- [src/tiled/stampbrush.cpp:43-66]()
- [src/tiled/eraser.cpp:33-42]()
- [src/tiled/bucketfilltool.cpp:37-46]()
- [src/tiled/abstracttilefilltool.cpp:33-59]()
- [src/tiled/scriptedtool.cpp:42-80]()

### Scripted Tools

`ScriptedTool` ([src/tiled/scriptedtool.h]()) allows JavaScript scripts to register custom tools via the `tiled` scripting API. It extends `AbstractTileTool` and stores a `QJSValue mScriptObject`. On construction it reads `name`, `icon`, `toolBarActions`, `usesSelectedTiles`, `targetLayerType` from the script object's properties, then sets itself as the object's prototype so that script code can call methods like `map()` or `setStatusInfo()` directly.

Event methods (`activate`, `deactivate`, `mousePressed`, etc.) call the matching property on `mScriptObject` if it exists.

Sources:
- [src/tiled/scriptedtool.cpp:42-200]()
- [src/tiled/scriptedtool.h:1-100]()

## Tool Visualization

Tools provide visual feedback through `QGraphicsItem` subclasses added to `MapScene`:

| Visual element | Class | Used by |
|---|---|---|
| Tile paint preview | `BrushItem` | All `AbstractTileTool` subclasses |
| Wang fill preview | `WangBrushItem` (subclass of `BrushItem`) | `AbstractTileFillTool` subclasses |
| Object selection outlines | `MapObjectOutline` (inside `ObjectSelectionItem`) | Always-on when objects are selected |
| Object name labels | `MapObjectLabel` (inside `ObjectSelectionItem`) | Shown per preferences |
| Rotate handles | `RotateHandle` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Resize handles | `ResizeHandle` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Rotation origin | `OriginIndicator` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Rubber-band selection | `SelectionRectangle` | `ObjectSelectionTool` |

`ObjectSelectionItem` is a persistent graphics item that lives inside `MapItem` (created in `MapItem::MapItem()` for editable maps). It independently tracks selected objects, hover state, and object reference arrows, keeping these synchronized with `MapDocument` signals.

Sources:
- [src/tiled/abstracttiletool.cpp:61-71]()
- [src/tiled/objectselectiontool.cpp:138-308]()
- [src/tiled/objectselectiontool.cpp:364-405]()
- [src/tiled/objectselectionitem.h:44-130]()
- [src/tiled/objectselectionitem.cpp:265-320]()
- [src/tiled/mapitem.cpp:196-204]()

## Tool States and Behaviors

Most tools maintain internal state to track their current operational mode:

```cpp
// Example from StampBrush
enum class BrushBehavior {
    Neutral,        // nothing special
    Line,           // hold shift: a line
    Circle          // hold Shift + Ctrl: a circle
};

enum class BrushState {
    Free,           // nothing special: you can move ...
    StartSet,       // starting point set, endpoint not yet chosen
    Paint,          // Painting mode - moving the mouse paints tiles
    Capture         // capturing a stamp
};
```

These states determine how the tool responds to user input at any given moment.

Sources:
- [src/tiled/stampbrush.h:127-142]()
- [src/tiled/objectselectiontool.cpp:79-88]()
- [src/tiled/wangbrush.cpp:192-248]()

## Tool Parameters and Options

Tools expose configurable options through the toolbar:

```cpp
void StampBrush::populateToolBar(QToolBar *toolBar)
{
    mStampActions->populateToolBar(toolBar, mIsRandom, mIsWangFill);
}
```

This allows users to customize tool behavior (e.g., random stamp placement, wang filling options, selection modes).

Sources:
- [src/tiled/stampbrush.cpp:283-286]()
- [src/tiled/objectselectiontool.cpp:763-769]()

## Map Modifications and Undo Integration

All edits produced by tools go through `MapDocument`'s undo stack. Tools either call `MapDocument` helper methods (which internally create and push undo commands) or push `QUndoCommand` subclasses directly.

| Approach | Example |
|---|---|
| `MapDocument` helper | `mapDocument()->paintTileLayers(...)` — used by `StampBrush::doPaint()` |
| `MapDocument` helper | `mapDocument()->eraseTileLayers(...)` — used by `Eraser::doErase()` |
| Direct command push | `mapDocument()->undoStack()->push(new TransformMapObjects(...))` — used by `ObjectSelectionTool` for moves/rotations |
| Direct command push | `mapDocument()->undoStack()->push(new ChangeMapObject(...))` — used by `AbstractObjectTool` |

Tile paint operations support a `Mergeable` flag (e.g., in `StampBrush::doPaint()`), which causes the undo system to merge consecutive strokes into a single command so that a freehand paint stroke is one undo step rather than many.

Sources:
- [src/tiled/stampbrush.cpp:389-400]()
- [src/tiled/eraser.cpp:105-118]()
- [src/tiled/objectselectiontool.cpp:457-464]()
- [src/tiled/abstractobjecttool.cpp:379-399]()

## Summary

The Tiled Tool System provides a flexible and extensible framework for implementing various editing tools. With a clear class hierarchy and well-defined interfaces, it allows for a consistent user experience while supporting diverse editing operations.

Key aspects of the system include:
- A consistent event handling model
- Visual feedback through previews and handles
- State management for complex tool behaviors
- Integration with Tiled's undo/redo system
- Support for different types of map elements (tiles, objects)

These features enable Tiled to provide a comprehensive set of editing tools while maintaining a clean and maintainable codebase.

---

