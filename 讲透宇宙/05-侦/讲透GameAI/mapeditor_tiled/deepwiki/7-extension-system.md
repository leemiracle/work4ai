<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 7 Extension System · fetched 2026-11-12 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/scripting-doc/index.d.ts
- qbs/imports/PythonProbe.qbs
- src/plugins/python/.gitignore
- src/plugins/python/python.qbs
- src/plugins/python/pythonbind.cpp
- src/plugins/python/pythonplugin.cpp
- src/plugins/python/pythonplugin.h
- src/plugins/python/qtbinding.py
- src/plugins/python/scripts/fotf.py
- src/plugins/python/scripts/lib/cpystruct.py
- src/plugins/python/scripts/lib/lbm.py
- src/plugins/python/scripts/lib/mappy_types.py
- src/plugins/python/scripts/lib/utils.py
- src/plugins/python/scripts/mappy.py
- src/plugins/python/scripts/pk2.py
- src/plugins/python/scripts/zst.py
- src/plugins/python/tiledbinding.py
- src/tiled/editablelayer.cpp
- src/tiled/editablelayer.h
- src/tiled/editablemap.cpp
- src/tiled/editablemap.h
- src/tiled/editablemapobject.cpp
- src/tiled/editablemapobject.h
- src/tiled/editabletile.cpp
- src/tiled/editabletile.h
- src/tiled/editabletileset.cpp
- src/tiled/editabletileset.h
- src/tiled/libtilededitor.qbs
- src/tiled/scriptmanager.cpp
- src/tiled/scriptmanager.h
- src/tiled/scriptmodule.cpp
- src/tiled/scriptmodule.h

</details>



Tiled's extension system supports two distinct mechanisms for extending the editor: **JavaScript scripting** (via an embedded QML/JS engine) and **C++ or Python plugins** (loaded as shared libraries). Together these allow adding custom file formats, tools, actions, and automation.

For details on the JavaScript scripting API, see page 7.1 (Scripting API). For details on C++ and Python plugins, see page 7.2 (Plugin System).

## Overview

The extension system enables:
- Custom actions and keyboard shortcuts
- Custom map and tileset file formats (read/write)
- Custom interactive tools in the map editor
- UI additions (dialogs, menu items)
- Reactive automation via signals (asset created, saved, etc.)
- Programmatic manipulation of maps, tilesets, layers, and objects

### Extension System Architecture

The core of the scripting system is the `ScriptManager` singleton, which manages a `QQmlEngine` and exposes Tiled's API via a `ScriptModule` instance registered as the global `tiled` object. C++ and Python plugins are loaded separately via `PluginManager`.

**Extension System — Key Classes and Relationships**

```mermaid
graph TD
    subgraph "src/tiled (scripting)"
        SM["ScriptManager\n(scriptmanager.cpp)"]
        SMod["ScriptModule\n(scriptmodule.cpp)"]
        QQml["QQmlEngine"]
        tiledGlobal["global: tiled"]
    end

    subgraph "User JS Extensions"
        JSFiles[".js / .mjs files"]
        ScriptedAction["ScriptedAction\n(scriptedaction.cpp)"]
        ScriptedMapFormat["ScriptedMapFormat\n(scriptedfileformat.cpp)"]
        ScriptedTool["ScriptedTool\n(scriptedtool.cpp)"]
    end

    subgraph "C++ / Python Plugins"
        PM["PluginManager"]
        PythonPlugin["PythonPlugin\n(pythonplugin.cpp)"]
        NativePlugins["Native MapFormat / TilesetFormat"]
    end

    SM --> QQml
    SM --> SMod
    QQml --> tiledGlobal
    SMod --> tiledGlobal
    JSFiles --> tiledGlobal
    tiledGlobal --> ScriptedAction
    tiledGlobal --> ScriptedMapFormat
    tiledGlobal --> ScriptedTool
    PM --> PythonPlugin
    PM --> NativePlugins
    PythonPlugin --> PM
```

Sources: [src/tiled/scriptmanager.cpp:100-153](), [src/tiled/scriptmanager.cpp:367-418](), [src/tiled/scriptmodule.cpp:57-75](), [src/plugins/python/pythonplugin.h:55-80]()

## Using Extensions

### Extension Locations

`ScriptManager` loads scripts from two primary locations:

| Location | Source |
|---|---|
| User extensions directory (e.g. `~/.config/tiled/extensions`) | Resolved from `Preferences::configLocation()` |
| Project extensions directory | Specified per-project; stored in `Project::mExtensionsPath` |

For each directory on the extensions path:
- Script files (`*.js`, `*.mjs`) at the top level are loaded directly.
- Each subdirectory is also scanned and treated as a separate extension.

The extension search paths are also registered as Qt search paths under the `ext:` prefix, allowing scripts to reference assets using `ext:icon.png`.

Sources: [src/tiled/scriptmanager.cpp:146-153](), [src/tiled/scriptmanager.cpp:260-298](), [src/tiled/scriptmanager.cpp:436-473]()

### Enabling Project Extensions

For security reasons, project extensions are disabled by default. When a project has an `mExtensionsPath` set and that path exists, `ScriptManager::refreshExtensionsPaths()` checks whether the project file is listed in the `Scripting/EnabledProjects` preference. If not, the project's extensions are suppressed and a `projectExtensionsSuppressedChanged` signal is emitted.

To enable project extensions, the user must explicitly grant permission (stored persistently in preferences). `ScriptManager::enableProjectExtensions()` adds the current project's file name to the enabled list.

Sources: [src/tiled/scriptmanager.cpp:436-488]()

### Extension Loading Process

**ScriptManager Initialization and Extension Loading**

```mermaid
sequenceDiagram
    participant SM as "ScriptManager"
    participant FS as "FileSystemWatcher"
    participant QE as "QQmlEngine"
    participant SMod as "ScriptModule"

    SM->>QE: "new QQmlEngine"
    SM->>SMod: "new ScriptModule"
    SM->>QE: "globalObject.setProperty(\"tiled\", ScriptModule)"
    SM->>QE: "Register: TileMap, Tileset, TileLayer, ... (meta-objects)"
    SM->>SM: "registerBase64 / registerDialog / registerFile / ..."
    SM->>SM: "loadExtensions()"

    loop "for each extensionPath"
        SM->>SM: "loadExtension(path)"
        SM->>FS: "mWatcher.addPath(path)"
        loop "for each *.js / *.mjs"
            SM->>SM: "evaluateFileOrLoadModule(file)"
            SM->>FS: "mWatcher.addPath(file)"
        end
    end

    Note over SM,FS: "File changes trigger scriptFilesChanged() → reset()"
```

When a watched file changes, `ScriptManager::scriptFilesChanged()` triggers `reset()`, which tears down and re-creates the engine and reloads all extensions. A `mResetTimer` (500 ms one-shot) coalesces rapid file-system events.

Sources: [src/tiled/scriptmanager.cpp:100-107](), [src/tiled/scriptmanager.cpp:260-298](), [src/tiled/scriptmanager.cpp:344-418](), [src/tiled/scriptmanager.cpp:430-434]()

## Scripting API

The JavaScript API is exposed through the global `tiled` object, which is an instance of `ScriptModule`. Full API details are in page 7.1; the table below summarizes the major capability groups.

**`ScriptModule` (`tiled` global) — API Surface**

```mermaid
graph TD
    tiledGlobal["ScriptModule\n(global: tiled)"]

    tiledGlobal --> AssetAccess["Asset Access\nactiveAsset, openAssets\nopen(), close(), reload()"]
    tiledGlobal --> Registration["Extension Registration\nregisterAction(id, cb)\nregisterMapFormat(name, obj)\nregisterTilesetFormat(name, obj)\nregisterTool(name, obj)\nextendMenu(id, items)"]
    tiledGlobal --> Dialogs["UI Interaction\nalert(), confirm(), prompt()\npromptOpenFile(), promptSaveFile()\nlog(), warn(), error()"]
    tiledGlobal --> Events["Signals\nassetCreated, assetOpened\nassetAboutToBeSaved, assetSaved\nassetAboutToBeClosed\nactiveAssetChanged"]
    tiledGlobal --> Utilities["Utilities\nfilePath(), objectRef()\ncolor(), cursor()\ncompress(), decompress()\nversionLessThan()"]
```

Sources: [src/tiled/scriptmodule.h:52-209](), [docs/scripting-doc/index.d.ts:1-20]()

### Editable Object Hierarchy

Scripts interact with maps, tilesets, layers, and objects through a hierarchy of "Editable" wrapper classes. These wrappers provide undo/redo integration—modifications push commands onto `MapDocument`'s or `TilesetDocument`'s undo stack.

**Editable Wrapper Class Hierarchy**

```mermaid
graph TD
    EditableObject["EditableObject\n(editableobject.h)"]
    EditableAsset["EditableAsset\n(editableasset.h)"]
    EditableMap["EditableMap\n(editablemap.h)\nJS: TileMap"]
    EditableTileset["EditableTileset\n(editabletileset.h)\nJS: Tileset"]
    EditableLayer["EditableLayer\n(editablelayer.h)\nJS: Layer"]
    EditableTileLayer["EditableTileLayer\nJS: TileLayer"]
    EditableObjectGroup["EditableObjectGroup\nJS: ObjectGroup"]
    EditableImageLayer["EditableImageLayer\nJS: ImageLayer"]
    EditableGroupLayer["EditableGroupLayer\nJS: GroupLayer"]
    EditableTile["EditableTile\n(editabletile.h)\nJS: Tile"]
    EditableMapObject["EditableMapObject\n(editablemapobject.h)\nJS: MapObject"]

    EditableObject --> EditableAsset
    EditableObject --> EditableLayer
    EditableObject --> EditableTile
    EditableObject --> EditableMapObject
    EditableAsset --> EditableMap
    EditableAsset --> EditableTileset
    EditableLayer --> EditableTileLayer
    EditableLayer --> EditableObjectGroup
    EditableLayer --> EditableImageLayer
    EditableLayer --> EditableGroupLayer
```

Sources: [src/tiled/editablemap.h:39-120](), [src/tiled/editabletileset.h:34-120](), [src/tiled/editablelayer.h:28-95](), [src/tiled/editabletile.h:30-90](), [src/tiled/editablemapobject.h:28-100]()

## Creating Extensions

### Summary of Registration Points

Scripts register extensions by calling methods on the `tiled` (`ScriptModule`) object. The table below shows the three primary registration methods and what they produce internally.

| Method | Internal class created | Stored in `ScriptModule` |
|---|---|---|
| `tiled.registerAction(id, callback)` | `ScriptedAction` | `mRegisteredActions` |
| `tiled.registerMapFormat(name, obj)` | `ScriptedMapFormat` | `mRegisteredMapFormats` |
| `tiled.registerTilesetFormat(name, obj)` | `ScriptedTilesetFormat` | `mRegisteredTilesetFormats` |
| `tiled.registerTool(name, obj)` | `ScriptedTool` | `mRegisteredTools` |

Sources: [src/tiled/scriptmodule.h:195-199](), [src/tiled/scriptmodule.cpp:399-470]()

### Custom Actions

`tiled.registerAction(id, callback)` creates a `ScriptedAction` and registers it with `ActionManager`. The returned action object can be configured and then placed in menus via `tiled.extendMenu()`.

```javascript
let action = tiled.registerAction("MyAction", function() {
    tiled.log("triggered");
});
action.text = "My Action";
action.shortcut = "Ctrl+Alt+M";
tiled.extendMenu("Edit", [{ action: "MyAction" }]);
```

Sources: [src/tiled/scriptmodule.cpp:399-425](), [src/tiled/scriptmodule.cpp:529-579]()

### Custom File Formats

`tiled.registerMapFormat(shortName, object)` and `tiled.registerTilesetFormat(shortName, object)` accept a JS object with `name`, `extension`, and optionally `read` and/or `write` functions. The capabilities (read/write) are inferred from which functions are present. See page 7.1 for the full format object specification.

```javascript
tiled.registerMapFormat("myformat", {
    name: "My Format",
    extension: "myf",
    read: function(fileName) { /* return TileMap */ },
    write: function(map, fileName) { /* write file */ }
});
```

Sources: [src/tiled/scriptmodule.cpp:427-453]()

### Custom Tools

`tiled.registerTool(name, object)` wraps a JS object as a `ScriptedTool`. The object can implement lifecycle callbacks (`activated`, `deactivated`) and pointer event handlers (`mousePressed`, `mouseReleased`, `mouseMoved`, `mouseDoubleClicked`). See page 7.1 for the full tool object specification.

```javascript
tiled.registerTool("MyTool", {
    name: "My Tool",
    activated: function() { tiled.log("on"); },
    mousePressed: function(button, x, y, modifiers) { }
});
```

Sources: [src/tiled/scriptmodule.cpp:455-470]()

### Event Handling

`ScriptModule` emits Qt signals that scripts can connect to using `.connect()`.

```javascript
tiled.assetAboutToBeSaved.connect(function(asset) {
    tiled.log("Saving: " + asset.fileName);
});
tiled.activeAssetChanged.connect(function(asset) {
    if (asset && asset.isTileMap)
        tiled.log("Now editing: " + asset.fileName);
});
```

Sources: [src/tiled/scriptmodule.h:159-169](), [src/tiled/scriptmodule.cpp:712-745]()

## Plugin System

In addition to JS extensions, Tiled supports native C++ plugins (shared libraries) loaded by `PluginManager`, and an embedded **Python plugin** (`PythonPlugin`) that bridges Python scripts into the same `MapFormat`/`TilesetFormat` infrastructure.

| Mechanism | Entry point | Typical use |
|---|---|---|
| C++ plugin | Implements `Tiled::Plugin` interface | Custom formats, deep integration |
| Python plugin | Extends `tiled.Plugin` or `tiled.TilesetPlugin` base class | Custom read/write formats in Python |
| JS extension | Calls `tiled.registerMapFormat()` etc. | Lightweight format handlers, automation |

The Python plugin (`src/plugins/python/pythonplugin.cpp`) embeds a Python interpreter, scans `~/.tiled/` for `*.py` files, and for each script file finds a class inheriting from `PythonScript` (exposed to Python as `tiled.Plugin`) or `PythonTilesetScript` (exposed as `tiled.TilesetPlugin`). These are then registered as `PythonMapFormat` or `PythonTilesetFormat` instances with `PluginManager`.

For full details on the plugin architecture, see page 7.2.

Sources: [src/plugins/python/pythonplugin.h:55-160](), [src/plugins/python/pythonplugin.cpp:49-172]()

## Technical Architecture

### ScriptManager

The `ScriptManager` is a singleton class responsible for:
- Initializing the JavaScript engine (QQmlEngine)
- Loading and evaluating scripts
- Watching script files for changes
- Handling script errors
- Managing the script environment lifecycle

Sources: [src/tiled/scriptmanager.h:43-149](), [src/tiled/scriptmanager.cpp:78-142]()

### ScriptModule

The `ScriptModule` exposes Tiled's API to JavaScript as the global `tiled` object. It:
- Provides access to Tiled's documents and assets
- Registers custom actions, formats, and tools
- Handles events and signals
- Provides utility functions

Sources: [src/tiled/scriptmodule.h:52-203](), [src/tiled/scriptmodule.cpp:57-73]()

### Integration with Tiled

The Extension System integrates with Tiled's document system to provide scripts with access to maps, tilesets, and other resources. This integration allows scripts to observe and modify Tiled's state.

```mermaid
graph TD
    ScriptManager["ScriptManager"]
    ScriptModule["ScriptModule"]
    DocumentManager["DocumentManager"]
    MapDocument["MapDocument"]
    TilesetDocument["TilesetDocument"]
    EditableMap["EditableMap"]
    EditableTileset["EditableTileset"]
    UndoStack["UndoStack"]
    
    ScriptManager --> ScriptModule
    ScriptModule <--> DocumentManager
    DocumentManager --> MapDocument
    DocumentManager --> TilesetDocument
    MapDocument --> EditableMap
    TilesetDocument --> EditableTileset
    EditableMap --> UndoStack
    EditableTileset --> UndoStack
```

Changes made through the Editable objects are recorded on Tiled's undo stack, allowing users to undo/redo changes made by scripts just like any other operation.

Sources: [src/tiled/scriptmodule.cpp:62-72](), [src/tiled/editablemap.cpp:57-62](), [src/tiled/editabletileset.cpp:53-58]()

## Conclusion

The Tiled Extension System provides a powerful way to customize and automate the Tiled Map Editor. With JavaScript extensions, you can add new features, support additional file formats, create custom tools, and automate repetitive tasks. The C++ plugin system offers even more advanced options for extending Tiled's functionality.

For more detailed information on writing scripts with the JavaScript API, see [Scripting API](#7.1).

Sources: [docs/scripting-doc/index.d.ts:1-1292]()

---

