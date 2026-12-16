<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/autotiles.satc
- data/images/tiles.strf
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
- src/object/draggable_region.cpp
- src/object/draggable_region.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/supertux/autotile.cpp
- src/supertux/autotile.hpp
- src/supertux/autotile_parser.cpp
- src/supertux/autotile_parser.hpp
- src/supertux/game_object_iterator.cpp
- src/supertux/game_object_iterator.hpp
- src/supertux/game_object_manager.cpp
- src/supertux/game_object_manager.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/level.cpp
- src/supertux/level.hpp
- src/supertux/level_parser.cpp
- src/supertux/level_parser.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/menu/editor_level_menu.cpp
- src/supertux/menu/editor_level_select_menu.cpp
- src/supertux/menu/editor_level_select_menu.hpp
- src/supertux/menu/editor_levelset_menu.cpp
- src/supertux/menu/editor_levelset_menu.hpp
- src/supertux/menu/editor_levelset_select_menu.cpp
- src/supertux/menu/editor_levelset_select_menu.hpp
- src/supertux/menu/editor_menu.cpp
- src/supertux/menu/editor_menu.hpp
- src/supertux/menu/editor_objectgroup_menu.cpp
- src/supertux/menu/editor_sector_menu.cpp
- src/supertux/menu/editor_sector_menu.hpp
- src/supertux/menu/editor_sectors_menu.cpp
- src/supertux/menu/editor_sectors_menu.hpp
- src/supertux/menu/editor_tilegroup_menu.cpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/sector.cpp
- src/supertux/sector.hpp
- src/supertux/sector_parser.cpp
- src/supertux/tile.cpp
- src/supertux/tile.hpp
- src/supertux/tile_set.cpp
- src/supertux/tile_set.hpp
- src/supertux/tile_set_parser.cpp
- src/supertux/tile_set_parser.hpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/video/canvas.cpp
- src/video/canvas.hpp
- src/video/compositor.cpp
- src/video/compositor.hpp
- src/video/drawing_context.cpp
- src/video/drawing_context.hpp
- src/video/drawing_request.hpp
- src/video/drawing_transform.hpp
- src/video/gl/gl_painter.cpp
- src/video/gl/gl_painter.hpp
- src/video/null/null_painter.cpp
- src/video/null/null_painter.hpp
- src/video/painter.hpp
- src/video/sdl/sdl_painter.cpp
- src/video/sdl/sdl_painter.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



## Purpose and Scope
This page defines codebase-specific terms, terminology, architectural abbreviations, and file-format extensions used throughout the SuperTux engine and level editor. It serves as a technical reference linking conceptual domain names to their concrete C++ classes, data structures, and parser routines.

Sources: [`src/supertux/game_session.cpp:65-106]()`, [`src/editor/editor.hpp:52-54]()`

---

## Core Architecture Jargon

* **GameSession**: The primary runtime screen manager for active gameplay (`GameSession`). It coordinates the active level execution, player state tracking, respawns, pauses, and transition fades.
  Sources: [`src/supertux/game_session.cpp:65-106]()`, [`src/supertux/game_session.hpp:1-58]()`

* **Sector**: A subdivision of a `Level` (`Sector`). Each sector encapsulates its own set of `GameObject` instances, tilemaps, ambient lighting, physics constraints via `CollisionSystem`, and spatial boundary rules.
  Sources: [`src/supertux/sector.hpp:51-60]()`, [`src/supertux/sector.cpp:65-75]()`

* **Player (Tux)**: The primary interactive avatar class (`Player`) inheriting from `MovingSprite`. It manages player inputs, state machines (walking, running, swimming, jumping, small/big/flower bonuses), and hitboxes.
  Sources: [`src/object/player.hpp:50-51]()`, [`src/object/player.cpp:160-193]()`

* **BadGuy**: The abstract base class hierarchy for enemies and hazards in a sector (`BadGuy`).
  Sources: [`src/badguy/badguy.hpp:1-30]()`

* **COLGROUP**: Collision group bitmasks (`COLGROUP_MOVING`, `COLGROUP_STATIC`, `COLGROUP_MOVINGSTATIC`) determining how `MovingObject` instances interact during collision detection phases handled by `CollisionSystem`.
  Sources: [`src/supertux/sector.hpp:110-152]()`

Sources: [`src/supertux/game_session.cpp:65-106](), [`src/supertux/sector.hpp:51-60](), [`src/object/player.hpp:50-51]()`

---

## Editor and GUI Terminology

* **Editor**: The integrated level editing screen (`Editor`) inheriting from `Screen`. It hosts overlay tools, toolboxes, tile selectors, and handles live level testing loops.
  Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189]()`

* **EditorOverlayWidget**: The central canvas overlay (`EditorOverlayWidget`) responsible for rendering mouse interactions, grid snapping, tile painting (`input_tile`, `input_autotile`), object dragging, and path editing.
  Sources: [`src/editor/overlay_widget.cpp:73-103]()`

* **EditorTilebox**: The UI widget container (`EditorTilebox`) managing tile selection grids, tilegroups, and object catalog categories within the editor toolbox.
  Sources: [`src/editor/editor.hpp:26-28]()`

Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189](), [`src/editor/overlay_widget.cpp:73-103]()`

---

## File Formats & Extensions

SuperTux relies heavily on custom S-expression formats, JSON-like structures, and asset descriptors parsed via the PhysFS virtual filesystem stack.

| Extension | Description | Key Parsers / Handlers |
| :--- | :--- | :--- |
| **`.stl`** | SuperTux Level file containing S-expression level and sector definitions. | `LevelParser`, `SectorParser` |
| **`.stwm`** | SuperTux Worldmap file defining world navigation and level nodes. | `WorldMap`, `WorldMapSectorParser` |
| **`.sprite`** | Sprite configuration descriptor containing animations, actions, and graphic frames. | `Sprite`, `SpriteManager` |
| **`.strf`** | Tile definition and mapping file specifying attributes (solid, ice, water) and tile IDs. | `TileManager`, `TileSet` [`data/images/tiles.strf:1-17]()` |
| **`.satc`** | Autotile rule set configuration for automatic corner/edge tile matching. | `AutoTile` |
| **`.nut`** | Squirrel script source file used for level cutscenes, triggers, and scripting APIs. | `SquirrelVirtualMachine` |

Sources: [`data/images/tiles.strf:1-17]()`, [`src/worldmap/worldmap.cpp:92-120]()`

---

## System-to-Code Mapping Diagrams

### Game Session Execution Flow (Natural Language to Code Entity Space)
This diagram bridges conceptual game execution phases to their corresponding C++ classes and subsystems.

```mermaid
graph TD
  ActiveGame["Active Level Session"] -->|manages execution| GS[GameSession]
  GS -->|contains active area| SEC[Sector]
  SEC -->|updates and resolves| CS[CollisionSystem]
  SEC -->|ticks entities| PL[Player]
  SEC -->|hosts environment| BG[Background / MusicObject]
  PL -->|reads input from| IM[InputManager]
  GS -->|exposes scripting state| SVM[SquirrelVirtualMachine]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [`src/supertux/game_session.cpp:65-106](), [`src/supertux/sector.hpp:51-60](), [`src/object/player.hpp:50-51]()`

---

### Level Editor Architecture (Natural Language to Code Entity Space)
This diagram maps level editing constructs to their corresponding editor screen components and widget managers.

```mermaid
graph TD
  EditorWorkspace["Level Editor Screen"] -->|subclasses Screen| ED[Editor]
  ED -->|renders canvas and tools| EOW[EditorOverlayWidget]
  ED -->|manages widgets via toolbox| ETW[EditorToolboxWidget]
  ETW -->|manages tile selection| ETB[EditorTilebox]
  ED -->|persists via parser stack| LP[LevelParser]
  ED -->|modifies active world state| LEV[Level]
  LEV -->|contains multiple| SECT[Sector]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189](), [`src/editor/overlay_widget.cpp:73-103]()`