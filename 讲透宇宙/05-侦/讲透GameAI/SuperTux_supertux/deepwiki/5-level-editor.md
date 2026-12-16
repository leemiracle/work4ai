<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 5 Level Editor · fetched 2026-11-12 -->

# Level Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/editor/button_widget.cpp
- src/editor/button_widget.hpp
- src/editor/editor.cpp
- src/editor/editor.hpp
- src/editor/layers_widget.cpp
- src/editor/layers_widget.hpp
- src/editor/overlay_widget.cpp
- src/editor/overlay_widget.hpp
- src/editor/tool_icon.cpp
- src/editor/tool_icon.hpp
- src/editor/toolbox_widget.cpp
- src/editor/toolbox_widget.hpp
- src/supertux/menu/editor_level_select_menu.cpp
- src/supertux/menu/editor_level_select_menu.hpp
- src/supertux/menu/editor_levelset_menu.cpp
- src/supertux/menu/editor_levelset_menu.hpp
- src/supertux/menu/editor_levelset_select_menu.cpp
- src/supertux/menu/editor_levelset_select_menu.hpp
- src/supertux/menu/editor_menu.cpp
- src/supertux/menu/editor_menu.hpp
- src/supertux/menu/editor_objectgroup_menu.cpp
- src/supertux/menu/editor_sectors_menu.cpp
- src/supertux/menu/editor_sectors_menu.hpp
- src/supertux/menu/editor_tilegroup_menu.cpp

</details>



The Level Editor is an integrated development environment within SuperTux that enables game designers to create and modify levels and worldmaps. It provides a comprehensive visual interface for tile and object placement, manipulation of level sectors, live testing, and saving. This page gives a high-level overview of the Level Editor system and links to child pages for detailed documentation of its subcomponents.

## Architecture Overview

The Level Editor is implemented as a specialized `Editor` screen in SuperTux. It encapsulates state and logic for editing a current level (via the `Level` object) and references to the active world and tileset. The editor hosts several key widgets responsible for visual and input handling, coordinating to provide a fluid editing experience.

### Component Architecture Diagram

```mermaid
classDiagram
    Editor "1" *-- "1" Level : edits
    Editor "1" *-- "1" World : references
    Editor "1" *-- "1" TileSet : uses
    Editor "1" *-- "*" Widget : contains
    Editor o-- EditorOverlayWidget : manages
    Editor o-- EditorToolboxWidget : manages
    Editor o-- EditorLayersWidget : manages
    Level *-- "1..*" Sector : contains
    Sector *-- "1..*" TileMap : contains
    Sector *-- "1..*" GameObject : contains
    
    class Editor {
        +draw()
        +update(dt_sec, controller)
        +setup()
        +leave()
        +save_level(filename, switch_file)
        +test_level()
        +undo()
        +redo()
        +select_object(GameObject*)
        +load_sector(name)
        +delete_current_sector()
        +get_level() Level*
        +get_world() World*
        +get_tileset() TileSet*
    }
    
    class EditorOverlayWidget {
        +draw(DrawingContext&)
        +update(dt_sec)
        +input_tile(pos, tile)
        +put_tiles(target_tile, TileSelection*)
        +delete_markers()
    }
    
    class EditorToolboxWidget {
        +draw(DrawingContext&)
        +get_tilebox() EditorTilebox&
        +on_mouse_button_down(button)
        +on_mouse_button_up(button)
    }
    
    class EditorLayersWidget {
        +draw(DrawingContext&)
        +update(dt_sec)
        +get_selected_tilemap() TileMap*
        +add_layer(GameObject*)
    }
```

Sources:  
[src/editor/editor.hpp:19-200](), [src/editor/editor.cpp:90-189](), [src/editor/overlay_widget.hpp:40-180](), [src/editor/overlay_widget.cpp:1-185](), [src/editor/toolbox_widget.cpp:19-111](), [src/editor/layers_widget.cpp:17-179]()

---

## Main Components

The Level Editor system is composed of the following main parts:

### Editor (src/editor/editor.hpp / editor.cpp)

- The core controller class for the level editor.
- Maintains the current `Level`, its associated `World`, active `Sector`, and the tileset in use.
- Manages the editor's lifecycle (`setup()`, `update()`, `draw()`, `leave()`).
- Handles requests for saving, testing, undo/redo, and sector switching.
- Creates and owns main editor widgets: `EditorOverlayWidget`, `EditorToolboxWidget`, `EditorLayersWidget`.
- Tracks editor state flags such as whether the level is loaded, tested, or if a save/test is requested.

### EditorOverlayWidget (src/editor/overlay_widget.hpp / overlay_widget.cpp)

- A widget drawn on top of the sector layers.
- Responsible for mouse input handling over the tilemap and objects.
- Manages tile placement, object placement, dragging and object editing.
- Implements operations such as fill, replace, and autotiling.
- Shows visual aids like tile previews, selection rectangles, and object tooltips.

### EditorToolboxWidget (src/editor/toolbox_widget.hpp / toolbox_widget.cpp)

- Provides the tile and object selection interface.
- Contains the `EditorTilebox` which present tiles and objects available for placement.
- Includes tool icons for rubber (erase), select modes, move modes, and undo.
- Handles mouse interactions for tool selection and tile/object picking.

### EditorLayersWidget (src/editor/layers_widget.hpp / layers_widget.cpp)

- Presents the list of layers within the current sector.
- Allows selection of active tilemaps or object layers.
- Supports adding new layers to the sector.
- Shows tooltip information for layers and supports scrolling through layers.

Sources:  
[src/editor/editor.cpp:118-190](), [src/editor/overlay_widget.cpp:50-135](), [src/editor/toolbox_widget.cpp:38-110](), [src/editor/layers_widget.cpp:44-194]()

---

## Editor Workflow Overview

The user's interaction with the Level Editor proceeds through the following high-level workflow:

```mermaid
flowchart TD
    start("Start Editor")
    setup["Editor::setup() - prepare editor state"]
    loadLevel["Load or create level (Editor::set_level / level_from_nothing)"]
    editLoop["Main editing loop (Editor::update & draw)"]
    inputLeft["Left Click / Drag (EditorOverlayWidget::process_left_click)"]
    inputRight["Right Click / Drag (EditorOverlayWidget::process_right_click)"]
    inputMiddle["Middle Click / Drag (Pan/Scroll)"]
    keyboard["Keyboard shortcuts/process Input events"]
    saveRequest["Request save (Ctrl+S/menu)"]
    testRequest["Request test (Ctrl+T/menu)"]
    saveLevel["Editor::save_level()"]
    testLevel["Editor::test_level()"]
    runGame["GameManager::start_level()"]
    reactivate["Editor::reactivate()"]

    start --> setup --> loadLevel --> editLoop
    editLoop -->|User input| inputLeft
    editLoop -->|User input| inputRight
    editLoop -->|User input| inputMiddle
    editLoop -->|User input| keyboard
    keyboard -->|Save command| saveRequest --> saveLevel --> editLoop
    keyboard -->|Test command| testRequest --> testLevel --> runGame --> reactivate --> editLoop
```

- On startup, the editor sets up and loads a selected level or creates a new blank one.
- The main loop updates editor widgets and draws the scene.
- Mouse input on overlay widget handles tile/object editing actions.
- Keyboard shortcuts trigger save, test, undo/redo, zoom, and other editor features.
- Testing launches the current level in the game engine for live playtesting and returns to editing on exit from the test run.

Sources:  
[src/editor/editor.cpp:90-189](), [src/editor/editor.cpp:350-370](), [src/editor/editor.cpp:310-340](), [src/editor/overlay_widget.cpp:110-120]()

---

## Tile Editing System

The Level Editor's core function is editing the tile-based world layout.

### Tile Data and Grouping

- Tiles are loaded from a `TileSet` file typically `images/tiles.strf`.
- Tiles are organized into groups (e.g., snow tiles, forest tiles).
- Each tile has visual assets and properties like solid, ice, water, etc.
- The tileset is accessed via `Editor::get_tileset()` and manipulated in the editor.

### Tile Placement and Manipulation

- Tiles are placed through user clicks on the tilemap in the `EditorOverlayWidget`.
- The `input_tile()` method applies a tile change to the selected tilemap at a position.
- Batch placement uses `put_tiles()` with a `TileSelection` region.
- Advanced operations like fill and replace enable mass tile editing.
- The editor supports undo/redo of tile changes.

### Autotiling

- A sophisticated autotile system uses the `AutotileSet` rules (from `.satc` config files).
- When autotile mode is active, tile placement automatically chooses correct subtile variants for seamless terrains.
- The editor allows toggling autotiling mode and erasing autotiles.

Sources:  
[src/editor/overlay_widget.cpp:180-210](), [src/editor/overlay_widget.cpp:215-260](), [src/editor/overlay_widget.cpp:350-480](), [src/supertux/autotile.hpp:1-120](), [data/images/tiles.strf:1-30]()

---

## Object Manipulation

Aside from tiles, objects are critical elements placed and modified in the editor:

- Objects belong to layers within sectors and represent gameplay entities such as spawn points, triggers, platforms, enemies, and decorations.
- Object types are selected in the toolbox and placed by clicking on the sector overlay.
- The overlay widget manages object drag, move, clone, and delete operations.
- Object properties can be edited through context menus or dedicated property panels.
- Objects use unique identifiers (`TypedUID<>`) to track selection and validity.

Sources:  
[src/editor/overlay_widget.cpp:600-700](), [src/editor/overlay_widget.hpp:44-180](), [src/editor/toolbox_widget.cpp:20-50]()

---

## Sector Management

Levels are composed of multiple sectors, each representing distinct areas or screens:

- The editor tracks the current active sector with tools scoped to it.
- Users can add new sectors, delete sectors (with a check to prevent deleting the last one), and switch sectors during editing.
- A dedicated menu (EditorSectorsMenu) lists sectors and actions.
- Each sector contains tilemaps, objects, and settings.

Sources:  
[src/editor/editor.cpp:460-475](), [src/editor/editor.cpp:480-515](), [src/supertux/menu/editor_sectors_menu.cpp:1-100]()

---

## Saving and Testing

### Level Saving

- The editor supports manual saving with the `save_level()` method.
- It maintains an autosave backup file that is periodically updated.
- Save requests can be triggered from keyboard shortcuts or menu actions.
- Prerequisite checks ensure levels have necessary elements before saving (e.g., spawn points).

### Level Testing

- The current level can be tested by running a temporary saved copy via `test_level()`.
- This loads the level into the main game engine allowing playtesting instantly.
- On return, the editor reactivates and continues editing.

Sources:  
[src/editor/editor.cpp:310-340](), [src/editor/editor.cpp:350-390](), [src/editor/editor.cpp:827-855]()

---

## User Interface Components

The editor UI presents the following widgets, each with distinct roles:

### Toolbox Widget

- Displays tiles and objects available for placement.
- Contains tools for rubber (erase), selection modes, move modes, and undo/redo.
- Handles mouse interaction to pick tiles or objects.

### Overlay Widget

- Drawn over the current sector.
- Handles user input for tile and object placement.
- Provides visual feedback: tile previews, selection rectangles, object highlighting.

### Layers Widget

- Lists the layers in the current sector for selection.
- Allows visibility toggling and layer ordering.
- Supports adding new layers (tilemaps or object groups).

Sources:  
[src/editor/toolbox_widget.cpp:20-110](), [src/editor/overlay_widget.cpp:90-145](), [src/editor/layers_widget.cpp:44-180]()

---

## Keyboard Shortcuts

The editor supports various shortcuts for productivity:

| Shortcut                 | Function                                  |
|--------------------------|-------------------------------------------|
| `Ctrl+S`                 | Save the current level                     |
| `Ctrl+T`                 | Test the current level                      |
| `Ctrl+Shift+T`           | Test at cursor location                     |
| `Ctrl+Alt+Shift+T`       | Test at last test position                  |
| `Ctrl+Z`                 | Undo                                        |
| `Ctrl+Y`                 | Redo                                        |
| `F5`                     | Toggle autotiling mode                      |
| `F6`                     | Toggle lighting rendering                   |
| `F7`                     | Toggle grid snapping                        |
| `F8`                     | Toggle grid display                         |
| `Escape`                 | Open the editor menu                        |
| Arrow keys               | Scroll the edit view                        |

Sources:  
[src/supertux/menu/editor_menu.cpp:180-210](), [src/editor/editor.cpp:420-460]()

---

## Undo/Redo System

The Level Editor maintains a robust undo/redo stack:

- Before changes to tiles or objects, a snapshot of the state is saved.
- Undo reverts the last action, pushing it to the redo stack.
- Redo reapplies the reverted action.
- This covers tile placement, object operations (create, move, delete), and property changes.

```mermaid
flowchart TD
    UserAction["User performs action (tile/object change)"] --> SaveSnapshot["Save state before change"]
    SaveSnapshot --> DoChange["Execute change"]
    DoChange --> AddUndo["Push to undo stack"]

    UndoCmd["User requests Undo (Ctrl+Z)"] --> UndoPop["Pop undo stack"]
    UndoPop --> RevertState["Restore previous state"]
    RevertState --> AddRedo["Push to redo stack"]

    RedoCmd["User requests Redo (Ctrl+Y)"] --> RedoPop["Pop redo stack"]
    RedoPop --> ReapplyChange["Reapply change"]
    ReapplyChange --> AddUndoBack["Push back to undo stack"]
```

Sources:  
[src/editor/editor.hpp:160-200]()

---

## Level Creation and Management

- New levels or worldmaps can be created from scratch with default sectors and spawnpoints.
- Existing levels can be opened via the level selection menus.
- A hierarchy of menus support creation, deletion, renaming, and switching of levels/worlds.
- Level files use `.stl` (level) and `.stwm` (worldmap) extensions.

Sources:  
[src/supertux/menu/editor_level_select_menu.cpp:110-160]()  
[src/supertux/menu/editor_levelset_select_menu.cpp:50-140]()  

---

## Integration with Game Systems

The editor links closely with core game components:

```mermaid
flowchart TD
    Editor --> Level["Level System"]
    Editor --> TileSystem["Tile & Tileset System"]
    Editor --> ObjectSystem["GameObject & Sector Management"]
    Editor --> MenuSystem["Menu & UI system"]
    Editor -- runs tests --> GameManager["GameManager/Session"]

    Level --> Sector["Sector Objects & Tilemaps"]
    TileSystem --> TileSet["TileSet & Autotiling"]
    ObjectSystem --> GameObjectFactory["Game Object Factory"]
    MenuSystem --> EditorMenus["Editor-specific menus"]
```

This integration provides seamless transitions between editing, saving, testing, and world/level management.

Sources:  
[src/editor/editor.cpp:350-380](), [src/supertux/menu/editor_menu.cpp:40-277]()

---

## File Formats Used by the Editor

| File Extension | Description                     |
|----------------|--------------------------------|
| `.stl`         | SuperTux Level data file       |
| `.stwm`        | SuperTux Worldmap file         |
| `.strf`        | TileSet definition file        |
| `.satc`        | Autotile configuration file    |

Sources:  
[data/images/tiles.strf:1-30](), [data/images/autotiles.satc:1-47]()

---

## Links to Child Pages

For more detailed technical information on the Level Editor subcomponents, please refer to the following child pages:

- [Editor Components](#5.1) — Detailed documentation of the editor's UI widgets including overlay, toolbox, layers, and toolbar, their menus, and interaction models.

- [Tile & Object Placement](#5.2) — Explanation of how tiles and objects are selected, placed, and modified; includes object property editing and marker usage.

- [Particle Editor & Interface Controls](#5.3) — Documentation of the particle editor screen, its interface controls, and the widget toolkit it uses.

---

This page provides a concise top-down overview of the SuperTux Level Editor. For implementation details and usage examples, please consult the linked child topics.

Sources:  
[src/editor/editor.cpp](), [src/editor/editor.hpp](), [src/editor/overlay_widget.cpp](), [src/editor/toolbox_widget.cpp](), [src/editor/layers_widget.cpp](), [src/supertux/menu/editor_menu.cpp](), [src/supertux/menu/editor_level_select_menu.cpp](), [src/supertux/menu/editor_levelset_select_menu.cpp](), [src/supertux/menu/editor_sectors_menu.cpp]()

---

