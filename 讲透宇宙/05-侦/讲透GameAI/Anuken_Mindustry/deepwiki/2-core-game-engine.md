<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 2 Core Game Engine · fetched 2026-11-12 -->

# Core Game Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/GameState.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java
- gradle.properties

</details>



The Core Game Engine forms the foundation of Mindustry, providing essential systems for game logic, rendering, world management, content management, and user interface. It coordinates all aspects of the game's functionality, enabling smooth gameplay across different platforms.

For details on the startup sequence, see [Application Lifecycle and Initialization](#2.1).

## Architecture Overview

The Core Game Engine consists of several interconnected systems that work together to create the game experience. These systems are globally accessible via `Vars.java` [core/src/mindustry/Vars.java:41-63]().

```mermaid
graph TD
    subgraph "Core Engine Components [Vars.java]"
        Logic["Logic (Logic.java)"]
        Control["Control (Control.java)"]
        Renderer["Renderer (Renderer.java)"]
        World["World (World.java)"]
        Input["InputHandler (InputHandler.java)"]
    end

    subgraph "Entity System [gen/]"
        Units["Units (UnitComp)"]
        Buildings["Buildings (BuildingComp)"]
        Bullets["Bullets (BulletComp)"]
    end

    subgraph "Content System [mindustry.content]"
        Blocks["Blocks.java"]
        UnitTypes["UnitTypes.java"]
        Planets["Planets.java"]
    end

    Logic <--> World
    Logic <--> Units
    Control <--> Logic
    Control <--> Input
    Renderer <--> World
    Renderer <--> Units
    Renderer <--> Buildings
    Input --> Logic
    Blocks --> World
    UnitTypes --> Units
    Buildings --> World
```

Sources:
- [core/src/mindustry/core/Logic.java]()
- [core/src/mindustry/core/Control.java]()
- [core/src/mindustry/core/Renderer.java]()
- [core/src/mindustry/Vars.java:41-63]()
- [core/src/mindustry/content/Blocks.java]()
- [core/src/mindustry/content/UnitTypes.java]()

## Game State and World Management

The `Logic` and `Control` modules manage the high-level game loop and state transitions. `Logic.java` coordinates the simulation, including wave spawning and game rules [core/src/mindustry/core/Logic.java:73-106](), while `World.java` manages the tile grid and physical environment.

- **Game State**: Tracked via `GameState.java`, defining whether the game is menu-bound, playing, or paused [core/src/mindustry/core/GameState.java]().
- **World**: Handles the `Tiles` grid and provides `QuadTree` structures for efficient spatial queries of buildings and units.

For details, see [Game State and World Management](#2.2).

Sources:
- [core/src/mindustry/core/Logic.java:36-67]()
- [core/src/mindustry/core/World.java]()
- [core/src/mindustry/core/GameState.java]()

## Entity-Component System (ECS)

Mindustry uses an annotation-driven ECS where entity logic is defined in "component" files (e.g., `UnitComp.java`, `BuildingComp.java`) and then processed into final generated classes in the `mindustry.gen` package [core/src/mindustry/entities/comp/UnitComp.java:35-36]().

- **BuildingComp**: The base for all interactive world elements. It handles health, team association, and resource modules like `ItemModule` or `PowerModule` [core/src/mindustry/entities/comp/BuildingComp.java:82-85]().
- **UnitComp**: Defines mobile entities. It handles movement logic (e.g., `moveAt`, `approach`), combat, and status effects [core/src/mindustry/entities/comp/UnitComp.java:99-144]().
- **BulletComp**: Manages projectiles, their lifecycles, and damage application via the `Damage` utility [core/src/mindustry/entities/comp/BulletComp.java]().

For details, see [Entity-Component System](#2.3).

Sources:
- [core/src/mindustry/entities/comp/BuildingComp.java:52-54]()
- [core/src/mindustry/entities/comp/UnitComp.java:35-36]()
- [core/src/mindustry/type/UnitType.java:34-88]()

## Rendering System

The `Renderer` module manages the visual pipeline. It utilizes specialized sub-renderers for different game layers, such as `BlockRenderer` for the terrain and `FogRenderer` for the fog of war [core/src/mindustry/core/Renderer.java:28-34]().

- **Pipeline**: Includes pre-drawing floors, drawing entities (units/buildings), and applying post-processing like bloom or shaders [core/src/mindustry/core/Renderer.java:115-140]().
- **Planet Rendering**: `PlanetRenderer` handles 3D spherical rendering for the campaign map using custom shaders like `planet.vert` [core/src/mindustry/graphics/g3d/PlanetRenderer.java]().

For details, see [Rendering System](#2.4).

Sources:
- [core/src/mindustry/core/Renderer.java:115-140]()
- [core/src/mindustry/graphics/BlockRenderer.java]()
- [core/src/mindustry/ui/dialogs/PlanetDialog.java:54-56]()

## Input and Control

The input system translates platform-specific events (mouse/keyboard on desktop, gestures on mobile) into unified game actions via `InputHandler`.

- **DesktopInput**: Manages mouse-driven building, line-dragging, and hotkeys [core/src/mindustry/input/DesktopInput.java:30-51]().
- **MobileInput**: Implements touch-specific controls and multi-touch gestures [core/src/mindustry/input/MobileInput.java]().
- **Command System**: Handles RTS-style unit commanding and group management [core/src/mindustry/input/InputHandler.java:109-118]().

```mermaid
flowchart LR
    subgraph "Input Processing [InputHandler.java]"
        DI["DesktopInput.java"]
        MI["MobileInput.java"]
    end

    subgraph "Logic Translation"
        BP["BuildPlan"]
        UC["UnitCommand"]
    end

    DI -- "Mouse/Key" --> BP
    MI -- "Gestures" --> BP
    DI -- "RTS Rect" --> UC
```

Sources:
- [core/src/mindustry/input/InputHandler.java:51-118]()
- [core/src/mindustry/input/DesktopInput.java:30-51]()

## Content Registry

All game objects (Blocks, Units, Items) are registered as `UnlockableContent`. These are defined in static classes like `Blocks.java` and `UnitTypes.java` [core/src/mindustry/content/Blocks.java:43-44]().

- **Blocks**: Over 150 types including production, defense (Turrets), and distribution [core/src/mindustry/content/Blocks.java:86-156]().
- **UnitTypes**: Definitions for mechs, flyers, and naval units, including their weapons and AI controllers [core/src/mindustry/content/UnitTypes.java:30-84]().

Sources:
- [core/src/mindustry/content/Blocks.java:43-156]()
- [core/src/mindustry/content/UnitTypes.java:30-84]()
- [core/src/mindustry/world/Block.java:43-102]()

---

