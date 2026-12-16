<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 8 Scripting System · fetched 2026-11-12 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/objects/keys/key_air.sprite
- data/images/objects/keys/key_earth.sprite
- data/images/objects/keys/key_fire.sprite
- data/images/objects/keys/key_water.sprite
- data/images/objects/keys/key_wood.sprite
- data/levels/world1/default.nut
- data/levels/world2/ancient_ruin.stl
- data/levels/world2/default.nut
- data/levels/world2/granito_village.stl
- data/levels/world2/lost_sanctuary.stl
- data/scripts/console.nut
- data/scripts/default.nut
- src/object/display_effect.cpp
- src/object/display_effect.hpp
- src/object/scripted_object.cpp
- src/object/scripted_object.hpp
- src/object/text_object.cpp
- src/object/text_object.hpp
- src/object/unstable_tile.cpp
- src/object/unstable_tile.hpp
- src/squirrel/squirrel_environment.cpp
- src/squirrel/squirrel_environment.hpp
- src/squirrel/squirrel_scheduler.cpp
- src/squirrel/squirrel_scheduler.hpp
- src/squirrel/squirrel_thread_queue.cpp
- src/squirrel/squirrel_thread_queue.hpp
- src/squirrel/squirrel_util.cpp
- src/squirrel/squirrel_util.hpp
- src/squirrel/squirrel_virtual_machine.cpp
- src/squirrel/squirrel_virtual_machine.hpp

</details>



The SuperTux scripting system is designed to enable extensive customization and control over game behavior through scripts using the Squirrel programming language. It empowers level designers, modders, and developers to implement complex game logic, cutscenes, triggers, and interactive behaviors without changes to the C++ codebase.

This page provides a high-level overview of the scripting system—including its architecture, key exposed objects, and how scripting integrates with the game's runtime—and links to more detailed child pages covering the Squirrel VM integration and level scripting specifics.

---

## Scripting System Architecture

SuperTux embeds a Squirrel Virtual Machine (VM) that executes scripts written in `.nut` files or as inline script snippets. The VM environment is enriched by exposing game objects and subsystems as Squirrel classes and instances, allowing scripted logic to manipulate game state and respond to events.

Scripts are loaded and run at multiple points:
- At sector initialization (sector-level init scripts)
- During gameplay for event triggers and cutscenes
- Via the console interface for interactive commands or cheats
- As part of level data (embedded or referenced scripts)

The core C++ game objects that influence gameplay and visuals are exposed as scriptable objects, providing a seamless bridge between "natural language" scripting and the engine's code entity space.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph ScriptingInput["Script Sources"]
        DefaultScript["default.nut"]
        LevelScripts["Level .nut Scripts & Init Scripts"]
        ConsoleCommands["Console Script Commands"]
        EventTriggers["Event-based Script Triggers"]
    end

    subgraph ScriptingEngine["Squirrel Scripting Engine"]
        SquirrelVM["SquirrelVirtualMachine (Squirrel VM)"]
        Environment["SquirrelEnvironment (Exposed Objects)"]
        Scheduler["SquirrelScheduler & ThreadQueue"]
        API["SuperTux API Bindings"]
    end

    subgraph GameRuntime["SuperTux Game Runtime"]
        Sector["Sector (Current Level)"]
        Player["Player (Tux)"]
        GameObjects["GameObjects (ScriptedObject, TextObject, etc.)"]
        Level["Level Control"]
        Camera["Camera"]
        Effects["DisplayEffect & Visual Effects"]
    end

    DefaultScript --> SquirrelVM
    LevelScripts --> SquirrelVM
    ConsoleCommands --> SquirrelVM
    EventTriggers --> SquirrelVM

    SquirrelVM --> Environment
    Environment --> Sector
    Environment --> Player
    Environment --> GameObjects
    Environment --> Level
    Environment --> Camera
    Environment --> Effects

    Scheduler --> SquirrelVM
    API --> Environment
```

This architecture enables scripts to interact with and manipulate most game subsystems via a consistent scripting interface.

Sources: [src/squirrel/squirrel_virtual_machine.cpp:17-156](), [src/squirrel/squirrel_environment.cpp:29-149](), [src/supertux/sector.cpp:274-290](), [data/scripts/default.nut:1-38]()

---

## Exposed Scripted Objects Overview

Several key game objects are exposed to scripts as Squirrel classes. These include both native gameplay objects and utility objects that help manage effects and text.

### ScriptedObject

- Represents a generic in-game moving sprite that can be controlled and extended through scripting.
- Supports physics (velocity, gravity) and visibility toggles.
- Can run scripts when hit or triggered.
- Used extensively to create interactive level objects with scripted behavior.

```mermaid
classDiagram
class ScriptedObject {
    +set_velocity(float x, float y)
    +get_velocity_x() float
    +get_velocity_y() float
    +enable_gravity(bool enabled)
    +gravity_enabled() bool
    +set_visible(bool visible)
    +is_visible() bool
    +set_solid(bool solid)
    +is_solid() bool
    +hit_script : string
}
```

Sources: [src/object/scripted_object.hpp:28-143](), [src/object/scripted_object.cpp:31-178]()

### TextObject

- Displays on-screen text controlled by scripts, e.g., for story messages or UI notifications.
- Supports font selection, fading and growing animations, positioning, and color customization.
- Scripts can dynamically update the text content and visibility.

```mermaid
classDiagram
class TextObject {
    +set_text(string text)
    +get_text() string
    +set_font(string fontname)
    +fade_in(float time)
    +fade_out(float time)
    +grow_in(float time)
    +grow_out(float time)
    +set_visible(bool visible)
    +get_visible() bool
    +set_pos(float x, float y)
    +set_front_fill_color(float r, float g, float b, float a)
    +set_back_fill_color(float r, float g, float b, float a)
}
```

Sources: [src/object/text_object.hpp:37-285](), [src/object/text_object.cpp:31-255]()

### DisplayEffect

- Controls visual screen effects such as fade-ins, fade-outs, and letterbox borders.
- Used in scripting to create polished scene transitions and cinematic effects.

```mermaid
classDiagram
class DisplayEffect {
    +fade_out(float fadetime)
    +fade_in(float fadetime)
    +set_black()
    +is_black() bool
    +sixteen_to_nine(float fadetime)
    +four_to_three(float fadetime)
}
```

Sources: [src/object/display_effect.hpp:28-115](), [src/object/display_effect.cpp:17-197]()

---

## How Scripts Extend the Game

Scripts typically live in `.nut` files. Many are loaded automatically, for example:

- The root-level `default.nut` loaded at sector start
- Level-specific `.nut` scripts embedded in or referenced by level files
- Console script (`console.nut`) providing in-game command functions
- Cutscene and trigger scripts embedded inside level data

Scripts gain access to the game's scripting environment, e.g., the `sector` table, plus globally exposed objects like `Tux` (the player), `Effect` (display effects), `Text` (on-screen text), `Level`, and others.

Typical uses include:

- Manipulating player behavior, movement, and bonuses
- Running scripted cutscenes with animation, text, and camera control
- Triggering level events such as unlocking areas or spawning enemies
- Custom interactive object behavior via ScriptedObject instances

---

## Example: Script Interaction with ScriptedObject and TextObject

```squirrel
// Move a scripted object by setting velocity
scripted_object.set_velocity(100.0, 0.0);

// Show text with fade in/out effects
Text.set_text("Welcome to the level!");
Text.fade_in(2);
wait(5);
Text.fade_out(2);
```

This flexibility enables complex, dynamic, and immersive gameplay scenarios controlled entirely by script.

---

## Scripting System in Levels and Runtime

Scripts are integrated deeply into the level system and game runtime:

- **Loading and Execution:** When a sector is activated, `default.nut` (if present) and sector-specific init scripts run in the VM.
- **Exposure:** Named game objects (e.g., ScriptedObject with assigned names, player Tux) are exposed to the script environment so scripts can manipulate them.
- **Scheduling and Threads:** The scripting engine supports scheduled execution, cooperative threading, and yield/resume via the `SquirrelScheduler` and `SquirrelThreadQueue`.
- **Serialization:** Scripts and environments support serialization, enabling save/load of game states that include running scripts.

For intricate details on the integration and VM architecture, see the child page [Squirrel VM Integration](#8.1). For how scripts are embedded and triggered inside levels, see [Scripting in Levels](#8.2).

---

## Summary and Related Topics

The SuperTux Scripting System provides a modular, powerful way to extend and control game behavior through the Squirrel scripting language. It exposes key game objects and subsystems, supports script scheduling and state persistence, facilitates scripting at the level design phase, and provides runtime control via the console.

| Aspect                         | Description                                                                         | See Also                  |
|-------------------------------|-------------------------------------------------------------------------------------|---------------------------|
| **VM Integration**             | Squirrel VM, environments, thread queue, scheduler, serialization, API bindings     | [Squirrel VM Integration](#8.1)   |
| **Level Scripting**            | Embedding .nut scripts, init scripts, triggers, sequences, cutscenes in levels      | [Scripting in Levels](#8.2)        |
| **Exposed Scripted Objects**  | ScriptedObject, TextObject, DisplayEffect, Player, Sector, Level, Camera            | [src/object/] files, Squirrel API |
| **Runtime Usage & Console**   | Interactive console commands and debugging support                                 | data/scripts/console.nut   |

---

# Child Pages in This Section

- ## 8.1 Squirrel VM Integration  
  Details about how `SquirrelVirtualMachine`, environments, script threading, scheduler, serialization, and the `supertux_api` bindings are implemented.

- ## 8.2 Scripting in Levels  
  Explanation of how `.nut` scripts, init scripts, sequence triggers, and cutscenes are embedded and used within level files, including script execution flow tied to gameplay.

---

_Use these child pages for deeper technical information beyond the high-level overview provided here._

---

# References To Source Code

- ScriptedObject class and scripting binding: [src/object/scripted_object.hpp:28-143](), [src/object/scripted_object.cpp:31-178]()
- TextObject class and scripting binding: [src/object/text_object.hpp:37-285](), [src/object/text_object.cpp:31-255]()
- DisplayEffect class and bindings: [src/object/display_effect.hpp:28-115](), [src/object/display_effect.cpp:17-197]()
- Squirrel VM implementation and scheduler: [src/squirrel/squirrel_virtual_machine.cpp:17-156]()
- Squirrel environment exposure and script execution: [src/squirrel/squirrel_environment.cpp:29-149]()
- Example scripts (`default.nut`, `console.nut`): [data/scripts/default.nut:1-38](), [data/scripts/console.nut:1-102]()

---

This concludes the high-level overview for SuperTux's scripting system. For implementation details, consult the child pages as well as the source code listed above.

---

