<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 10 Editor System · fetched 2026-11-12 -->

# Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Editor/Editor.cpp
- Editor/Editor.h
- Editor/Translator.cpp
- Editor/Translator.h
- Editor/config.ini
- Editor/main_SDL2.cpp
- Editor/main_Windows.cpp
- WickedEngine/wiBacklog.cpp
- WickedEngine/wiBacklog.h
- WickedEngine/wiBacklog_BindLua.cpp

</details>



## Purpose and Scope

The Editor System provides the complete interactive editing environment for WickedEngine. It encompasses the main editor application, scene management, history/undo functionality, hotkey bindings, and integration with the underlying rendering and GUI systems. This document covers the editor's architecture and core systems.

For information about the GUI widget framework used throughout the editor, see [GUI Framework](#9.2). For details on specific editor windows and tools, see [Editor Tools and Windows](#9.3).

---

## Editor Application Architecture

The editor is implemented as two primary classes: `Editor` extends `wi::Application` and owns an `EditorComponent` which extends `wi::RenderPath2D`. The `Editor` class manages application lifecycle, configuration, and hot-reloading, while `EditorComponent` handles the actual editor UI, tools, and scene manipulation.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Editor<br/>(wi::Application)"]
        CONFIG["wi::config::File<br/>config"]
    end
    
    subgraph "Editor Component"
        EDCOMP["EditorComponent<br/>(wi::RenderPath2D)"]
        SCENES["wi::vector&lt;EditorScene&gt;<br/>Multiple scene tabs"]
        RENDERPATH["RenderPath3D<br/>3D viewport rendering"]
    end
    
    subgraph "Editor Windows"
        TOPMENUWND["topmenuWnd<br/>Top menu bar"]
        COMPONENTSWND["ComponentsWindow<br/>Entity tree + properties"]
        GENERALWND["GeneralWindow"]
        GRAPHICSWND["GraphicsWindow"]
        CAMERAWND["CameraWindow"]
        MATERIALPICKERWND["MaterialPickerWindow"]
        PAINTTOOLWND["PaintToolWindow"]
        CONTENTBROWSERWND["ContentBrowserWindow"]
    end
    
    subgraph "Editor Tools"
        TRANSLATOR["Translator<br/>Move/Rotate/Scale gizmo"]
        HISTORY["History System<br/>wi::Archive snapshots"]
        HOTKEYS["Hotkey System<br/>EditorActions + HotkeyInfo"]
    end
    
    APP --> CONFIG
    APP --> EDCOMP
    EDCOMP --> SCENES
    EDCOMP --> RENDERPATH
    EDCOMP --> TRANSLATOR
    EDCOMP --> HISTORY
    EDCOMP --> TOPMENUWND
    EDCOMP --> COMPONENTSWND
    EDCOMP --> GENERALWND
    EDCOMP --> GRAPHICSWND
    EDCOMP --> CAMERAWND
    EDCOMP --> MATERIALPICKERWND
    EDCOMP --> PAINTTOOLWND
    EDCOMP --> CONTENTBROWSERWND
    EDCOMP --> HOTKEYS
```

**Sources:** [Editor/Editor.h:256-275](), [Editor/Editor.h:16-254]()

### Editor Class

The `Editor` class manages the application lifecycle and provides hot-reloading capabilities:

| Member | Type | Purpose |
|--------|------|---------|
| `renderComponent` | `EditorComponent` | Main editor component |
| `config` | `wi::config::File` | Persistent configuration |
| `exit_requested` | `bool` | Exit flag for save checks |

Key methods:
- `Initialize()`: Sets up the editor, loads configuration, creates GUI
- `HotReload()`: Checks and reloads shaders and resources if modified
- `Exit()`: Checks for unsaved changes before exiting
- `KeepRunning()`: Returns whether the main loop should continue

**Sources:** [Editor/Editor.h:256-275](), [Editor/Editor.cpp:307-387]()

### EditorComponent Class

`EditorComponent` extends `wi::RenderPath2D` and contains all editor functionality:

| Member | Type | Purpose |
|--------|------|---------|
| `scenes` | `wi::vector<std::unique_ptr<EditorScene>>` | Multiple scene tabs |
| `current_scene` | `int` | Active scene index |
| `renderPath` | `std::unique_ptr<wi::RenderPath3D>` | 3D rendering pipeline |
| `translator` | `Translator` | Transform manipulation gizmo |
| `componentsWnd` | `ComponentsWindow` | Entity tree and properties |
| `viewport3D` | `wi::graphics::Viewport` | 3D view bounds |

**Sources:** [Editor/Editor.h:17-254]()

---

## Scene Management

The editor supports multiple simultaneous scenes through scene tabs. Each scene is represented by an `EditorScene` structure containing the scene data, camera state, and undo history.

```mermaid
graph LR
    subgraph "EditorComponent"
        SCENES["wi::vector&lt;EditorScene&gt;<br/>scenes"]
        CURRENT["int current_scene"]
    end
    
    subgraph "EditorScene Structure"
        PATH["std::string path<br/>File path"]
        SCENE["wi::scene::Scene scene<br/>ECS data"]
        CAMERA["CameraComponent camera"]
        CAMTRANSFORM["TransformComponent camera_transform"]
        HISTORY["wi::vector&lt;Archive&gt; history<br/>Undo stack"]
        HISTORYPOS["int historyPos"]
        UNSAVED["bool has_unsaved_changes"]
        TABBUTTONS["gui::Button tabSelectButton<br/>gui::Button tabCloseButton"]
    end
    
    SCENES --> CURRENT
    SCENES --> PATH
    SCENES --> SCENE
    SCENES --> CAMERA
    SCENES --> CAMTRANSFORM
    SCENES --> HISTORY
    SCENES --> HISTORYPOS
    SCENES --> UNSAVED
    SCENES --> TABBUTTONS
```

**Sources:** [Editor/Editor.h:204-218]()

### EditorScene Structure

Each `EditorScene` encapsulates a complete editing session:

| Member | Type | Purpose |
|--------|------|---------|
| `path` | `std::string` | File path if saved |
| `scene` | `wi::scene::Scene` | ECS scene data |
| `camera` | `CameraComponent` | Editor camera |
| `camera_transform` | `TransformComponent` | Camera position/rotation |
| `history` | `wi::vector<wi::Archive>` | Undo/redo snapshots |
| `historyPos` | `int` | Current position in history |
| `has_unsaved_changes` | `bool` | Modified flag |
| `tabSelectButton` | `wi::gui::Button` | Scene tab button |
| `tabCloseButton` | `wi::gui::Button` | Close tab button |

**Sources:** [Editor/Editor.h:204-218]()

### Scene Tab Operations

Key methods for managing multiple scenes:

- `NewScene()`: Creates a new untitled scene tab
- `SetCurrentScene(int index)`: Switches to a different scene tab
- `RefreshSceneList()`: Updates tab buttons after scene changes
- `CheckUnsavedChanges(int scene_index)`: Prompts user to save before closing

**Sources:** [Editor/Editor.h:221-228](), [Editor/Editor.cpp:1227-1382]()

---

## History and Undo System

The editor implements comprehensive undo/redo functionality using `wi::Archive` to serialize operation snapshots. Each operation type is recorded with before/after states.

```mermaid
graph TB
    subgraph "History Recording"
        ADVANCEHISTORY["AdvanceHistory()"]
        RECORDSELECTION["RecordSelection()"]
        RECORDENTITY["RecordEntity()"]
    end
    
    subgraph "History Operation Types"
        HISTORYOP_TRANSLATOR["HISTORYOP_TRANSLATOR<br/>Transform changes"]
        HISTORYOP_SELECTION["HISTORYOP_SELECTION<br/>Selection changes"]
        HISTORYOP_ADD["HISTORYOP_ADD<br/>Entity creation"]
        HISTORYOP_DELETE["HISTORYOP_DELETE<br/>Entity deletion"]
        HISTORYOP_COMPONENT_DATA["HISTORYOP_COMPONENT_DATA<br/>Property changes"]
        HISTORYOP_PAINTTOOL["HISTORYOP_PAINTTOOL<br/>Paint operations"]
    end
    
    subgraph "History Storage"
        HISTORY["EditorScene::history<br/>wi::vector&lt;Archive&gt;"]
        HISTORYPOS["EditorScene::historyPos<br/>Current position"]
    end
    
    subgraph "History Playback"
        CONSUMEHISTORYOP["ConsumeHistoryOperation(bool undo)"]
        UNDO["Undo action (Ctrl+Z)"]
        REDO["Redo action (Ctrl+Y)"]
    end
    
    ADVANCEHISTORY --> RECORDSELECTION
    ADVANCEHISTORY --> RECORDENTITY
    RECORDSELECTION --> HISTORY
    RECORDENTITY --> HISTORY
    ADVANCEHISTORY --> HISTORYOP_TRANSLATOR
    ADVANCEHISTORY --> HISTORYOP_SELECTION
    ADVANCEHISTORY --> HISTORYOP_ADD
    ADVANCEHISTORY --> HISTORYOP_DELETE
    ADVANCEHISTORY --> HISTORYOP_COMPONENT_DATA
    ADVANCEHISTORY --> HISTORYOP_PAINTTOOL
    HISTORY --> HISTORYPOS
    HISTORYPOS --> CONSUMEHISTORYOP
    CONSUMEHISTORYOP --> UNDO
    CONSUMEHISTORYOP --> REDO
```

**Sources:** [Editor/Editor.h:162-179](), [Editor/Editor.cpp:2185-2458]()

### History Operation Types

The `HistoryOperationType` enum defines what kind of operation was recorded:

| Operation Type | Purpose | Data Stored |
|----------------|---------|-------------|
| `HISTORYOP_TRANSLATOR` | Transform tool changes | Before/after transform matrices |
| `HISTORYOP_SELECTION` | Selection changes | Selected entity lists |
| `HISTORYOP_ADD` | Entity creation | New entity data |
| `HISTORYOP_DELETE` | Entity deletion | Deleted entity data |
| `HISTORYOP_COMPONENT_DATA` | Component edits | Component state snapshots |
| `HISTORYOP_PAINTTOOL` | Paint tool strokes | Vertex color/texture changes |

**Sources:** [Editor/Editor.h:162-171]()

### Recording Operations

To record an operation:

1. Call `AdvanceHistory()` to create a new archive and move the history position forward
2. Write operation type to the archive
3. Call `RecordSelection()` to save current selection state
4. Call `RecordEntity()` to serialize affected entities
5. Perform the operation
6. Call `RecordSelection()` and `RecordEntity()` again to save post-operation state

**Sources:** [Editor/Editor.cpp:2185-2218](), [Editor/Editor.cpp:2133-2183]()

### Undo/Redo Execution

`ConsumeHistoryOperation(bool undo)` reads archives from the history stack and applies them:

- Undo: Decrements `historyPos`, reads operation type, restores "before" state
- Redo: Reads operation type, restores "after" state, increments `historyPos`

**Sources:** [Editor/Editor.cpp:2220-2458]()

---

## Hotkey System

The editor provides a comprehensive hotkey system using an `EditorActions` enum mapped to `HotkeyInfo` structures that specify key bindings with modifiers.

```mermaid
graph LR
    subgraph "Hotkey Definition"
        EDITORACTIONS["EditorActions enum"]
        HOTKEYACTIONS["HotkeyInfo hotkeyActions[]<br/>Static array"]
    end
    
    subgraph "HotkeyInfo Structure"
        BUTTON["wi::input::BUTTON button"]
        PRESS["bool press<br/>Press vs hold"]
        CTRL["bool control"]
        SHIFT["bool shift"]
    end
    
    subgraph "Hotkey Checking"
        CHECKINPUT["CheckInput(EditorActions)"]
        GETINPUTSTRING["GetInputString(EditorActions)"]
    end
    
    subgraph "Hotkey Remapping"
        CONFIG["config file [hotkeys]"]
        HOTKEYREMAP["HotkeyRemap()"]
    end
    
    EDITORACTIONS --> HOTKEYACTIONS
    HOTKEYACTIONS --> BUTTON
    HOTKEYACTIONS --> PRESS
    HOTKEYACTIONS --> CTRL
    HOTKEYACTIONS --> SHIFT
    HOTKEYACTIONS --> CHECKINPUT
    HOTKEYACTIONS --> GETINPUTSTRING
    CONFIG --> HOTKEYREMAP
    HOTKEYREMAP --> HOTKEYACTIONS
```

**Sources:** [Editor/Editor.cpp:53-194]()

### EditorActions Enum

Common editor actions with default key bindings:

| Action | Default Binding | Purpose |
|--------|----------------|---------|
| `MOVE_CAMERA_FORWARD` | W | Move camera forward |
| `MOVE_CAMERA_BACKWARD` | S | Move camera backward |
| `MOVE_CAMERA_LEFT` | A | Move camera left |
| `MOVE_CAMERA_RIGHT` | D | Move camera right |
| `DUPLICATE_ENTITY` | Ctrl+D | Duplicate selected entities |
| `SELECT_ALL_ENTITIES` | Ctrl+A | Select all entities |
| `DESELECT_ALL_ENTITIES` | Escape | Clear selection |
| `UNDO_ACTION` | Ctrl+Z | Undo last operation |
| `REDO_ACTION` | Ctrl+Y | Redo operation |
| `COPY_ACTION` | Ctrl+C | Copy to clipboard |
| `PASTE_ACTION` | Ctrl+V | Paste from clipboard |
| `DELETE_ACTION` | Delete | Delete selected entities |
| `SAVE_SCENE` | Ctrl+S | Save current scene |
| `SCREENSHOT` | F3 | Take screenshot |
| `WIREFRAME_MODE` | Ctrl+W | Toggle wireframe |

**Sources:** [Editor/Editor.cpp:53-158]()

### HotkeyInfo Structure

Each hotkey binding specifies:

```cpp
struct HotkeyInfo {
    wi::input::BUTTON button;  // Key or mouse button
    bool press;                 // true = trigger on press, false = hold
    bool control;               // Requires Ctrl modifier
    bool shift;                 // Requires Shift modifier
};
```

**Sources:** [Editor/Editor.cpp:114-120]()

### Hotkey Remapping

Hotkeys can be customized through the config file `[hotkeys]` section. The `HotkeyRemap()` function reads the config and updates the `hotkeyActions` array. Format: `ACTION_NAME = [CTRL +] [SHIFT +] KEY`

**Sources:** [Editor/Editor.cpp:195-305]()

---

## File Operations

The editor supports loading and saving scenes, as well as importing various model formats.

```mermaid
graph TB
    subgraph "File Type Detection"
        FILETYPES["wi::unordered_map&lt;string, FileType&gt;<br/>filetypes"]
        FILETYPE_WISCENE["WISCENE<br/>Native format"]
        FILETYPE_GLTF["GLTF/GLB/VRM/VRMA"]
        FILETYPE_OBJ["OBJ"]
        FILETYPE_LUA["LUA scripts"]
        FILETYPE_IMAGE["IMAGE"]
        FILETYPE_VIDEO["VIDEO"]
        FILETYPE_SOUND["SOUND"]
    end
    
    subgraph "Open Operations"
        OPEN["Open(string filename)"]
        FILEDIALOG["wi::helper::FileDialog()"]
        IMPORT_MODEL["ImportModel_GLTF/OBJ"]
        LOAD_SCENE["Scene::Serialize(Archive)"]
    end
    
    subgraph "Save Operations"
        SAVE["Save(string filename)"]
        SAVEAS["SaveAs()"]
        SAVEMODE["saveModeComboBox<br/>EMBED/NO_EMBEDDING"]
        SAVECOMPRESSED["saveCompressionCheckBox"]
    end
    
    subgraph "Recent Files"
        RECENTFILES["recentFilenames<br/>wi::vector&lt;string&gt;"]
        RECENTFOLDERS["recentFolders<br/>wi::vector&lt;string&gt;"]
        REGISTERRECENT["RegisterRecentlyUsed()"]
    end
    
    FILETYPES --> FILETYPE_WISCENE
    FILETYPES --> FILETYPE_GLTF
    FILETYPES --> FILETYPE_OBJ
    FILETYPES --> FILETYPE_LUA
    FILETYPES --> FILETYPE_IMAGE
    FILETYPES --> FILETYPE_VIDEO
    FILETYPES --> FILETYPE_SOUND
    FILEDIALOG --> FILETYPES
    FILEDIALOG --> OPEN
    OPEN --> FILETYPE_WISCENE
    OPEN --> FILETYPE_GLTF
    OPEN --> FILETYPE_OBJ
    FILETYPE_WISCENE --> LOAD_SCENE
    FILETYPE_GLTF --> IMPORT_MODEL
    FILETYPE_OBJ --> IMPORT_MODEL
    OPEN --> REGISTERRECENT
    SAVE --> SAVEMODE
    SAVE --> SAVECOMPRESSED
    SAVEAS --> SAVE
    REGISTERRECENT --> RECENTFILES
    REGISTERRECENT --> RECENTFOLDERS
```

**Sources:** [Editor/Editor.cpp:21-51](), [Editor/Editor.cpp:2460-2744]()

### File Type Registry

The editor maintains a map of file extensions to `FileType` enum values for dispatch:

```cpp
static wi::unordered_map<std::string, FileType> filetypes = {
    {"LUA", FileType::LUA},
    {"WISCENE", FileType::WISCENE},
    {"OBJ", FileType::OBJ},
    {"GLTF", FileType::GLTF},
    {"GLB", FileType::GLB},
    // ... additional types registered at runtime
};
```

**Sources:** [Editor/Editor.cpp:21-51](), [Editor/Editor.cpp:353-367]()

### Opening Files

The `Open()` method handles various file types:

1. Detects file type from extension
2. For `.wiscene` files: Deserializes using `wi::Archive`
3. For model files (`.gltf`, `.glb`, `.obj`): Calls appropriate importer from `ModelImporter.h`
4. For script files (`.lua`): Executes the script
5. Updates recent files list

**Sources:** [Editor/Editor.cpp:2460-2682]()

### Saving Files

The `Save()` method serializes the current scene:

1. Checks `saveModeComboBox` for embedding mode (`EMBED_FILE_DATA` vs `NO_EMBEDDING`)
2. Checks `saveCompressionCheckBox` for compression
3. Creates `wi::Archive` in write mode
4. Serializes scene using `Scene::Serialize()`
5. Saves archive to file
6. Clears unsaved changes flag

**Sources:** [Editor/Editor.cpp:2684-2744](), [Editor/GeneralWindow.cpp:294-317]()

### Recent Files Tracking

The editor tracks recently used files and folders:

- `recentFilenames`: Up to `maxRecentFilenames` (10) file paths
- `recentFolders`: Up to `maxRecentFolders` (8) folder paths
- Displayed in `ContentBrowserWindow` for quick access

**Sources:** [Editor/Editor.h:181-185](), [Editor/Editor.cpp:2746-2789]()

---

## Transform Tools (Translator)

The `Translator` class provides interactive 3D gizmos for manipulating object transforms. It supports translation, rotation, and scaling modes with axis constraints and snapping.

```mermaid
graph TB
    subgraph "Translator Modes"
        ISTRANSLATOR["isTranslator<br/>Move mode"]
        ISROTATOR["isRotator<br/>Rotate mode"]
        ISSCALATOR["isScalator<br/>Scale mode"]
    end
    
    subgraph "Translator State"
        STATE["TRANSLATOR_STATE<br/>Current axis/plane"]
        IDLE["TRANSLATOR_IDLE"]
        X["TRANSLATOR_X"]
        Y["TRANSLATOR_Y"]
        Z["TRANSLATOR_Z"]
        XY["TRANSLATOR_XY"]
        XZ["TRANSLATOR_XZ"]
        YZ["TRANSLATOR_YZ"]
        XYZ["TRANSLATOR_XYZ"]
    end
    
    subgraph "Selection Management"
        SELECTED["selected<br/>wi::vector&lt;PickResult&gt;"]
        SELECTEDLOOKUP["selectedEntitiesLookup<br/>Fast lookup set"]
        SELECTEDNONRECURSIVE["selectedEntitiesNonRecursive<br/>Exclude children"]
    end
    
    subgraph "Transform Operations"
        PRETRANSLATE["PreTranslate()<br/>Capture start state"]
        UPDATE["Update()<br/>Compute interaction"]
        POSTTRANSLATE["PostTranslate()<br/>Apply transforms"]
    end
    
    subgraph "Snapping"
        TRANSLATE_SNAP["translate_snap"]
        ROTATE_SNAP["rotate_snap"]
        SCALE_SNAP["scale_snap"]
    end
    
    ISTRANSLATOR --> UPDATE
    ISROTATOR --> UPDATE
    ISSCALATOR --> UPDATE
    STATE --> IDLE
    STATE --> X
    STATE --> Y
    STATE --> Z
    STATE --> XY
    STATE --> XZ
    STATE --> YZ
    STATE --> XYZ
    SELECTED --> PRETRANSLATE
    SELECTEDLOOKUP --> PRETRANSLATE
    SELECTEDNONRECURSIVE --> POSTTRANSLATE
    PRETRANSLATE --> UPDATE
    UPDATE --> STATE
    UPDATE --> POSTTRANSLATE
    TRANSLATE_SNAP --> UPDATE
    ROTATE_SNAP --> UPDATE
    SCALE_SNAP --> UPDATE
```

**Sources:** [Editor/Translator.h:3-84](), [Editor/Translator.cpp:107-458]()

### Translator Modes

The translator operates in one of three modes:

| Mode | Property | Behavior |
|------|----------|----------|
| Translate | `isTranslator` | Move objects along axes or planes |
| Rotate | `isRotator` | Rotate objects around axes |
| Scale | `isScalator` | Scale objects along axes |

Toggle between modes using buttons or hotkeys (1, 2, 3).

**Sources:** [Editor/Translator.h:55-71](), [Editor/Editor.cpp:922-955]()

### Translator State

During interaction, the `TRANSLATOR_STATE` enum indicates which axis or plane is being manipulated:

- `TRANSLATOR_IDLE`: No interaction
- `TRANSLATOR_X/Y/Z`: Single axis constraint
- `TRANSLATOR_XY/XZ/YZ`: Planar constraint
- `TRANSLATOR_XYZ`: Free manipulation (rotation only)

**Sources:** [Editor/Translator.h:38-48](), [Editor/Translator.cpp:156-243]()

### Transform Process

1. **PreTranslate()**: Called when selection changes
   - Computes bounding center of selected entities
   - Stores initial transform state in `transform_start`
   - Stores matrices in `matrices_start`
   - Filters entities to exclude recursive children

2. **Update()**: Called each frame
   - Casts ray from mouse position
   - Determines which axis/plane is hovered
   - Updates `state` based on interaction
   - Computes transform delta based on mode

3. **PostTranslate()**: Called after interaction
   - Applies computed transforms to selected entities
   - Updates transforms recursively for hierarchies
   - Handles snapping if enabled

**Sources:** [Editor/Translator.cpp:460-637](), [Editor/Translator.cpp:107-458]()

### Snapping

Snap values can be configured per mode:

- `translate_snap`: Distance in world units (e.g., 1.0)
- `rotate_snap`: Angle in radians (default: π/4 = 45°)
- `scale_snap`: Scale multiplier (e.g., 1.0)

**Sources:** [Editor/Translator.h:32-34](), [Editor/GeneralWindow.cpp:399-469]()

---

## Editor Features

### Selection System

The editor maintains selection state with several data structures:

- `translator.selected`: All selected picks with entity and subsetIndex
- `translator.selectedEntitiesLookup`: Fast O(1) lookup for membership testing
- `translator.selectedEntitiesNonRecursive`: Entities excluding recursive children
- `selectAll`/`selectAllStorage`: Select-all toggle and storage

Selection methods:
- `ClearSelected()`: Clears all selections
- `AddSelected(Entity)`: Adds entity to selection
- `IsSelected(Entity)`: Checks if entity is selected

**Sources:** [Editor/Editor.h:147-152](), [Editor/Editor.cpp:1384-1585]()

### Camera Control

Editor camera is freely movable with configurable controls:

| Control | Default | Purpose |
|---------|---------|---------|
| W/S | Forward/Back | Camera movement |
| A/D | Left/Right | Camera strafe |
| Q/E | Down/Up | Camera vertical |
| Right Mouse | Hold + Drag | Free look |
| Scroll | Wheel | Zoom in/out |
| F | Key | Focus on selection |

The camera state is saved per `EditorScene`.

**Sources:** [Editor/Editor.cpp:3031-3235]()

### Viewport Management

The editor maintains separate viewport and scissor rectangles for the 3D view:

- `viewport3D`: Defines 3D rendering area
- `viewport3D_hitbox`: Used for mouse picking
- `ResizeViewport3D()`: Adjusts viewport based on layout

**Sources:** [Editor/Editor.h:107-109](), [Editor/Editor.cpp:1008-1039]()

### Entity Highlighting

Selected and hovered entities are visually highlighted:

- `rt_selectionOutline[2]`: Render targets for outline effect
- `selectionColor`/`selectionColor2`: Outline colors
- `inactiveEntityColor`: Color for unselected entities
- `hoveredEntityColor`: Color for hovered entity
- Stencil-based outlining with blur passes

**Sources:** [Editor/Editor.h:115-131](), [Editor/Editor.cpp:4021-4152]()

### Content Browser

The `ContentBrowserWindow` provides quick access to assets:

- Recently used files
- Content folders (models, scripts)
- Recent folders
- File type icons and previews

**Sources:** [Editor/ContentBrowserWindow.cpp:1-380]()

### Hot Reload

The editor supports hot-reloading of shaders and resources:

- `HotReload()`: Checks for file modifications
- `wi::shadercompiler::CheckRegisteredShadersOutdated()`: Shader changes
- `wi::resourcemanager::CheckResourcesOutdated()`: Resource changes
- Reloads automatically when changes detected

**Sources:** [Editor/Editor.cpp:389-434]()

### Configuration Persistence

The `wi::config::File` stores editor settings:

- Window layouts and sizes
- Theme selection
- Hotkey mappings
- Recent files/folders
- Rendering options
- Camera settings

Changes are committed on exit: `config.Commit()`

**Sources:** [Editor/Editor.h:260](), [Editor/Editor.cpp:307-368]()

---

## Integration with Rendering

The editor integrates with the rendering pipeline through `RenderPath3D`:

```mermaid
graph TB
    subgraph "EditorComponent"
        RENDERPATH["std::unique_ptr&lt;RenderPath3D&gt;<br/>renderPath"]
        VIEWPORT3D["Viewport viewport3D"]
    end
    
    subgraph "Rendering Pipeline"
        UPDATE["Update(float dt)"]
        PRERENDER["PreRender()"]
        RENDER["Render()"]
        COMPOSE["Compose(CommandList)"]
    end
    
    subgraph "Editor Rendering"
        SCENE_RENDER["Scene rendering in viewport"]
        OUTLINE_RENDER["Selection outline"]
        TRANSLATOR_RENDER["Translator gizmo"]
        DUMMY_RENDER["Reference dummy"]
        DEBUG_RENDER["Debug visualizers"]
        GUI_RENDER["GUI overlay"]
    end
    
    RENDERPATH --> UPDATE
    UPDATE --> PRERENDER
    PRERENDER --> RENDER
    RENDER --> COMPOSE
    VIEWPORT3D --> SCENE_RENDER
    SCENE_RENDER --> OUTLINE_RENDER
    OUTLINE_RENDER --> TRANSLATOR_RENDER
    TRANSLATOR_RENDER --> DUMMY_RENDER
    DUMMY_RENDER --> DEBUG_RENDER
    DEBUG_RENDER --> GUI_RENDER
```

**Sources:** [Editor/Editor.h:90-105](), [Editor/Editor.cpp:3508-4584]()

### Render Flow

1. **Update()**: Updates scene, camera, translator, GUI
2. **PreRender()**: Prepares rendering state, updates render path
3. **Render()**: Renders scene to viewport, selection outlines, gizmos
4. **Compose()**: Composes final output with GUI overlay

**Sources:** [Editor/Editor.cpp:99-105](), [Editor/Editor.cpp:3508-4584]()

### Custom Rendering Features

The editor adds several visual aids:

- Selection outlines using stencil buffer
- Translator gizmo with custom geometry
- Dummy visualizer for scale reference
- Debug rendering (bones, emitters, colliders)
- Metadata dummies for non-visual entities

**Sources:** [Editor/Editor.cpp:4021-4444]()

---

