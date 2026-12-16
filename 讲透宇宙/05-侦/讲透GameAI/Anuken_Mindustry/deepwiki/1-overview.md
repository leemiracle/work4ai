<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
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



## Purpose and Scope

This page provides a high-level introduction to the Mindustry codebase architecture, explaining how major systems interact and the key design patterns used throughout the game. Mindustry is a tower defense and real-time strategy game implemented in Java using the [Arc](https://github.com/Anuken/Arc) framework.

For detailed information about specific systems, see:
- Project structure and build configuration: [Project Structure](#1.1)
- Entity management and components: [Entity-Component System](#2.3)
- Block and unit definitions: [Content System](#3)
- Player input handling: [Input and Control](#5)
- Network synchronization: [Networking and Multiplayer](#8)

---

## Project Module Structure

Mindustry uses a multi-module Gradle project to support deployment across desktop, mobile, and server platforms.

### Module Organization

```mermaid
graph TB
    Core["core/<br/>Main game logic"]
    Desktop["desktop/<br/>Desktop launcher"]
    Server["server/<br/>Headless server"]
    Android["android/<br/>Android launcher"]
    iOS["ios/<br/>iOS launcher"]
    Tools["tools/<br/>Asset generation"]
    Annotations["annotations/<br/>Code generation"]
    
    Desktop --> Core
    Server --> Core
    Android --> Core
    iOS --> Core
    Tools --> Core
    Core --> Annotations
    
    Core -.->|"contains"| ContentPkg["mindustry.content.*<br/>Block/Unit definitions"]
    Core -.->|"contains"| WorldPkg["mindustry.world.*<br/>Block logic"]
    Core -.->|"contains"| EntitiesPkg["mindustry.entities.*<br/>Units/Bullets"]
    Core -.->|"contains"| UIPkg["mindustry.ui.*<br/>Dialogs/HUD"]
```

**Sources:** [gradle.properties:1-30]()

---

## High-Level Architecture

The codebase is organized into several major subsystems that operate at 60 FPS on the client side.

### Primary Systems

```mermaid
graph TB
    subgraph "Game Loop (60 FPS)"
        Logic["Logic<br/>Wave system, rules"]
        Control["Control<br/>Scene management"]
        World["World<br/>Tile grid: Tiles[]"]
    end
    
    subgraph "Entity Management"
        Groups["Groups<br/>Entity groups by type"]
        BuildingComp["BuildingComp<br/>Building entities"]
        UnitComp["UnitComp<br/>Unit entities"]
        BulletComp["BulletComp<br/>Bullet entities"]
    end
    
    subgraph "Input Processing"
        InputHandler["InputHandler<br/>Abstract base"]
        DesktopInput["DesktopInput"]
        MobileInput["MobileInput"]
        BuildPlans["BuildPlan queue"]
    end
    
    subgraph "Rendering (Layer-based)"
        Renderer["Renderer<br/>Main coordinator"]
        BlockRenderer["BlockRenderer<br/>Quadtree culling"]
        MinimapRenderer["MinimapRenderer"]
        OverlayRenderer["OverlayRenderer"]
    end
    
    subgraph "Content Registry"
        Blocks["Blocks<br/>Static definitions"]
        UnitTypes["UnitTypes<br/>Static definitions"]
        ContentLoader["ContentLoader<br/>JSON/HJSON parser"]
    end
    
    Logic --> World
    Control --> Logic
    World --> Groups
    
    Groups --> BuildingComp
    Groups --> UnitComp
    Groups --> BulletComp
    
    InputHandler --> DesktopInput
    InputHandler --> MobileInput
    InputHandler --> BuildPlans
    BuildPlans --> Control
    
    Renderer --> BlockRenderer
    Renderer --> MinimapRenderer
    Renderer --> OverlayRenderer
    
    BlockRenderer -.->|"draws"| BuildingComp
    
    ContentLoader --> Blocks
    ContentLoader --> UnitTypes
    Blocks -.->|"creates"| BuildingComp
    UnitTypes -.->|"creates"| UnitComp
```

**Sources:** 
- [core/src/mindustry/Vars.java:41-150]()
- [core/src/mindustry/core/Renderer.java:28-50]()
- [core/src/mindustry/input/InputHandler.java:51-139]()

---

## Core Concepts

### Blocks and Buildings

The game distinguishes between **Block** (static type definition) and **Building** (runtime entity instance).

| Concept | Class | Purpose |
|---------|-------|---------|
| Block Type | `Block` | Static definition (health, size, behavior) |
| Block Instance | `BuildingComp` | Runtime entity with modules (items, liquids, power) |
| Block Categories | `Blocks.*` | Content definitions (walls, turrets, production, etc.) |

```mermaid
graph LR
    BlockDef["Block<br/>(Type definition)"]
    Building["BuildingComp<br/>(Entity instance)"]
    
    ItemModule["ItemModule"]
    LiquidModule["LiquidModule"]
    PowerModule["PowerModule"]
    
    BlockDef -->|"creates"| Building
    Building --> ItemModule
    Building --> LiquidModule
    Building --> PowerModule
    
    Blocks["Blocks.java<br/>Static registry"]
    Blocks -.->|"defines"| BlockDef
```

**Example:** A `Turret` block definition in `Blocks.java` specifies range and reload time, while each placed turret is a `TurretBuild` instance (generated from `BuildingComp`) with current ammo and rotation state.

**Sources:**
- [core/src/mindustry/world/Block.java:43-150]()
- [core/src/mindustry/entities/comp/BuildingComp.java:54-161]()
- [core/src/mindustry/content/Blocks.java:43-158]()

### Units

Similar to blocks, units separate type from instance using `UnitType` and `UnitComp`.

| Concept | Class | Purpose |
|---------|-------|---------|
| Unit Type | `UnitType` | Static definition (speed, health, weapons) |
| Unit Instance | `UnitComp` | Runtime entity with AI controller |
| AI Controller | `UnitController` | Behavior logic (GroundAI, FlyingAI, CommandAI) |

```mermaid
graph TB
    UnitTypeDef["UnitType<br/>(Type definition)"]
    UnitEntity["UnitComp<br/>(Entity instance)"]
    
    UnitController["UnitController"]
    GroundAI["GroundAI"]
    FlyingAI["FlyingAI"]
    CommandAI["CommandAI<br/>(Player/RTS control)"]
    
    Weapons["Weapon[]<br/>Weapon mounts"]
    Abilities["Ability[]<br/>Special abilities"]
    
    UnitTypeDef -->|"creates"| UnitEntity
    UnitEntity --> UnitController
    UnitController -.-> GroundAI
    UnitController -.-> FlyingAI
    UnitController -.-> CommandAI
    
    UnitEntity --> Weapons
    UnitEntity --> Abilities
    
    UnitTypes["UnitTypes.java<br/>Static registry"]
    UnitTypes -.->|"defines"| UnitTypeDef
```

**Sources:**
- [core/src/mindustry/type/UnitType.java:43-156]()
- [core/src/mindustry/entities/comp/UnitComp.java:36-110]()
- [core/src/mindustry/content/UnitTypes.java:31-97]()

### Bullets and Combat

Bullets are entities with types that define damage, speed, and effects.

```mermaid
graph LR
    BulletTypeDef["BulletType<br/>(Projectile definition)"]
    BulletEntity["BulletComp<br/>(Projectile instance)"]
    
    Weapon["Weapon<br/>(Mounted on unit/turret)"]
    Turret["Turret<br/>(Building subclass)"]
    
    Weapon -->|"shoots"| BulletTypeDef
    Turret -->|"has weapons"| Weapon
    BulletTypeDef -->|"creates"| BulletEntity
    
    DamageUtil["Damage<br/>Utility class"]
    BulletEntity -->|"calls"| DamageUtil
    DamageUtil -.->|"damages"| BuildingComp["BuildingComp"]
    DamageUtil -.->|"damages"| UnitComp["UnitComp"]
```

**Sources:**
- [core/src/mindustry/entities/bullet/BulletType.java:1-50]()
- [core/src/mindustry/entities/comp/BulletComp.java:1-50]()
- [core/src/mindustry/world/blocks/defense/turrets/Turret.java:36-155]()
- [core/src/mindustry/entities/Damage.java:1-50]()

---

## Entity-Component System

Mindustry uses annotation-driven code generation to implement an Entity-Component System (ECS).

### Component Architecture

```mermaid
graph TB
    subgraph "Component Definitions (mindustry.entities.comp)"
        Posc["Posc<br/>Position component"]
        Velc["Velc<br/>Velocity component"]
        Healthc["Healthc<br/>Health component"]
        Teamc["Teamc<br/>Team component"]
        Builderc["Builderc<br/>Building ability"]
        Minerc["Minerc<br/>Mining ability"]
    end
    
    subgraph "Generated Entity Classes (mindustry.gen)"
        Unit["Unit<br/>@EntityDef"]
        Building["Building<br/>@EntityDef"]
        Bullet["Bullet<br/>@EntityDef"]
    end
    
    subgraph "Component Implementations"
        UnitComp["UnitComp<br/>@Component"]
        BuildingComp["BuildingComp<br/>@Component"]
        BulletComp["BulletComp<br/>@Component"]
    end
    
    UnitComp -.->|"implements"| Posc
    UnitComp -.->|"implements"| Velc
    UnitComp -.->|"implements"| Healthc
    UnitComp -.->|"implements"| Teamc
    UnitComp -.->|"implements"| Builderc
    UnitComp -.->|"implements"| Minerc
    
    BuildingComp -.->|"implements"| Posc
    BuildingComp -.->|"implements"| Healthc
    BuildingComp -.->|"implements"| Teamc
    
    BulletComp -.->|"implements"| Posc
    BulletComp -.->|"implements"| Velc
    BulletComp -.->|"implements"| Teamc
    
    UnitComp -->|"generates"| Unit
    BuildingComp -->|"generates"| Building
    BulletComp -->|"generates"| Bullet
```

**Key Annotations:**
- `@Component`: Defines a component implementation with mixins. [core/src/mindustry/entities/comp/UnitComp.java:35-35]()
- `@EntityDef`: Marks which components to combine into an entity class. [core/src/mindustry/entities/comp/BuildingComp.java:52-52]()
- Code generation occurs in the `annotations` module during compilation.

**Sources:**
- [core/src/mindustry/entities/comp/UnitComp.java:35-48]()
- [core/src/mindustry/entities/comp/BuildingComp.java:52-64]()

---

## Content Registration System

Content (blocks, units, items, liquids) is registered statically and loaded at startup.

### Content Loading Flow

```mermaid
graph TB
    Start["Game Startup"]
    
    subgraph "Static Content (Java)"
        BlocksLoad["Blocks.load()<br/>Defines all blocks"]
        UnitTypesLoad["UnitTypes.load()<br/>Defines all unit types"]
    end
    
    subgraph "Content Registry"
        ContentType["ContentType enum<br/>block, unit, item, etc."]
        ContentRegistry["content.getBy(ContentType)"]
    end
    
    subgraph "Mod System"
        ModLoader["Mods.load()"]
        JSONParser["JSON/HJSON parser"]
        ModContent["Mod-defined content"]
    end
    
    Start --> BlocksLoad
    Start --> UnitTypesLoad
    
    BlocksLoad --> ContentRegistry
    UnitTypesLoad --> ContentRegistry
    
    ModLoader --> JSONParser
    JSONParser --> ModContent
    ModContent --> ContentRegistry
    
    ContentRegistry -.->|"indexed by"| ContentType
```

**Example Registration:**
```java
// In UnitTypes.java
dagger = new UnitType("dagger"){{
    speed = 0.5f;
    hitSize = 8f;
    health = 150;
    weapons.add(new Weapon("large-weapon"){{
        reload = 13f;
        bullet = new BasicBulletType(2.5f, 9);
    }});
}};
```

**Sources:**
- [core/src/mindustry/content/Blocks.java:43-158]()
- [core/src/mindustry/content/UnitTypes.java:96-150]()

---

## Main Game Loop

The game runs at 60 FPS with distinct update phases.

### Update Sequence

```mermaid
graph TB
    Input["Input Processing<br/>InputHandler.update()"]
    
    subgraph "Game State Update"
        Logic["Logic.update()<br/>Wave spawning, rules"]
        World["World.update()<br/>Tile updates"]
        Groups["Groups.update()<br/>Entity updates"]
    end
    
    subgraph "Entity Updates (in Groups)"
        Buildings["Buildings update<br/>Production, power, etc."]
        Units["Units update<br/>AI, movement, weapons"]
        Bullets["Bullets update<br/>Movement, collision"]
    end
    
    subgraph "Rendering"
        Render["Renderer.draw()<br/>Layer-based rendering"]
        BlockRender["BlockRenderer.draw()"]
        UI["UI overlay"]
    end
    
    Input --> Logic
    Logic --> World
    World --> Groups
    
    Groups --> Buildings
    Groups --> Units
    Groups --> Bullets
    
    Buildings --> Render
    Units --> Render
    Bullets --> Render
    
    Render --> BlockRender
    Render --> UI
```

**Sources:**
- [core/src/mindustry/Vars.java:100-150]()
- [core/src/mindustry/core/Renderer.java:28-50]()

---

## Input Handling Architecture

Input is abstracted to support desktop and mobile platforms with different interaction models.

### Input System Structure

```mermaid
graph TB
    subgraph "Platform-Specific Input"
        Desktop["DesktopInput<br/>Mouse + Keyboard"]
        Mobile["MobileInput<br/>Touch + Gestures"]
    end
    
    subgraph "Abstract Input Handler"
        InputHandler["InputHandler<br/>Base class"]
        BuildPlans["BuildPlan queue<br/>Construction queue"]
        SelectedUnits["selectedUnits<br/>RTS unit selection"]
    end
    
    subgraph "Input Actions"
        PlaceBlock["Place block<br/>via BuildPlan"]
        CommandUnits["Command units"]
    end
    
    Desktop --> InputHandler
    Mobile --> InputHandler
    
    InputHandler --> BuildPlans
    InputHandler --> SelectedUnits
    
    BuildPlans --> PlaceBlock
```

**Key Differences:**
| Desktop | Mobile |
|---------|--------|
| Mouse cursor positioning [mindustry/input/DesktopInput.java:130-131]() | Touch/Gesture based [mindustry/input/MobileInput.java:1-50]() |
| Keyboard shortcuts (e.g. `Binding.schematicSelect`) [mindustry/input/DesktopInput.java:140-141]() | On-screen fragments [mindustry/input/InputHandler.java:123-125]() |

**Sources:**
- [core/src/mindustry/input/InputHandler.java:51-125]()
- [core/src/mindustry/input/DesktopInput.java:30-70]()

---

## Campaign and Planet System

Mindustry features a grand campaign involving multiple planets and sectors.

```mermaid
graph TB
    Universe["Universe<br/>Time simulation"]
    Planet["Planet<br/>3D Sphere/Grid"]
    Sector["Sector<br/>Hexagonal tile on Planet"]
    PlanetDialog["PlanetDialog<br/>3D Navigation UI"]
    
    Universe --> Planet
    Planet --> Sector
    PlanetDialog --> Planet
    PlanetDialog --> Sector
```

**Key Entities:**
- `Planet`: Represents a world (e.g., Serpulo, Erekir). [core/src/mindustry/type/Planet.java:43-100]()
- `Sector`: A specific playable area on a planet. [core/src/mindustry/type/Sector.java:1-50]()
- `PlanetDialog`: The 3D UI for selecting sectors and launching. [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-100]()

**Sources:**
- [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-180]()
- [core/src/mindustry/type/Planet.java:43-156]()

---

## Localization System

Mindustry supports 30+ languages through property file bundles.

### Bundle Structure

| Bundle File | Purpose |
|-------------|---------|
| `bundle.properties` | Default English strings [core/assets/bundles/bundle.properties:1-100]() |
| `bundle_ru.properties` | Russian translation |
| etc. | Other languages |

**Runtime Access:**
```java
Core.bundle.get("schematic.add") // "Save Schematic..."
```

**Sources:**
- [core/assets/bundles/bundle.properties:1-200]()

---

## Summary

Mindustry's architecture follows these key principles:

1. **Separation of Type and Instance**: Blocks/UnitTypes define behavior, BuildingComp/UnitComp are runtime entities.
2. **Entity-Component System**: Code generation creates entities from composable components.
3. **Static Content Registration**: All game content defined in Java, extensible via JSON mods.
4. **Layer-Based Rendering**: Specialized renderers with spatial culling for performance.
5. **Platform Abstraction**: Input handling abstracted for desktop and mobile.

For implementation details of specific systems, see the subsection pages linked at the top of this document.

---

