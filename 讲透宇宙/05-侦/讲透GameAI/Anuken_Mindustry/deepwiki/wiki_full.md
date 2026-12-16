# Page: Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/Mindustry-CodeStyle-IJ.xml
- CONTRIBUTING.md
- README.md
- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- android/res/mipmap-anydpi-v26/ic_launcher.xml
- android/res/mipmap-anydpi-v26/ic_launcher_round.xml
- android/res/xml/backup_rules.xml
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/blocks/liquid/liquid-overflow-gate-top.png
- core/assets-raw/sprites/blocks/liquid/liquid-overflow-gate.png
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/build.gradle
- core/src/mindustry/net/BeControl.java
- desktop/build.gradle
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- server/build.gradle
- settings.gradle
- tests/build.gradle
- tools/build.gradle

</details>



This document describes the multi-project Gradle structure of the Mindustry codebase, detailing the purpose and dependencies of each subproject. The repository is organized into several primary subprojects that separate platform-independent game logic from platform-specific implementations, build tooling, and testing infrastructure.

---

## Multi-Project Architecture

Mindustry uses a Gradle multi-project build with a root project that coordinates several subprojects. The architecture separates concerns into distinct modules with clear dependency relationships.

### Project Dependency Graph

```mermaid
graph TD
    root["Root Build<br/>(build.gradle)"]
    annotations[":annotations<br/>Annotation Processors"]
    core[":core<br/>Game Logic"]
    desktop[":desktop<br/>Desktop Platform"]
    android[":android<br/>Android Platform"]
    ios[":ios<br/>iOS Platform"]
    server[":server<br/>Headless Server"]
    tests[":tests<br/>Unit Tests"]
    tools[":tools<br/>Build Tools"]
    
    root --> annotations
    root --> core
    root --> desktop
    root --> android
    root --> ios
    root --> server
    root --> tests
    root --> tools
    
    annotations -->|"compile-time<br/>code generation"| core
    core -->|implementation| desktop
    core -->|implementation| android
    core -->|implementation| ios
    core -->|implementation| server
    core -->|testImplementation| tests
    core -->|implementation| tools
```

**Sources:** [settings.gradle:5-21](), [build.gradle:124-126](), [android/build.gradle:124]()

---

### Subproject Overview

| Subproject | Purpose | Key Dependencies | Output Artifacts |
|------------|---------|------------------|------------------|
| `:annotations` | Compile-time annotation processors for code generation | `javapoet`, `arc-core` | JAR with annotation processors |
| `:core` | Platform-independent game logic, entities, rendering | `arc-core`, `rhino`, `lz4-java` | Core JAR, assets, and generated code |
| `:desktop` | Desktop launcher with Steam and Discord integration | `:core`, `backend-sdl` | Executable JAR (`Mindustry.jar`) |
| `:android` | Android launcher with mobile-specific features | `:core`, `backend-android` | APK |
| `:ios` | iOS launcher with platform restrictions | `:core`, RoboVM | iOS application |
| `:server` | Headless dedicated server | `:core`, `backend-headless` | Server JAR (`server-release.jar`) |
| `:tests` | JUnit test suite | `:core`, `junit-jupiter` | Test reports |
| `:tools` | Asset processing and build utilities | `:core`, `arc-packer` | Processed sprites and fonts |

**Sources:** [settings.gradle:5-21](), [desktop/build.gradle:41-58](), [server/build.gradle:35-61](), [android/build.gradle:22-28]()

---

## Core Subprojects

### Annotations Project

The `:annotations` subproject provides compile-time annotation processors that generate boilerplate code for the entity component system, remote method calls, and serialization.

**Key Characteristics:**
- Processors are auto-registered via META-INF services [build.gradle:152-178]().
- Scans for classes extending `BaseProcessor` or implementing `Plugin` [build.gradle:158-172]().
- Generates the `mindustry.gen` package, which includes `Call`, `Unit`, and `Sounds` [README.md:58-67]().

**Sources:** [build.gradle:152-178](), [README.md:58-67]()

---

### Core Project

The `:core` subproject contains all platform-independent game logic. It is the largest subproject, serving as the foundation for all platform-specific implementations.

**Build Configuration:**
- Requires Java 17 or above to compile [settings.gradle:1-3]().
- Integrates with the Arc framework, either locally or via JitPack [build.gradle:7-13]().
- Includes generated source directories for annotation processor output [core/build.gradle:1]().

**Pre-generation Tasks:**
The build system executes several tasks to prepare metadata:
- `writeVersion()`: Generates `version.properties` with build number, date, and commit hash [build.gradle:123-150]().
- `generateLocales()`: Creates a `locales` file listing all supported languages from `assets/bundles/` [build.gradle:112-121]().

**Sources:** [settings.gradle:1-3](), [core/build.gradle:1](), [build.gradle:112-150]()

---

## Platform Launcher Projects

### Desktop Project

**Purpose:** Provides the desktop application launcher (`mindustry.desktop.DesktopLauncher`) [desktop/build.gradle:3]().

**Key Features:**
- Supports Steam integration when the `steam` version modifier is present [desktop/build.gradle:54-56]().
- Uses `packr` to bundle the JVM for Windows, Linux, and macOS [desktop/build.gradle:99-130]().
- Configures SDL-specific JVM arguments, such as `-XstartOnFirstThread` for macOS [desktop/build.gradle:18-20]().

**Sources:** [desktop/build.gradle:3-130]()

### Android Project

**Purpose:** Provides the Android application launcher (`mindustry.android.AndroidLauncher`) [android/AndroidManifest.xml:24]().

**Key Features:**
- Uses a custom `dalvik-dx` dependency for runtime DEX loading [android/build.gradle:127]().
- Merges assets from the core project and Android-specific folders [android/build.gradle:41]().
- Includes `proguard-rules.pro` for R8/ProGuard configuration to prevent stripping required classes [android/build.gradle:102-112]().

**Sources:** [android/build.gradle:30-127](), [android/AndroidManifest.xml:24]()

### Server Project

**Purpose:** Provides a headless dedicated server launcher (`mindustry.server.ServerLauncher`) [server/build.gradle:3]().

**Key Features:**
- The `dist` task excludes graphical assets like sprites, music, and shaders to reduce JAR size [server/build.gradle:41-53]().
- Includes a `BeControl` system for auto-updating bleeding-edge builds [core/src/mindustry/net/BeControl.java:140-165]().

**Sources:** [server/build.gradle:3-53](), [core/src/mindustry/net/BeControl.java:140-165]()

---

## Tools Project

**Purpose:** Provides build-time utilities for asset processing.

**Key Tasks:**
- `pack`: Processes raw sprites from `core/assets-raw/sprites/` into a texture atlas (`sprites.aatls`) using `arc.packer.TexturePacker` [tools/build.gradle:123-179]().
- `antialiasImages`: Applies an anti-aliasing filter to generated sprites to improve visual quality [tools/build.gradle:105-112](), [tools/build.gradle:158-174]().
- `fontgen`: A pipeline for generating icon fonts from SVGs [tools/build.gradle:205-208]().

**Sources:** [tools/build.gradle:105-208]()

---

## Build System Integration

### Code Entity to System Mapping

The following diagram bridges the high-level system names to their primary code entry points and configuration files.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DesktopLauncher["mindustry.desktop.DesktopLauncher"]
        ServerLauncher["mindustry.server.ServerLauncher"]
        AndroidLauncher["mindustry.android.AndroidLauncher"]
        ImagePacker["mindustry.tools.ImagePacker"]
        BeControl["mindustry.net.BeControl"]
    end

    subgraph "System Names"
        DesktopSystem["Desktop Platform"]
        ServerSystem["Headless Server"]
        AndroidSystem["Android Platform"]
        AssetPipeline["Asset Processing"]
        UpdateSystem["BE Update System"]
    end

    DesktopLauncher --- DesktopSystem
    ServerLauncher --- ServerSystem
    AndroidLauncher --- AndroidSystem
    ImagePacker --- AssetPipeline
    BeControl --- UpdateSystem
```

**Sources:** [desktop/build.gradle:3](), [server/build.gradle:3](), [android/AndroidManifest.xml:24](), [tools/build.gradle:144](), [core/src/mindustry/net/BeControl.java:24]()

### Project Directory Structure

The physical layout of the repository maps directly to the Gradle module structure.

```mermaid
graph TD
    root["/ (Root)"]
    coreDir["/core (Game Logic)"]
    desktopDir["/desktop (PC Launcher)"]
    androidDir["/android (Mobile Launcher)"]
    serverDir["/server (Headless)"]
    toolsDir["/tools (Asset Utils)"]
    assetsDir["/core/assets (Game Data)"]
    rawAssets["/core/assets-raw (Source Sprites)"]

    root --- coreDir
    root --- desktopDir
    root --- androidDir
    root --- serverDir
    root --- toolsDir
    coreDir --- assetsDir
    coreDir --- rawAssets
```

**Sources:** [settings.gradle:5-21](), [desktop/build.gradle:4](), [server/build.gradle:4](), [tools/build.gradle:129-134]()

---

## Build Dependencies and Utilities

### Versioning Logic
The build version is determined by the `buildversion` property. If missing, it defaults to "custom build" [build.gradle:89-92](). This version is baked into the game via the `writeVersion` task [build.gradle:123-150]().

### Asset Pipeline
The game requires a sprite atlas to run. If `sprites.aatls` is missing, the `desktop:run` and `android:assembleDebug` tasks will automatically trigger the `tools:pack` task [desktop/build.gradle:68-72](), [android/build.gradle:160-166]().

**Sources:** [build.gradle:89-150](), [desktop/build.gradle:68-72](), [android/build.gradle:160-166]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/deployment.yml
- .github/workflows/gradle-wrapper-validation.yml
- .github/workflows/pr.yml
- .github/workflows/push.yml
- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/build.gradle
- core/src/mindustry/net/BeControl.java
- desktop/build.gradle
- fastlane/metadata/android/ko-KR/full_description.txt
- fastlane/metadata/android/ko-KR/short_description.txt
- fastlane/metadata/android/ko-KR/summary.txt
- fastlane/metadata/android/ko-KR/title.txt
- fastlane/metadata/steam/korean/achievements.vdf
- fastlane/metadata/steam/korean/description.txt
- fastlane/metadata/steam/korean/short-description.txt
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- jitpack.yml
- server/build.gradle
- settings.gradle
- tests/build.gradle
- tools/build.gradle

</details>



## Purpose and Scope

This document describes the Gradle-based build system used to compile, package, and deploy Mindustry across multiple platforms. It covers the Gradle build configuration, asset generation pipeline, annotation processing, and CI/CD workflows. The system is designed to target desktop (Windows, Linux, macOS), Android, iOS, and dedicated server platforms from a unified Java 17 codebase.

## Build System Architecture

Mindustry uses a multi-module Gradle project structure. The root `build.gradle` manages global versioning, repository resolution, and shared tasks, while submodules handle platform-specific logic.

```mermaid
graph TB
    subgraph "Build Configuration"
        RootBG["build.gradle (Root)"]
        SettingsG["settings.gradle"]
        Wrapper["gradle-wrapper.properties"]
    end
    
    subgraph "Sub-Projects"
        Core["core"]
        Desktop["desktop"]
        Android["android"]
        Server["server"]
        Tools["tools"]
        Annotations["annotations"]
    end
    
    RootBG --> Core
    RootBG --> Desktop
    RootBG --> Android
    RootBG --> Server
    
    Core --> Annotations
    Desktop --> Core
    Android --> Core
    Server --> Core
    Tools --> Core
    
    subgraph "External Integration"
        Arc["Arc Framework (JitPack/Local)"]
        GitHub["GitHub Actions (CI/CD)"]
        Fastlane["Fastlane (Store Metadata)"]
    end

    RootBG -.-> Arc
    GitHub -.-> RootBG
```

**Sources:** [build.gradle:1-180](), [settings.gradle:1-41](), [gradle/wrapper/gradle-wrapper.properties:1-6]()

## Gradle Configuration

### Dependency Management & Arc Integration
The build system relies heavily on the **Arc** framework. The `arcModule` closure in the root build script dynamically resolves dependencies based on whether a local checkout of Arc exists in the parent directory.

- **Local Development:** If `../Arc` exists, it uses `includeBuild` in `settings.gradle` [settings.gradle:28-33]() and resolves modules locally [build.gradle:7-13]().
- **Production/CI:** Resolves via JitPack using a specific `archash` defined in the build properties [build.gradle:5-13]().

### Versioning System
The versioning is controlled by several variables and tasks that generate a `version.properties` file used at runtime by the `Version` class.

| Variable | Description | Source |
|----------|-------------|--------|
| `versionNumber` | Major release version (e.g., "8") | [build.gradle:41]() |
| `versionModifier` | Build type (e.g., "release", "beta", "steam") | [build.gradle:42]() |
| `versionType` | Distribution type (e.g., "official") | [build.gradle:43]() |
| `buildversion` | Incremental build number from CI | [build.gradle:89-92]() |

The `writeVersion` task [build.gradle:123-150]() automates the creation of `core/assets/version.properties`, injecting the current timestamp and Git commit hash if available.

**Sources:** [build.gradle:4-13](), [build.gradle:40-50](), [build.gradle:123-150]()

## Asset Generation Pipeline

The `tools` module contains utilities for processing raw assets into game-ready formats.

### Sprite Packing and Antialiasing
The `pack` task in `tools/build.gradle` [tools/build.gradle:123-193]() performs the following steps:
1. **Generation:** Runs `mindustry.tools.ImagePacker` to generate procedural sprites (e.g., unit shadows, rotations) [tools/build.gradle:143-147]().
2. **Antialiasing:** Applies a custom 9-point sampling antialiasing algorithm [tools/build.gradle:32-103]() to generated sprites to smooth edges.
3. **Texture Packing:** Uses `arc.packer.TexturePacker` to create `sprites.aatls` at 4096px (standard) and 2048px (fallback) resolutions [tools/build.gradle:179-191]().

### Localization and Metadata
The `generateLocales` closure [build.gradle:112-121]() scans the `assets/bundles/` directory to generate a `locales` manifest file. It also indexes schematic base parts from `assets/baseparts/`.

**Sources:** [tools/build.gradle:123-193](), [build.gradle:112-121]()

## Annotation Processing

Mindustry uses custom annotation processors to generate boilerplate code for the Entity-Component System (ECS) and other systems.

### Processor Discovery
To avoid manual registration, the build system includes tasks to auto-generate `META-INF/services` files:
- **`writeProcessors`**: Scans the `annotations` module for classes extending `BaseProcessor` and registers them as `javax.annotation.processing.Processor` [build.gradle:152-164]().
- **`writePlugins`**: Registers compiler plugins implementing `com.sun.source.util.Plugin` [build.gradle:166-178]().

### KAPT Integration
The `core` module applies the Kotlin KAPT plugin [build.gradle:31-32]() to handle annotation processing for both Java and Kotlin sources, ensuring that generated entity classes are available during the main compilation phase.

**Sources:** [build.gradle:152-178](), [build.gradle:30-32]()

## Platform Deployment Tasks

### Desktop (Windows, Linux, macOS)
The `desktop` module uses **Packr** to bundle the JAR with a minimized JRE.
- **`dist` Task**: Creates a fat JAR containing all dependencies and assets [desktop/build.gradle:41-66]().
- **`packr` Tasks**: Iterates through `Linux64`, `Windows64`, and `MacOS` to create native executables [desktop/build.gradle:99-195]().

### Android
The `android` module uses the standard Android Gradle Plugin (AGP).
- **`deploy` Task**: Assembles a release APK and renames it using `generateDeployName` for consistency [android/build.gradle:22-28]().
- **Minification**: Uses R8/ProGuard with specific rules to prevent stripping default interface methods which are required for mod compatibility [android/build.gradle:102-112]().

### Server
The `server` module provides a headless distribution.
- **`deploy` Task**: Packages the server JAR and includes a `server_template` folder containing startup scripts [server/build.gradle:79-96]().

**Sources:** [desktop/build.gradle:41-195](), [android/build.gradle:22-121](), [server/build.gradle:79-96]()

## CI/CD Workflows

The project uses GitHub Actions for automated testing and deployment.

### Workflow Logic
| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `push.yml` | Push to master | Runs unit tests, updates localization bundles, and triggers Bleeding Edge (BE) builds [push.yml:1-60](). |
| `pr.yml` | Pull Request | Validates PRs by running tests and building a testable desktop JAR [pr.yml:1-33](). |
| `deployment.yml` | Tag (`v*`) | Creates a GitHub Release, uploads JARs, updates documentation, and triggers F-Droid builds [deployment.yml:1-91](). |

### Bleeding Edge (BE) Updates
The `BeControl` class [core/src/mindustry/net/BeControl.java:24]() handles in-game updates for "Bleeding Edge" builds. It queries the GitHub API for the latest release in the `Anuken/MindustryBuilds` repository [core/src/mindustry/net/BeControl.java:65-88]().

**Sources:** [.github/workflows/push.yml:1-60](), [.github/workflows/deployment.yml:1-91](), [core/src/mindustry/net/BeControl.java:24-173]()

## Store Metadata (Fastlane)

Mindustry utilizes Fastlane metadata structures for multi-language store listings.
- **Android:** Located in `fastlane/metadata/android/`, supporting locales like `ko-KR`. It includes `title.txt`, `short_description.txt`, and `full_description.txt`.
- **Steam:** Located in `fastlane/metadata/steam/`, managing achievements (`achievements.vdf`) and descriptions across languages like Korean.

**Sources:** [fastlane/metadata/android/ko-KR/title.txt](), [fastlane/metadata/steam/korean/achievements.vdf]() (referenced by directory structure).

---

# Page: Core Game Engine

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

# Page: Application Lifecycle and Initialization

# Application Lifecycle and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/assets/shaders/planet.vert
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/Vars.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/ContentLoader.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/Weather.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java
- desktop/src/mindustry/desktop/DesktopLauncher.java
- ios/src/mindustry/ios/IOSLauncher.java
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



## Purpose and Scope

This document describes the application startup sequence, from platform-specific launcher creation through asset loading and initialization of core game systems. It covers the `ClientLauncher` abstract class, platform implementations, global state initialization via `Vars`, and the ordered loading of subsystems and modules.

For information about game state management during gameplay, see Game State and World Management. For rendering system initialization, see Rendering System. For mod loading specifics, see Mod Loading and Management.

---

## Initialization Sequence Overview

The application initialization follows a strict sequence to ensure dependencies are available when needed. The lifecycle is managed by `ApplicationCore` and its subclass `ClientLauncher`.

```mermaid
graph TD
    Start["Application Start"]
    PlatformCreate["Platform Launcher Created<br/>(Desktop/Android/iOS)"]
    Setup["ClientLauncher.setup()"]
    CheckLaunch["Vars.checkLaunch()"]
    LoadLogger["Vars.loadLogger()"]
    AssetSetup["Asset Manager Setup"]
    VarsLoad["Vars.loadAsync()"]
    LoadSettings["Vars.loadSettings()"]
    VarsInit["Vars.init()"]
    ContentLoad["Content Loading"]
    ClientInit["ClientLauncher.init()"]
    UIInit["UI Initialization"]
    FinishLaunch["Vars.finishLaunch()"]
    Ready["Application Ready"]
    
    Start --> PlatformCreate
    PlatformCreate --> Setup
    Setup --> CheckLaunch
    CheckLaunch --> LoadLogger
    LoadLogger --> AssetSetup
    AssetSetup --> VarsLoad
    VarsLoad --> LoadSettings
    LoadSettings --> VarsInit
    VarsInit --> ContentLoad
    ContentLoad --> ClientInit
    ClientInit --> UIInit
    UIInit --> FinishLaunch
    FinishLaunch --> Ready
```

**Initialization Flow Diagram** - Shows the sequential stages of application startup from platform launcher creation to application ready state.

Sources: [core/src/mindustry/ClientLauncher.java:27-236](), [core/src/mindustry/Vars.java:293-402]()

---

## Platform Launcher Architecture

Mindustry uses a multi-platform architecture where platform-specific launchers extend the abstract `ClientLauncher` class and implement the `Platform` interface.

```mermaid
classDiagram
    class ApplicationCore {
        <<abstract>>
        +setup()
        +init()
        +resize()
        +update()
        +dispose()
    }
    
    class ClientLauncher {
        <<abstract>>
        -LoadRenderer loader
        -long beginTime
        -boolean finished
        +setup()
        +init()
        +resize()
    }
    
    class Platform {
        <<interface>>
        +loadJar(Fi, ClassLoader) ClassLoader
        +getNet() NetProvider
        +createScripts() Scripts
        +getScriptContext() Context
        +shareFile(Fi)
        +showFileChooser(...)
        +getUUID() String
    }
    
    class DesktopLauncher {
        -String[] args
        -boolean useDiscord
        -Throwable steamError
        +main(String[])
        -initSteam(String[])
    }
    
    class AndroidLauncher {
        -FileChooser chooser
        -Runnable permCallback
        +onCreate(Bundle)
        +loadJar(Fi, ClassLoader) ClassLoader
    }
    
    class IOSLauncher {
        -boolean forced
        +createApplication() IOSApplication
        +shareFile(Fi)
    }
    
    ApplicationCore <|-- ClientLauncher
    ClientLauncher <|-- DesktopLauncher
    ClientLauncher <|-- AndroidLauncher
    ClientLauncher <|-- IOSLauncher
    Platform <|.. DesktopLauncher
    Platform <|.. AndroidLauncher
    Platform <|.. IOSLauncher
```

**Platform Launcher Class Hierarchy** - The inheritance structure showing how platform-specific launchers extend the common base and implement platform-specific features.

Sources: [core/src/mindustry/ClientLauncher.java:27-236](), [desktop/src/mindustry/desktop/DesktopLauncher.java:33-267](), [android/src/mindustry/android/AndroidLauncher.java:30-218](), [ios/src/mindustry/ios/IOSLauncher.java:31-259](), [core/src/mindustry/core/Platform.java:23-188]()

### Platform-Specific Entry Points

Each platform has its own entry point mechanism:

| Platform | Entry Point | Key Features |
|----------|-------------|--------------|
| Desktop | `DesktopLauncher.main()` | OpenGL version selection, Steam API, Discord RPC, command-line arguments |
| Android | `AndroidLauncher.onCreate()` | DEX class loading, permission handling, file chooser via intents |
| iOS | `IOSLauncher.createApplication()` | UIKit integration, document browser, restricted JAR loading |

Sources: [desktop/src/mindustry/desktop/DesktopLauncher.java:40-111](), [android/src/mindustry/android/AndroidLauncher.java:37-56](), [ios/src/mindustry/ios/IOSLauncher.java:35-42]()

---

## ClientLauncher Setup Phase

The `setup()` method in `ClientLauncher` performs early initialization before assets are loaded.

```mermaid
graph TD
    SetupStart["ClientLauncher.setup()"]
    DataDir["Set Data Directory"]
    CheckLaunch["checkLaunch()"]
    LoadLogger["loadLogger()"]
    FileLogger["loadFileLogger()"]
    CreateLoader["Create LoadRenderer"]
    FireEvent["Fire ClientCreateEvent"]
    SetPlatform["platform = this"]
    GLInfo["Log GL Information"]
    SetDelta["Configure Time.setDeltaProvider()"]
    LoadColors["UI.loadColors()"]
    CreateBatch["batch = new SpriteBatch()"]
    CreateAssets["assets = new AssetManager()"]
    SetupLoaders["Setup Custom Loaders"]
    LoadAssets["Load Initial Assets"]
    SetupEnd["Setup Complete"]
    
    SetupStart --> DataDir
    DataDir --> CheckLaunch
    CheckLaunch --> LoadLogger
    LoadLogger --> FileLogger
    FileLogger --> CreateLoader
    CreateLoader --> FireEvent
    FireEvent --> SetPlatform
    SetPlatform --> GLInfo
    GLInfo --> SetDelta
    SetDelta --> LoadColors
    LoadColors --> CreateBatch
    CreateBatch --> CreateAssets
    CreateAssets --> SetupLoaders
    SetupLoaders --> LoadAssets
    LoadAssets --> SetupEnd
```

**ClientLauncher Setup Sequence** - The ordered steps during the setup phase, including logger initialization, asset manager creation, and custom loader registration.

Sources: [core/src/mindustry/ClientLauncher.java:37-173]()

### Key Setup Operations

1.  **Data Directory Configuration**: Reads `mindustry.data.dir` system property or `MINDUSTRY_DATA_DIR` environment variable [core/src/mindustry/ClientLauncher.java:38-41]().
2.  **Launch Failure Detection**: Calls `checkLaunch()` to detect if the previous launch crashed [core/src/mindustry/Vars.java:382-392]().
3.  **Logger Initialization**:
    *   `loadLogger()` - Sets up console logger with color formatting [core/src/mindustry/Vars.java:404-436]().
    *   `loadFileLogger()` - Creates `last_log.txt` file logger [core/src/mindustry/Vars.java:438-463]().
4.  **OpenGL Detection**: Logs GL version, max texture size, and GPU detection [core/src/mindustry/ClientLauncher.java:55-66]().
5.  **Asset Manager Setup**: Creates custom loaders for specialized types like `Sound` and `Music` using the `mainExecutor` [core/src/mindustry/ClientLauncher.java:88-146]().
6.  **Initial Asset Loading**: Loads the main texture atlas (`sprites.aatls`), fonts, and core audio assets [core/src/mindustry/ClientLauncher.java:159-166]().

Sources: [core/src/mindustry/ClientLauncher.java:37-173](), [core/src/mindustry/Vars.java:382-463]()

---

## Vars Global State Initialization

The `Vars` class serves as the central hub for game state and subsystem access. It implements `Loadable` to integrate with the `AssetManager`.

```mermaid
graph LR
    VarsClass["Vars (static fields)"]
    LoadAsync["loadAsync()"]
    LoadSettings["loadSettings()"]
    Init["init()"]
    
    LoadSync["loadSync()"]
    
    VarsClass -->|"AssetManager calls"| LoadAsync
    LoadAsync --> LoadSettings
    LoadSettings --> Init
    VarsClass -->|"AssetManager calls"| LoadSync
    
    subgraph "Global Subsystems (Vars.*)"
        Net["net: Net"]
        Content["content: ContentLoader"]
        State["state: GameState"]
        Mods["mods: Mods"]
        Maps["maps: Maps"]
        UI["ui: UI"]
        Renderer["renderer: Renderer"]
        Control["control: Control"]
        World["world: World"]
    end
    
    Init --> Net
    Init --> Content
    Init --> State
    Init --> Mods
    Init --> Maps
    
    LoadSync --> UI
    LoadSync --> Renderer
    LoadSync --> Control
    LoadSync --> World
```

**Vars Global State Initialization Flow** - Shows how the `Vars` class initializes global subsystems through its `Loadable` interface implementation.

Sources: [core/src/mindustry/Vars.java:43-540]()

### Subsystem Creation Sequence

The `Vars.init()` method creates core game subsystems in dependency order:

1.  **Version and Locales**: Initializes `Version` and loads language bundles [core/src/mindustry/Vars.java:304-307]().
2.  **File System**: Sets up data directories for maps, saves, mods, and schematics [core/src/mindustry/Vars.java:326-334]().
3.  **Core Modules**:
    *   `Mods`: Handles mod discovery and loading [core/src/mindustry/Vars.java:344]().
    *   `ContentLoader`: Manages registration of blocks, units, and other content [core/src/mindustry/Vars.java:345]().
    *   `World`: Manages the tile grid and physics [core/src/mindustry/Vars.java:353]().
    *   `Universe`: Manages campaign sector simulation [core/src/mindustry/Vars.java:354]().
4.  **Content Discovery**: Triggers `mods.load()` and `maps.load()` to populate the game with data [core/src/mindustry/Vars.java:374-375]().

Sources: [core/src/mindustry/Vars.java:299-378]()

---

## Module Loading Sequence

After `Vars.init()`, `ClientLauncher.init()` completes the setup by instantiating the controller and renderer.

```mermaid
sequenceDiagram
    participant Assets as AssetManager
    participant CL as ClientLauncher
    participant Vars as Vars
    participant Content as ContentLoader
    participant Mods as Mods
    participant UI as UI
    participant Renderer as Renderer
    participant Control as Control
    
    Assets->>CL: loadAsync() callbacks complete
    CL->>CL: init()
    CL->>Renderer: renderer = new Renderer()
    CL->>Control: control = new Control()
    CL->>UI: ui = new UI()
    UI->>UI: loadSync()
    UI->>UI: init()
    CL->>Mods: mods.loadScripts()
    CL->>Content: content.init()
    Content->>Content: createBaseContent()
    Content->>Mods: mods.loadContent()
    CL->>CL: Fire ClientLoadEvent
    CL->>Vars: finishLaunch()
```

**Module Loading Sequence Diagram** - The interaction between subsystems during the final initialization phase.

Sources: [core/src/mindustry/ClientLauncher.java:175-236](), [core/src/mindustry/core/Renderer.java:100-129](), [core/src/mindustry/core/Control.java:63-197]()

### Content Initialization Order

Content is loaded via `ContentLoader.init()`, which follows a specific order:
1.  **Base Content**: Built-in game content definitions.
2.  **Mod Content**:
    *   Java mods' `loadContent()` methods are invoked [core/src/mindustry/mod/Mods.java:871-880]().
    *   JSON/HJSON content files are parsed and registered [core/src/mindustry/mod/Mods.java:905-944]().

Sources: [core/src/mindustry/mod/Mods.java:870-970](), [core/src/mindustry/ctype/ContentLoader.java:60-80]()

---

## Launch Failure Detection and Recovery

Mindustry implements a crash detection mechanism to prevent boot loops when mods cause crashes.

### Launch Detection Implementation

1.  **checkLaunch()**: Called early in `setup()`. It creates a `launchid.dat` file. If the file already exists, it means the previous session did not close cleanly [core/src/mindustry/Vars.java:382-392]().
2.  **Recovery**: If a failure is detected, the `failedToLaunch` flag is set. If the `modcrashdisable` setting is enabled, `mods.load()` will skip loading any mod code or scripts to allow the game to reach the main menu [core/src/mindustry/mod/Mods.java:485-487]().
3.  **finishLaunch()**: Called once the UI is ready and initialization is successful. It deletes the `launchid.dat` file, marking the launch as successful [core/src/mindustry/Vars.java:395-402]().

Sources: [core/src/mindustry/Vars.java:380-402](), [core/src/mindustry/mod/Mods.java:484-487]()

---

## Platform-Specific Initialization Details

### Desktop Platform
Desktop initialization includes specialized `GpuDetect` logic to handle driver-specific workarounds and integrates Steam/Discord services [desktop/src/mindustry/desktop/DesktopLauncher.java:45-132]().

### Android Platform
Android uses `DexClassLoader` to load mod JARs, as the standard JVM `URLClassLoader` is not supported. It also implements a specific security workaround for Android 14+ by copying JARs to a read-only cache directory before loading [android/src/mindustry/android/AndroidLauncher.java:74-126]().

### iOS Platform
iOS initialization is restricted by the platform's inability to load dynamic code. It focuses on setting up the `UIDocumentBrowserViewController` for save and map management [ios/src/mindustry/ios/IOSLauncher.java:67-146]().

Sources: [desktop/src/mindustry/desktop/DesktopLauncher.java:40-266](), [android/src/mindustry/android/AndroidLauncher.java:74-126](), [ios/src/mindustry/ios/IOSLauncher.java:31-259]()

---

# Page: Game State and World Management

# Game State and World Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/GameState.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/game/Gamemode.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/game/Waves.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



This page documents the core state management systems in Mindustry: `GameState`, `World`, `Universe`, and the event-driven architecture that coordinates game systems. For rendering details, see page 2.4. For input handling, see page 5.1.

## Overview

Mindustry's state management is centered around three core modules that work together to maintain and update the game world:

- **`GameState`**: Central state manager tracking current game mode, wave progress, teams, rules, and win/loss conditions [core/src/mindustry/core/GameState.java:1-30]().
- **`World`**: Manages the tile grid, map data, and provides spatial operations for buildings and entities [core/src/mindustry/core/World.java:1-50]().
- **`Logic`**: The application listener responsible for handling the progression of entities, waves, and game state events [core/src/mindustry/core/Logic.java:37-40]().
- **`Universe`**: Handles global turn-based sector simulation when not actively playing a sector [core/src/mindustry/game/Universe.java:1-50]().
- **`Events`**: Event-driven architecture that coordinates communication between systems without tight coupling [core/src/mindustry/game/EventType.java:1-50]().

These systems are coordinated through the `Vars` class, which serves as a global dependency injection container providing access to all major game systems [core/src/mindustry/Vars.java:258-300]().

**Diagram: State Management Architecture**

```mermaid
graph TB
    Vars["Vars<br/>(Global DI Container)"]
    
    subgraph "State Management Core"
        GameState["GameState<br/>state, rules, teams"]
        World["World<br/>tiles, width, height"]
        Universe["Universe<br/>sectors, turn timer"]
    end
    
    subgraph "Game State Components"
        State["State enum<br/>(playing, paused, menu)"]
        Rules["Rules<br/>(gameplay parameters)"]
        Teams["Teams<br/>(TeamData for each team)"]
        Stats["Stats<br/>(playtime, waves, etc)"]
    end
    
    subgraph "World Components"
        Tiles["Tiles<br/>(2D tile array)"]
        Tile["Tile<br/>(block, floor, build)"]
        Block["Block<br/>(type definition)"]
        Building["Building<br/>(tile entity)"]
    end
    
    subgraph "Coordination"
        Logic["Logic<br/>update() loop"]
        Control["Control<br/>Input & Saves"]
        Events["Events<br/>fire() and on()"]
    end
    
    Vars --> GameState
    Vars --> World
    Vars --> Universe
    Vars --> Logic
    Vars --> Control
    
    GameState --> State
    GameState --> Rules
    GameState --> Teams
    GameState --> Stats
    
    World --> Tiles
    Tiles --> Tile
    Tile --> Block
    Tile --> Building
    
    Logic --> GameState
    Logic --> World
    Logic --> Universe
    Logic --> Events
    
    Events -.->|StateChangeEvent| GameState
    Events -.->|WorldLoadEvent| World
    Events -.->|WaveEvent| GameState
```
Sources: [core/src/mindustry/Vars.java:258-290](), [core/src/mindustry/core/GameState.java:1-50](), [core/src/mindustry/core/Logic.java:37-40](), [core/src/mindustry/core/Control.java:50-66]()

## GameState Class

The `GameState` class is the central state manager for all game sessions. It tracks the current game mode, wave progression, team data, rules, and win/loss conditions [core/src/mindustry/core/GameState.java:1-48]().

### State Enum

The `State` enum defines the different modes the game can be in [core/src/mindustry/core/GameState.java:166-170]():

| State | Description | Common Transitions |
|-------|-------------|-------------------|
| `playing` | Active gameplay with entity updates | From `paused` when resumed |
| `paused` | Game paused, no updates | From `playing` when paused |
| `menu` | In main menu or map selection | From `playing` after reset |

State changes fire `StateChangeEvent` to notify other systems [core/src/mindustry/core/GameState.java:80-84]().

### Wave Management

`GameState` tracks wave progression for wave-based game modes [core/src/mindustry/core/GameState.java:25-30]():

- `wave`: Current wave number (increments when wave spawns).
- `wavetime`: Countdown timer until next wave in ticks (60 ticks = 1 second).
- `enemies`: Current count of enemy units (tracked by `Logic`).

Wave timing is updated in `Logic.update()` when rules allow [core/src/mindustry/core/Logic.java:515-523]().

Sources: [core/src/mindustry/core/GameState.java:1-170](), [core/src/mindustry/core/Logic.java:515-523]()

## World Class

The `World` class manages the tile grid that forms the game map. It provides spatial operations for placing blocks, querying tiles, and managing map state [core/src/mindustry/core/World.java:1-100]().

### Tile Grid

The world is a 2D grid where each position contains a `Tile` object. Tiles are accessed through the `tiles` field [core/src/mindustry/core/World.java:30-45]():

```java
// Direct tile access
Tile tile = world.tiles.get(x, y);  // Fast array lookup
Tile tile = world.tile(x, y);        // With bounds checking
```

Each `Tile` contains the block, floor, overlay (ore), and the `Building` entity (if any) [core/src/mindustry/world/Tile.java:1-50]().

### Loading Maps

`World.loadMap()` initializes the tile grid from a `Map` object, resizes the grid, applies generation filters, and fires `WorldLoadEvent` [core/src/mindustry/core/World.java:200-400]().

Sources: [core/src/mindustry/core/World.java:1-400](), [core/src/mindustry/world/Tile.java:1-50]()

## Rules System

The `Rules` class defines current configuration for how the game functions. It does not store state, but rather parameters [core/src/mindustry/game/Rules.java:23-25]().

### Key Rule Categories

| Category | Description | Field Example |
|----------|-------------|---------------|
| **Sandbox** | Infinite resources and build speed | `infiniteResources` [core/src/mindustry/game/Rules.java:27]() |
| **Wave** | Timing and spawning of enemies | `waveTimer`, `waveSpacing` [core/src/mindustry/game/Rules.java:31, 159]() |
| **Combat** | Damage and health multipliers | `unitDamageMultiplier`, `blockHealthMultiplier` [core/src/mindustry/game/Rules.java:85, 111]() |
| **Building** | Construction constraints | `ghostBlocks`, `buildCostMultiplier` [core/src/mindustry/game/Rules.java:95, 115]() |
| **Campaign** | Sector-specific constraints | `sector`, `coreIncinerates` [core/src/mindustry/game/Rules.java:144, 147]() |

**Diagram: Rules Interaction**

```mermaid
graph LR
    Rules["Rules.java"]
    Logic["Logic.java"]
    Control["Control.java"]
    CustomRulesDialog["CustomRulesDialog.java"]

    CustomRulesDialog -- "Configures" --> Rules
    Logic -- "Reads to enforce mechanics" --> Rules
    Control -- "Reads for UI/Input behavior" --> Rules
    
    subgraph "Rule Components"
        Teams["TeamRules teams"]
        Objectives["Seq objectives"]
        Weather["Seq weather"]
    end
    
    Rules --> Teams
    Rules --> Objectives
    Rules --> Weather
```

Sources: [core/src/mindustry/game/Rules.java:23-160](), [core/src/mindustry/ui/dialogs/CustomRulesDialog.java:31-160]()

## Planet and Sector Management

Campaign progression is managed via `Planet` and `Sector` types.

- **`Planet`**: Defines a celestial body, its grid, generator, and atmosphere [core/src/mindustry/type/Planet.java:31-110]().
- **`Sector`**: Represents a specific landing site on a planet grid, containing `SectorInfo` [core/src/mindustry/type/Sector.java:1-50]().
- **`PlanetDialog`**: The UI interface for navigating the campaign map and launching to sectors [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-78]().

### Launch Sequence

When launching to a new sector, the `Renderer` manages the transition via `LaunchAnimator` [core/src/mindustry/core/Renderer.java:55, 182-189](). `CoreBlock` handles the landing animation and player spawning [core/src/mindustry/world/blocks/storage/CoreBlock.java:57-65, 94-121]().

Sources: [core/src/mindustry/type/Planet.java:31-140](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-179](), [core/src/mindustry/core/Renderer.java:182-190](), [core/src/mindustry/world/blocks/storage/CoreBlock.java:94-121]()

## Logic and Control Modules

The engine separates logic (authoritative simulation) from control (client-side input and orchestration).

### Logic Module (`Logic.java`)
Handles entity updates, wave spawning, and event listening for gameplay triggers.
- **Event Handling**: Listens for `BlockDestroyEvent` to create ghost blocks [core/src/mindustry/core/Logic.java:41-51]().
- **Campaign Logic**: Adjusts rules for campaign maps upon loading [core/src/mindustry/core/Logic.java:104-121]().
- **Win/Loss**: Fires `GameOverEvent` when player cores are destroyed [core/src/mindustry/core/Logic.java:328-335]().

### Control Module (`Control.java`)
Manages input, sound, and save state. It is not instantiated on headless servers [core/src/mindustry/core/Control.java:45-49]().
- **Input Handling**: Wraps an `InputHandler` to process player actions [core/src/mindustry/core/Control.java:53]().
- **Saves**: Manages the `Saves` system for persistent game state [core/src/mindustry/core/Control.java:64]().
- **Indicators**: Tracks damage indicators for player structures [core/src/mindustry/core/Control.java:68-72]().

Sources: [core/src/mindustry/core/Logic.java:37-335](), [core/src/mindustry/core/Control.java:45-121]()

## Event-Driven Architecture

Mindustry uses a central `Events` bus to decouple systems.

| Event Class | Trigger Point | Listener Example |
|-------------|---------------|------------------|
| `WorldLoadEvent` | After `World.loadMap()` [core/src/mindustry/core/World.java:400]() | `Renderer` resets background buffers [core/src/mindustry/core/Renderer.java:122-128]() |
| `StateChangeEvent` | When `GameState.set()` is called [core/src/mindustry/core/GameState.java:81]() | `Control` updates platform RPC [core/src/mindustry/core/Control.java:84-88]() |
| `SectorCaptureEvent` | When an enemy base is destroyed [core/src/mindustry/core/Logic.java:134]() | `Control` checks for auto-unlocks [core/src/mindustry/core/Control.java:177-185]() |
| `WaveEvent` | When a new wave spawns [core/src/mindustry/core/Logic.java:535]() | `Control` plays spawn sound [core/src/mindustry/core/Control.java:123-130]() |

Sources: [core/src/mindustry/core/GameState.java:80-85](), [core/src/mindustry/core/Logic.java:41-185](), [core/src/mindustry/core/Control.java:68-185](), [core/src/mindustry/core/Renderer.java:79-83]()

---

# Page: Entity-Component System

# Entity-Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- annotations/src/main/java/mindustry/annotations/Annotations.java
- annotations/src/main/java/mindustry/annotations/BaseProcessor.java
- annotations/src/main/java/mindustry/annotations/entity/EntityIO.java
- annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java
- annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java
- annotations/src/main/java/mindustry/annotations/remote/CallGenerator.java
- annotations/src/main/java/mindustry/annotations/util/AnnotationProxyMaker.java
- annotations/src/main/java/mindustry/annotations/util/Selement.java
- annotations/src/main/java/mindustry/annotations/util/Smethod.java
- annotations/src/main/java/mindustry/annotations/util/Stype.java
- annotations/src/main/java/mindustry/annotations/util/Svar.java
- annotations/src/main/java/mindustry/annotations/util/TypeIOResolver.java
- annotations/src/main/resources/classids.properties
- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/core/PerfCounter.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/GroupDefs.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/net/Packet.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



## Purpose and Scope

This document explains Mindustry's Entity-Component System (ECS), an annotation-driven architecture that generates entity classes from component definitions at compile time. The ECS manages the three primary entity types in the game: Buildings, Units, and Bullets. 

For information about specific entity behaviors, see:
- Block system architecture: [3.2.1 Block Architecture and Components]()
- Unit AI and control: [3.3.2 Unit AI and Control Systems]()
- Bullet behavior: [6.1 Bullet and Projectile System]()

## Architecture Overview

Mindustry implements a compile-time ECS using annotation processing. Components are abstract classes marked with `@Component`, entity types are specified via `@EntityDef` annotations, and concrete entity classes are generated automatically during compilation.

### High-Level ECS Architecture

```mermaid
graph TB
    subgraph "Annotation Layer"
        Component["@Component<br/>Abstract Component Classes"]
        EntityDef["@EntityDef<br/>Entity Type Specifications"]
        Import["@Import<br/>Field Dependencies"]
    end
    
    subgraph "Component Definitions"
        UnitComp["UnitComp<br/>Unit behavior & state"]
        BuildingComp["BuildingComp<br/>Building state & modules"]
        BulletComp["BulletComp<br/>Projectile physics"]
        
        Physicsc["Physicsc<br/>Physics & collision"]
        Healthc["Healthc<br/>Health & damage"]
        Teamc["Teamc<br/>Team affiliation"]
        Posc["Posc<br/>Position & movement"]
    end
    
    subgraph "Code Generation"
        AnnotationProcessor["Annotation Processor<br/>Compile-time generation"]
        GeneratedClasses["Generated Entity Classes<br/>Unit, Building, Bullet"]
    end
    
    subgraph "Runtime Entities"
        UnitEntity["Unit Instances<br/>Generated from UnitComp"]
        BuildingEntity["Building Instances<br/>Generated from BuildingComp"]
        BulletEntity["Bullet Instances<br/>Generated from BulletComp"]
    end
    
    Component --> UnitComp
    Component --> BuildingComp
    Component --> BulletComp
    
    EntityDef --> AnnotationProcessor
    UnitComp --> AnnotationProcessor
    BuildingComp --> AnnotationProcessor
    BulletComp --> AnnotationProcessor
    
    Physicsc -.imported by.-> UnitComp
    Healthc -.imported by.-> UnitComp
    Teamc -.imported by.-> BuildingComp
    Posc -.imported by.-> BulletComp
    
    AnnotationProcessor --> GeneratedClasses
    GeneratedClasses --> UnitEntity
    GeneratedClasses --> BuildingEntity
    GeneratedClasses --> BulletEntity
```

Sources: [core/src/mindustry/entities/comp/UnitComp.java:35-36](), [core/src/mindustry/entities/comp/BuildingComp.java:52-54](), [core/src/mindustry/entities/comp/BulletComp.java:23-25]()

## Component System

Components are abstract classes annotated with `@Component` that define reusable behaviors and state. The base components use `base = true` to indicate they are fundamental building blocks.

### Component Definition Structure

| Annotation Parameter | Purpose | Example |
|---------------------|---------|---------|
| `base = true` | Marks component as a base/fundamental component | `@Component(base = true)` |
| `genInterface = false` | Prevents generating a component interface | Used in BuildingComp |
| `@Import` | Imports fields from other components | `@Import float x, y, health` |

**Core Component Hierarchy:**

```mermaid
graph TB
    subgraph "Base Components"
        UnitComp["UnitComp<br/>@Component(base=true)"]
        BuildingComp["BuildingComp<br/>@Component(base=true, genInterface=false)"]
        BulletComp["BulletComp<br/>@Component(base=true)"]
    end
    
    subgraph "Interface Components"
        Healthc["Healthc<br/>health, maxHealth, dead"]
        Physicsc["Physicsc<br/>vel, drag, physics"]
        Hitboxc["Hitboxc<br/>hitbox collision"]
        Statusc["Statusc<br/>status effects"]
        Teamc["Teamc<br/>team affiliation"]
        Itemsc["Itemsc<br/>item storage"]
        Rotc["Rotc<br/>rotation"]
        Posc["Posc<br/>x, y position"]
        Timedc["Timedc<br/>time tracking"]
        Damagec["Damagec<br/>damage dealing"]
        Weaponsc["Weaponsc<br/>weapon mounts"]
        Minerc["Minerc<br/>mining capability"]
        Builderc["Builderc<br/>building capability"]
    end
    
    UnitComp -.implements.-> Healthc
    UnitComp -.implements.-> Physicsc
    UnitComp -.implements.-> Hitboxc
    UnitComp -.implements.-> Statusc
    UnitComp -.implements.-> Teamc
    UnitComp -.implements.-> Itemsc
    UnitComp -.implements.-> Rotc
    UnitComp -.implements.-> Weaponsc
    UnitComp -.implements.-> Minerc
    UnitComp -.implements.-> Builderc
    
    BuildingComp -.implements.-> Posc
    BuildingComp -.implements.-> Teamc
    BuildingComp -.implements.-> Healthc
    
    BulletComp -.implements.-> Timedc
    BulletComp -.implements.-> Damagec
    BulletComp -.implements.-> Hitboxc
    BulletComp -.implements.-> Teamc
    BulletComp -.implements.-> Posc
```

Sources: [core/src/mindustry/entities/comp/UnitComp.java:35-36](), [core/src/mindustry/entities/comp/BuildingComp.java:52-54](), [core/src/mindustry/entities/comp/BulletComp.java:23-25]()

### Field Imports

Components use `@Import` to declare dependencies on fields from other components. This creates a dependency graph resolved at compile time:

**Example from UnitComp:**
```java
@Import boolean dead, disarmed;
@Import float x, y, rotation, maxHealth, drag, armor, hitSize, health, shield, dragMultiplier, armorOverride, speedMultiplier;
@Import Team team;
@Import int id;
@Import @Nullable Tile mineTile;
@Import Vec2 vel;
@Import WeaponMount[] mounts;
@Import ItemStack stack;
```

**Example from BuildingComp:**
```java
@Import float x, y, health, maxHealth;
@Import Team team;
@Import boolean dead;
```

Sources: [core/src/mindustry/entities/comp/UnitComp.java:40-48](), [core/src/mindustry/entities/comp/BuildingComp.java:63-65]()

## Entity Definitions

Entity types are declared using `@EntityDef` annotations, which specify the component interfaces an entity implements. The annotation processor generates concrete classes from these definitions.

### Entity Definition Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `value` | Array of component interfaces | `{Unitc.class, Mechc.class}` |
| `pooled = true` | Enables object pooling for performance | Used in BulletComp |
| `serialize = false` | Disables serialization | Used for transient entities |
| `genio = false` | Disables I/O generation | Used in BuildingComp |
| `isFinal = false` | Allows subclassing generated entity | Used in BuildingComp |
| `legacy = true` | Marks entity as deprecated | Used for old unit types |

### Entity Type Definitions

```mermaid
graph LR
    subgraph "Unit Entities"
        BasicUnit["@EntityDef({Unitc.class})<br/>flare, eclipse, horizon"]
        MechUnit["@EntityDef({Unitc.class, Mechc.class})<br/>dagger, mace, fortress"]
        LegUnit["@EntityDef({Unitc.class, Legsc.class})<br/>atrax, corvus"]
        NavalUnit["@EntityDef({Unitc.class, WaterMovec.class})<br/>risso, minke"]
        PayloadUnit["@EntityDef({Unitc.class, Payloadc.class})<br/>mega, quad"]
        TankUnit["@EntityDef({Unitc.class, Tankc.class})<br/>stell, locus"]
    end
    
    subgraph "Building Entity"
        BuildingDef["@EntityDef({Buildingc.class})<br/>All buildings"]
    end
    
    subgraph "Bullet Entity"
        BulletDef["@EntityDef({Bulletc.class})<br/>pooled=true, serialize=false"]
    end
    
    subgraph "Special Entities"
        BlockUnit["@EntityDef({Unitc.class, BlockUnitc.class})<br/>Block-bound units"]
        TetheredUnit["@EntityDef({Unitc.class, BuildingTetherc.class})<br/>Assembler drones"]
    end
```

Sources: [core/src/mindustry/content/UnitTypes.java:34-88](), [core/src/mindustry/entities/comp/BuildingComp.java:52](), [core/src/mindustry/entities/comp/BulletComp.java:23]()

### Unit Type Examples

**Mech Units (ground, walks on legs):**
```java
public static @EntityDef({Unitc.class, Mechc.class}) UnitType mace, dagger, crawler, fortress, scepter, reign, vela;
```

**Leg Units (spider-like movement):**
```java
public static @EntityDef({Unitc.class, Legsc.class}) UnitType corvus, atrax, merui, cleroi, anthicus, tecta, collaris;
```

**Naval Units (water movement):**
```java
public static @EntityDef({Unitc.class, WaterMovec.class}) UnitType risso, minke, bryde, sei, omura, retusa, oxynoe, cyerce, aegires, navanax;
```

Sources: [core/src/mindustry/content/UnitTypes.java:34-74]()

## Code Generation Process

The ECS uses annotation processing to generate entity classes at compile time. This process reads `@Component` and `@EntityDef` annotations and produces concrete entity implementations.

### Generation Pipeline

```mermaid
graph TB
    subgraph "Source Code"
        CompSource["Component Definitions<br/>UnitComp.java<br/>BuildingComp.java<br/>BulletComp.java"]
        TypeSource["Type Definitions<br/>UnitTypes.java<br/>Blocks.java"]
    end
    
    subgraph "Annotation Processing"
        Scanner["Annotation Scanner<br/>Finds @Component & @EntityDef"]
        Analyzer["Dependency Analyzer<br/>Resolves @Import fields"]
        Generator["Code Generator<br/>Generates entity classes"]
    end
    
    subgraph "Generated Code"
        EntityClass["Unit.java (generated)<br/>Building.java (generated)<br/>Bullet.java (generated)"]
        Interfaces["Unitc.java (generated)<br/>Buildingc.java (generated)<br/>Bulletc.java (generated)"]
    end
    
    subgraph "Compilation Output"
        Bytecode["Compiled .class files<br/>Ready for runtime"]
    end
    
    CompSource --> Scanner
    TypeSource --> Scanner
    Scanner --> Analyzer
    Analyzer --> Generator
    Generator --> EntityClass
    Generator --> Interfaces
    EntityClass --> Bytecode
    Interfaces --> Bytecode
```

Sources: [gradle.properties:2-14]() (JVM options for annotation processing)

### Generated Entity Structure

For each entity definition, the generator produces:

1. **Interface** (e.g., `Unitc`, `Buildingc`) - Defines the contract.
2. **Implementation** (e.g., `Unit`, `Building`) - Concrete entity class.
3. **Component Fields** - All imported and declared fields.
4. **Component Methods** - All component behavior methods.

**Example: UnitComp generates Unit class with:**
- All component interfaces (`Healthc`, `Physicsc`, etc.).
- Imported fields (`x`, `y`, `health`, `team`, etc.).
- Component methods (`moveAt`, `approach`, `speed`, etc.).
- Lifecycle methods (`update`, `draw`, `remove`, etc.).

Sources: [core/src/mindustry/entities/comp/UnitComp.java:35-36]()

## Core Components

### BuildingComp - Building Entity Component

`BuildingComp` is the base component for all buildings/blocks in the game. It manages tile-based positioning, modules (items/liquids/power), and building state.

**Key Responsibilities:**
- Tile association and positioning via `init(Tile, Team, ...)` [core/src/mindustry/entities/comp/BuildingComp.java:112-140]().
- Resource modules (`ItemModule`, `LiquidModule`, `PowerModule`) [core/src/mindustry/entities/comp/BuildingComp.java:82-85]().
- Proximity management (adjacent buildings) [core/src/mindustry/entities/comp/BuildingComp.java:69]().
- Efficiency and consumption tracking [core/src/mindustry/entities/comp/BuildingComp.java:87-93]().
- Serialization via `writeBase(Writes)` [core/src/mindustry/entities/comp/BuildingComp.java:185-214]().

**Important Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `tile` | `Tile` | Tile this building occupies |
| `block` | `Block` | Block type definition |
| `proximity` | `Seq<Building>` | Adjacent buildings |
| `rotation` | `int` | Building rotation (0-3) |
| `items` | `ItemModule` | Item storage (if `block.hasItems`) |
| `liquids` | `LiquidModule` | Liquid storage (if `block.hasLiquids`) |
| `power` | `PowerModule` | Power graph node (if `block.hasPower`) |
| `enabled` | `boolean` | Whether building is active |
| `efficiency` | `float` | Production efficiency [0-1] |

**Module System:**

```mermaid
graph LR
    Building["Building Entity"]
    
    subgraph "Optional Modules"
        ItemModule["ItemModule<br/>items.get(Item)<br/>items.set(Item, amount)"]
        LiquidModule["LiquidModule<br/>liquids.get(Liquid)<br/>liquids.current()"]
        PowerModule["PowerModule<br/>power.status<br/>power.graph"]
    end
    
    Building -->|"block.hasItems"| ItemModule
    Building -->|"block.hasLiquids"| LiquidModule
    Building -->|"block.hasPower"| PowerModule
```

Sources: [core/src/mindustry/entities/comp/BuildingComp.java:67-93](), [core/src/mindustry/world/Block.java:45-49]()

### UnitComp - Unit Entity Component

`UnitComp` is the base component for all mobile units. It handles movement, combat, mining, building, and AI control.

**Key Responsibilities:**
- Movement physics (velocity, acceleration) via `moveAt(Vec2)` [core/src/mindustry/entities/comp/UnitComp.java:138-140]().
- Weapon management (`mounts`, targeting) [core/src/mindustry/entities/comp/UnitComp.java:46]().
- AI controller assignment via `controller` field [core/src/mindustry/entities/comp/UnitComp.java:49]().
- Mining and building behavior (`mineTile`, `activelyBuilding()`) [core/src/mindustry/entities/comp/UnitComp.java:44]().
- Elevation and boosting via `updateBoosting(boolean)` [core/src/mindustry/entities/comp/UnitComp.java:115-128]().

**Important Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `UnitType` | Unit type definition |
| `controller` | `UnitController` | AI or player controller |
| `abilities` | `Ability[]` | Active abilities (shields, regen, etc.) |
| `mounts` | `WeaponMount[]` | Weapon instances |
| `elevation` | `float` | Height above ground [0-1] |
| `mineTile` | `Tile` | Currently mining tile |
| `stack` | `ItemStack` | Carried items |

**Movement System:**

```mermaid
graph TB
    Controller["UnitController<br/>(AI or Player)"]
    
    subgraph "Movement Logic"
        MovePref["movePref(Vec2)<br/>Delegates based on omniMovement"]
        OmniMove["moveAt(Vec2)<br/>Omnidirectional movement"]
        RotateMove["rotateMove(Vec2)<br/>Forward-facing movement"]
    end
    
    subgraph "Physics & Floor"
        Speed["speed()<br/>Calculates final velocity"]
        FloorMult["floorSpeedMultiplier()<br/>Terrain impact"]
        Elevation["elevation<br/>Affects speed and wobble"]
    end
    
    Controller --> MovePref
    MovePref -->|"type.omniMovement"| OmniMove
    MovePref -->|"!type.omniMovement"| RotateMove
    OmniMove --> Speed
    RotateMove --> Speed
    Speed --> FloorMult
    Speed --> Elevation
```

Sources: [core/src/mindustry/entities/comp/UnitComp.java:130-152](), [core/src/mindustry/entities/comp/UnitComp.java:187-191]()

### BulletComp - Bullet/Projectile Component

`BulletComp` represents projectiles, missiles, and continuous beams. It is pooled for performance via `@EntityDef(pooled = true)`.

**Key Responsibilities:**
- Projectile physics (velocity, lifetime).
- Collision detection against units and buildings.
- Damage application via `BulletType`.
- Hit tracking (pierce mechanics) using a `collided` sequence.

Sources: [core/src/mindustry/entities/comp/BulletComp.java:23-25](), [core/src/mindustry/entities/bullet/BulletType.java:32-63]()

## Entity Lifecycle

### Creation and Initialization

**Building Creation:**
The building lifecycle starts with the `Block` definition but instances are created when placed on a `Tile`.

```mermaid
graph TB
    PlaceBlock["Player/Logic Places Block"]
    CreateBuilding["Building.create(block, team)<br/>Initialize modules"]
    InitBuilding["Building.init(tile, team, shouldAdd, rotation)<br/>Set position, add to world"]
    CreatedCallback["Building.created()<br/>Block-specific initialization"]
    
    PlaceBlock --> CreateBuilding
    CreateBuilding --> InitBuilding
    InitBuilding --> CreatedCallback
```

Sources: [core/src/mindustry/entities/comp/BuildingComp.java:112-161]()

**Unit Spawning:**
Units are instantiated through `UnitType` constructors.

```mermaid
graph TB
    SpawnUnit["UnitType.spawn(team, x, y)"]
    Constructor["UnitType.constructor.get()<br/>Create pooled/new instance"]
    SetType["unit.type = this<br/>unit.team = team"]
    InitController["unit.controller = controller(unit)<br/>Assign AI"]
    
    SpawnUnit --> Constructor
    Constructor --> SetType
    SetType --> InitController
```

Sources: [core/src/mindustry/type/UnitType.java:278-280](), [core/src/mindustry/entities/comp/UnitComp.java:49-51]()

### Update Loop

Entities update every frame (60 FPS target) through global `Groups`.

```mermaid
graph TB
    GameLoop["Logic.update()<br/>60 FPS game loop"]
    
    subgraph "Entity Groups"
        UnitsUpdate["Groups.unit.update()"]
        BuildingsUpdate["Groups.build.update()"]
        BulletsUpdate["Groups.bullet.update()"]
    end
    
    subgraph "Entity Update Logic"
        UnitUpdate["Unit.update()<br/>AI, Movement, Weapons"]
        BuildingUpdate["Building.updateTile()<br/>Production, Resource flow"]
        BulletUpdate["Bullet.update()<br/>Physics, Collision"]
    end
    
    GameLoop --> UnitsUpdate
    GameLoop --> BuildingsUpdate
    GameLoop --> BulletsUpdate
    
    UnitsUpdate --> UnitUpdate
    BuildingsUpdate --> BuildingUpdate
    BulletsUpdate --> BulletUpdate
```

Sources: [core/src/mindustry/world/Block.java:102](), [core/src/mindustry/entities/comp/UnitComp.java:130-152]()

## Serialization

Buildings serialize their state for save files using a versioned module bitmask to ensure compatibility.

**Module Bitmask Flags:**
- Bit 0: `ItemModule` present.
- Bit 1: `PowerModule` present.
- Bit 2: `LiquidModule` present.

Sources: [core/src/mindustry/entities/comp/BuildingComp.java:185-199](), [core/src/mindustry/entities/comp/BuildingComp.java:265-273]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/shaders/fog.frag
- core/assets/shaders/light.frag
- core/assets/shaders/planet.vert
- core/assets/shaders/screenspace.vert
- core/assets/shaders/shield.frag
- core/assets/shaders/slag.frag
- core/assets/shaders/tar.frag
- core/assets/shaders/water.frag
- core/assets/sprites/noise.png
- core/src/mindustry/Vars.java
- core/src/mindustry/ai/types/HugAI.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/entities/EntityCollisions.java
- core/src/mindustry/entities/comp/WaterMoveComp.java
- core/src/mindustry/game/FogControl.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/FogRenderer.java
- core/src/mindustry/graphics/OverlayRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/Trail.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/unit/NeoplasmUnitType.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



## Purpose and Scope

The Rendering System is responsible for drawing all visual elements of Mindustry to the screen, including blocks, units, effects, the minimap, UI overlays, and 3D planet views. This system manages camera control, spatial culling, lighting effects, fog-of-war, and rendering optimizations using frame buffers and cache layers.

The system is designed to handle high entity counts (thousands of units and bullets) by utilizing specialized rendering pipelines and spatial data structures.

## Core Architecture

The rendering system is centered around the `Renderer` class, which coordinates multiple specialized renderer components and manages the rendering pipeline through frame buffers.

### Main Renderer Components

```mermaid
graph TB
    Renderer["Renderer<br/>(core/src/mindustry/core/Renderer.java)"]
    BlockRenderer["BlockRenderer<br/>Blocks & Buildings"]
    FogRenderer["FogRenderer<br/>Fog-of-War"]
    MinimapRenderer["MinimapRenderer<br/>Tactical Overview"]
    OverlayRenderer["OverlayRenderer<br/>UI Elements"]
    LightRenderer["LightRenderer<br/>Dynamic Lighting"]
    PlanetRenderer["PlanetRenderer<br/>3D Planets"]
    Pixelator["Pixelator<br/>Pixel Effect"]
    
    Renderer --> BlockRenderer
    Renderer --> FogRenderer
    Renderer --> MinimapRenderer
    Renderer --> OverlayRenderer
    Renderer --> LightRenderer
    Renderer --> PlanetRenderer
    Renderer --> Pixelator
    
    BlockRenderer --> FloorRenderer["FloorRenderer<br/>Floor Tiles"]
    BlockRenderer --> CacheBatch["CacheBatch<br/>Layer Cache System"]
    
    Renderer --> FrameBuffers["FrameBuffer System"]
    FrameBuffers --> BackgroundBuffer["backgroundBuffer"]
    FrameBuffers --> EffectBuffer["effectBuffer"]
    
    Renderer --> Bloom["Bloom<br/>Post-Processing"]
```
Sources: [core/src/mindustry/core/Renderer.java:31-39](), [core/src/mindustry/core/Renderer.java:101]()

The `Renderer` class implements `ApplicationListener` and acts as the central coordinator. It instantiates and manages specialized renderers as final fields:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `BlockRenderer` | Renders blocks and buildings | Quadtree culling, cache layers, shadows |
| `FogRenderer` | Fog-of-war rendering | Team-based visibility, shader-based blurring |
| `MinimapRenderer` | Tactical minimap | Real-time updates, fog overlay, pixmap-to-texture |
| `OverlayRenderer` | UI overlays on world | Health bars, block status, power grids |
| `LightRenderer` | Dynamic lighting | Light sources, additive blending |
| `PlanetRenderer` | 3D planet view | Orbital mechanics, sector overlays, shaders |
| `Pixelator` | Pixelation effect | Post-processing pixel scale adjustment |

Sources: [core/src/mindustry/core/Renderer.java:31-38]()

### Rendering Configuration and State

The `Renderer` maintains global visual state, including screen shake, camera scaling, and weather alpha levels.

```mermaid
graph LR
    RendererState["Renderer State Variables"]
    
    RendererState --> Zoom["Zoom Parameters"]
    RendererState --> Shake["Screen Shake"]
    RendererState --> Toggles["Feature Toggles"]
    
    Zoom --> targetscale["targetscale (Lerp target)"]
    Zoom --> camerascale["camerascale (Current)"]
    Zoom --> minZoomInGame["minZoomInGame (Settings)"]
    Zoom --> maxZoomInGame["maxZoomInGame (Settings)"]
    
    Shake --> shakeIntensity["shakeIntensity"]
    Shake --> shakeTime["shakeTime"]
    Shake --> camShakeOffset["camShakeOffset (Vec2)"]
    
    Toggles --> drawLight["drawLight"]
    Toggles --> pixelate["pixelate"]
    Toggles --> animateShields["animateShields"]
```
Sources: [core/src/mindustry/core/Renderer.java:42-72]()

### Static Rendering Parameters

The `Renderer` exposes global static variables for rendering opacities that are used throughout the codebase for consistent transparency:

- `laserOpacity = 0.5f`: Opacity for turret laser beams. [core/src/mindustry/core/Renderer.java:29]()
- `unitLaserOpacity = 1f`: Opacity for unit-fired lasers. [core/src/mindustry/core/Renderer.java:29]()
- `bridgeOpacity = 0.75f`: Opacity for bridge connections (conveyors, conduits). [core/src/mindustry/core/Renderer.java:29]()

## Block Rendering System

The `BlockRenderer` is responsible for rendering all blocks, buildings, and floor tiles. It employs sophisticated spatial culling and caching mechanisms.

### Spatial Organization and Culling

Mindustry uses a Quadtree to manage buildings, allowing the renderer to quickly query only those entities within the camera's viewport.

- **Quadtree Integration**: The system queries `world.buildingTree` using the current camera bounds.
- **Viewport Tracking**: The renderer stores `lastCamX`, `lastCamY`, and ranges to detect if the camera has moved enough to warrant a cache update.

Sources: [core/src/mindustry/graphics/BlockRenderer.java:1-20]()

### Cache Layer System

To optimize performance, blocks that do not change frequently are rendered to cached layers.

| Cache Layer | Description |
|-------------|-------------|
| `normal` | Default layer for most buildings. |
| `walls` | Specialized layer for wall blocks. |
| `water` / `slag` | Liquid floor layers using specialized shaders. |
| `cryofluid` | Animated liquid layer. |

Sources: [core/src/mindustry/graphics/BlockRenderer.java:20-21]()

## Camera and Zoom Control

The camera system manages viewport transformations and is regulated by both logic (cutscenes) and user input.

- **In-Game Limits**: `minZoomInGame` and `maxZoomInGame` are derived from user settings multiplied by base constants. [core/src/mindustry/core/Renderer.java:173-174]()
- **Interpolation**: Camera scale transitions are smoothed using `Mathf.lerpDelta(camerascale, dest, 0.1f)`. [core/src/mindustry/core/Renderer.java:163]()
- **Logic Overrides**: When `control.input.logicCutscene` is active, the camera target is determined by logic parameters rather than player input. [core/src/mindustry/core/Renderer.java:158-160]()

## Planet and Sector Rendering

The planet rendering system handles the 3D visualization of the universe and individual planets (e.g., Serpulo, Erekir).

### 3D Planet Pipeline

The `PlanetRenderer` uses `GenericMesh` and specialized shaders to draw planetary spheres.

1. **Atmosphere**: Rendered using `atmosphereColor` and radius parameters (`atmosphereRadIn`, `atmosphereRadOut`). [core/src/mindustry/type/Planet.java:109,67]()
2. **Sectors**: The planet surface is divided into sectors based on a `PlanetGrid`. These are rendered as part of the `mesh` or `gridMesh`. [core/src/mindustry/type/Planet.java:41-49]()
3. **Lighting**: Suns (like `Planets.sun`) provide `lightColor` which affects the shading of child planets. [core/src/mindustry/type/Planet.java:107]()

### Planet Dialog and Interaction

The `PlanetDialog` provides the UI interface for the 3D planet view, handling drag-to-rotate and zoom.

- **Rotation Logic**: Uses `state.camPos.rotate()` based on touch/mouse deltas. [core/src/mindustry/ui/dialogs/PlanetDialog.java:132-137]()
- **Zoom Handling**: Clamped between `planet.minZoom` and `planet.maxZoom`. [core/src/mindustry/ui/dialogs/PlanetDialog.java:144]()
- **Frame Buffers**: Uses a `FrameBuffer` to isolate planet rendering from the rest of the UI. [core/src/mindustry/ui/dialogs/PlanetDialog.java:52]()

## Post-Processing and Shaders

The engine utilizes several post-processing effects to enhance visuals.

### Bloom Effect

The Bloom system creates a glow effect for bright objects (lasers, explosions, lights).
- **Setup**: Initialized in `Renderer.setupBloom()` if enabled in settings. [core/src/mindustry/core/Renderer.java:104]()
- **Composition**: Bright pixels are extracted, blurred, and additively blended back.

### Custom Shaders

Mindustry includes a variety of specialized GLSL shaders located in `core/assets/shaders/`:
- **Liquid Shaders**: `water.frag`, `slag.frag`, `tar.frag` for animated floor surfaces.
- **Atmospheric Shaders**: `planet.vert` and `planet.frag` for 3D rendering.
- **Fog Shader**: `fog.frag` for team-based visibility.
- **Shield Shader**: `shield.frag` for force field animations.

Sources: [core/src/mindustry/graphics/Shaders.java:1-20]()

## Minimap and HUD Fragments

The Minimap provides a 2D projection of the world.

- **Rendering**: The `MinimapRenderer` draws to a pixmap, which is then uploaded to a texture.
- **Fog Overlay**: The minimap respects `FogControl` visibility to hide unexplored areas. [core/src/mindustry/graphics/MinimapRenderer.java:1-15]()
- **HUD Integration**: The `HudFragment` manages the placement of the minimap and other world-space UI overlays. [core/src/mindustry/ui/fragments/HudFragment.java:40-45]()

## Performance Optimization: Pixelator

The `Pixelator` is a specialized renderer component that can downscale the game's resolution to achieve a "pixel art" aesthetic or improve performance on low-end hardware by reducing the number of pixels processed during post-processing.

- **Toggle**: Enabled via `settings.getBool("pixelate")`. [core/src/mindustry/core/Renderer.java:178]()
- **Buffer**: Uses a low-resolution buffer that is upscaled using nearest-neighbor filtering.

Sources: [core/src/mindustry/core/Renderer.java:36,178]()

---

# Page: Content System

# Content System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/TechTree.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/core/ContentLoader.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/io/SaveFileReader.java
- core/src/mindustry/io/SaveIO.java
- core/src/mindustry/io/SaveReadState.java
- core/src/mindustry/io/SaveVersion.java
- core/src/mindustry/io/versions/LegacyRegionSaveVersion.java
- core/src/mindustry/io/versions/Save11.java
- core/src/mindustry/io/versions/Save12.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/mod/ContentParser.java
- core/src/mindustry/mod/DataPatcher.java
- core/src/mindustry/net/NetworkIO.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/ui/dialogs/ResearchDialog.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties
- tests/src/test/java/PatcherTests.java

</details>



The Content System in Mindustry is the core framework responsible for managing all game entities, including blocks, items, units, liquids, and other types of game content. It handles the definition, loading, initialization, and registration of content from both the base game and mods.

## Content System Overview

This diagram illustrates the high-level architecture of the content system, bridging natural language concepts to code entities.

```mermaid
graph TD
    subgraph "Content Management"
        ContentLoader["ContentLoader.java"]
        ContentParser["ContentParser.java"]
        VarsContent["Vars.content (ContentLoader)"]
    end
    
    subgraph "Static Definitions (Java)"
        Blocks["Blocks.java"]
        Items["Items.java"]
        UnitTypes["UnitTypes.java"] 
        Liquids["Liquids.java"]
        StatusEffects["StatusEffects.java"]
    end
    
    subgraph "Mod Processing"
        ModSystem["Mods.java"]
        HJSON["JSON/HJSON Files"]
    end
    
    VarsContent --> ContentLoader
    ContentLoader --> Blocks
    ContentLoader --> UnitTypes
    ModSystem --> ContentParser
    ContentParser --> HJSON
    ContentParser --> VarsContent
```

Sources: [core/src/mindustry/core/ContentLoader.java:1-50](), [core/src/mindustry/mod/ContentParser.java:1-100](), [core/src/mindustry/content/Blocks.java:1-168](), [core/src/mindustry/content/UnitTypes.java:1-96]()

## Content Class Hierarchy

All content in Mindustry follows a specific class hierarchy. The base `Content` class provides core identification, while `UnlockableContent` adds progression and UI metadata.

```mermaid
classDiagram
    class Content {
        +short id
        +ContentType type
        +void load()
        +void init()
    }
    
    class UnlockableContent {
        +TextureRegion uiIcon
        +ItemStack[] researchRequirements
        +String description
        +TechNode techNode
    }
    
    class Block {
        +boolean hasItems
        +boolean hasLiquids
        +float health
        +Building create()
    }
    
    class UnitType {
        +float health
        +float speed
        +Weapon[] weapons
        +Unit create()
    }
    
    Content <|-- UnlockableContent
    UnlockableContent <|-- Block
    UnlockableContent <|-- UnitType
    UnlockableContent <|-- Item
    UnlockableContent <|-- Liquid
```

Sources: [core/src/mindustry/world/Block.java:43-150](), [core/src/mindustry/type/UnitType.java:43-150](), [core/src/mindustry/entities/bullet/BulletType.java:29-130]()

## Content Types and Definitions

Mindustry content is categorized by the `ContentType` enum. Primary content is defined statically in the `mindustry.content` package.

| Content Type | Definition Class | Entity Instance | Key Properties |
| ------------ | ----------- | --------------- | -------------- |
| **Block** | `Blocks.java` | `Building` | `health`, `update`, `solid` [core/src/mindustry/world/Block.java:43-112]() |
| **Unit** | `UnitTypes.java` | `Unit` | `speed`, `flying`, `hitSize` [core/src/mindustry/type/UnitType.java:55-70]() |
| **Bullet** | `BulletType.java` | `Bullet` | `damage`, `lifetime`, `speed` [core/src/mindustry/entities/bullet/BulletType.java:33-41]() |

For details on specific systems, see:
- [Content Definition and Loading](#3.1) — Details on the `ContentLoader`, registration, and JSON parsing.
- [Block System](#3.2) — Architecture of `Block` types vs `Building` instances.
- [Unit System](#3.3) — Relationship between `UnitType` and `Unit` entities.
- [Tech Tree and Progression](#3.4) — How content integrates with research and the campaign.

Sources: [core/src/mindustry/content/Blocks.java:43-158](), [core/src/mindustry/content/UnitTypes.java:30-95]()

## Content Loading and Initialization

The loading process is managed by `Vars.content` (an instance of `ContentLoader`). It occurs in distinct phases to handle dependencies.

1.  **Creation**: Static instances are created in classes like `Blocks` [core/src/mindustry/content/Blocks.java:44-158]().
2.  **Mod Parsing**: `ContentParser` reads mod JSON files and creates new instances [core/src/mindustry/mod/ContentParser.java:62-100]().
3.  **Initialization**: The `init()` method is called on all content to set up internal logic and cross-references.
4.  **Asset Loading**: The `load()` method is called to load textures and sounds into memory.

Sources: [core/src/mindustry/core/ContentLoader.java:1-50](), [core/src/mindustry/mod/ContentParser.java:54-184]()

## Entity-Content Relationship

Mindustry separates static "Type" definitions from runtime "Entity" instances. This flyweight-like pattern ensures that thousands of entities can exist without duplicating static data.

```mermaid
graph LR
    subgraph "Static Space (Content)"
        BT["Block (Static)"]
        UT["UnitType (Static)"]
    end
    
    subgraph "Runtime Space (Entities)"
        BC["Building (Entity)"]
        UC["Unit (Entity)"]
    end
    
    BC -- "references" --> BT
    UC -- "references" --> UT
    
    BT -- "creates" --> BC
    UT -- "creates" --> UC
```

- **Blocks**: The `Block` class defines properties like `health` [core/src/mindustry/world/Block.java:104](). When placed, it creates a `Building` instance defined in `BuildingComp` [core/src/mindustry/entities/comp/BuildingComp.java:54-70]().
- **Units**: `UnitType` defines `speed` and `weapons` [core/src/mindustry/type/UnitType.java:56-92](). At runtime, these are mapped to `Unit` instances defined in `UnitComp` [core/src/mindustry/entities/comp/UnitComp.java:36-51]().

Sources: [core/src/mindustry/world/Block.java:1-100](), [core/src/mindustry/entities/comp/BuildingComp.java:112-161](), [core/src/mindustry/type/UnitType.java:43-100](), [core/src/mindustry/entities/comp/UnitComp.java:36-51]()

---

# Page: Content Definition and Loading

# Content Definition and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/assets/maps/serpulo/extractionOutpost.msav
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/TechTree.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/core/ContentLoader.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/io/JsonIO.java
- core/src/mindustry/io/SaveFileReader.java
- core/src/mindustry/io/SaveIO.java
- core/src/mindustry/io/SaveReadState.java
- core/src/mindustry/io/SaveVersion.java
- core/src/mindustry/io/versions/LegacyRegionSaveVersion.java
- core/src/mindustry/io/versions/Save11.java
- core/src/mindustry/io/versions/Save12.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/maps/Map.java
- core/src/mindustry/mod/ContentParser.java
- core/src/mindustry/mod/DataPatcher.java
- core/src/mindustry/net/NetworkIO.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/ui/dialogs/MapListDialog.java
- core/src/mindustry/ui/dialogs/ResearchDialog.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties
- tests/src/test/java/PatcherTests.java

</details>



This page documents the content definition and loading system in Mindustry. Content refers to all game entities such as blocks, units, items, liquids, status effects, and other unlockable types. This system handles how content is defined (in Java code or JSON/HJSON files), parsed, loaded into memory, and made available for instantiation during gameplay.

For information about specific content types after loading, see [Block System](#3.2), [Unit System](#3.3), and [Tech Tree and Progression](#3.4). For runtime entity instances created from content definitions, see [Block Architecture and Components](#3.2.1) and [Unit Types and Components](#3.3.1).

## Overview

Content in Mindustry can originate from three sources:
1. **Core Java classes** - Built-in content defined in `Blocks.java`, `UnitTypes.java`, `Items.java`, etc.
2. **Mod JSON/HJSON files** - User-created content loaded from `content/*.json` or `content/*.hjson`
3. **Mod Java code** - Custom content classes in compiled mod JAR files

All content flows through the `ContentLoader` system, which coordinates parsing, registration, and initialization. The `ContentParser` converts JSON/HJSON files into Java objects, while core and mod Java content is directly instantiated.

Title: Content Loading Flow
```mermaid
graph LR
    CoreJava["Core Java Definitions<br/>(Blocks.java, UnitTypes.java)"]
    ModJSON["Mod JSON Files<br/>(content/*.json, *.hjson)"]
    ModJava["Mod Java Classes<br/>(Mod.loadContent())"]
    
    ContentParser["ContentParser<br/>JSON → Object conversion"]
    ContentLoader["ContentLoader<br/>Central coordinator"]
    
    ContentRegistry["Content Registry<br/>(Vars.content)"]
    
    CoreJava --> ContentLoader
    ModJSON --> ContentParser
    ModJava --> ContentLoader
    ContentParser --> ContentLoader
    ContentLoader --> ContentRegistry
    
    ContentRegistry --> RuntimeBlocks["BuildingComp Instances"]
    ContentRegistry --> RuntimeUnits["UnitComp Instances"]
    ContentRegistry --> RuntimeBullets["BulletComp Instances"]
```

**Sources:** [core/src/mindustry/content/Blocks.java:1-43](), [core/src/mindustry/content/UnitTypes.java:1-30](), [core/src/mindustry/mod/ContentParser.java:1-50]()

## Content Types

Content is categorized by the `ContentType` enum. Each type has a corresponding base class that all content of that type extends.

| ContentType | Base Class | Description | Example Definition File |
|-------------|-----------|-------------|------------------------|
| `block` | `Block` | All placeable structures | [core/src/mindustry/content/Blocks.java:43-184]() |
| `unit` | `UnitType` | All unit types | [core/src/mindustry/content/UnitTypes.java:30-95]() |
| `bullet` | `BulletType` | Projectile definitions | [core/src/mindustry/entities/bullet/BulletType.java:29-154]() |

All unlockable content (blocks, units, items, etc.) extends `UnlockableContent`, which provides research tree integration, localization, and visibility management.

**Sources:** [core/src/mindustry/world/Block.java:43-151](), [core/src/mindustry/type/UnitType.java:43-174](), [core/src/mindustry/entities/bullet/BulletType.java:29-154]()

## Content Loading Pipeline

### Loading Sequence

Title: Content Initialization Sequence
```mermaid
sequenceDiagram
    participant CL as ClientLauncher
    participant Vars as Vars.loadContent()
    participant CLoader as ContentLoader
    participant Mods as Mods System
    participant CP as ContentParser
    participant Reg as Content Registry
    
    CL->>Vars: Load content
    Vars->>CLoader: createContent()
    CLoader->>CLoader: Load core content<br/>(Blocks.load(), UnitTypes.load())
    CLoader->>Mods: Load mods
    
    loop For each mod
        Mods->>CP: Parse JSON content
        CP->>CP: readValue(ContentType, JsonValue)
        CP->>Reg: Register parsed content
        Mods->>Mods: Execute Mod.loadContent()
    end
    
    CLoader->>CLoader: init() all content
    CLoader->>CLoader: load() all content
```

The loading process follows this order:

1. **Core Content Creation** - Core Java classes instantiate static content [core/src/mindustry/content/Blocks.java:43-184](), [core/src/mindustry/content/UnitTypes.java:96-210]().
2. **Content Initialization** - The `load()` methods in content classes are called to populate fields [core/src/mindustry/content/UnitTypes.java:96-150]().
3. **Mod Discovery** - Mods are discovered and their `loadContent()` methods are invoked.

**Sources:** [core/src/mindustry/content/Blocks.java:43-184](), [core/src/mindustry/content/UnitTypes.java:96-210]()

### Core Java Content Definition

Core content is defined as static fields in classes like `Blocks` and `UnitTypes`. The pattern involves declaring static fields and then populating them in a `load()` method.

Example from `UnitTypes.java`:
```java
// Declaration
public static @EntityDef({Unitc.class, Mechc.class}) UnitType mace, dagger;

// Definition in load()
public static void load(){
    dagger = new UnitType("dagger"){{
        speed = 0.5f;
        health = 150;
        weapons.add(new Weapon("large-weapon"){{
            reload = 13f;
            bullet = new BasicBulletType(2.5f, 9);
        }});
    }};
}
```
The double-brace `{{ }}` syntax creates an anonymous inner class with an instance initializer for inline field assignment.

**Sources:** [core/src/mindustry/content/UnitTypes.java:34-118](), [core/src/mindustry/content/Blocks.java:44-184]()

## ContentParser and JSON

The `ContentParser` converts JSON/HJSON files into Java objects using reflection.

### Parser Architecture

Title: ContentParser Logic
```mermaid
graph TB
    JSONFile["JSON/HJSON File"]
    Jval["JsonValue (Arc JSON)"]
    
    subgraph "ContentParser Logic"
        ClassResolver["Class Resolution<br/>resolve(type)"]
        FieldParsers["Field Parsers<br/>(Color, BulletType, etc.)"]
        ReadFields["readFields()<br/>Reflection assignment"]
    end
    
    TypeInstance["Content Instance<br/>(Block or UnitType)"]
    Registry["Content Registry<br/>Vars.content"]
    
    JSONFile --> Jval
    Jval --> ClassResolver
    ClassResolver --> FieldParsers
    FieldParsers --> ReadFields
    ReadFields --> TypeInstance
    TypeInstance --> Registry
```

**Sources:** [core/src/mindustry/mod/ContentParser.java:1-100]()

## Content Registry and Lookup

All loaded content is stored in `Vars.content`. Content can be retrieved by name or ID.

### Registry Structure

Title: Content Registry and Code Entities
```mermaid
graph TB
    ContentLoader["ContentLoader (Vars.content)"]
    
    subgraph "Content Storage"
        BlockArray["Seq&lt;Block&gt; Blocks.java"]
        UnitArray["Seq&lt;UnitType&gt; UnitTypes.java"]
    end
    
    subgraph "Lookup Methods"
        NameMap["ObjectMap&lt;String, Content&gt;<br/>getByName()"]
        IDMap["Content[]<br/>getByID()"]
    end
    
    ContentLoader --> BlockArray
    ContentLoader --> UnitArray
    ContentLoader --> NameMap
    ContentLoader --> IDMap
```

**Sources:** [core/src/mindustry/content/Blocks.java:44-184](), [core/src/mindustry/content/UnitTypes.java:34-95]()

## Runtime Instances

Content definitions (e.g., `Block`, `UnitType`) serve as templates for runtime instances (`Building`, `Unit`).

| Content Class | Runtime Entity Class | Component / Interface |
|---------------|----------------------|-----------------------|
| `Block` | `Building` | `BuildingComp` [core/src/mindustry/entities/comp/BuildingComp.java:54-140]() |
| `UnitType` | `Unit` | `UnitComp` [core/src/mindustry/entities/comp/UnitComp.java:36-51]() |
| `BulletType` | `Bullet` | `BulletComp` |

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:54-140](), [core/src/mindustry/entities/comp/UnitComp.java:36-51](), [core/src/mindustry/world/Block.java:43-102]()

---

# Page: Block System

# Block System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/environment/colored-wall-autotile.png
- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/TileBitmask.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/environment/CharacterOverlay.java
- core/src/mindustry/world/blocks/environment/ColoredFloor.java
- core/src/mindustry/world/blocks/environment/ColoredWall.java
- core/src/mindustry/world/blocks/environment/Floor.java
- core/src/mindustry/world/blocks/environment/RemoveOre.java
- core/src/mindustry/world/blocks/environment/RemoveWall.java
- core/src/mindustry/world/blocks/environment/StaticWall.java
- core/src/mindustry/world/blocks/logic/CanvasBlock.java
- core/src/mindustry/world/blocks/logic/LogicDisplay.java
- core/src/mindustry/world/blocks/logic/MemoryBlock.java
- core/src/mindustry/world/blocks/logic/MessageBlock.java
- core/src/mindustry/world/blocks/logic/SwitchBlock.java
- core/src/mindustry/world/blocks/logic/TileableLogicDisplay.java
- core/src/mindustry/world/consumers/Consume.java
- core/src/mindustry/world/consumers/ConsumeCoolant.java
- core/src/mindustry/world/consumers/ConsumeItemDynamic.java
- core/src/mindustry/world/consumers/ConsumeItemFilter.java
- core/src/mindustry/world/consumers/ConsumeItems.java
- core/src/mindustry/world/consumers/ConsumeLiquid.java
- core/src/mindustry/world/consumers/ConsumeLiquidBase.java
- core/src/mindustry/world/consumers/ConsumeLiquidFilter.java
- core/src/mindustry/world/consumers/ConsumeLiquids.java
- core/src/mindustry/world/consumers/ConsumePayloadDynamic.java
- core/src/mindustry/world/consumers/ConsumePayloadFilter.java
- core/src/mindustry/world/consumers/ConsumePayloads.java
- core/src/mindustry/world/meta/BuildVisibility.java
- gradle.properties

</details>



## Purpose and Scope

The Block System is the core architecture for all placeable structures in Mindustry, including production facilities, turrets, conveyors, power nodes, and walls. This page provides an overview of how blocks are defined, instantiated, and managed at runtime.

**Scope of this document:**
- The separation between `Block` types and `Building` instances
- High-level system architecture and data flow
- Resource management through modules
- Block lifecycle and update mechanisms

**Related pages:**
- For detailed information about `Block` class properties, modules, and proximity systems, see [Block Architecture and Components](#3.2.1)
- For specific block categories (production, defense, distribution, etc.), see [Block Categories and Types](#3.2.2)
- For content loading and registration, see [Content Definition and Loading](#3.1)
- For player interaction and placement mechanics, see [Building and Schematic System](#5.2)

Sources: [core/src/mindustry/world/Block.java:1-250](), [core/src/mindustry/entities/comp/BuildingComp.java:1-150]()

---

## Block vs Building Separation

The block system uses a **type-instance pattern** where `Block` objects represent static type definitions (blueprints), while `Building` entities represent runtime instances placed on the map.

### Type-Instance Pattern

| Aspect | `Block` (Type) | `Building` (Instance) |
|--------|----------------|---------------------|
| **Purpose** | Static definition and configuration | Runtime state and behavior |
| **Lifecycle** | Created once at game initialization | Created when placed, destroyed when removed |
| **Storage** | Stored in content registry | Stored in world tile grid and entity groups |
| **Examples** | `Blocks.copperWall`, `Blocks.duo` | Individual wall at (10, 15), specific turret at (20, 30) |
| **Mutability** | Immutable after load | Mutable state (health, items, etc.) |

### Key Distinction

```mermaid
graph LR
    subgraph "Block (Static Type)"
        B["Block.java"]
        B1["size"]
        B2["health"]
        B3["hasItems"]
        B4["update"]
        B5["requirements"]
    end

    subgraph "Building (Runtime Instance)"
        BC["BuildingComp.java"]
        BC1["x, y (position)"]
        BC2["health (current)"]
        BC3["items (module)"]
        BC4["team"]
        BC5["rotation"]
    end

    B -- "creates" --> BC
    BC -- "references via building.block" --> B
```

**Example:**
- `Blocks.duo` is a single `Block` object defining properties of all Duo turrets [core/src/mindustry/content/Blocks.java:153-153]()
- Each placed Duo turret is a separate `Building` entity with its own position, health, ammo, and target [core/src/mindustry/entities/comp/BuildingComp.java:54-70]()
- All Duo buildings reference the same `Blocks.duo` block for their type definition [core/src/mindustry/entities/comp/BuildingComp.java:68-68]()

Sources: [core/src/mindustry/world/Block.java:42-250](), [core/src/mindustry/entities/comp/BuildingComp.java:49-153](), [core/src/mindustry/content/Blocks.java:43-186]()

---

## Block System Architecture

### Core Components Diagram

```mermaid
graph TB
    subgraph "Content Registration"
        BlocksClass["Blocks.java<br/>Static definitions"]
        BlockClass["Block.java<br/>Type properties"]
        ContentRegistry["Content Registry<br/>content.blocks()"]
    end
    
    subgraph "Runtime Entities"
        BuildingComp["BuildingComp.java<br/>Entity component"]
        Tile["Tile<br/>Grid position"]
        EntityGroups["Groups.build<br/>Entity tracking"]
    end
    
    subgraph "Resource Modules"
        ItemModule["ItemModule<br/>Item storage"]
        LiquidModule["LiquidModule<br/>Liquid storage"]
        PowerModule["PowerModule<br/>Power graph"]
    end
    
    subgraph "Update & Logic"
        WorldModule["World.update()<br/>Tile updates"]
        BuildingUpdate["Building.update()<br/>Per-building logic"]
        Consumers["Consume<br/>Resource consumption"]
    end
    
    BlocksClass -->|"defines"| BlockClass
    BlockClass -->|"registered in"| ContentRegistry
    ContentRegistry -->|"used to create"| BuildingComp
    
    BuildingComp -->|"placed on"| Tile
    BuildingComp -->|"tracked in"| EntityGroups
    BuildingComp -->|"references"| BlockClass
    
    BuildingComp -->|"has (optional)"| ItemModule
    BuildingComp -->|"has (optional)"| LiquidModule
    BuildingComp -->|"has (optional)"| PowerModule
    
    WorldModule -->|"calls"| BuildingUpdate
    BuildingUpdate -->|"uses"| Consumers
    Consumers -->|"accesses"| ItemModule
    Consumers -->|"accesses"| LiquidModule
    Consumers -->|"accesses"| PowerModule
```

### Block Definition to Runtime Instance Flow

```mermaid
graph LR
    subgraph "Initialization Phase"
        Load["Blocks.load()<br/>Content initialization"]
        BlockDef["new Block('duo')<br/>Type definition"]
        Register["Content.blocks()<br/>Registry"]
    end
    
    subgraph "Placement Phase"
        Input["Player input<br/>InputHandler"]
        BuildPlan["BuildPlan<br/>Queued placement"]
        Placement["Block.placeBlock()<br/>Validation"]
    end
    
    subgraph "Runtime Phase"
        Create["Building.create()<br/>Entity creation"]
        Init["Building.init()<br/>Module setup"]
        AddWorld["World.tiles<br/>Tile assignment"]
        UpdateLoop["Building.update()<br/>60 FPS logic"]
    end
    
    Load --> BlockDef
    BlockDef --> Register
    
    Input --> BuildPlan
    BuildPlan --> Placement
    Placement -->|"references"| Register
    
    Placement --> Create
    Create --> Init
    Init --> AddWorld
    AddWorld --> UpdateLoop
    
    UpdateLoop -->|"references"| BlockDef
```

Sources: [core/src/mindustry/world/Block.java:42-100](), [core/src/mindustry/entities/comp/BuildingComp.java:107-153](), [core/src/mindustry/content/Blocks.java:186-206]()

---

## Block Lifecycle

### State Transitions

Blocks transition through distinct lifecycle phases from definition to destruction:

| Phase | Description | Key Methods | State Changes |
|-------|-------------|-------------|---------------|
| **Definition** | Block type is created and configured | `Block()` constructor [core/src/mindustry/world/Block.java:158-158]() | Static properties set |
| **Registration** | Block added to content registry | `Blocks.load()` [core/src/mindustry/content/Blocks.java:186-186]() | Available for placement |
| **Placement** | Player/system queues block placement | `InputHandler.planPlace()` | `BuildPlan` created [core/src/mindustry/input/InputHandler.java:101-105]() |
| **Creation** | Building entity instantiated | `Building.create()` [core/src/mindustry/entities/comp/BuildingComp.java:143-161]() | Modules allocated |
| **Initialization** | Building connected to world | `Building.init()` [core/src/mindustry/entities/comp/BuildingComp.java:112-140]() | Proximity established |
| **Active** | Building updates each frame | `Building.update()` | Resources processed |
| **Destruction** | Building removed from world | `Building.onRemoved()` | Resources dropped |

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant Player
    participant InputHandler
    participant Block
    participant Building
    participant World
    participant Modules
    
    Note over Block: Content Load Phase
    Block->>Block: Block() constructor
    Block->>Block: load() - load textures
    Block->>Block: init() - compute stats
    
    Note over Player: Placement Phase
    Player->>InputHandler: Click to place block
    InputHandler->>Block: placeBlock(tile, team)
    Block->>Building: create(block, team)
    Building->>Modules: new ItemModule()
    Building->>Modules: new PowerModule()
    Building->>Building: init(tile, team)
    Building->>World: Add to tile grid
    Building->>Building: onProximityAdded()
    
    Note over Building: Active Phase
    loop Every Frame
        World->>Building: update()
        Building->>Modules: consume resources
        Building->>Building: updateTile() logic
    end
    
    Note over Building: Destruction Phase
    Player->>Building: Remove block
    Building->>Building: onRemoved()
    Building->>Modules: Drop resources
    Building->>World: Remove from grid
```

Sources: [core/src/mindustry/entities/comp/BuildingComp.java:107-153](), [core/src/mindustry/world/Block.java:158-180]()

---

## Resource Management Through Modules

Buildings manage three types of resources through dedicated module systems. The `Block` type specifies which modules are needed via boolean flags.

### Module System Overview

```mermaid
graph TB
    subgraph "Block Configuration"
        HasItems["Block.hasItems<br/>boolean flag"]
        HasLiquids["Block.hasLiquids<br/>boolean flag"]
        HasPower["Block.hasPower<br/>boolean flag"]
    end
    
    subgraph "Module Instances"
        ItemModule["ItemModule<br/>items: IntMap"]
        LiquidModule["LiquidModule<br/>liquids: FloatMap"]
        PowerModule["PowerModule<br/>graph: PowerGraph"]
    end
    
    subgraph "Building Storage"
        Building["Building entity"]
        ItemsField["Building.items<br/>nullable"]
        LiquidsField["Building.liquids<br/>nullable"]
        PowerField["Building.power<br/>nullable"]
    end
    
    HasItems -->|"if true"| ItemsField
    HasLiquids -->|"if true"| LiquidsField
    HasPower -->|"if true"| PowerField
    
    ItemsField --> ItemModule
    LiquidsField --> LiquidModule
    PowerField --> PowerModule
    
    Building --> ItemsField
    Building --> LiquidsField
    Building --> PowerField
    
    ItemModule -->|"capacity"| ItemCap["Block.itemCapacity<br/>max items"]
    LiquidModule -->|"capacity"| LiquidCap["Block.liquidCapacity<br/>max liquids"]
    PowerModule -->|"connects"| PowerGraph["PowerGraph<br/>network of buildings"]
```

### Module Allocation Logic

The module allocation happens during building creation based on the block's configuration [core/src/mindustry/entities/comp/BuildingComp.java:151-157]():

**From BuildingComp.create():**
```
Block Configuration          →    Module Allocation
─────────────────────────         ──────────────────
hasItems = true              →    items = new ItemModule()
hasLiquids = true            →    liquids = new LiquidModule()
hasPower = true              →    power = new PowerModule()
                                  power.graph.add(this)
```

### Resource Flow Example

```mermaid
graph LR
    subgraph "Producer Building"
        ProdBlock["Block: graphite-press"]
        ProdBuild["Building instance"]
        ProdItems["ItemModule<br/>coal: 10<br/>graphite: 5"]
    end
    
    subgraph "Consumer Building"
        ConsBlock["Block: duo turret"]
        ConsBuild["Building instance"]
        ConsItems["ItemModule<br/>graphite: 15"]
    end
    
    subgraph "Transport"
        Conveyor["Conveyor chain"]
    end
    
    ProdBlock -->|"defines"| ProdBuild
    ProdBuild -->|"has"| ProdItems
    
    ConsBlock -->|"defines"| ConsBuild
    ConsBuild -->|"has"| ConsItems
    
    ProdItems -->|"outputs via"| Conveyor
    Conveyor -->|"delivers to"| ConsItems
    
    ProdBuild -->|"update(): produce()"| ProdItems
    ConsBuild -->|"update(): consume()"| ConsItems
```

**Key Properties:**

| Module | Storage Type | Capacity Source |
|--------|-------------|-----------------|
| `ItemModule` | `int[]` per item | `Block.itemCapacity` [core/src/mindustry/world/Block.java:75-75]() |
| `LiquidModule` | `float[]` per liquid | `Block.liquidCapacity` [core/src/mindustry/world/Block.java:77-77]() |
| `PowerModule` | Graph node | `Block.powerCapacity` |

Sources: [core/src/mindustry/entities/comp/BuildingComp.java:134-149](), [core/src/mindustry/world/Block.java:43-74]()

---

## Integration with Game Systems

The block system interfaces with multiple game subsystems for rendering, networking, logic control, and player interaction.

### Cross-System Integration Architecture

```mermaid
graph TB
    subgraph "Block Core"
        Block["Block<br/>Type definition"]
        Building["Building<br/>Runtime instance"]
    end
    
    subgraph "Rendering System"
        BlockRenderer["BlockRenderer<br/>Quadtree culling"]
        DrawRegion["Block.draw()<br/>Sprite rendering"]
        DrawBlock["Building.draw()<br/>Instance rendering"]
    end
    
    subgraph "Input System"
        InputHandler["InputHandler<br/>Player interaction"]
        BuildPlan["BuildPlan<br/>Placement queue"]
        BlockConfig["BlockConfigFragment<br/>Configuration UI"]
    end
    
    subgraph "Networking"
        BlockSnapshot["Block snapshots<br/>6s TCP reliable"]
        BlockCalls["Call.setBlock()<br/>Remote placement"]
        ConfigSync["Call.tileConfig()<br/>Configuration sync"]
    end
    
    subgraph "Logic System"
        LogicBlock["LogicBlock<br/>Processor"]
        LAccess["LAccess enum<br/>Building properties"]
        BuildingSense["Building.sense()<br/>Property queries"]
    end
    
    subgraph "World State"
        Tile["Tile<br/>Grid cell"]
        WorldTiles["World.tiles<br/>Tile array"]
        Proximity["Building.proximity<br/>Neighbor tracking"]
    end
    
    Block -->|"instantiates"| Building
    
    Building -->|"rendered by"| BlockRenderer
    BlockRenderer -->|"calls"| DrawBlock
    DrawBlock -->|"uses"| DrawRegion
    
    InputHandler -->|"creates"| BuildPlan
    BuildPlan -->|"places"| Building
    Building -->|"configured via"| BlockConfig
    
    Building -->|"serialized to"| BlockSnapshot
    BlockSnapshot -->|"synced via"| BlockCalls
    BlockConfig -->|"synced via"| ConfigSync
    
    LogicBlock -->|"reads/writes"| Building
    Building -->|"implements"| BuildingSense
    BuildingSense -->|"uses"| LAccess
    
    Building -->|"placed on"| Tile
    Tile -->|"stored in"| WorldTiles
    Building -->|"maintains"| Proximity
```

### System Interaction Table

| System | Block Role | Building Role | Key Interfaces |
|--------|-----------|---------------|----------------|
| **Rendering** | Defines sprite regions | Updates visual state | `Block.draw()`, `Building.draw()` |
| **Input** | Validates placement | Handles configuration | `Block.canPlaceOn()`, `Building.configure()` |
| **Networking** | Static reference | Synced state | `Building.writeBase()` [core/src/mindustry/entities/comp/BuildingComp.java:185-214]() |
| **Logic** | Defines accessibility | Provides sensor values | `Block.privileged`, `Building.sense()` |
| **World Grid** | Size and placement rules | Position and neighbors | `Block.size`, `Building.proximity` [core/src/mindustry/entities/comp/BuildingComp.java:69-69]() |
| **Combat** | Base health and armor | Current health | `Block.health` [core/src/mindustry/world/Block.java:104-104](), `Building.health` [core/src/mindustry/entities/comp/BuildingComp.java:63-63]() |

Sources: [core/src/mindustry/world/Block.java:700-900](), [core/src/mindustry/entities/comp/BuildingComp.java:400-700](), [core/src/mindustry/input/InputHandler.java:1-160](), [core/src/mindustry/logic/LAccess.java:1-50]()

---

## Block Categories

Blocks are organized into functional categories that determine their behavior and interactions. Each category implements specific patterns:

| Category | Example Blocks | Module Requirements | Primary Purpose |
|----------|----------------|---------------------|-----------------|
| **Environment** | `stone`, `water`, `oreCopper` | None | Terrain and resource deposits [core/src/mindustry/content/Blocks.java:47-81]() |
| **Production** | `graphitePress`, `kiln` | Items, Power (optional) | Transform input items to outputs [core/src/mindustry/content/Blocks.java:87-87]() |
| **Defense** | `duo`, `copperWall` | Items (ammo), Power (optional) | Protect against enemies [core/src/mindustry/content/Blocks.java:98-153]() |
| **Distribution** | `conveyor`, `router` | None | Transport items between buildings [core/src/mindustry/content/Blocks.java:120-120]() |
| **Liquid** | `conduit`, `pump` | None or Power | Transport and extract liquids [core/src/mindustry/content/Blocks.java:130-130]() |
| **Power** | `powerNode`, `solarPanel` | Power | Generate and distribute electricity [core/src/mindustry/content/Blocks.java:136-136]() |
| **Storage** | `vault`, `coreShard` | Items | Store resources and spawn units [core/src/mindustry/content/Blocks.java:148-148]() |
| **Units** | `groundFactory` | Items, Power | Produce and upgrade units [core/src/mindustry/content/Blocks.java:159-159]() |
| **Logic** | `logicProcessor` | None | Automation and control |

For detailed information about specific block categories and implementations, see [Block Categories and Types](#3.2.2).

Sources: [core/src/mindustry/content/Blocks.java:43-184](), [core/src/mindustry/world/Block.java:238-242]()

---

# Page: Block Architecture and Components

# Block Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/environment/colored-wall-autotile.png
- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/TileBitmask.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/distribution/Junction.java
- core/src/mindustry/world/blocks/distribution/OverflowGate.java
- core/src/mindustry/world/blocks/distribution/Router.java
- core/src/mindustry/world/blocks/distribution/Sorter.java
- core/src/mindustry/world/blocks/environment/CharacterOverlay.java
- core/src/mindustry/world/blocks/environment/ColoredFloor.java
- core/src/mindustry/world/blocks/environment/ColoredWall.java
- core/src/mindustry/world/blocks/environment/Floor.java
- core/src/mindustry/world/blocks/environment/RemoveOre.java
- core/src/mindustry/world/blocks/environment/RemoveWall.java
- core/src/mindustry/world/blocks/environment/StaticWall.java
- core/src/mindustry/world/blocks/liquid/ArmoredConduit.java
- core/src/mindustry/world/blocks/liquid/LiquidJunction.java
- core/src/mindustry/world/blocks/logic/CanvasBlock.java
- core/src/mindustry/world/blocks/logic/LogicDisplay.java
- core/src/mindustry/world/blocks/logic/MemoryBlock.java
- core/src/mindustry/world/blocks/logic/MessageBlock.java
- core/src/mindustry/world/blocks/logic/SwitchBlock.java
- core/src/mindustry/world/blocks/logic/TileableLogicDisplay.java
- core/src/mindustry/world/blocks/power/LightBlock.java
- core/src/mindustry/world/blocks/sandbox/ItemSource.java
- core/src/mindustry/world/blocks/sandbox/ItemVoid.java
- core/src/mindustry/world/blocks/sandbox/LiquidSource.java
- core/src/mindustry/world/blocks/sandbox/LiquidVoid.java
- core/src/mindustry/world/blocks/storage/StorageBlock.java
- core/src/mindustry/world/blocks/storage/Unloader.java
- core/src/mindustry/world/consumers/Consume.java
- core/src/mindustry/world/consumers/ConsumeCoolant.java
- core/src/mindustry/world/consumers/ConsumeItemDynamic.java
- core/src/mindustry/world/consumers/ConsumeItemFilter.java
- core/src/mindustry/world/consumers/ConsumeItems.java
- core/src/mindustry/world/consumers/ConsumeLiquid.java
- core/src/mindustry/world/consumers/ConsumeLiquidBase.java
- core/src/mindustry/world/consumers/ConsumeLiquidFilter.java
- core/src/mindustry/world/consumers/ConsumeLiquids.java
- core/src/mindustry/world/consumers/ConsumePayloadDynamic.java
- core/src/mindustry/world/consumers/ConsumePayloadFilter.java
- core/src/mindustry/world/consumers/ConsumePayloads.java
- core/src/mindustry/world/meta/BuildVisibility.java
- core/src/mindustry/world/modules/ItemModule.java
- core/src/mindustry/world/modules/LiquidModule.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the core architecture of Mindustry's block system, focusing on the fundamental separation between **Block types** (static definitions) and **Building instances** (runtime entities). It covers the `Block` base class, the `BuildingComp` entity component, resource modules (items/liquids/power), proximity systems, and the block lifecycle from creation to destruction.

For information about specific block categories (production, defense, distribution, etc.) and their implementations, see [3.2.2 Block Categories and Types](). For the broader content loading system that registers blocks, see [3.1 Content Definition and Loading]().

---

## Block vs Building: The Type-Instance Pattern

Mindustry uses a **type-instance pattern** to separate static block definitions from runtime block entities. This is analogous to the class-object relationship in object-oriented programming.

### Core Distinction

```mermaid
graph LR
    Block["Block<br/>(Type/Definition)"]
    Building["Building<br/>(Instance/Entity)"]
    Tile["Tile<br/>(World Position)"]
    
    Block -->|"defines properties"| Building
    Building -->|"references"| Block
    Building -->|"placed at"| Tile
    Tile -->|"contains"| Building
    
    Block -.->|"example: Blocks.duo"| BlockInstance["Duo (static definition)"]
    Building -.->|"example: TurretBuild"| BuildingInstance["TurretBuild at (10,15)"]
```

**Sources:** [core/src/mindustry/world/Block.java:43-43](), [core/src/mindustry/entities/comp/BuildingComp.java:54-54]()

| Aspect | Block (Type) | Building (Instance) |
|--------|-------------|---------------------|
| **Nature** | Static definition | Runtime entity |
| **Lifetime** | Exists for entire game session | Created/destroyed dynamically |
| **Examples** | `Blocks.duo`, `Blocks.copperWall` | Individual turret at position (10,15) |
| **Properties** | Health cap, size, requirements | Current health, items, rotation |
| **Location** | Registered in content system | Placed in world at specific tile |
| **Mutability** | Immutable after load | Mutable state (health, items, etc.) |

**Sources:** [core/src/mindustry/content/Blocks.java:43-44](), [core/src/mindustry/entities/comp/BuildingComp.java:64-74]()

---

## Block Class: Static Definition

The `Block` class defines the **immutable properties** of a block type. Each block type is registered once during content loading and shared across all instances.

### Key Block Properties

```mermaid
graph TB
    subgraph "Block Base Class"
        Block["mindustry.world.Block"]
        
        subgraph "Physical Properties"
            size["size (int)<br/>Multiblock dimension"]
            health["health (int)<br/>Base health"]
            solid["solid (boolean)<br/>Blocks movement"]
            rotate["rotate (boolean)<br/>Can rotate"]
        end
        
        subgraph "Resource Flags"
            hasItems["hasItems (boolean)"]
            hasLiquids["hasLiquids (boolean)"]
            hasPower["hasPower (boolean)"]
            itemCapacity["itemCapacity (int)"]
            liquidCapacity["liquidCapacity (float)"]
        end
        
        subgraph "Behavior"
            update["update (boolean)<br/>Has tick logic"]
            consumers["consumers (Seq)<br/>Resource consumption"]
            requirements["requirements (ItemStack[])<br/>Build cost"]
        end
        
        Block --> size & health & solid & rotate
        Block --> hasItems & hasLiquids & hasPower
        Block --> update & consumers & requirements
    end
```

**Sources:** [core/src/mindustry/world/Block.java:43-150]()

### Block Definition Example

Blocks are typically defined in `Blocks.java` using initialization blocks:

```java
// From Blocks.java - defining a turret
duo = new Turret("duo"){{
    size = 1;
    health = 250;
    hasItems = true;
    hasLiquids = false;
    hasPower = false;
    itemCapacity = 10;
    // ... more properties
}};
```

**Sources:** [core/src/mindustry/content/Blocks.java:152-153](), [core/src/mindustry/world/blocks/defense/turrets/Turret.java:157-170]()

### Critical Block Fields

| Field | Type | Purpose |
|-------|------|---------|
| `size` | `int` | Dimensions in tiles (size × size grid) |
| `hasItems` | `boolean` | Whether buildings have `ItemModule` [core/src/mindustry/world/Block.java:45-45]() |
| `hasLiquids` | `boolean` | Whether buildings have `LiquidModule` [core/src/mindustry/world/Block.java:47-47]() |
| `hasPower` | `boolean` | Whether buildings have `PowerModule` [core/src/mindustry/world/Block.java:49-49]() |
| `update` | `boolean` | Whether `updateTile()` is called each frame [core/src/mindustry/world/Block.java:102-102]() |
| `solid` | `boolean` | Whether this blocks unit movement [core/src/mindustry/world/Block.java:112-112]() |
| `rotate` | `boolean` | Whether this can be rotated when placed [core/src/mindustry/world/Block.java:120-120]() |
| `destructible` | `boolean` | Whether this can be destroyed [core/src/mindustry/world/Block.java:104-104]() |

---

## Building Entity Component: Runtime Instance

The `Building` class (implemented via `BuildingComp`) represents a **runtime instance** of a block placed in the world. It maintains mutable state and is updated each frame if `block.update = true`.

### Building Component Architecture

```mermaid
graph TB
    subgraph "BuildingComp Structure"
        BuildingComp["mindustry.entities.comp.BuildingComp"]
        
        subgraph "Core State"
            tile["tile (Tile)<br/>World position"]
            block["block (Block)<br/>Type reference"]
            team["team (Team)"]
            rotation["rotation (int)"]
            health["health (float)"]
        end
        
        subgraph "Resource Modules"
            items["items (ItemModule)<br/>@Nullable"]
            liquids["liquids (LiquidModule)<br/>@Nullable"]
            power["power (PowerModule)<br/>@Nullable"]
        end
        
        subgraph "Connectivity"
            proximity["proximity (Seq&lt;Building&gt;)<br/>Adjacent buildings"]
        end
        
        subgraph "Efficiency"
            efficiency["efficiency (float)<br/>Base efficiency"]
            optionalEfficiency["optionalEfficiency (float)"]
            potentialEfficiency["potentialEfficiency (float)"]
        end
        
        BuildingComp --> tile & block & team & rotation & health
        BuildingComp --> items & liquids & power
        BuildingComp --> proximity
        BuildingComp --> efficiency
    end
```

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:54-94]()

### Key Building Fields

| Field | Type | Nullability | Purpose |
|-------|------|-------------|---------|
| `tile` | `Tile` | Non-null | World position reference [core/src/mindustry/entities/comp/BuildingComp.java:67-67]() |
| `block` | `Block` | Non-null | Type definition reference [core/src/mindustry/entities/comp/BuildingComp.java:68-68]() |
| `team` | `Team` | Non-null | Ownership team [core/src/mindustry/entities/comp/BuildingComp.java:64-64]() |
| `rotation` | `int` | - | Rotation state (0-3) [core/src/mindustry/entities/comp/BuildingComp.java:71-71]() |
| `health` | `float` | - | Current health [core/src/mindustry/entities/comp/BuildingComp.java:63-63]() |
| `items` | `ItemModule` | Nullable | Item storage (if `block.hasItems`) [core/src/mindustry/entities/comp/BuildingComp.java:83-83]() |
| `liquids` | `LiquidModule` | Nullable | Liquid storage (if `block.hasLiquids`) [core/src/mindustry/entities/comp/BuildingComp.java:84-84]() |
| `power` | `PowerModule` | Nullable | Power state (if `block.hasPower`) [core/src/mindustry/entities/comp/BuildingComp.java:82-82]() |
| `proximity` | `Seq<Building>` | Non-null | Adjacent connected buildings [core/src/mindustry/entities/comp/BuildingComp.java:69-69]() |

---

## Resource Modules

Resource modules are **optional components** attached to buildings based on the block's flags. They manage items, liquids, and power independently.

### Module Initialization Logic

```mermaid
graph LR
    Block -->|"hasItems = true"| ItemModule["mindustry.world.modules.ItemModule"]
    Block -->|"hasLiquids = true"| LiquidModule["mindustry.world.modules.LiquidModule"]
    Block -->|"hasPower = true"| PowerModule["mindustry.world.modules.PowerModule"]
    
    ItemModule -->|"attached to"| Building
    LiquidModule -->|"attached to"| Building
    PowerModule -->|"attached to"| Building
```

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:151-157]()

### ItemModule
Manages **item storage** for buildings. Items are stored in an array indexed by item ID.
- **Initialization:** `if(block.hasItems) items = new ItemModule();` [core/src/mindustry/entities/comp/BuildingComp.java:151-151]()
- **Capacity:** Defined by `block.itemCapacity` [core/src/mindustry/world/Block.java:75-75]()

### LiquidModule
Manages **liquid storage** for buildings. 
- **Initialization:** `if(block.hasLiquids) liquids = new LiquidModule();` [core/src/mindustry/entities/comp/BuildingComp.java:152-152]()
- **Capacity:** Defined by `block.liquidCapacity` [core/src/mindustry/world/Block.java:77-77]()

### PowerModule
Manages **power state** and connects buildings to a `PowerGraph`.
- **Initialization:** `if(block.hasPower) { power = new PowerModule(); power.graph.add(self()); }` [core/src/mindustry/entities/comp/BuildingComp.java:153-156]()
- **Graphing:** New power graphs are initialized in `init()` if the building is re-placed or loaded [core/src/mindustry/entities/comp/BuildingComp.java:116-120]().

---

## Proximity System

The **proximity system** tracks adjacent buildings. The `proximity` sequence is a transient list of neighboring `Building` instances [core/src/mindustry/entities/comp/BuildingComp.java:69-69]().

### Proximity Management
- **Clearance:** Cleared during `init()` to ensure fresh connectivity on placement [core/src/mindustry/entities/comp/BuildingComp.java:122-122]().
- **Notification:** Buildings are notified when neighbors are added or removed to update their own internal logic (e.g., power graph merging or conveyor blending).

---

## Block Lifecycle

The lifecycle of a building spans from placement to destruction, handled by `BuildingComp`.

### Lifecycle Stages

```mermaid
stateDiagram-v2
    [*] --> Created: create(block, team)
    Created --> Initialized: init(tile, team, rotation)
    Initialized --> Added: add()
    Added --> Active: created()
    
    Active --> Active: update() / updateTile()
    Active --> Removed: kill() / remove()
    
    Removed --> [*]: removed()
```

### 1. Creation Phase (`create`)
Initializes health, max health, and timers. Allocates resource modules based on block flags [core/src/mindustry/entities/comp/BuildingComp.java:143-161]().

### 2. Initialization Phase (`init`)
Sets the `tile` reference, world coordinates (`x`, `y`), and rotation. If `shouldAdd` is true, the building is added to the world entity groups [core/src/mindustry/entities/comp/BuildingComp.java:112-140]().

### 3. Destruction Phase (`writeBase`)
Serialization handles saving health, rotation, team, and the presence of modules using a bitmask [core/src/mindustry/entities/comp/BuildingComp.java:185-199]().

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:112-161]()

---

## Efficiency and Consumer System

Buildings calculate **efficiency** based on their **consumers**—requirements for items, liquids, or power defined in the `Block` type.

### Efficiency Fields in BuildingComp
- `efficiency`: Base efficiency from mandatory consumers [core/src/mindustry/entities/comp/BuildingComp.java:87-87]().
- `optionalEfficiency`: Efficiency for optional secondary consumers [core/src/mindustry/entities/comp/BuildingComp.java:89-89]().
- `potentialEfficiency`: The efficiency the block would have if it were currently consuming [core/src/mindustry/entities/comp/BuildingComp.java:91-91]().

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:86-94]()

---

# Page: Block Categories and Types

# Block Categories and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- annotations/src/main/java/mindustry/annotations/impl/AssetsProcess.java
- core/assets-raw/sprites/blocks/defense/shield-projector-team.png
- core/assets-raw/sprites/blocks/defense/shield-projector.png
- core/assets-raw/sprites/blocks/power/beam-link-glow.png
- core/assets-raw/sprites/blocks/power/beam-link.png
- core/assets-raw/sprites/blocks/power/beam-node.png
- core/assets-raw/sprites/blocks/power/beam-tower.png
- core/assets-raw/sprites/blocks/walls/thruster-top.png
- core/assets-raw/sprites/blocks/walls/thruster.png
- core/assets-raw/sprites/units/emanate-cell.png
- core/assets-raw/sprites/units/emanate.png
- core/assets-raw/sprites/units/evoke-cell.png
- core/assets-raw/sprites/units/evoke.png
- core/assets-raw/sprites/units/incite-cell.png
- core/assets-raw/sprites/units/incite.png
- core/assets-raw/sprites/units/weapons/build-weapon.png
- core/src/mindustry/entities/EntityGroup.java
- core/src/mindustry/graphics/Drawf.java
- core/src/mindustry/input/Placement.java
- core/src/mindustry/world/blocks/Autotiler.java
- core/src/mindustry/world/blocks/defense/BaseShield.java
- core/src/mindustry/world/blocks/defense/ForceProjector.java
- core/src/mindustry/world/blocks/defense/MendProjector.java
- core/src/mindustry/world/blocks/defense/OverdriveProjector.java
- core/src/mindustry/world/blocks/defense/RegenProjector.java
- core/src/mindustry/world/blocks/defense/ShockwaveTower.java
- core/src/mindustry/world/blocks/defense/Thruster.java
- core/src/mindustry/world/blocks/defense/Wall.java
- core/src/mindustry/world/blocks/distribution/BufferedItemBridge.java
- core/src/mindustry/world/blocks/distribution/Conveyor.java
- core/src/mindustry/world/blocks/distribution/DirectionBridge.java
- core/src/mindustry/world/blocks/distribution/DirectionLiquidBridge.java
- core/src/mindustry/world/blocks/distribution/Duct.java
- core/src/mindustry/world/blocks/distribution/DuctBridge.java
- core/src/mindustry/world/blocks/distribution/ItemBridge.java
- core/src/mindustry/world/blocks/distribution/MassDriver.java
- core/src/mindustry/world/blocks/distribution/StackConveyor.java
- core/src/mindustry/world/blocks/heat/HeatBlock.java
- core/src/mindustry/world/blocks/heat/HeatConductor.java
- core/src/mindustry/world/blocks/heat/HeatProducer.java
- core/src/mindustry/world/blocks/liquid/Conduit.java
- core/src/mindustry/world/blocks/liquid/LiquidBlock.java
- core/src/mindustry/world/blocks/liquid/LiquidBridge.java
- core/src/mindustry/world/blocks/liquid/LiquidRouter.java
- core/src/mindustry/world/blocks/payloads/BlockProducer.java
- core/src/mindustry/world/blocks/payloads/Constructor.java
- core/src/mindustry/world/blocks/payloads/PayloadConveyor.java
- core/src/mindustry/world/blocks/payloads/PayloadDeconstructor.java
- core/src/mindustry/world/blocks/payloads/PayloadMassDriver.java
- core/src/mindustry/world/blocks/payloads/PayloadRouter.java
- core/src/mindustry/world/blocks/payloads/PayloadSource.java
- core/src/mindustry/world/blocks/power/BeamNode.java
- core/src/mindustry/world/blocks/power/ConsumeGenerator.java
- core/src/mindustry/world/blocks/power/HeaterGenerator.java
- core/src/mindustry/world/blocks/power/ImpactReactor.java
- core/src/mindustry/world/blocks/power/LongPowerNode.java
- core/src/mindustry/world/blocks/power/NuclearReactor.java
- core/src/mindustry/world/blocks/power/PowerDiode.java
- core/src/mindustry/world/blocks/power/PowerGenerator.java
- core/src/mindustry/world/blocks/power/PowerGraph.java
- core/src/mindustry/world/blocks/power/PowerNode.java
- core/src/mindustry/world/blocks/power/ThermalGenerator.java
- core/src/mindustry/world/blocks/power/VariableReactor.java
- core/src/mindustry/world/blocks/production/BeamDrill.java
- core/src/mindustry/world/blocks/production/BurstDrill.java
- core/src/mindustry/world/blocks/production/Drill.java
- core/src/mindustry/world/blocks/production/Fracker.java
- core/src/mindustry/world/blocks/production/GenericCrafter.java
- core/src/mindustry/world/blocks/production/HeatCrafter.java
- core/src/mindustry/world/blocks/production/Pump.java
- core/src/mindustry/world/blocks/production/Separator.java
- core/src/mindustry/world/blocks/production/SolidPump.java
- core/src/mindustry/world/blocks/production/WallCrafter.java
- core/src/mindustry/world/blocks/sandbox/PowerSource.java
- core/src/mindustry/world/consumers/ConsumeItemEfficiency.java
- core/src/mindustry/world/draw/DrawArcSmelt.java
- core/src/mindustry/world/draw/DrawBlurSpin.java
- core/src/mindustry/world/draw/DrawBubbles.java
- core/src/mindustry/world/draw/DrawCircles.java
- core/src/mindustry/world/draw/DrawCrucibleFlame.java
- core/src/mindustry/world/draw/DrawFlame.java
- core/src/mindustry/world/draw/DrawFrames.java
- core/src/mindustry/world/draw/DrawGlowRegion.java
- core/src/mindustry/world/draw/DrawHeatInput.java
- core/src/mindustry/world/draw/DrawHeatRegion.java
- core/src/mindustry/world/draw/DrawLiquidRegion.java
- core/src/mindustry/world/draw/DrawLiquidTile.java
- core/src/mindustry/world/draw/DrawMulti.java
- core/src/mindustry/world/draw/DrawMultiWeave.java
- core/src/mindustry/world/draw/DrawParticles.java
- core/src/mindustry/world/draw/DrawRegion.java
- core/src/mindustry/world/draw/DrawSoftParticles.java
- core/src/mindustry/world/draw/DrawSpikes.java
- core/src/mindustry/world/meta/Attribute.java
- ios/Info.plist.xml
- ios/build.gradle
- ios/convert_audio.sh
- ios/data/Base.lproj/LaunchScreen.storyboard
- ios/robovm.xml

</details>



This page documents the technical implementation of the various block categories in Mindustry. In the codebase, blocks are defined as static data types (extending `Block`), while their runtime state is managed by `Building` entities.

## 1. Distribution Blocks
Distribution blocks manage the flow of items across the map. These include conveyors, routers, and long-range transport systems.

### 1.1 Conveyors and Chained Buildings
Standard conveyors (e.g., `Conveyor`, `Duct`) implement `Autotiler` for visual connectivity and `ChainedBuilding` for logic. They use parallel arrays for item storage to optimize performance.

*   **Data Flow**: Items move along a 1D coordinate system (`xs`, `ys`) relative to the conveyor's length [core/src/mindustry/world/blocks/distribution/Conveyor.java:125-128]().
*   **Tiling**: Connectivity is determined by `blends()` which checks if the neighboring block outputs items or is "looking at" the current tile [core/src/mindustry/world/blocks/distribution/Conveyor.java:82-85]().

### 1.2 Long-Range Transport
*   **Item Bridges**: Use a `link` integer (packed position) to define a destination. They check `linkValid()` to ensure the target is within `range` and on the same team [core/src/mindustry/world/blocks/distribution/ItemBridge.java:145-155]().
*   **Mass Drivers**: Act as projectile launchers. They transition through `DriverState` (idle, accepting, shooting). Items are collected until they reach `minDistribute` before firing a `MassDriverBolt` [core/src/mindustry/world/blocks/distribution/MassDriver.java:119-160]().

### Distribution Class Hierarchy
```mermaid
flowchart TD
    Block["Block"] --> Conveyor["Conveyor"]
    Block --> StackConveyor["StackConveyor"]
    Block --> ItemBridge["ItemBridge"]
    Block --> MassDriver["MassDriver"]
    
    Conveyor --> ConveyorBuild["ConveyorBuild : Building"]
    StackConveyor --> StackConveyorBuild["StackConveyorBuild : Building"]
    ItemBridge --> ItemBridgeBuild["ItemBridgeBuild : Building"]
    MassDriver --> MassDriverBuild["MassDriverBuild : Building"]

    subgraph "Logic Interfaces"
        ConveyorBuild -- implements --> ChainedBuilding["ChainedBuilding"]
        MassDriverBuild -- implements --> RotBlock["RotBlock"]
    end
```
Sources: [core/src/mindustry/world/blocks/distribution/Conveyor.java:26-123](), [core/src/mindustry/world/blocks/distribution/MassDriver.java:27-115]().

---

## 2. Production Blocks
Production blocks extract raw materials or refine them into secondary resources.

### 2.1 Drills
Drills extract items from `Floor` tiles.
*   **Mining Logic**: `countOre(Tile)` identifies the dominant item on the tiles covered by the drill's size [core/src/mindustry/world/blocks/production/Drill.java:105-111]().
*   **Efficiency**: Drilling speed is calculated based on `drillTime`, `hardnessDrillMultiplier`, and liquid boosters [core/src/mindustry/world/blocks/production/Drill.java:170-172]().
*   **Beam Drills**: Unlike standard drills, `BeamDrill` mines wall tiles (ores in walls) within a specific `range` in front of the block [core/src/mindustry/world/blocks/production/BeamDrill.java:143-162]().

### 2.2 Crafters
`GenericCrafter` is the base for most factory blocks.
*   **Warmup**: Uses a `warmup` float that approaches 1.0 when requirements are met, controlling visual animations and production speed [core/src/mindustry/world/blocks/production/GenericCrafter.java:189-193]().
*   **Output**: Can handle multiple `outputItems` and `outputLiquids`. Liquid output directions can be restricted using `liquidOutputDirections` [core/src/mindustry/world/blocks/production/GenericCrafter.java:24-34]().

Sources: [core/src/mindustry/world/blocks/production/Drill.java:27-75](), [core/src/mindustry/world/blocks/production/BeamDrill.java:25-78](), [core/src/mindustry/world/blocks/production/GenericCrafter.java:23-62]().

---

## 3. Power Blocks
The power system is governed by a graph-based simulation rather than a standard flow.

### 3.1 Power Graphs
Every connected set of power blocks belongs to a `PowerGraph`.
*   **Simulation**: The graph calculates `getPowerProduced()` and `getPowerNeeded()` every frame [core/src/mindustry/world/blocks/power/PowerGraph.java:95-116]().
*   **Batteries**: Excess power is distributed to batteries via `chargeBatteries()`, which fills them by a percentage relative to the total capacity available [core/src/mindustry/world/blocks/power/PowerGraph.java:170-185]().

### 3.2 Power Nodes
`PowerNode` acts as the connector. 
*   **Links**: Links are stored as an `IntSeq` of packed positions in the `PowerModule` [core/src/mindustry/world/blocks/power/PowerNode.java:60-68]().
*   **Reflow**: When a node is destroyed or unlinked, the `PowerGraph` performs a `reflow()` to split or merge power networks [core/src/mindustry/world/blocks/power/PowerNode.java:70-84]().

### Power System Entity Relationship
```mermaid
erDiagram
    PowerBlock ||--o{ PowerModule : contains
    PowerModule }o--|| PowerGraph : "belongs to"
    PowerNode ||--o{ PowerModule : manages
    PowerGraph ||--o{ Building : "tracks (producers/consumers)"
    
    Building {
        float power_status
        int pos
    }
    PowerGraph {
        Seq_Building producers
        Seq_Building consumers
        Seq_Building batteries
    }
```
Sources: [core/src/mindustry/world/blocks/power/PowerGraph.java:8-34](), [core/src/mindustry/world/blocks/power/PowerNode.java:25-58]().

---

## 4. Defense and Support Blocks
Defense blocks protect the base through physical barriers or active fields.

### 4.1 Projectors
*   **Force Projector**: Creates a hexagonal shield. It intercepts bullets using `shieldConsumer`, which checks if a bullet is within the regular polygon defined by `sides` and `radius` [core/src/mindustry/world/blocks/defense/ForceProjector.java:59-69]().
*   **Damage Scaling**: Bullet damage is added to `buildup`. If `buildup` exceeds `shieldHealth`, the shield enters a `broken` state and must cool down [core/src/mindustry/world/blocks/defense/ForceProjector.java:165-175]().

### 4.2 Walls
Standard `Wall` blocks simply provide high health and collision. Some variants (e.g., `MendProjector`) provide active healing by iterating through nearby buildings and applying health increments.

Sources: [core/src/mindustry/world/blocks/defense/ForceProjector.java:30-87]().

---

## 5. Liquid Blocks
Liquid handling mimics distribution but uses a pressure-like simulation.

### 5.1 Conduits
*   **Tiling**: Similar to conveyors, `Conduit` uses `Autotiler` to visually connect to other liquid-handling blocks [core/src/mindustry/world/blocks/liquid/Conduit.java:26-58]().
*   **Leaking**: If a conduit is not connected to a target, and `leaks` is true, it may spill liquid into the environment [core/src/mindustry/world/blocks/liquid/Conduit.java:43]().

Sources: [core/src/mindustry/world/blocks/liquid/Conduit.java:26-66]().

---

# Page: Unit System

# Unit System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/CrawlComp.java
- core/src/mindustry/entities/comp/LegsComp.java
- core/src/mindustry/entities/comp/TankComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



The Unit System manages all mobile entities in Mindustry, from basic combat units to complex builder units. This page provides an overview of how unit types are defined and how unit entities function during gameplay. For detailed information about unit properties and capabilities, see [Unit Types and Components](#3.3.1). For AI behavior and control systems, see [Unit AI and Control Systems](#3.3.2). For the underlying entity architecture, see [Entity-Component System](#2.2.3).

---

## Overview and Scope

The unit system consists of two primary layers:

1.  **UnitType** - Static content definitions that specify unit properties, weapons, abilities, and default behaviors.
2.  **Unit Entity** - Runtime instances created from `UnitType` definitions that move, fight, build, and respond to commands.

Units in Mindustry are entities composed using the Entity-Component System (ECS). The `UnitComp` component provides the core unit functionality, while additional components like `Payloadc`, `Mechc`, `Legsc`, `WaterMovec`, and `Tankc` enable specialized movement and behaviors.

Sources: [core/src/mindustry/type/UnitType.java:43-43](), [core/src/mindustry/entities/comp/UnitComp.java:35-36]()

---

## UnitType vs Unit Entity

```mermaid
graph TB
    subgraph "Content Layer (Code Entity Space)"
        UT["UnitType<br/>(UnlockableContent)"]
        UTProps["Properties:<br/>speed, health, armor<br/>hitSize, range, etc."]
        Weapons["weapons: Seq&lt;Weapon&gt;"]
        Abilities["abilities: Seq&lt;Ability&gt;"]
        AIFactory["aiController: Prov&lt;UnitController&gt;"]
        Constructor["constructor: Prov&lt;Unit&gt;"]
        
        UT --> UTProps
        UT --> Weapons
        UT --> Abilities
        UT --> AIFactory
        UT --> Constructor
    end
    
    subgraph "Runtime Layer (Code Entity Space)"
        UnitEntity["Unit Entity<br/>(Unitc interface)"]
        UnitComp["UnitComp<br/>(base component)"]
        OtherComps["Other Components:<br/>Mechc, Legsc, Payloadc<br/>WaterMovec, Tankc"]
        Controller["UnitController instance<br/>(AI or player)"]
        MountArray["WeaponMount[]<br/>(runtime weapon state)"]
        AbilityArray["Ability[]<br/>(cloned from type)"]
        
        UnitEntity --> UnitComp
        UnitEntity --> OtherComps
        UnitComp --> Controller
        UnitComp --> MountArray
        UnitComp --> AbilityArray
    end
    
    UT -.constructor.get.-> UnitEntity
    UT -.copies.-> MountArray
    UT -.copies.-> AbilityArray
    AIFactory -.creates.-> Controller
```

**UnitType** acts as a template containing immutable definitions loaded during content initialization. Each `UnitType` specifies what a unit can do and how it behaves.

**Unit entities** are runtime instances created from these templates. When a unit spawns, the `UnitType.constructor` creates a new entity, copies weapons into `WeaponMount` arrays, clones abilities, and assigns a controller based on the team and control mode.

Sources: [core/src/mindustry/type/UnitType.java:43-156](), [core/src/mindustry/entities/comp/UnitComp.java:36-54]()

---

## Unit Type Definitions

Unit types are defined in `UnitTypes.java` using the `@EntityDef` annotation to specify which components each unit variant requires. This informs the code generation pipeline on how to build the final entity classes.

| Unit Category | Components (Interfaces) | Example Units |
| :--- | :--- | :--- |
| Mechs | `Unitc`, `Mechc` | `dagger`, `mace`, `fortress` |
| Legged Units | `Unitc`, `Legsc` | `corvus`, `atrax`, `merui` |
| Naval Units | `Unitc`, `WaterMovec` | `risso`, `minke`, `omura` |
| Tanks | `Unitc`, `Tankc` | `stell`, `locus`, `precept` |
| Payload Flyers | `Unitc`, `Payloadc` | `mega`, `quad`, `oct` |

Sources: [core/src/mindustry/content/UnitTypes.java:34-84]()

---

## Unit Component Composition

```mermaid
graph LR
    subgraph "Core Components (UnitComp.java)"
        Unitc["Unitc<br/>(interface)"]
        Healthc["Healthc"]
        Physicsc["Physicsc"]
        Teamc["Teamc"]
        Statusc["Statusc"]
        Itemsc["Itemsc"]
        Weaponsc["Weaponsc"]
        Minerc["Minerc"]
        Builderc["Builderc"]
        
        Unitc --> Healthc
        Unitc --> Physicsc
        Unitc --> Teamc
        Unitc --> Statusc
        Unitc --> Itemsc
        Unitc --> Weaponsc
        Unitc --> Minerc
        Unitc --> Builderc
    end
    
    subgraph "Movement Variants (Codegen)"
        Mechc["Mechc<br/>(walking)"]
        Legsc["Legsc<br/>(multi-leg)"]
        WaterMovec["WaterMovec<br/>(swimming)"]
        Tankc["Tankc<br/>(treads)"]
    end
    
    Unitc -.-> Mechc
    Unitc -.-> Legsc
    Unitc -.-> WaterMovec
    Unitc -.-> Tankc
```

The component system allows units to mix and match capabilities. For example, a unit with `Unitc + Payloadc` can carry payloads, while `Unitc + Legsc` provides spider-like leg movement. The base `UnitComp` provides core functionality like health, movement, weapons, mining, and building.

Sources: [core/src/mindustry/entities/comp/UnitComp.java:35-36](), [core/src/mindustry/content/UnitTypes.java:34-92]()

---

## Unit Lifecycle

1.  **Creation**: Units are spawned via `UnitType.create(Team)` or produced by buildings like the `UnitFactory`. The `constructor` provides the specific entity instance.
2.  **Initialization**: The entity's `create()` method is called, setting up the unit with its type, team, and initial state. Weapons are copied into `WeaponMount` instances, and abilities are cloned.
3.  **Controller Assignment**: Based on the unit's team and whether a player controls it, a `UnitController` is assigned (e.g., `GroundAI`, `CommandAI`).
4.  **Active Loop**: Each frame, `update()` is called on the unit, which:
    *   Calls `controller.updateUnit()` for AI or player input.
    *   Updates movement and velocity via `moveAt()` or `rotateMove()`.
    *   Updates weapons through `updateWeapons()`, processing each `WeaponMount`.
    *   Updates abilities and building/mining tasks.
5.  **Death/Despawn**: When health reaches 0, `kill()` is called, death effects play, and the unit is removed from `Groups.unit`.

Sources: [core/src/mindustry/entities/comp/UnitComp.java:74-212](), [core/src/mindustry/type/UnitType.java:43-156]()

---

## Key Properties and Systems

### Movement and Physics
Units have several properties that determine movement behavior:
*   `speed`: Base movement speed in world units per tick.
*   `accel`: Acceleration as fraction of speed.
*   `drag`: Movement drag as fraction.
*   `flying`: Whether the unit is always at elevation 1.

The `speed()` method calculates effective speed by factoring in `strafePenalty`, `boostMultiplier`, and `floorSpeedMultiplier()`.

Sources: [core/src/mindustry/type/UnitType.java:56-112](), [core/src/mindustry/entities/comp/UnitComp.java:187-191]()

### Weapons and Combat
Weapons are stored in `UnitType.weapons`. At runtime, each unit has a `WeaponMount[]` array tracking individual weapon state. Combat is handled by the `Weaponsc` interface, which manages shooting, aiming, and reload timers.

Sources: [core/src/mindustry/type/UnitType.java:21-22](), [core/src/mindustry/entities/comp/UnitComp.java:46-46]()

### Building and Mining
Units with `buildSpeed > 0` can construct buildings via the `Builderc` interface. Units with `mineTier >= 0` can mine ores using the `Minerc` interface. Both rely on `buildRange` and `mineRange` properties.

Sources: [core/src/mindustry/type/UnitType.java:94-96](), [core/src/mindustry/entities/comp/UnitComp.java:36-36]()

---

## Input and Control

Units can be controlled by AI or players:
*   **AI Controllers**: Managed by `UnitController`. Different AI types (e.g., `FlyingAI`, `SuicideAI`) implement different logic in `updateUnit()`.
*   **Player Control**: Handled via `InputHandler`. Players can possess units or issue RTS-style commands in `commandMode`.
*   **Logic Control**: Units can be commanded by logic processors, overriding their default AI.

For details, see [Unit AI and Control Systems](#3.3.2).

Sources: [core/src/mindustry/entities/comp/UnitComp.java:49-49](), [core/src/mindustry/input/InputHandler.java:109-118]()

---

For detailed information about unit properties and capabilities, see [Unit Types and Components](#3.3.1). For AI behavior and command systems, see [Unit AI and Control Systems](#3.3.2).

---

# Page: Unit Types and Components

# Unit Types and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/types/MinerAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/abilities/Ability.java
- core/src/mindustry/entities/abilities/EnergyFieldAbility.java
- core/src/mindustry/entities/abilities/ForceFieldAbility.java
- core/src/mindustry/entities/abilities/MoveLightningAbility.java
- core/src/mindustry/entities/abilities/RepairFieldAbility.java
- core/src/mindustry/entities/abilities/ShieldArcAbility.java
- core/src/mindustry/entities/abilities/ShieldRegenFieldAbility.java
- core/src/mindustry/entities/abilities/StatusFieldAbility.java
- core/src/mindustry/entities/abilities/UnitSpawnAbility.java
- core/src/mindustry/entities/bullet/ArtilleryBulletType.java
- core/src/mindustry/entities/bullet/BasicBulletType.java
- core/src/mindustry/entities/bullet/BombBulletType.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/bullet/ExplosionBulletType.java
- core/src/mindustry/entities/bullet/FlakBulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/CrawlComp.java
- core/src/mindustry/entities/comp/LegsComp.java
- core/src/mindustry/entities/comp/MinerComp.java
- core/src/mindustry/entities/comp/PayloadComp.java
- core/src/mindustry/entities/comp/TankComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/payloads/BuildPayload.java
- core/src/mindustry/world/blocks/payloads/Payload.java
- core/src/mindustry/world/blocks/payloads/PayloadBlock.java
- core/src/mindustry/world/blocks/payloads/UnitPayload.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the `UnitType` class and `UnitComp` entity component that together define unit behavior and properties in Mindustry. `UnitType` serves as the static definition (blueprint) for unit behavior, while `UnitComp` is the runtime entity component attached to each unit instance.

For information about unit AI and control systems, see [Unit AI and Control Systems](#3.3.2). For general content system architecture, see [Content Definition and Loading](#3.1).

---

## UnitType Class Structure

The `UnitType` class extends `UnlockableContent` and defines all static properties for a unit type. Each unit instance references its type for configuration data.

### Core Properties

```mermaid
graph TB
    UnitType["UnitType<br/>(mindustry.type.UnitType)"]
    
    Movement["Movement Properties"]
    Combat["Combat Properties"]
    Resources["Resource Properties"]
    Environment["Environment Constraints"]
    Physical["Physical Properties"]
    Rendering["Rendering Properties"]
    
    UnitType --> Movement
    UnitType --> Combat
    UnitType --> Resources
    UnitType --> Environment
    UnitType --> Physical
    UnitType --> Rendering
    
    Movement --> speed["speed: float"]
    Movement --> rotateSpeed["rotateSpeed: float"]
    Movement --> accel["accel: float"]
    Movement --> drag["drag: float"]
    Movement --> flying["flying: boolean"]
    Movement --> omniMovement["omniMovement: boolean"]
    
    Combat --> health["health: float"]
    Combat --> armor["armor: float"]
    Combat --> hitSize["hitSize: float"]
    Combat --> weapons["weapons: Seq&lt;Weapon&gt;"]
    Combat --> range["range: float"]
    
    Resources --> itemCapacity["itemCapacity: int"]
    Resources --> mineTier["mineTier: int"]
    Resources --> mineSpeed["mineSpeed: float"]
    Resources --> buildSpeed["buildSpeed: float"]
    
    Environment --> envRequired["envRequired: int"]
    Environment --> envEnabled["envEnabled: int"]
    Environment --> envDisabled["envDisabled: int"]
    
    Physical --> canDrown["canDrown: boolean"]
    Physical --> allowLegStep["allowLegStep: boolean"]
    Physical --> hovering["hovering: boolean"]
```

**Key Property Categories:**

| Category | Key Fields | Purpose |
|----------|-----------|---------|
| **Movement** | `speed`, `rotateSpeed`, `accel`, `drag`, `flying` | Controls unit locomotion and maneuverability |
| **Combat** | `health`, `armor`, `weapons`, `range`, `targetAir`, `targetGround` | Defines combat capabilities and targeting |
| **Resources** | `itemCapacity`, `mineTier`, `mineSpeed`, `buildSpeed` | Resource gathering and construction abilities |
| **Environment** | `envRequired`, `envEnabled`, `envDisabled` | Determines valid operating environments |
| **AI** | `aiController`, `controller`, `commands`, `stances` | Behavioral and control configuration |

Sources: [core/src/mindustry/type/UnitType.java:49-276]()

### Movement and Physics Configuration

```mermaid
graph LR
    MovementTypes["Movement Types"]
    
    Ground["Ground Units"]
    Flying["Flying Units"]
    Naval["Naval Units"]
    Legs["Legged Units"]
    Hover["Hover Units"]
    Tank["Tank Units"]
    
    MovementTypes --> Ground
    MovementTypes --> Flying
    MovementTypes --> Naval
    MovementTypes --> Legs
    MovementTypes --> Hover
    MovementTypes --> Tank
    
    Ground --> omniMovement["omniMovement: true<br/>flying: false"]
    Flying --> elevation["flying: true<br/>elevation > 0"]
    Naval --> WaterMovec["@EntityDef: WaterMovec<br/>naval: true"]
    Legs --> Legsc["@EntityDef: Legsc<br/>legCount, legLength"]
    Hover --> ElevationMovec["@EntityDef: ElevationMovec<br/>hovering: true"]
    Tank --> Tankc["@EntityDef: Tankc<br/>omniMovement: false"]
```

**Movement Parameters:**

- **`speed`**: Base movement speed in world units per tick [core/src/mindustry/type/UnitType.java:56]()
- **`boostMultiplier`**: Speed multiplier when boosting (for units with `canBoost = true`) [core/src/mindustry/type/UnitType.java:58]()
- **`rotateSpeed`**: Body rotation speed in degrees per tick [core/src/mindustry/type/UnitType.java:62]()
- **`drag`**: Movement drag as fraction of velocity [core/src/mindustry/type/UnitType.java:66]()
- **`accel`**: Acceleration as fraction of speed [core/src/mindustry/type/UnitType.java:68]()
- **`omniMovement`**: If true, unit can move in any direction regardless of rotation [core/src/mindustry/type/UnitType.java:222]()

Sources: [core/src/mindustry/type/UnitType.java:56-68](), [core/src/mindustry/type/UnitType.java:220-224]()

### Entity Definition Annotations

`UnitTypes` use `@EntityDef` annotations to specify which component interfaces the generated entity class implements. This is handled by the Mindustry annotation processor during compilation.

```java
// Ground mech units
public static @EntityDef({Unitc.class, Mechc.class}) UnitType mace, dagger;

// Flying units
public static @EntityDef({Unitc.class}) UnitType flare, eclipse;

// Naval units
public static @EntityDef({Unitc.class, WaterMovec.class}) UnitType risso, minke;

// Legged units
public static @EntityDef({Unitc.class, Legsc.class}) UnitType corvus, atrax;

// Tank units
public static @EntityDef({Unitc.class, Tankc.class}) UnitType stell, locus;
```

Sources: [core/src/mindustry/content/UnitTypes.java:34-83]()

---

## UnitComp Entity Component

`UnitComp` is the base component that all unit entities inherit. It implements the runtime behavior and state for units.

### Component Structure

```mermaid
graph TB
    UnitComp["UnitComp<br/>(mindustry.entities.comp.UnitComp)"]
    
    Interfaces["Implemented Interfaces"]
    State["Runtime State"]
    Controllers["Control System"]
    Abilities["Ability System"]
    
    UnitComp --> Interfaces
    UnitComp --> State
    UnitComp --> Controllers
    UnitComp --> Abilities
    
    Interfaces --> Healthc
    Interfaces --> Physicsc
    Interfaces --> Statusc
    Interfaces --> Teamc
    Interfaces --> Itemsc
    Interfaces --> Weaponsc
    Interfaces --> Minerc
    Interfaces --> Builderc
    
    State --> elevation["elevation: float"]
    State --> type["type: UnitType"]
    State --> stack["stack: ItemStack"]
    State --> mounts["mounts: WeaponMount[]"]
    
    Controllers --> controller["controller: UnitController"]
    Controllers --> aiController["aiController from UnitType"]
    
    Abilities --> abilities["abilities: Ability[]"]
```

**Component Composition:**

The `@Component(base = true)` annotation indicates this is a foundational component. The `@EntityDef` generates entity classes implementing multiple interfaces:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `Healthc` | Health and damage | `health()`, `maxHealth()`, `damage()`, `kill()` |
| `Physicsc` | Position and velocity | `x()`, `y()`, `vel()`, `rotation()` |
| `Statusc` | Status effects | `apply()`, `unapply()`, `speedMultiplier()` |
| `Itemsc` | Item carrying | `stack()`, `addItem()`, `canAccept()` |
| `Weaponsc` | Weapon mounting | `mounts()`, `aimX()`, `aimY()` |
| `Minerc` | Resource mining | `mineTile()`, `mining()`, `mineTimer()` |
| `Builderc` | Construction | `buildPlan()`, `isBuilding()`, `activelyBuilding()` |

Sources: [core/src/mindustry/entities/comp/UnitComp.java:36]()

### State Management Fields

- **`elevation`**: Height above ground (0-1), synchronized across network with `@SyncLocal` [core/src/mindustry/entities/comp/UnitComp.java:68]()
- **`controller`**: Current controller (AI, player, or logic) [core/src/mindustry/entities/comp/UnitComp.java:49]()
- **`abilities`**: Array of active abilities (shields, regen fields, etc.) [core/src/mindustry/entities/comp/UnitComp.java:50]()
- **`spawnedByCore`**: Whether this unit was spawned by a core block [core/src/mindustry/entities/comp/UnitComp.java:52]()
- **`mounts`**: Weapon mount array containing aim and reload state [core/src/mindustry/entities/comp/UnitComp.java:46]()

Sources: [core/src/mindustry/entities/comp/UnitComp.java:40-70]()

### Movement Methods

**Core Movement Functions:**

1. **`moveAt(Vec2 vector, float acceleration)`** [core/src/mindustry/entities/comp/UnitComp.java:99-103]()
   - Calculates acceleration delta toward target vector.
   - Limits acceleration by provided parameter and `Time.delta`.

2. **`movePref(Vec2 movement)`** [core/src/mindustry/entities/comp/UnitComp.java:130-136]()
   - Routes to appropriate movement method based on `type.omniMovement`.
   - Omni-movement units use `moveAt()`, while others use `rotateMove()`.

3. **`speed()`** [core/src/mindustry/entities/comp/UnitComp.java:187-191]()
   - Calculates effective speed with all multipliers.
   - Factors in: `strafePenalty`, `boostMultiplier`, and `floorSpeedMultiplier()`.

Sources: [core/src/mindustry/entities/comp/UnitComp.java:99-191]()

---

## Unit Capabilities System

### Flying and Elevation

- **Grounded**: `elevation < 0.001` - Unit is on the ground [core/src/mindustry/entities/comp/UnitComp.java:78-80]()
- **Flying**: `elevation >= 0.09` - Unit is in the air [core/src/mindustry/entities/comp/UnitComp.java:82-84]()

**Key Methods:**
- `updateBoosting(boolean boost)`: Manages elevation transitions based on boost input and terrain (solid tiles) [core/src/mindustry/entities/comp/UnitComp.java:119-123]()
- `canLand()`: Returns true if there is solid, unoccupied ground below [core/src/mindustry/entities/comp/UnitComp.java:174-176]()
- `floorSpeedMultiplier()`: Returns floor-based speed multiplier, or air (1.0) if flying [core/src/mindustry/entities/comp/UnitComp.java:105-108]()

Sources: [core/src/mindustry/entities/comp/UnitComp.java:78-123](), [core/src/mindustry/entities/comp/UnitComp.java:174-176]()

### Mining Capability

Mining logic is configured in `UnitType` and executed via the `Minerc` interface implementation in `UnitComp`.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `mineTier` | `int` | `-1` | Max ore hardness this unit can mine. -1 disables mining [core/src/mindustry/type/UnitType.java:377]() |
| `mineSpeed` | `float` | `1f` | Mining speed multiplier [core/src/mindustry/type/UnitType.java:379]() |
| `mineRange` | `float` | `70f` | Maximum range for mining tiles [core/src/mindustry/type/UnitType.java:94]() |
| `mineWalls` | `boolean` | `false` | Whether unit can mine wall ores [core/src/mindustry/type/UnitType.java:383]() |

Sources: [core/src/mindustry/type/UnitType.java:94](), [core/src/mindustry/type/UnitType.java:377-383]()

### Building Capability

- **`buildSpeed`**: Multiplier for construction/deconstruction rate. `-1` disables building [core/src/mindustry/type/UnitType.java:121]()
- **`buildRange`**: Maximum distance from unit to build target. Default: `Vars.buildingRange` [core/src/mindustry/type/UnitType.java:96]()
- **`buildBeamOffset`**: Visual offset of build beam from unit front [core/src/mindustry/type/UnitType.java:125]()

Sources: [core/src/mindustry/type/UnitType.java:96-125]()

### Payload Capability

Units with `Payloadc` in their entity definition can pick up and carry blocks or other units.

- **`payloadCapacity`**: Measured in square world units. Maximum pickup size is `√payloadCapacity` [core/src/mindustry/type/UnitType.java:119]()
- **`pickupUnits`**: If false, this payload unit cannot pick up other units [core/src/mindustry/type/UnitType.java:198]()

Sources: [core/src/mindustry/type/UnitType.java:119](), [core/src/mindustry/type/UnitType.java:198]()

---

## Environment Constraints

`UnitType` defines where a unit can function via bitmasks.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `envRequired` | `int` | `0` | Bitflags that must ALL be present [core/src/mindustry/type/UnitType.java:49]() |
| `envEnabled` | `int` | `Env.terrestrial` | Unit functions if ANY of these flags present [core/src/mindustry/type/UnitType.java:51]() |
| `envDisabled` | `int` | `Env.scorching` | Unit disabled/explodes if ANY flag matches [core/src/mindustry/type/UnitType.java:53]() |

Sources: [core/src/mindustry/type/UnitType.java:49-53]()

---

## Weapon and Ability Integration

### Weapon Mounting

Units store an array of `Weapon` objects in `UnitType.weapons` [core/src/mindustry/type/UnitType.java:287](). When a unit is instantiated, each weapon gets a corresponding `WeaponMount` in the `mounts` array that tracks reload and aim state [core/src/mindustry/entities/comp/UnitComp.java:46]().

### Ability System

Abilities are defined in `UnitType.abilities` [core/src/mindustry/type/UnitType.java:285]() and copied to each unit instance [core/src/mindustry/entities/comp/UnitComp.java:50]().

| Ability | Purpose | Source |
|---------|---------|--------|
| `ShieldRegenFieldAbility` | Regenerates shields for nearby allies | [core/src/mindustry/entities/abilities/ShieldRegenFieldAbility.java]() |
| `RepairFieldAbility` | Heals nearby units | [core/src/mindustry/entities/abilities/RepairFieldAbility.java]() |
| `ForceFieldAbility` | Personal damage-absorbing shield | [core/src/mindustry/entities/abilities/ForceFieldAbility.java]() |
| `UnitSpawnAbility` | Spawns units periodically | [core/src/mindustry/entities/abilities/UnitSpawnAbility.java]() |

---

## Unit Definition Example: Dagger

```java
dagger = new UnitType("dagger"){{
    researchCostMultiplier = 0.5f;
    speed = 0.5f;
    hitSize = 8f;
    health = 150;
    stepSoundVolume = 0.4f;

    weapons.add(new Weapon("large-weapon"){{
        reload = 13f;
        x = 4f;
        y = 2f;
        top = false;
        ejectEffect = Fx.casing1;
        bullet = new BasicBulletType(2.5f, 9){{
            width = 7f;
            height = 9f;
            lifetime = 60f;
        }};
    }});
}};
```

Sources: [core/src/mindustry/content/UnitTypes.java:99-118]()

---

# Page: Unit AI and Control Systems

# Unit AI and Control Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/BlockIndexer.java
- core/src/mindustry/ai/ControlPathfinder.java
- core/src/mindustry/ai/Pathfinder.java
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/WaveSpawner.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/MinerAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/editor/DrawOperation.java
- core/src/mindustry/editor/EditorRenderer.java
- core/src/mindustry/editor/EditorTile.java
- core/src/mindustry/editor/EditorTool.java
- core/src/mindustry/editor/MapEditor.java
- core/src/mindustry/editor/MapEditorDialog.java
- core/src/mindustry/editor/MapView.java
- core/src/mindustry/editor/WaveGraph.java
- core/src/mindustry/editor/WaveInfoDialog.java
- core/src/mindustry/entities/Units.java
- core/src/mindustry/entities/comp/BuilderComp.java
- core/src/mindustry/entities/comp/MinerComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/game/SpawnGroup.java
- core/src/mindustry/game/Team.java
- core/src/mindustry/game/Teams.java
- core/src/mindustry/graphics/CacheLayer.java
- core/src/mindustry/graphics/FloorRenderer.java
- core/src/mindustry/graphics/LightRenderer.java
- core/src/mindustry/graphics/Pixelator.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/world/Build.java
- core/src/mindustry/world/Tile.java
- core/src/mindustry/world/blocks/ConstructBlock.java
- core/src/mindustry/world/blocks/power/SolarGenerator.java

</details>



## Purpose and Scope

This page documents the AI and control systems that govern unit behavior in Mindustry. It covers the `UnitController` interface hierarchy, autonomous AI types (`GroundAI`, `FlyingAI`, `CommandAI`), targeting mechanisms, and the RTS command infrastructure. It also details the pathfinding integration used by these controllers to navigate the game world.

---

## Controller Architecture Overview

Every unit entity has a `UnitController` that determines its behavior each frame. Controllers form a hierarchy where different implementations provide autonomous AI, player commands, or logic processor control.

**Controller Assignment Diagram**

```mermaid
graph TB
    Unit["Unit Entity<br/>(UnitComp.controller)"]
    
    Assignment["Controller Assignment<br/>UnitType.controller function"]
    
    PlayerCheck{"playerControllable<br/>AND<br/>(player OR RTS AI)"}
    
    AICheck{"Team AI<br/>AND<br/>NOT RTS"}
    
    CommandAI["CommandAI<br/>(Player/RTS Control)"]
    DefaultAI["Default AI Provider<br/>UnitType.aiController"]
    
    FlyingCheck{"UnitType.flying"}
    
    FlyingAI["FlyingAI<br/>(Autonomous Air)"]
    GroundAI["GroundAI<br/>(Autonomous Ground)"]
    
    LogicOverride["LogicAI Override<br/>When processor controls unit"]
    
    Unit -->|"assigns via<br/>UnitType.controller"| Assignment
    Assignment --> PlayerCheck
    
    PlayerCheck -->|"Yes"| CommandAI
    PlayerCheck -->|"No"| AICheck
    
    AICheck -->|"Yes"| DefaultAI
    AICheck -->|"No"| CommandAI
    
    DefaultAI --> FlyingCheck
    FlyingCheck -->|"true"| FlyingAI
    FlyingCheck -->|"false"| GroundAI
    
    CommandAI -.->|"replaced by<br/>logic processor"| LogicOverride
    FlyingAI -.->|"replaced by<br/>logic processor"| LogicOverride
    GroundAI -.->|"replaced by<br/>logic processor"| LogicOverride
```

**Sources:** [core/src/mindustry/entities/units/AIController.java:20-20](), [core/src/mindustry/ai/types/CommandAI.java:18-18]()

---

## UnitController Base Interface

The `UnitController` interface defines the contract for all unit control implementations. Each controller updates the unit's movement, targeting, and actions every frame. The primary implementation base is `AIController`.

| Method | Purpose |
|--------|---------|
| `unit()` | Returns the controlled unit |
| `unit(Unit)` | Sets the controlled unit |
| `isLogicControllable()` | Whether logic processors can override this controller. Returns `true` by default in `AIController` but `false` in `CommandAI` if a command is active. |
| `updateUnit()` | Called each frame to control the unit. Manages visuals, targeting, and movement. |

**Sources:** [core/src/mindustry/entities/units/AIController.java:20-119](), [core/src/mindustry/ai/types/CommandAI.java:107-109]()

---

## Autonomous AI Controllers

### GroundAI and FlyingAI

These controllers provide autonomous behavior for units. `AIController` provides the foundation for weapon handling and basic movement, while subclasses implement specific navigation.

**AI Update Cycle:**
1. **Fallback Check**: If `useFallback()` is true, it delegates to a `fallback` controller.
2. **Visuals**: Updates unit rotation and "wobble" effects for flying units.
3. **Targeting**: Calls `updateTargeting()` to find enemies and `updateWeapons()` to aim and fire.
4. **Movement**: `updateMovement()` (implemented by subclasses) handles navigation towards targets.

**Sources:** [core/src/mindustry/entities/units/AIController.java:45-56](), [core/src/mindustry/entities/units/AIController.java:102-108]()

### Pathfinding Integration

AI units navigate using the `Pathfinder` and `ControlPathfinder` systems. Ground units typically follow flowfields to reach objectives like the enemy core.

| Path Type | Implementation | Description |
|-----------|----------------|-------------|
| `costGround` | `Pathfinder` | Standard ground navigation, avoiding deep water and solid blocks. |
| `costLegs` | `Pathfinder` | Navigation for legged units, allowing movement over most terrain but avoiding deep water. |
| `costNaval` | `Pathfinder` | Navigation for water-based units, requiring liquid tiles. |

**Sources:** [core/src/mindustry/ai/Pathfinder.java:44-92](), [core/src/mindustry/ai/ControlPathfinder.java:31-80]()

---

## CommandAI - Player and RTS Control

`CommandAI` allows players to issue direct orders to units. It maintains a `commandQueue` and handles complex state transitions between commanding, mining, and building.

### Command and Stance System

`CommandAI` operates based on `UnitCommand` and `UnitStance`. 

- **UnitCommand**: Defines the high-level objective (e.g., `moveCommand`, `mineCommand`, `attackCommand`).
- **UnitStance**: Modifies behavior within a command (e.g., `pursueTarget`, `patrol`, `boost`). Stances are stored as a `Bits` set.

**Stance Logic:**
- Stances can be incompatible with each other; setting one may clear others via `incompatibleStanceBits`.
- The `stanceChanged()` method propagates changes to sub-controllers.

**Sources:** [core/src/mindustry/ai/types/CommandAI.java:43-53](), [core/src/mindustry/ai/types/CommandAI.java:66-96]()

### Update Logic Flow

```mermaid
graph TD
    Start["updateUnit()"]
    
    StanceCheck["Check Auto-Stances<br/>(e.g. Auto-Mine)"]
    
    TargetPursuit["Pursue Target?<br/>(pursueTarget stance)"]
    
    QueueCleanup["Remove Invalid Targets<br/>from commandQueue"]
    
    ControllerCheck{"Has commandController?"}
    
    UseSubController["Update sub-controller<br/>(e.g. BuilderAI, MinerAI)"]
    
    DefaultBehavior["Execute defaultBehavior()<br/>Move to targetPos / attackTarget"]
    
    BoostCheck["Check Boost Stance"]
    
    Start --> StanceCheck
    StanceCheck --> TargetPursuit
    TargetPursuit --> QueueCleanup
    QueueCleanup --> ControllerCheck
    
    ControllerCheck -->|"Yes"| UseSubController
    ControllerCheck -->|"No"| DefaultBehavior
    
    DefaultBehavior --> BoostCheck
```

**Sources:** [core/src/mindustry/ai/types/CommandAI.java:116-171]()

---

## Targeting System

Targeting is handled by `AIController` using utility methods in `Units` and `BlockIndexer`.

### Target Selection Pipeline

AI units periodically search for targets based on timers (`timerTarget`).

1. **Main Target**: Found using `findMainTarget()`, which prioritizes units over buildings.
2. **Weapon Mounts**: Each weapon mount on a unit can have its own `mount.target` if the unit is not `singleTarget`.
3. **Validation**: `Units.invalidateTarget()` checks if a target is still valid (exists, in range, correct team).

**Sources:** [core/src/mindustry/entities/units/AIController.java:172-225](), [core/src/mindustry/entities/Units.java:151-167]()

### Block Indexing

The `BlockIndexer` optimizes targeting by maintaining spatial quadrants of specific block types and damaged buildings.

- **Damaged Buildings**: Tracked in `damagedTiles` sequences per team.
- **Flagged Blocks**: AI can search for blocks with specific `BlockFlag` (e.g., `core`, `turret`, `generator`).
- **Ores**: Floor and wall ores are indexed in quadrants to allow miners to find resources efficiently.

**Sources:** [core/src/mindustry/ai/BlockIndexer.java:36-51](), [core/src/mindustry/ai/BlockIndexer.java:94-116]()

---

## Construction and Repair AI

Units with building capabilities (controlled by `BuilderComp`) use specialized logic to execute `BuildPlan` queues.

### Construction Logic

1. **Validation**: `validatePlans()` removes plans that are already complete or impossible.
2. **Selection**: The unit finds the closest valid plan within `buildRange`.
3. **Execution**:
    - **Placement**: Calls `Call.beginPlace()` to start a `ConstructBlock`.
    - **Deconstruction**: Calls `Call.beginBreak()` to remove blocks.
4. **Progress**: The unit increments `buildCounter` and applies progress to the `ConstructBuild` entity at the tile.

**Sources:** [core/src/mindustry/entities/comp/BuilderComp.java:57-74](), [core/src/mindustry/entities/comp/BuilderComp.java:110-174](), [core/src/mindustry/world/Build.java:71-160]()

### ConstructBlock Lifecycle

When a unit builds, the target tile is replaced with a `ConstructBlock`. Once progress reaches 100%, `constructFinish` is called to place the final `Block` and its associated `Building`.

**Sources:** [core/src/mindustry/world/blocks/ConstructBlock.java:72-121](), [core/src/mindustry/world/blocks/ConstructBlock.java:163-205]()

---

# Page: Tech Tree and Progression

# Tech Tree and Progression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/content/TechTree.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/io/SaveFileReader.java
- core/src/mindustry/io/SaveIO.java
- core/src/mindustry/io/SaveReadState.java
- core/src/mindustry/io/SaveVersion.java
- core/src/mindustry/io/versions/LegacyRegionSaveVersion.java
- core/src/mindustry/io/versions/Save11.java
- core/src/mindustry/io/versions/Save12.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/mod/ContentParser.java
- core/src/mindustry/mod/DataPatcher.java
- core/src/mindustry/net/NetworkIO.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/ResearchDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- tests/src/test/java/PatcherTests.java

</details>



## Purpose and Scope

The Tech Tree and Progression system defines the content unlock hierarchy in Mindustry's campaign mode. It controls what blocks, units, and other content players must research before gaining access to new technology. The system uses a directed acyclic graph of dependencies where each `TechNode` represents an unlockable piece of content with specific requirements.

For information about how sectors integrate with progression, see [4.1 Planet and Sector Management](). For UI presentation of the tech tree, see [4.3 Campaign UI and 3D Rendering]().

## System Overview

The tech tree system consists of three primary layers: content definition (which items can be researched), requirement specification (what conditions must be met), and runtime unlock state tracking.

Title: Tech Tree System Architecture
```mermaid
graph TB
    subgraph "Content Layer"
        UnlockableContent["UnlockableContent<br/>(Block, UnitType, etc.)"]
        ContentLoader["ContentLoader"]
        TechTreeInit["TechTree.load()"]
    end
    
    subgraph "Tech Tree Structure"
        TechTree["TechTree<br/>Root nodes per planet"]
        TechNode["TechNode<br/>Individual unlock nodes"]
        Objectives["Objectives<br/>Research, Produce, etc."]
        ItemStack["ItemStack<br/>Research costs"]
    end
    
    subgraph "Runtime State"
        UnlockedState["content.unlocked()<br/>Unlock flags"]
        SectorInfo["SectorInfo<br/>Sector completion"]
        TeamData["TeamData<br/>Player resources"]
    end
    
    subgraph "UI Presentation"
        ResearchDialog["ResearchDialog"]
        DatabaseDialog["DatabaseDialog"]
        PlanetDialog["PlanetDialog"]
    end
    
    ContentLoader --> UnlockableContent
    TechTreeInit --> TechTree
    TechTree --> TechNode
    TechNode --> Objectives
    TechNode --> ItemStack
    TechNode --> UnlockableContent
    
    UnlockableContent --> UnlockedState
    SectorInfo --> Objectives
    TeamData --> ItemStack
    
    ResearchDialog --> TechTree
    ResearchDialog --> UnlockedState
    DatabaseDialog --> UnlockableContent
    PlanetDialog --> TechNode
```

**Sources:** [core/src/mindustry/content/TechTree.java:13-17](), [core/src/mindustry/ctype/UnlockableContent.java](), [core/src/mindustry/ui/dialogs/ResearchDialog.java:36-50]()

## Core Tech Tree Architecture

### TechTree Class Structure

The `TechTree` class maintains the global tech tree structure with separate root nodes for each planet. Each planet (Serpulo, Erekir) has its own independent technology progression. Roots are initialized using `nodeRoot` [core/src/mindustry/content/TechTree.java:19-29]().

Title: TechNode Relationship Diagram
```mermaid
graph LR
    TechTree["TechTree"]
    
    subgraph "Static State"
        roots["Seq&lt;TechNode&gt; roots<br/>Root nodes per planet"]
        all["Seq&lt;TechNode&gt; all<br/>All registered nodes"]
    end
    
    subgraph "Planet-Specific Trees"
        SerpuloRoot["TechNode (Serpulo)<br/>parent=conveyor"]
        ErekirRoot["TechNode (Erekir)<br/>parent=duct"]
    end
    
    subgraph "Node Fields"
        content["UnlockableContent content"]
        requirements["ItemStack[] requirements"]
        objectives["Seq&lt;Objective&gt; objectives"]
        parent["TechNode parent"]
        children["Seq&lt;TechNode&gt; children"]
    end
    
    TechTree --> roots
    TechTree --> all
    roots --> SerpuloRoot
    roots --> ErekirRoot
    
    SerpuloRoot --> content
    SerpuloRoot --> requirements
    SerpuloRoot --> objectives
    SerpuloRoot --> parent
    SerpuloRoot --> children
```

**Sources:** [core/src/mindustry/content/TechTree.java:13-29](), [core/src/mindustry/content/TechTree.java:78-102]()

### TechNode Dependencies

Each `TechNode` represents a single unlockable item. Nodes form a tree structure where children depend on their parent being unlocked first. Costs are adjusted by `researchCostMultipliers` during construction [core/src/mindustry/content/TechTree.java:118-123]().

| Field | Type | Purpose |
|-------|------|---------|
| `content` | `UnlockableContent` | The block, unit, or item being unlocked [core/src/mindustry/content/TechTree.java:92]() |
| `requirements` | `ItemStack[]` | Resources consumed when researching [core/src/mindustry/content/TechTree.java:94]() |
| `objectives` | `Seq<Objective>` | Gameplay conditions that must be met [core/src/mindustry/content/TechTree.java:98]() |
| `parent` | `TechNode` | Parent node (must be unlocked first) [core/src/mindustry/content/TechTree.java:88]() |
| `children` | `Seq<TechNode>` | Child nodes (unlocked after this) [core/src/mindustry/content/TechTree.java:100]() |
| `planet` | `Planet` | Planet this node belongs to [core/src/mindustry/content/TechTree.java:102]() |
| `finishedRequirements` | `ItemStack[]` | Progress tracking for research [core/src/mindustry/content/TechTree.java:96]() |

**Sources:** [core/src/mindustry/content/TechTree.java:78-139]()

## Research Requirements and Objectives

### Objective Types

Research nodes can require various objectives beyond just resource costs. These are defined in `mindustry.game.Objectives`.

Title: Objective Type Hierarchy
```mermaid
graph TB
    Objective["Objective<br/>(base class)"]
    
    Research["Research<br/>Unlock other content"]
    Produce["Produce<br/>Obtain items"]
    SectorComplete["SectorComplete<br/>Capture a sector"]
    OnSector["OnSector<br/>Land on specific sector"]
    OnPlanet["OnPlanet<br/>Control sector on planet"]
    
    Objective --> Research
    Objective --> Produce
    Objective --> SectorComplete
    Objective --> OnSector
    Objective --> OnPlanet
```

**Sources:** [core/src/mindustry/content/TechTree.java:9-10](), [core/src/mindustry/content/ErekirTechTree.java:54-64]()

### Map Objectives System

In addition to meta-progression, `MapObjectives` handles in-map mission logic. These are registered in a static block [core/src/mindustry/game/MapObjectives.java:51-78]() and include types like `ResearchObjective`, `ProduceObjective`, and `SectorComplete`.

**Sources:** [core/src/mindustry/game/MapObjectives.java:38-65]()

## Planet-Specific Tech Trees

### Serpulo vs Erekir Technology

Mindustry has two separate tech trees. Serpulo is loaded via `SerpuloTechTree.load()` [core/src/mindustry/content/SerpuloTechTree.java:14]() and Erekir via `ErekirTechTree.load()` [core/src/mindustry/content/ErekirTechTree.java:50]().

| Aspect | Serpulo | Erekir |
|--------|---------|--------|
| Root Block | `coreShard` | `coreBastion` |
| Starting Sector | `groundZero` | `onset` |
| Research Multipliers | Standard (1.0x) | Custom (e.g., Oxide 0.5x, Carbide 0.3x) |
| Tech Tree Instance | `Planets.serpulo.techTree` | `Planets.erekir.techTree` |

**Sources:** [core/src/mindustry/content/SerpuloTechTree.java:15](), [core/src/mindustry/content/ErekirTechTree.java:60-65](), [core/src/mindustry/content/SectorPresets.java:22-30](), [core/src/mindustry/content/SectorPresets.java:166-169]()

## UnlockableContent System

All researchable content inherits from `UnlockableContent`. This class provides methods to check unlock status and dependencies.

Title: Content Class Hierarchy
```mermaid
graph TB
    UnlockableContent["UnlockableContent<br/>(abstract base)"]
    
    Block["Block<br/>Buildings"]
    UnitType["UnitType<br/>Units"]
    Item["Item<br/>Resources"]
    Liquid["Liquid<br/>Fluids"]
    SectorPreset["SectorPreset<br/>Campaign Maps"]
    
    UnlockableContent --> Block
    UnlockableContent --> UnitType
    UnlockableContent --> Item
    UnlockableContent --> Liquid
    UnlockableContent --> SectorPreset
```

**Sources:** [core/src/mindustry/type/SectorPreset.java:13](), [core/src/mindustry/content/TechTree.java:19-24]()

## Research Execution Flow

### Player Research Action

When a player researches content in the `ResearchDialog`, the system checks for satisfied requirements. The `ResearchDialog` handles the UI logic, including zooming [core/src/mindustry/ui/dialogs/ResearchDialog.java:159-164]() and panning [core/src/mindustry/ui/dialogs/ResearchDialog.java:193-198]().

Title: Research Process Sequence
```mermaid
sequenceDiagram
    participant UI as ResearchDialog
    participant Node as TechNode
    participant Content as UnlockableContent
    participant Team as TeamData
    participant Events as Event System
    
    UI->>Node: checkNodes(root)
    Node->>Node: Check objectives.all(complete)
    UI->>Team: Check items.has(requirements)
    
    alt Can Research
        UI->>Team: items.remove(requirements)
        UI->>Content: unlock()
        Content->>Events: Fire UnlockEvent
        Events->>UI: rebuildTree()
    end
```

**Sources:** [core/src/mindustry/ui/dialogs/ResearchDialog.java:60-73](), [core/src/mindustry/ui/dialogs/ResearchDialog.java:99-102](), [core/src/mindustry/content/TechTree.java:142-147]()

## Tech Tree Node Definition

### DSL for Tree Construction

Tech trees use a domain-specific language pattern. `TechTree.node()` [core/src/mindustry/content/TechTree.java:31-33]() and `TechTree.nodeRoot()` [core/src/mindustry/content/TechTree.java:19-22]() are used to build the hierarchy.

Example from `ErekirTechTree`:
```java
Planets.erekir.techTree = nodeRoot("erekir", coreBastion, true, () -> {
    node(duct, erekirSector, () -> {
        node(ductRouter, () -> {
            node(ductBridge, () -> {
                node(armoredDuct, () -> {
                    node(surgeConveyor, () -> {
                        node(surgeRouter);
                    });
                });
            });
        });
    });
});
```

**Sources:** [core/src/mindustry/content/ErekirTechTree.java:65-75](), [core/src/mindustry/content/TechTree.java:31-56]()

## Persistence and State Management

### Save Data Structure

Tech tree unlock state and requirements are persisted. `SaveVersion.writeMeta` iterates through `TechTree.all` to save node progress [core/src/mindustry/io/SaveVersion.java:121-123]().

Title: Save/Load Tech State
```mermaid
graph LR
    subgraph "Save File"
        UnlockBits["Unlock bitmask<br/>Per content type"]
        Requirements["req-contentName-item<br/>ItemStack amount"]
    end
    
    subgraph "Runtime State"
        ContentUnlocked["content.unlocked()"]
        TechNodeProgress["TechNode.finishedRequirements"]
    end
    
    UnlockBits --> SaveVersion
    Requirements --> SaveVersion
    SaveVersion --> TechNodeProgress
```

**Sources:** [core/src/mindustry/io/SaveVersion.java:121-150](), [core/src/mindustry/content/TechTree.java:172-174]()

### Data Patching

The `DataPatcher` system allows mods to modify the tech tree and content at runtime. It uses `ContentParser` to parse JSON/HJSON definitions [core/src/mindustry/mod/DataPatcher.java:45-46](). It can add plans to unit factories [tests/src/test/java/PatcherTests.java:51-78]() or modify unit weapons [tests/src/test/java/PatcherTests.java:175-200]().

**Sources:** [core/src/mindustry/mod/DataPatcher.java:86-110](), [core/src/mindustry/mod/ContentParser.java:57-84]()

## Summary

The Tech Tree system organizes Mindustry's content into a navigable progression hierarchy. It is planet-centric, with Serpulo and Erekir maintaining separate trees. Progression is gated by resource costs and specific gameplay objectives, such as capturing sectors or producing items. The `ResearchDialog` provides a zoomable UI for players to interact with this tree, while the `SaveVersion` and `DataPatcher` systems handle persistence and mod-driven modifications respectively.

**Sources:** [core/src/mindustry/content/TechTree.java:13-30](), [core/src/mindustry/content/SerpuloTechTree.java:14-20](), [core/src/mindustry/content/ErekirTechTree.java:50-65](), [core/src/mindustry/ui/dialogs/ResearchDialog.java:36-100](), [core/src/mindustry/io/SaveVersion.java:121-123]()

---

# Page: Campaign and Sector System

# Campaign and Sector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



The Campaign and Sector System implements Mindustry's single-player progression through a multi-planet structure where players capture sectors, unlock technology, and manage resources across interconnected maps. This system provides the strategic meta-layer for campaign gameplay, handling sector selection, simulation, progression, and inter-sector resource management.

**Scope**: This page covers the planet/sector architecture, sector simulation (Universe), objectives, rules, and the launch/transport system. For the technology unlock system itself, see [Tech Tree and Progression](#3.4). For UI implementation details, see [Campaign UI and 3D Rendering](#4.3).

---

## System Architecture

The campaign system is built on a hierarchical structure: `Planet` instances contain `Sector` instances, which are individual playable maps with associated metadata, rules, and persistent state.

**Campaign Structure Overview**

```mermaid
graph TB
    Planet["Planet<br/>class: mindustry.type.Planet"]
    Sector["Sector<br/>class: mindustry.type.Sector"]
    SectorPreset["SectorPreset<br/>class: mindustry.type.SectorPreset"]
    SectorInfo["SectorInfo<br/>class: mindustry.game.SectorInfo"]
    Universe["Universe<br/>class: mindustry.game.Universe"]
    Rules["Rules<br/>class: mindustry.game.Rules"]
    
    Planet -->|"sectors: Seq<Sector>"| Sector
    SectorPreset -->|"sector: Sector"| Sector
    Sector -->|"info: SectorInfo"| SectorInfo
    Sector -->|"preset: SectorPreset"| SectorPreset
    Rules -->|"sector: Sector"| Sector
    Universe -->|"runTurn()"| Sector
    SectorInfo -->|"production/export"| Universe
```

**Sources**: [core/src/mindustry/type/Planet.java:31-53](), [core/src/mindustry/game/Universe.java:1-38]() (inferred from imports in [core/src/mindustry/ui/dialogs/PlanetDialog.java:27-37]())

---

## Planet Structure

Each `Planet` instance represents a celestial body containing multiple sectors. Planets define their grid structure, generation, and visual appearance.

### Planet Class Structure

**Planet Key Fields and Methods**

```mermaid
graph LR
    Planet["Planet"]
    sectors["sectors: Seq<Sector>"]
    grid["grid: PlanetGrid"]
    generator["generator: PlanetGenerator"]
    sectorApproxRadius["sectorApproxRadius: float"]
    startSector["startSector: int"]
    allowLaunchToNumbered["allowLaunchToNumbered: boolean"]
    
    Planet --> sectors
    Planet --> grid
    Planet --> generator
    Planet --> sectorApproxRadius
    Planet --> startSector
    Planet --> allowLaunchToNumbered
```

| Field | Type | Purpose |
|-------|------|---------|
| `sectors` | `Seq<Sector>` | All sectors on this planet (direct mapping to grid tiles) [core/src/mindustry/type/Planet.java:53]() |
| `grid` | `PlanetGrid` | Hexagonal grid for sector placement [core/src/mindustry/type/Planet.java:49]() |
| `generator` | `PlanetGenerator` | Procedural terrain and base generation [core/src/mindustry/type/Planet.java:51]() |
| `sectorApproxRadius` | `float` | Approximate radius of one sector in world units [core/src/mindustry/type/Planet.java:81]() |
| `startSector` | `int` | Index of the first unlocked sector [core/src/mindustry/type/Planet.java:95]() |
| `allowSectorInvasion` | `boolean` | Whether enemy can attack captured sectors [core/src/mindustry/type/Planet.java:119]() |
| `allowLaunchToNumbered` | `boolean` | Whether numbered sectors can be launch destinations [core/src/mindustry/type/Planet.java:137]() |

**Key Methods**:
- `applyRules(Rules)`: Applies planet-specific rules to a sector [core/src/mindustry/type/Planet.java:235-250]() (inferred from [core/src/mindustry/core/Logic.java:81]())
- `clearStats()`: Clears campaign progress for the planet [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:148]()

**Sources**: [core/src/mindustry/type/Planet.java:31-146](), [core/src/mindustry/content/Planets.java:1-166]()

### Predefined Planets

The game defines planets in the `Planets` class, which are statically initialized. Major campaign planets include **Serpulo** and **Erekir**.

**Planet Hierarchy**

```mermaid
graph TB
    Sun["Planets.sun"]
    Serpulo["Planets.serpulo"]
    Erekir["Planets.erekir"]
    
    Sun --> Serpulo
    Sun --> Erekir
    
    Serpulo -.->|"sectors: 781"| SerpuloData["grid: PlanetGrid(3)<br/>allowSectorInvasion: true"]
    Erekir -.->|"sectors: 121"| ErekirData["grid: PlanetGrid(2)<br/>allowSectorInvasion: false"]
```

**Sources**: [core/src/mindustry/content/Planets.java:19-166](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:189-191]()

---

## Sector System

A `Sector` represents a single playable map location on a planet. Each sector stores its position, state, and relationships to neighboring sectors.

### Sector Class Structure

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `int` | Unique sector identifier |
| `planet` | `Planet` | Parent planet reference |
| `preset` | `SectorPreset` | Predefined map configuration (null if procedural) |
| `info` | `SectorInfo` | Persistent state (saved to settings) |
| `save` | `SaveSlot` | Save file for this sector |

**Key Methods**:
- `hasBase()`: Returns true if player has a core here [core/src/mindustry/ui/dialogs/PlanetDialog.java:183]()
- `isBeingPlayed()`: Returns true if the sector is currently the active world [core/src/mindustry/core/Logic.java:135]()

**Sources**: [core/src/mindustry/ui/dialogs/PlanetDialog.java:58-65](), [core/src/mindustry/core/Logic.java:78-86]()

### SectorPreset

Campaign maps are defined as `SectorPreset` instances. Each preset specifies map configuration and unlock requirements.

**Example presets from `SectorPresets.java`**:

| Preset | Planet | Sector ID | Capture Wave | Difficulty |
|--------|--------|-----------|--------------|------------|
| `groundZero` | Serpulo | 15 | 10 | 1 [core/src/mindustry/content/SectorPresets.java:22-30]() |
| `frozenForest` | Serpulo | 86 | 15 | 2 [core/src/mindustry/content/SectorPresets.java:41-44]() |
| `onset` | Erekir | 10 | - | 1 [core/src/mindustry/content/SectorPresets.java:166-169]() |
| `planetaryTerminal`| Serpulo | 93 | - | 10 (Last Sector) [core/src/mindustry/content/SectorPresets.java:156-159]() |

**Sources**: [core/src/mindustry/content/SectorPresets.java:1-237]()

---

## SectorInfo - Persistent State

`SectorInfo` stores the persistent state of a sector including production, resources, and damage calculations.

**SectorInfo State Tracking**

```mermaid
graph TB
    SectorInfo["SectorInfo"]
    
    subgraph "Core State"
        wave["wave: int"]
        damage["damage: float"]
        hasCore["hasCore: boolean"]
    end
    
    subgraph "Production"
        production["production: ItemSeq"]
        export["export: ItemSeq"]
    end
    
    SectorInfo --> wave
    SectorInfo --> damage
    SectorInfo --> hasCore
    SectorInfo --> production
```

**Key Interactions**:
- When loading a sector, `SectorInfo` is written and updated based on planet rules [core/src/mindustry/core/Logic.java:78-86]().
- Sector capture triggers `initialCapture` flags and updates planet stats [core/src/mindustry/core/Logic.java:134-166]().

**Sources**: [core/src/mindustry/core/Logic.java:78-86](), [core/src/mindustry/game/SectorInfo.java:1-85]() (inferred from logic usage).

---

## Universe Simulation System

The `Universe` class manages turn-based simulation of sectors when they are not actively being played.

- **Turn Duration**: Defined as `2 * Time.toMinutes` [core/src/mindustry/Vars.java:127]().
- **Invasions**: Captured sectors have a `baseInvasionChance` of 1% per turn after a 20-minute grace period [core/src/mindustry/Vars.java:129-131]().
- **Damage Simulation**: Handled via `SectorDamage` (see [Planet and Sector Management](#4.1) for details).

**Sources**: [core/src/mindustry/Vars.java:126-131](), [core/src/mindustry/game/Universe.java:1-50]()

---

## Sector Rules and Objectives

Each sector has associated `Rules` that configure gameplay parameters and `MapObjectives` that define win/loss conditions.

### Rules Configuration
When a campaign sector is loaded, specific logic-enforced rules are applied to ensure campaign integrity:
- `coreIncinerates` is set to true [core/src/mindustry/core/Logic.java:72]().
- `allowEditRules` is disabled [core/src/mindustry/core/Logic.java:74]().
- `infiniteResources` is disabled for players but potentially enabled for the `waveTeam` depending on planet settings [core/src/mindustry/core/Logic.java:107-115]().

**Sources**: [core/src/mindustry/game/Rules.java:23-223](), [core/src/mindustry/core/Logic.java:104-121]()

### MapObjectives System
Objectives gate progression and define the "Capture" state.
- **Objective Types**: Include `Research`, `Produce`, `SectorComplete`, `DestroyCore`, etc. [core/src/mindustry/core/Control.java:170-173]().
- **Campaign Completion**: Triggered when a sector marked as `isLastSector` is captured [core/src/mindustry/core/Control.java:180-184]().

**Sources**: [core/src/mindustry/game/Objectives.java:1-100](), [core/src/mindustry/core/Control.java:161-186]()

---

## Launch and Inter-Sector Transport

Players can transfer resources between sectors and launch to new sectors using the planet UI and launch loadout system.

**Launch Workflow**

```mermaid
sequenceDiagram
    participant Player
    participant PlanetDialog
    participant LaunchLoadoutDialog
    participant Control
    
    Player->>PlanetDialog: Select Sector
    PlanetDialog->>LaunchLoadoutDialog: show()
    Player->>LaunchLoadoutDialog: Select Core & Items
    LaunchLoadoutDialog->>Control: playSector()
```

- **Launch Loadout**: Players select a `CoreBlock` and starting resources [core/src/mindustry/ui/dialogs/PlanetDialog.java:53]().
- **Requirements**: Launches require specific item costs and often require the player to have researched the destination or met objectives [core/src/mindustry/content/ErekirTechTree.java:54-106]().

**Sources**: [core/src/mindustry/ui/dialogs/PlanetDialog.java:52-63](), [core/src/mindustry/core/Control.java:198-210](), [core/src/mindustry/world/blocks/storage/CoreBlock.java:197-201]()

---

## Summary of Progression Mechanics

1. **Capture**: Destroy enemy cores or survive waves to capture a sector [core/src/mindustry/core/Logic.java:134-166]().
2. **Research**: Captured sectors unlock new nodes in the `TechTree` [core/src/mindustry/core/Control.java:168-174]().
3. **Export**: Launch Pads (see `LaunchPad.java`) allow moving resources from captured sectors to active ones.
4. **Expansion**: Capturing a sector often unlocks adjacent numbered sectors or new named presets.

For technical implementation of these sub-systems, refer to the child pages:
- [Planet and Sector Management](#4.1)
- [Rules and Objectives](#4.2)
- [Campaign UI and 3D Rendering](#4.3)

**Sources**: All sections above.

---

# Page: Planet and Sector Management

# Planet and Sector Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/maps/serpulo/fallenVessel.msav
- core/assets/maps/serpulo/hidden/111.msav
- core/assets/maps/serpulo/hidden/13.msav
- core/assets/maps/serpulo/hidden/20.msav
- core/assets/maps/serpulo/hidden/245.msav
- core/assets/maps/serpulo/hidden/263.msav
- core/assets/maps/serpulo/hidden/6.msav
- core/assets/maps/serpulo/hidden/67.msav
- core/assets/maps/serpulo/littoralShipyard.msav
- core/assets/maps/serpulo/weatheredChannels.msav
- core/assets/planets/serpulo.json
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/Loadouts.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/editor/SectorGenerateDialog.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/LoadRenderer.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/GenericMesh.java
- core/src/mindustry/graphics/g3d/HexMesh.java
- core/src/mindustry/graphics/g3d/HexMesher.java
- core/src/mindustry/graphics/g3d/HexSkyMesh.java
- core/src/mindustry/graphics/g3d/MatMesh.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/MultiMesh.java
- core/src/mindustry/graphics/g3d/NoiseMesh.java
- core/src/mindustry/graphics/g3d/PlanetGrid.java
- core/src/mindustry/graphics/g3d/PlanetMesh.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/graphics/g3d/ShaderSphereMesh.java
- core/src/mindustry/graphics/g3d/SunMesh.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/maps/SectorSubmissions.java
- core/src/mindustry/maps/generators/BasicGenerator.java
- core/src/mindustry/maps/generators/BlankPlanetGenerator.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/maps/generators/PlanetGenerator.java
- core/src/mindustry/maps/planet/AsteroidGenerator.java
- core/src/mindustry/maps/planet/ErekirPlanetGenerator.java
- core/src/mindustry/maps/planet/SerpuloPlanetGenerator.java
- core/src/mindustry/maps/planet/TantrosPlanetGenerator.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/Fonts.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/ChatFragment.java
- core/src/mindustry/ui/fragments/ConsoleFragment.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



The Planet and Sector System forms the foundation of Mindustry's campaign mode. It provides the structure for progression through a solar system of planets, each containing sectors that players can capture, defend, and develop. This system manages the transition from tactical tower defense gameplay to a global strategy layer involving resource logistics and territory control.

## Core Architecture

The campaign is managed by several interconnected modules that handle the geometry of the planets, the simulation of time, and the tracking of player progress.

### System Overview

```mermaid
graph TD
    subgraph "Code Entity Space"
        P["Planet (Content)"]
        S["Sector (Instance)"]
        PG["PlanetGrid (Geometry)"]
        SI["SectorInfo (Data)"]
        U["Universe (Simulation)"]
        PR["PlanetRenderer (Graphics)"]
    end

    subgraph "Natural Language Space"
        Planet["Celestial Body"]
        Sector["Playable Map Area"]
        Grid["Hexagonal Surface"]
        Info["Production Stats"]
        Turn["Turn-based Simulation"]
        View["3D Map View"]
    end

    P --- Planet
    S --- Sector
    PG --- Grid
    SI --- Info
    U --- Turn
    PR --- View

    P --> S
    P --> PG
    S --> SI
    U --> P
```
Sources: [core/src/mindustry/type/Planet.java:31-31](), [core/src/mindustry/type/Sector.java:16-16](), [core/src/mindustry/game/Universe.java:15-15]()

### The Planet Class
The `Planet` class is a type of `UnlockableContent` that defines the physical and ruleset properties of a world. It contains the logic for orbital mechanics, environmental defaults, and campaign-specific behavior.

Key properties include:
- **Orbital Mechanics**: `orbitRadius`, `orbitTime`, and `rotateTime` define its position in the `Universe` [core/src/mindustry/type/Planet.java:71-77]().
- **Campaign Rules**: Flags like `allowSectorInvasion`, `enemyInfiniteItems`, and `clearSectorOnLose` dictate how the campaign plays out on this specific world [core/src/mindustry/type/Planet.java:119-129]().
- **Geometry**: Uses a `PlanetGrid` to subdivide its spherical surface into individual sectors [core/src/mindustry/type/Planet.java:49-49]().

Sources: [core/src/mindustry/type/Planet.java:31-150]()

### Sectors and SectorInfo
A `Sector` represents a specific tile on a `PlanetGrid`. It acts as the bridge between the global planet view and the local `World` state.

- **SectorInfo**: A data-tracking class that persists production rates, export statistics, and the current "health" of a sector [core/src/mindustry/game/SectorInfo.java:14-14]().
- **State Tracking**: Tracks whether a sector is captured, under attack, or has a functional core [core/src/mindustry/game/SectorInfo.java:23-40]().
- **Production**: Stores `ExportStat` objects for items, which are used to calculate resource transfers during the `Universe` turn simulation [core/src/mindustry/game/SectorInfo.java:15-18]().

Sources: [core/src/mindustry/type/Sector.java:16-50](), [core/src/mindustry/game/SectorInfo.java:14-60]()

## Universe Simulation and Turns

The campaign does not just exist as static maps; it is a simulated system where events occur over time via the `Universe` class.

### Turn Mechanics
The game simulates "turns" at fixed intervals defined by `Vars.turnDuration` (typically 2 minutes) [core/src/mindustry/Vars.java:126-127](). During these turns:
1. **Resource Transfer**: Items are moved between sectors based on launch pad configurations.
2. **Invasion Logic**: Enemy-controlled sectors may attempt to invade adjacent captured sectors based on `baseInvasionChance` [core/src/mindustry/Vars.java:129-129]().
3. **Background Production**: Captured sectors continue to produce resources even when the player is not actively playing them, based on the stats stored in `SectorInfo`.

### Attack and Defense Calculations
When a sector is under attack but not being actively played, the game performs background calculations to determine if the sector is lost or held.
- **Damage Progression**: Sectors under attack accumulate damage over time [core/src/mindustry/game/SectorInfo.java:38-38]().
- **Defense Strength**: Calculated based on the presence of turrets, ammunition, and power infrastructure saved in the sector's `SaveSlot`.

Sources: [core/src/mindustry/game/Universe.java:15-100](), [core/src/mindustry/Vars.java:126-131]()

## Planet Geometry and Grid

Mindustry uses a specialized geodesic grid to map a 2D coordinate system onto a 3D sphere.

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| **PlanetGrid** | Generates the hexagonal/pentagonal tiles for sectors. | `PlanetGrid.java` |
| **Sector Tiles** | Each tile in the grid corresponds to one `Sector` instance. | [core/src/mindustry/type/Planet.java:52-53]() |
| **Mesh Generation** | `mesh` and `cloudMesh` are generated based on the grid for 3D rendering. | [core/src/mindustry/type/Planet.java:41-43]() |

Sources: [core/src/mindustry/graphics/g3d/PlanetGrid.java](), [core/src/mindustry/type/Planet.java:40-53]()

## Technical Implementation: The PlanetDialog

The `PlanetDialog` is the primary interface for campaign management. It handles the 3D projection of the planet and the selection logic for sectors.

```mermaid
sequenceDiagram
    participant U as User
    participant PD as PlanetDialog
    participant PR as PlanetRenderer
    participant S as Sector

    U->>PD: Drag/Rotate Planet
    PD->>PD: Update state.camPos
    PD->>PR: render(state)
    U->>PD: Tap Sector
    PD->>PD: getHoverPlanet(x, y)
    PD->>S: selectSector(selected)
    S-->>PD: showSectorStats()
    PD->>U: Display Launch UI
```
Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:114-138](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:168-177]()

### Key Functions in PlanetDialog
- **Drag Handling**: Rotates the `state.camPos` vector around the planet's axis based on user input [core/src/mindustry/ui/dialogs/PlanetDialog.java:114-138]().
- **Zooming**: Clamps the camera distance between `planet.minZoom` and `planet.maxZoom` [core/src/mindustry/ui/dialogs/PlanetDialog.java:142-148]().
- **Planet Selection**: On initialization or via the UI, the dialog sets `state.planet` (defaulting to Serpulo or Erekir) [core/src/mindustry/ui/dialogs/PlanetDialog.java:84-86]().
- **Launch Mode**: When `launching` is true, the dialog filters selectable sectors to `launchCandidates` [core/src/mindustry/ui/dialogs/PlanetDialog.java:59-62]().

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-180]()

## Integration with Logic and Rules

The campaign state heavily influences the `Rules` of the current game session.

- **Campaign Initialization**: When a sector is loaded, `Logic` sets campaign-specific rules such as `coreIncinerates = true` and `allowEditRules = false` [core/src/mindustry/core/Logic.java:71-75]().
- **Sector Capture Events**: Upon capturing a sector, `Logic` triggers `sectorCaptureReplacements` (e.g., converting enemy floors to neutral ones) and updates planet-wide statistics [core/src/mindustry/core/Logic.java:134-166]().
- **Planet-Specific Difficulty**: Planets like Erekir can apply global modifiers to enemy build speeds and factory delays [core/src/mindustry/core/Logic.java:112-120]().

Sources: [core/src/mindustry/core/Logic.java:70-125](), [core/src/mindustry/core/Logic.java:134-173]()

---

# Page: Rules and Objectives

# Rules and Objectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/game/CampaignRules.java
- core/src/mindustry/game/Difficulty.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/dialogs/CampaignRulesDialog.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



This page documents the game configuration and mission systems in Mindustry. The **Rules** system defines how game mechanics function (wave timing, resource availability, build costs, etc.), while the **Objectives** system defines mission goals and win/loss conditions.

For information about sector management and planet-wide campaign settings, see Planet and Sector Management. For the UI dialogs that display and edit these systems, see Campaign UI.

## Overview

The Rules and Objectives systems work together to configure gameplay:

- **Rules** (`Rules` class) - Configuration defining game mechanics, team settings, and environmental parameters. Does not store game state, only configuration.
- **Objectives** (`MapObjectives` class) - Mission goals that must be completed, with visual markers to guide players.
- **Campaign Rules** (`CampaignRules` class) - Planet-wide difficulty multipliers that affect wave timing, enemy strength, and resource costs.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Rules["Rules<br/>Game Mechanics Config"]
        TeamRules["TeamRules<br/>Per-Team Settings"]
        CampaignRules["CampaignRules<br/>Difficulty Multipliers"]
    end
    
    subgraph "Mission Layer"
        MapObjectives["MapObjectives<br/>Objective Executor"]
        Objectives["MapObjective Types:<br/>Research, Produce, Item,<br/>BuildCount, Timer, etc."]
        Markers["ObjectiveMarker Types:<br/>Point, Shape, Text, Line"]
    end
    
    subgraph "Application Points"
        Planet["Planet.ruleSetter<br/>Apply Rules to Sector"]
        Logic["Logic.update()<br/>Check Objectives"]
        Renderer["Renderer.draw()<br/>Draw Markers"]
        CustomRulesDialog["CustomRulesDialog<br/>Edit Rules"]
    end
    
    Rules --> TeamRules
    Planet --> CampaignRules
    Planet --> Rules
    
    MapObjectives --> Objectives
    Objectives --> Markers
    
    Rules --> Logic
    MapObjectives --> Logic
    Objectives --> Renderer
    Markers --> Renderer
    
    Rules --> CustomRulesDialog
```
**Sources:** [core/src/mindustry/game/Rules.java:23-222](), [core/src/mindustry/game/MapObjectives.java:33-130](), [core/src/mindustry/type/Planet.java:168-172]()

## Rules System

### Rules Class Structure

The `Rules` class [core/src/mindustry/game/Rules.java:23-295]() defines all game configuration. Key characteristics:

- **Stateless** - Stores configuration only, not runtime state.
- **Serializable** - Can be copied or saved via `JsonIO`.
- **Team-aware** - Includes `TeamRules` for per-team settings.
- **Environment-aware** - Defines fog, lighting, weather, and attributes.

#### Major Rule Categories

| Category | Key Fields | Purpose |
|----------|-----------|---------|
| **Waves** | `waves`, `waveTimer`, `waveSpacing`, `winWave` | Control enemy wave spawning [core/src/mindustry/game/Rules.java:30-35]() |
| **Resources** | `infiniteResources`, `unitCostMultiplier`, `buildCostMultiplier` | Resource availability and costs [core/src/mindustry/game/Rules.java:27-115]() |
| **Building** | `buildSpeedMultiplier`, `ghostBlocks`, `enemyCoreBuildRadius` | Construction mechanics [core/src/mindustry/game/Rules.java:95-123]() |
| **Units** | `unitCap`, `unitHealthMultiplier`, `unitDamageMultiplier` | Unit limits and stats [core/src/mindustry/game/Rules.java:85-87]() |
| **Environment** | `env`, `lighting`, `weather`, `fog` | Visual and mechanical environment [core/src/mindustry/game/Rules.java:143-157]() |
| **Game Mode** | `pvp`, `attackMode`, `editor`, `canGameOver` | Core gameplay mode [core/src/mindustry/game/Rules.java:41-55]() |
| **Restrictions** | `bannedBlocks`, `bannedUnits`, `allowEditRules` | Content availability [core/src/mindustry/game/Rules.java:25-212]() |

**Sources:** [core/src/mindustry/game/Rules.java:23-295]()

### Rule Application Flow

```mermaid
graph LR
    subgraph "Sources"
        MapMeta["Map Metadata<br/>map.meta"]
        PlanetRules["Planet.ruleSetter<br/>Planet-specific Rules"]
        CustomDialog["CustomRulesDialog<br/>User Edits"]
        CampaignDefaults["Planet.campaignRules"]
    end
    
    subgraph "Rules Construction"
        BaseRules["Base Rules<br/>Constructed"]
        ApplyPlanet["Apply Planet Rules"]
        ApplyCampaign["Apply Campaign Multipliers"]
        FinalRules["state.rules<br/>Active Rules"]
    end
    
    subgraph "Runtime Usage"
        LogicUpdate["Logic.update()<br/>Check wave timing"]
        GameState["GameState<br/>Apply multipliers"]
        NetServer["NetServer<br/>Validate actions"]
    end
    
    MapMeta --> BaseRules
    PlanetRules --> ApplyPlanet
    CampaignDefaults --> ApplyCampaign
    CustomDialog --> BaseRules
    
    BaseRules --> ApplyPlanet
    ApplyPlanet --> ApplyCampaign
    ApplyCampaign --> FinalRules
    
    FinalRules --> LogicUpdate
    FinalRules --> GameState
    FinalRules --> NetServer
```
**Sources:** [core/src/mindustry/core/Logic.java:102-125](), [core/src/mindustry/type/Planet.java:227-240](), [core/src/mindustry/core/Control.java:372-551]()

### Team-Specific Rules

The `TeamRule` class [core/src/mindustry/game/Rules.java:297-363]() provides per-team configuration:

```mermaid
graph TB
    TeamRules["Rules.teams<br/>TeamRules Map"]
    
    TeamRules --> BuildAI["buildAi: boolean<br/>buildAiTier: float<br/>BaseBuilderAI"]
    TeamRules --> RtsAI["rtsAi: boolean<br/>rtsMinSquad/rtsMaxSquad<br/>RtsAI"]
    TeamRules --> Resources["infiniteResources: boolean<br/>fillItems: boolean"]
    TeamRules --> Multipliers["unitHealthMultiplier<br/>unitDamageMultiplier<br/>buildSpeedMultiplier"]
```
The `Logic` class applies campaign-specific team rules, such as enabling infinite resources for enemy teams on specific planets [core/src/mindustry/core/Logic.java:112-117]().

**Sources:** [core/src/mindustry/game/Rules.java:297-363](), [core/src/mindustry/core/Logic.java:104-122]()

### Campaign Rules and Difficulty

`CampaignRules` define planet-wide difficulty settings that scale based on the selected `Difficulty` enum [core/src/mindustry/game/Difficulty.java:3-10]().

- **Wave Spacing**: Multiplied by `difficulty.waveTimeMultiplier` [core/src/mindustry/game/Difficulty.java:20-22]().
- **Enemy Strength**: Multipliers for unit health and damage are applied based on difficulty levels.
- **Invasions**: `allowSectorInvasion` determines if captured sectors can be attacked [core/src/mindustry/type/Planet.java:119]().

Campaign rules are applied during sector initialization in `Logic` [core/src/mindustry/core/Logic.java:104-122]().

**Sources:** [core/src/mindustry/type/Planet.java:168-240](), [core/src/mindustry/game/Difficulty.java:3-25]()

## Objectives System

### MapObjectives Executor

The `MapObjectives` class [core/src/mindustry/game/MapObjectives.java:33-130]() manages objective execution. It is updated every tick in `Logic.update()` [core/src/mindustry/core/Logic.java:511-513]().

```mermaid
graph TB
    MapObjectives["MapObjectives<br/>Executor Container"]
    
    MapObjectives --> AllSeq["all: Seq&lt;MapObjective&gt;<br/>All objectives"]
    MapObjectives --> Update["update()<br/>Called each tick"]
    
    Update --> CheckRoot["Check root objectives"]
    CheckRoot --> Complete["complete() if satisfied"]
    
    Complete --> FireEvent["Fire ObjectiveCompleteEvent"]
    Complete --> SetFlags["Set objectiveFlags"]
```
**Sources:** [core/src/mindustry/game/MapObjectives.java:33-130](), [core/src/mindustry/core/Logic.java:511-513]()

### Objective Types

The system supports over 13 objective types [core/src/mindustry/game/MapObjectives.java:46-60]():

| Type | Description | Implementation |
|------|-------------|----------------|
| `ResearchObjective` | Research a specific piece of content | [core/src/mindustry/game/MapObjectives.java:445-470]() |
| `ItemObjective` | Collect a certain amount of an item | [core/src/mindustry/game/MapObjectives.java:500-540]() |
| `ProduceObjective` | Produce items at a specific rate | [core/src/mindustry/game/MapObjectives.java:550-590]() |
| `BuildCountObjective` | Build a specific number of blocks | [core/src/mindustry/game/MapObjectives.java:600-640]() |
| `DestroyCoreObjective` | Destroy a specific team's core | [core/src/mindustry/game/MapObjectives.java:750-775]() |
| `TimerObjective` | Survive for a set duration | [core/src/mindustry/game/MapObjectives.java:780-810]() |
| `FlagObjective` | Triggered by logic via flags | [core/src/mindustry/game/MapObjectives.java:820-845]() |

### Objective Markers

Markers provide visual feedback for objectives, rendered in `Renderer` [core/src/mindustry/core/Renderer.java:385-398]().

```mermaid
graph LR
    subgraph "Marker Types"
        Point["PointMarker<br/>Single position"]
        Shape["ShapeMarker<br/>Rectangle/Circle"]
        Text["TextMarker<br/>Floating text"]
        Line["LineMarker<br/>Path between points"]
    end
    
    subgraph "Marker Properties"
        World["world: boolean<br/>World vs UI space"]
        Radius["radius: float<br/>Size"]
        TextProp["text: String<br/>Display text"]
    end
    
    Point --> World
    Shape --> World
    Text --> World
```
**Sources:** [core/src/mindustry/game/MapObjectives.java:870-1400](), [core/src/mindustry/core/Renderer.java:385-398]()

## Integration Points

### Sector Initialization
When a sector is loaded, the `Logic` module applies campaign rules [core/src/mindustry/core/Logic.java:104-122](). This includes setting `coreIncinerates` to true, disabling rule editing, and applying planet-specific enemy build speed multipliers [core/src/mindustry/core/Logic.java:106-116]().

### Tech Tree Progression
Objectives gate progression in the tech tree. `TechNode.objectives` contains a list of requirements (like `SectorComplete`) that must be met before a node can be researched [core/src/mindustry/core/Control.java:168-174]().

**Sources:** [core/src/mindustry/core/Logic.java:104-122](), [core/src/mindustry/core/Control.java:161-175]()

---

# Page: Campaign UI and 3D Rendering

# Campaign UI and 3D Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/Loadouts.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/editor/SectorGenerateDialog.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/LoadRenderer.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/GenericMesh.java
- core/src/mindustry/graphics/g3d/HexMesh.java
- core/src/mindustry/graphics/g3d/HexMesher.java
- core/src/mindustry/graphics/g3d/HexSkyMesh.java
- core/src/mindustry/graphics/g3d/MatMesh.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/MultiMesh.java
- core/src/mindustry/graphics/g3d/NoiseMesh.java
- core/src/mindustry/graphics/g3d/PlanetGrid.java
- core/src/mindustry/graphics/g3d/PlanetMesh.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/graphics/g3d/ShaderSphereMesh.java
- core/src/mindustry/graphics/g3d/SunMesh.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/maps/generators/BasicGenerator.java
- core/src/mindustry/maps/generators/BlankPlanetGenerator.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/maps/generators/PlanetGenerator.java
- core/src/mindustry/maps/planet/AsteroidGenerator.java
- core/src/mindustry/maps/planet/ErekirPlanetGenerator.java
- core/src/mindustry/maps/planet/SerpuloPlanetGenerator.java
- core/src/mindustry/maps/planet/TantrosPlanetGenerator.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/Fonts.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/ChatFragment.java
- core/src/mindustry/ui/fragments/ConsoleFragment.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



This page documents the user interface systems that allow players to navigate the campaign, select sectors on planets, manage research, and configure difficulty settings. It also covers the 3D rendering pipeline used for planetary bodies.

For information about the underlying planet and sector data structures, see [Planet and Sector Management](#4.1). For campaign rules and objectives, see [Rules and Objectives](#4.2).

## Overview

The campaign UI consists of several interconnected dialogs that provide different views into the campaign state:

| Dialog Class | Purpose | Primary File |
|--------------|---------|--------------|
| `PlanetDialog` | Interactive 3D planet map and sector selection | [core/src/mindustry/ui/dialogs/PlanetDialog.java:47]() |
| `ResearchDialog` | Technology tree navigation | Referenced in [core/src/mindustry/ui/dialogs/PlanetDialog.java:316]() |
| `CampaignRulesDialog` | Difficulty and modifier configuration | [core/src/mindustry/ui/dialogs/PlanetDialog.java:75]() |
| `LaunchLoadoutDialog` | Resource loadout selection | [core/src/mindustry/ui/dialogs/PlanetDialog.java:53]() |
| `SectorSelectDialog` | List-based sector navigation | [core/src/mindustry/ui/dialogs/PlanetDialog.java:75]() |

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-76]()

## PlanetDialog Architecture

`PlanetDialog` is the central UI component for campaign interaction. It renders a 3D interactive planet view and manages sector selection across multiple operational modes.

### Dialog Modes

```mermaid
stateDiagram-v2
    [*] --> look: show()
    look --> select: showSelect()
    look --> planetLaunch: showPlanetLaunch()
    select --> look: hide()
    planetLaunch --> look: hide()
    
    look: Mode.look<br/>Normal exploration
    select: Mode.select<br/>Choose launch destination
    planetLaunch: Mode.planetLaunch<br/>Interplanetary travel
```

**Mode: look (Normal Exploration)**

The default mode when opening the planet dialog. Players can:
- View all unlocked planets in the solar system.
- Select sectors to play or inspect [core/src/mindustry/ui/dialogs/PlanetDialog.java:613-627]().
- Access research tree and difficulty settings [core/src/mindustry/ui/dialogs/PlanetDialog.java:316]().

**Mode: select (Launch Destination)**

Activated when selecting a launch destination from within a sector. Restricts selectable sectors to those on the same planet with existing bases [core/src/mindustry/ui/dialogs/PlanetDialog.java:376-393]().

**Mode: planetLaunch (Interplanetary Travel)**

Handles launches from interplanetary accelerators. Displays available destination planets and their landing sectors [core/src/mindustry/ui/dialogs/PlanetDialog.java:334-374]().

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:45-46](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:334-393]()

### State Management

```mermaid
graph TB
    PlanetDialog["PlanetDialog"]
    State["PlanetParams state"]
    PlanetRenderer["PlanetRenderer planets"]
    
    Selected["Sector selected"]
    Hovered["Sector hovered"]
    LaunchSector["Sector launchSector"]
    
    PlanetDialog --> State
    PlanetDialog --> Selected
    PlanetDialog --> Hovered
    PlanetDialog --> LaunchSector
    
    State --> PlanetRenderer
    State --> Planet["Planet planet"]
    State --> CamPos["Vec3 camPos"]
    State --> Zoom["float zoom"]
    State --> UIAlpha["float uiAlpha"]
    
    Selected --> UpdateSelected["updateSelected()"]
```

**PlanetParams state**

Container for rendering parameters passed to `PlanetRenderer`:
- `planet`: Currently viewed planet [core/src/mindustry/ui/dialogs/PlanetDialog.java:84]().
- `camPos`: 3D camera position vector [core/src/mindustry/ui/dialogs/PlanetDialog.java:122]().
- `zoom`: Zoom level (clamped by planet's `minZoom`/`maxZoom`) [core/src/mindustry/ui/dialogs/PlanetDialog.java:144]().

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:56-61](), [core/src/mindustry/graphics/g3d/PlanetRenderer.java:46-67]()

## 3D Planet Rendering Pipeline

The planet rendering system uses a 3D graphics pipeline with camera, shaders, and mesh geometry.

### Rendering Architecture

```mermaid
graph TB
    PlanetDialog["PlanetDialog.draw()"]
    
    PlanetRenderer["PlanetRenderer.render(PlanetParams)"]
    
    Setup["Setup 3D State<br/>Gl.depthTest<br/>Gl.cullFace"]
    
    Camera["Camera3D.resize()<br/>Update projection"]
    
    PlanetMesh["Planet.mesh.render()"]
    CloudMesh["Planet.cloudMesh"]
    Atmosphere["atmosphere Mesh"]
    
    UICallbacks["PlanetInterfaceRenderer<br/>callbacks"]
    
    RenderSectors["renderSectors()"]
    RenderProjections["renderProjections()"]
    
    PlanetDialog --> PlanetRenderer
    PlanetRenderer --> Setup
    Setup --> Camera
    Camera --> PlanetMesh
    PlanetMesh --> CloudMesh
    CloudMesh --> Atmosphere
    Atmosphere --> UICallbacks
    
    UICallbacks --> RenderSectors
    UICallbacks --> RenderProjections
```

Sources: [core/src/mindustry/graphics/g3d/PlanetRenderer.java:46-117](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:698-701]()

### Camera and Projection

The `PlanetRenderer` manages a `Camera3D` to handle perspective projection [core/src/mindustry/graphics/g3d/PlanetRenderer.java:41-43](). Camera distance is calculated from planet radius and zoom [core/src/mindustry/graphics/g3d/PlanetRenderer.java:64]().

### Planet Mesh Generation

Planets use specialized mesh types generated at load time:

| Mesh Class | Purpose | Example Usage |
|------------|---------|---------------|
| `HexMesh` | Hexagonal tiled planet surface | Serpulo, Erekir [core/src/mindustry/content/Planets.java:123]() |
| `SunMesh` | Animated sun with color layers | Sun [core/src/mindustry/content/Planets.java:62]() |
| `HexSkyMesh` | Procedural cloud layers | Serpulo Clouds [core/src/mindustry/content/Planets.java:127]() |

Implementation: [core/src/mindustry/graphics/g3d/MeshBuilder.java:27-100](), [core/src/mindustry/graphics/g3d/HexSkyMesh.java:1-80]()

### Planet Shaders

**planet.vert** transforms vertex positions and passes lighting data [core/assets/shaders/planet.vert:1-18]().
**planet.frag** applies Lambertian lighting and emissive effects to create day/night cycles [core/src/mindustry/graphics/Shaders.java:30]().

### Atmosphere Rendering

The atmosphere is rendered as a scaled sphere with additive blending [core/src/mindustry/graphics/g3d/PlanetRenderer.java:95-110]().
- **Mesh**: Built once at initialization [core/src/mindustry/graphics/g3d/PlanetRenderer.java:34]().
- **Color**: Defined by `planet.atmosphereColor` [core/src/mindustry/type/Planet.java:109]().

## UI Rendering Integration

`PlanetDialog` implements `PlanetInterfaceRenderer` to draw UI elements over the 3D planet [core/src/mindustry/ui/dialogs/PlanetDialog.java:47]().

### Sector Coloring

**renderSectors()** draws colored fills on sector tiles [core/src/mindustry/ui/dialogs/PlanetDialog.java:445-488]().
- **Player base**: `Team.sharded.color`.
- **Enemy base**: `Team.crux.color`.
- **Locked preset**: Gray.

### Icon Projection

**renderProjections()** projects 2D icons onto the 3D surface using billboard sprites [core/src/mindustry/ui/dialogs/PlanetDialog.java:531-587]().
- **Warning**: Shown if `sector.isAttacked()` [core/src/mindustry/ui/dialogs/PlanetDialog.java:541]().
- **Lock**: Shown for locked presets [core/src/mindustry/ui/dialogs/PlanetDialog.java:543]().

### Arc Line Drawing

**renderOverProjections()** draws curved lines for launch paths and resource flow [core/src/mindustry/ui/dialogs/PlanetDialog.java:491-528]().
- **White Arcs**: Launch trajectories.
- **Gray/Accent Arcs**: Import/Export routes.

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:491-587](), [core/src/mindustry/graphics/g3d/PlanetRenderer.java:132-189]()

## Sector Selection UI

The sector list provides a searchable interface for navigating owned sectors [core/src/mindustry/ui/dialogs/PlanetDialog.java:754-849]().

```mermaid
graph TB
    ExpandTable["expandTable"]
    ToggleButton["Sector List Button"]
    Collapser["Collapser"]
    SectorList["Scrollable Sector List"]
    
    ExpandTable --> ToggleButton
    ExpandTable --> Collapser
    Collapser --> SectorList
    SectorList --> |"for each base"| SectorButton["Sector Button"]
```

Attacked sectors are sorted to the top and highlighted with a pulsing red warning icon [core/src/mindustry/ui/dialogs/PlanetDialog.java:817-821]().

## Sector Information Display

When a sector is selected, `updateSelected()` populates the `sectorTop` table with contextual information [core/src/mindustry/ui/dialogs/PlanetDialog.java:978-1160]().

- **Resource List**: Icons for discovered resources [core/src/mindustry/ui/dialogs/PlanetDialog.java:1044]().
- **Wave Info**: Current wave or attack status [core/src/mindustry/ui/dialogs/PlanetDialog.java:1198-1225]().
- **Action Buttons**: Launch, Resume, or Configure Loadout [core/src/mindustry/ui/dialogs/PlanetDialog.java:1073-1110]().

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:978-1225]()

## Campaign Rules and Data Management

The `SettingsMenuDialog` provides tools for managing campaign progress:
- **Clear Planet Research**: Resets the tech tree for a specific planet [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:127-142]().
- **Clear Campaign Saves**: Deletes all sector saves for a planet [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:146-168]().

Implementation: [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:94-203]()

## Launch Loadout Configuration

For planets allowing loadouts (`allowLaunchLoadout`), the `LaunchLoadoutDialog` manages resource selection [core/src/mindustry/ui/dialogs/PlanetDialog.java:53]().
- **Core Selection**: Choose the core block type to land with [core/src/mindustry/world/blocks/storage/CoreBlock.java:180]().
- **Item Loadout**: Persisted in `Universe` [core/src/mindustry/game/Universe.java:100-142]().

Sources: [core/src/mindustry/ui/dialogs/PlanetDialog.java:53](), [core/src/mindustry/type/Sector.java:92-98]()

---

# Page: Input and Control

# Input and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the input handling system that translates player actions into game commands across desktop and mobile platforms. It covers the abstraction layer that unifies different input methods, building placement mechanics, unit command systems, and how raw input events become concrete game actions.

For information about specific building mechanics and block configuration, see [Building and Schematic System](#5.2). For details on the UI fragments that display input state, see [User Interface](#11).

---

## Input System Architecture

The input system uses a platform abstraction pattern where `InputHandler` provides the common interface and data structures, while `DesktopInput` and `MobileInput` implement platform-specific behavior.

**High-Level Input Flow**

```mermaid
graph TB
    subgraph "Platform Input Sources"
        KeyMouse["Keyboard & Mouse<br/>(Desktop)"]
        Touch["Touch & Gestures<br/>(Mobile)"]
    end
    
    subgraph "Input Handler Layer"
        InputHandler["InputHandler<br/>(Abstract Base)"]
        DesktopInput["DesktopInput<br/>extends InputHandler"]
        MobileInput["MobileInput<br/>extends InputHandler"]
    end
    
    subgraph "Input State Management"
        BuildPlans["BuildPlan Queues<br/>linePlans, selectPlans"]
        Selection["Unit Selection<br/>selectedUnits[]"]
        CommandMode["Command Mode State<br/>commandMode, commandRect"]
        BlockState["Block Placement<br/>block, rotation"]
    end
    
    subgraph "UI Fragments"
        BlockInv["BlockInventoryFragment<br/>Item I/O"]
        BlockConfig["BlockConfigFragment<br/>Building Config"]
        PlanConfig["PlanConfigFragment<br/>Plan Editing"]
    end
    
    subgraph "Game Actions"
        BuildActions["Building Placement<br/>Call.beginPlace()"]
        UnitCommands["Unit Commands<br/>Call.commandUnits()"]
        BlockConfig2["Block Configuration<br/>Call.tileConfig()"]
    end
    
    KeyMouse --> DesktopInput
    Touch --> MobileInput
    DesktopInput --> InputHandler
    MobileInput --> InputHandler
    
    InputHandler --> BuildPlans
    InputHandler --> Selection
    InputHandler --> CommandMode
    InputHandler --> BlockState
    
    InputHandler --> BlockInv
    InputHandler --> BlockConfig
    InputHandler --> PlanConfig
    
    BuildPlans --> BuildActions
    Selection --> UnitCommands
    BlockState --> BlockConfig2
```

Sources: [core/src/mindustry/input/InputHandler.java:51-156](), [core/src/mindustry/input/DesktopInput.java:30-77](), [core/src/mindustry/input/MobileInput.java:32-86]()

---

## InputHandler Base Class

`InputHandler` serves as the abstract foundation for all input processing. It maintains shared state and provides common functionality for both desktop and mobile platforms.

### Core Responsibilities

| Responsibility | Data Structure | Purpose |
|----------------|----------------|---------|
| Build Planning | `linePlans`, `selectPlans`, `lastPlans` | Queue and manage building placement plans [core/src/mindustry/input/InputHandler.java:103-105]() |
| Unit Control | `selectedUnits`, `controlGroups[]` | Track selected units and control group assignments [core/src/mindustry/input/InputHandler.java:110-117]() |
| Command Mode | `commandMode`, `commandRect`, `commandBuildings` | RTS-style unit commanding state [core/src/mindustry/input/InputHandler.java:112-115]() |
| Block State | `block`, `rotation`, `isBuilding` | Current block placement configuration [core/src/mindustry/input/InputHandler.java:88-94]() |
| UI Integration | `inv`, `config`, `planConfig` | Fragment instances for input-related UI [core/src/mindustry/input/InputHandler.java:123-125]() |

**InputHandler Class Structure**

```mermaid
classDiagram
    class InputHandler {
        <<abstract>>
        +Block block
        +int rotation
        +boolean isBuilding
        +Seq~BuildPlan~ linePlans
        +Seq~BuildPlan~ selectPlans
        +Queue~BuildPlan~ lastPlans
        +Seq~Unit~ selectedUnits
        +IntSeq[] controlGroups
        +boolean commandMode
        +BlockInventoryFragment inv
        +BlockConfigFragment config
        +PlanConfigFragment planConfig
        +update()
        +drawTop()
        +drawBottom()
        #isPlacing() boolean
        #validPlace(x,y,block,rotation) boolean
    }
    
    class DesktopInput {
        +int selectX, selectY
        +PlaceMode mode
        +boolean panning
        +Cursor cursorType
        +float panScale, panSpeed
        +keyDown(key) boolean
        +touchDown(x,y,button) boolean
        +mouseMoved(x,y) boolean
    }
    
    class MobileInput {
        +Vec2 movement, targetPos
        +boolean selecting
        +boolean lineMode, schematicMode
        +float edgePan
        +Teamc target
        +pan(x,y,deltaX,deltaY)
        +tap(x,y,count) boolean
        +fling(velocityX,velocityY) boolean
    }
    
    InputHandler <|-- DesktopInput
    InputHandler <|-- MobileInput
```

Sources: [core/src/mindustry/input/InputHandler.java:51-131](), [core/src/mindustry/input/DesktopInput.java:30-64](), [core/src/mindustry/input/MobileInput.java:32-86]()

### Input Lock System

The `inputLocks` sequence contains predicates that can disable input processing. When any function returns true, input is locked.

```mermaid
graph LR
    Input["Player Input"] --> CheckLocks{"Check inputLocks[]"}
    CheckLocks -->|"Any true"| Blocked["Input Blocked"]
    CheckLocks -->|"All false"| Process["Process Input"]
    
    Cutscene["renderer.isCutscene()"] --> CheckLocks
    Logic["logicCutscene"] --> CheckLocks
```

Sources: [core/src/mindustry/input/InputHandler.java:86]()

---

## Desktop Input Implementation

`DesktopInput` provides keyboard and mouse-based controls optimized for precision and speed. It supports advanced features like line placement, schematic manipulation, and camera panning.

### Key Features

**Placement Modes**

```mermaid
stateDiagram-v2
    [*] --> none
    none --> placing: Select Block
    none --> breaking: Hold Break Key
    
    placing --> none: Cancel
    placing --> placing: Place Block
    breaking --> none: Release Key
    
    none --> selecting: Drag Select
    selecting --> none: Release
```

| Mode | Trigger | Behavior |
|------|---------|----------|
| `none` | Default state | Hover over existing plans [core/src/mindustry/input/DesktopInput.java:168]() |
| `placing` | Block selected | Draw placement indicators, validate positions [core/src/mindustry/input/DesktopInput.java:156]() |
| `breaking` | Hold `Binding.deconstructBlock` | Show break selection area [core/src/mindustry/input/DesktopInput.java:134]() |

Sources: [core/src/mindustry/input/DesktopInput.java:30-77](), [core/src/mindustry/input/PlaceMode.java]()

### Mouse and Keyboard Mapping

**Core Input Bindings**

```mermaid
graph LR
    subgraph "Mouse Actions"
        LeftClick["Left Click"] --> Place["Place Block/<br/>Select Unit"]
        RightClick["Right Click"] --> Break["Break Block"]
        MiddleClick["Middle Click"] --> Copy["Copy Config"]
        Scroll["Scroll Wheel"] --> Zoom["Zoom Camera"]
    end
    
    subgraph "Keyboard Shortcuts"
        Shift["Shift + Drag"] --> Line["Line Placement"]
        Ctrl["Ctrl + Click"] --> Rotate["Rotate Block"]
        KeyG["G"] --> CommandToggle["Toggle Command Mode"]
        Key1to0["1-0"] --> ControlGroup["Select Control Group"]
    end
    
    subgraph "Camera Control"
        WASD["WASD"] --> Pan["Pan Camera"]
        KeyT["T"] --> PanMode["Toggle Pan Mode"]
        KeyC["C"] --> DetachCam["Detach Camera"]
    end
```

Sources: [core/src/mindustry/input/DesktopInput.java:80-121](), [core/src/mindustry/input/Binding.java]()

### Line Placement System

Desktop input supports efficient multi-block placement by dragging lines. The system calculates intermediate positions and validates each placement.

**Line Placement Process**

```mermaid
sequenceDiagram
    participant Player
    participant DesktopInput
    participant PlaceLine
    participant BuildPlan
    
    Player->>DesktopInput: Hold Shift + Drag
    DesktopInput->>DesktopInput: Set selectX, selectY
    DesktopInput->>PlaceLine: calculateLine(start, end)
    PlaceLine->>PlaceLine: Bresenham algorithm
    loop For each position
        PlaceLine->>BuildPlan: Create plan at position
        BuildPlan->>DesktopInput: Add to linePlans
    end
    Player->>DesktopInput: Release Mouse
    DesktopInput->>DesktopInput: Commit linePlans to unit queue
```

Sources: [core/src/mindustry/input/DesktopInput.java:134-148](), [core/src/mindustry/input/PlaceLine.java]()

### Pan and Zoom Controls

| Control | Default Binding | Behavior |
|---------|----------------|----------|
| Pan Camera | Middle Mouse Drag / WASD | Move camera view [core/src/mindustry/input/DesktopInput.java:45-47]() |
| Pan Speed | `panSpeed = 4.5f` | Normal pan velocity [core/src/mindustry/input/DesktopInput.java:47]() |
| Boost Speed | `panBoostSpeed = 15f` | Hold shift for faster pan [core/src/mindustry/input/DesktopInput.java:47]() |
| Pan Scale | `panScale = 0.005f` | Mouse drag sensitivity [core/src/mindustry/input/DesktopInput.java:47]() |
| Detach Camera | `detachCamera` toggle | Follow player or free camera |

Sources: [core/src/mindustry/input/DesktopInput.java:45-47]()

---

## Mobile Input Implementation

`MobileInput` adapts the control scheme for touchscreens, using gestures and context-sensitive tap behaviors. It includes edge panning and simplified placement controls.

### Touch Gesture System

**Gesture Recognition Pipeline**

```mermaid
graph TB
    Touch["Touch Event"] --> Detector["GestureDetector"]
    
    Detector --> Tap["tap(x,y,count)"]
    Detector --> Pan["pan(x,y,deltaX,deltaY)"]
    Detector --> Fling["fling(velocityX,velocityY)"]
    Detector --> Zoom["zoom(initialDist,dist)"]
    Detector --> Pinch["pinch(...)"]
    
    Tap --> CheckContext{"Context?"}
    CheckContext -->|"Unit"| SelectUnit["Select/Command Unit"]
    CheckContext -->|"Building"| ConfigBuilding["Open Config"]
    CheckContext -->|"Empty"| PlaceBlock["Place Block"]
    
    Pan --> EdgeCheck{"Near Edge?"}
    EdgeCheck -->|"Yes"| EdgePan["Pan Camera"]
    EdgeCheck -->|"No"| UnitMove["Move Unit Target"]
    
    Fling --> UnitFling["Unit Movement Command"]
    Zoom --> CameraZoom["Adjust Camera Zoom"]
```

Sources: [core/src/mindustry/input/MobileInput.java:32-86](), [core/src/mindustry/input/InputHandler.java:99]()

### Context-Sensitive Tap Behavior

Mobile input uses a single tap for multiple actions depending on what is touched.

```mermaid
graph TD
    Tap["Player Taps Screen"] --> Check["checkTargets(x,y)"]
    
    Check --> FindUnit{"Find Unit<br/>at position?"}
    FindUnit -->|"Yes"| IsEnemy{"Enemy Unit?"}
    IsEnemy -->|"Yes"| SetTarget["Set as attack target"]
    IsEnemy -->|"No"| SelectUnit2["Select friendly unit"]
    
    FindUnit -->|"No"| FindBuilding{"Find Building<br/>at position?"}
    FindBuilding -->|"Yes"| IsEnemyBuilding{"Enemy Building?"}
    IsEnemyBuilding -->|"Yes"| AttackBuilding["Set as attack target"]
    IsEnemyBuilding -->|"No"| ConfigOrMove{"Double Tap?"}
    ConfigOrMove -->|"Yes"| OpenConfig["Open configuration"]
    ConfigOrMove -->|"No"| MoveToBuilding["Move to building"]
    
    FindBuilding -->|"No"| EmptyTile["Empty tile: Place block or move"]
```

Sources: [core/src/mindustry/input/MobileInput.java:90-107]()

---

## Build Planning System

Both input implementations share a common build planning system that queues block placements and removals.

### BuildPlan Data Structure

`BuildPlan` represents a queued construction or deconstruction task.

| Field | Type | Purpose |
|-------|------|---------|
| `x`, `y` | `int` | Tile coordinates [core/src/mindustry/input/Placement.java]() |
| `rotation` | `short` | Block rotation (0-3) [core/src/mindustry/input/Placement.java]() |
| `block` | `Block` | Block type to place [core/src/mindustry/input/Placement.java]() |
| `breaking` | `boolean` | True if this is a removal plan [core/src/mindustry/input/Placement.java]() |
| `config` | `Object` | Configuration data for block [core/src/mindustry/input/Placement.java]() |

```mermaid
classDiagram
    class BuildPlan {
        +int x, y
        +short rotation
        +Block block
        +boolean breaking
        +Object config
        +Block originalBlock
        +set(x,y,rotation,block)
    }
    
    class InputHandler {
        +Seq~BuildPlan~ linePlans
        +Seq~BuildPlan~ selectPlans
        +Queue~BuildPlan~ lastPlans
    }
    
    class Unit {
        +Queue~BuildPlan~ plans
    }
    
    InputHandler --> BuildPlan: manages
    Unit --> BuildPlan: executes
```

Sources: [core/src/mindustry/input/Placement.java](), [core/src/mindustry/input/InputHandler.java:103-105]()

---

## Command Mode and Unit Control

Command mode enables RTS-style control of multiple units simultaneously.

### Selection and Grouping

| System | Field | Purpose |
|-------------|------|---------|
| Selected Units | `selectedUnits` | Currently selected units for commanding [core/src/mindustry/input/InputHandler.java:110]() |
| Control Groups | `controlGroups` | Units saved to hotkeys (1-0) [core/src/mindustry/input/InputHandler.java:117]() |
| Command Mode | `commandMode` | Whether RTS control mode is active [core/src/mindustry/input/InputHandler.java:112]() |
| Selection Rect | `commandRect` | State of the selection rectangle [core/src/mindustry/input/InputHandler.java:113]() |

Sources: [core/src/mindustry/input/InputHandler.java:109-117]()

---

## Input State Management

The input system maintains stateful components that persist across frames.

### Rotation and Building

Block rotation is managed separately from placement to allow orientation before confirmation.

| Field | Type | Purpose |
|-------|------|---------|
| `rotation` | `int` | Current rotation (0-3) [core/src/mindustry/input/InputHandler.java:90]() |
| `isBuilding` | `boolean` | Whether the player is in building mode [core/src/mindustry/input/InputHandler.java:94]() |
| `droppingItem` | `boolean` | Whether player is dropping items [core/src/mindustry/input/InputHandler.java:91]() |

Sources: [core/src/mindustry/input/InputHandler.java:88-94]()

---

## Performance Considerations

The input system uses spatial indexing to maintain responsiveness.

### Spatial Indexing

`InputHandler` uses QuadTrees to index build plans for fast spatial lookups.

| Structure | Purpose |
|-----------|---------|
| `playerPlanTree` | Spatial index of current player build plans [core/src/mindustry/input/InputHandler.java:120]() |
| `selectPlanTree` | Spatial index of plans being selected/dragged [core/src/mindustry/input/InputHandler.java:121]() |

Sources: [core/src/mindustry/input/InputHandler.java:120-121](), [core/src/mindustry/input/InputHandler.java:148-149]()

For details, see [Input Handling System](#5.1) and [Building and Schematic System](#5.2).

---

# Page: Input Handling System

# Input Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/ui/fragments/PlacementFragment.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



## Purpose and Scope

This document describes the input handling architecture that translates platform-specific user input (mouse/keyboard on desktop, touch on mobile) into game actions such as building blocks, commanding units, and controlling the player. This system serves as the bridge between raw input events and gameplay mechanics.

For information about unit AI and automated control, see section 3.3.2. For block configuration UI, see section 11.1.

---

## Architecture Overview

The input system uses an abstract base class `InputHandler` [core/src/mindustry/input/InputHandler.java:51]() with platform-specific implementations that handle the differences between desktop (mouse/keyboard) and mobile (touch/gestures) interaction paradigms.

### Class Hierarchy and Input Flow

The following diagram maps the relationship between framework input events and the Mindustry-specific handler implementations.

**Input Flow and Entity Association**
```mermaid
graph TB
    subgraph "Arc Framework"
        CoreInput["Core.input<br/>InputMultiplexer"]
        GestureDetector["GestureDetector"]
    end
    
    subgraph "InputHandler Hierarchy"
        InputHandler["InputHandler<br/>abstract class<br/>implements InputProcessor, GestureListener"]
        DesktopInput["DesktopInput extends InputHandler"]
        MobileInput["MobileInput extends InputHandler<br/>implements GestureListener"]
    end
    
    subgraph "State Management (Code Entities)"
        BlockVar["block: Block"]
        RotationVar["rotation: int"]
        SelectedUnits["selectedUnits: Seq&lt;Unit&gt;"]
        LinePlans["linePlans: Seq&lt;BuildPlan&gt;"]
        SelectPlans["selectPlans: Seq&lt;BuildPlan&gt;"]
        CommandMode["commandMode: boolean"]
        ControlGroups["controlGroups: IntSeq[10]"]
    end
    
    subgraph "UI Fragments"
        BlockInventoryFrag["inv: BlockInventoryFragment"]
        BlockConfigFrag["config: BlockConfigFragment"]
        PlanConfigFrag["planConfig: PlanConfigFragment"]
    end
    
    subgraph "Action Execution (Gen/Net)"
        CallCommandUnits["Call.commandUnits()"]
        CallDeletePlans["Call.deletePlans()"]
        CallTransferItem["Call.transferItemTo()"]
        BuildPlanExec["player.unit().plans()"]
    end
    
    CoreInput --> DesktopInput
    CoreInput --> MobileInput
    GestureDetector --> MobileInput
    
    DesktopInput -.-> InputHandler
    MobileInput -.-> InputHandler
    
    InputHandler --> BlockVar
    InputHandler --> RotationVar
    InputHandler --> SelectedUnits
    InputHandler --> LinePlans
    InputHandler --> SelectPlans
    InputHandler --> CommandMode
    InputHandler --> ControlGroups
    
    InputHandler --> BlockInventoryFrag
    InputHandler --> BlockConfigFrag
    InputHandler --> PlanConfigFrag
    
    InputHandler --> CallCommandUnits
    InputHandler --> CallDeletePlans
    InputHandler --> CallTransferItem
    InputHandler --> BuildPlanExec
```
**Sources:** [core/src/mindustry/input/InputHandler.java:51-125](), [core/src/mindustry/input/DesktopInput.java:30](), [core/src/mindustry/input/MobileInput.java:32]()

---

## InputHandler Base Class

The `InputHandler` class [core/src/mindustry/input/InputHandler.java:51]() is an abstract base that implements `InputProcessor` and `GestureListener`, providing shared functionality for both platforms.

### Core Responsibilities

| Responsibility | Field/Method | Description |
|---|---|---|
| Block Placement | `block: Block`, `rotation: int` | Currently selected block and rotation [core/src/mindustry/input/InputHandler.java:88-90]() |
| Build Plans | `linePlans`, `selectPlans`, `lastPlans` | Queues of planned constructions [core/src/mindustry/input/InputHandler.java:103-105]() |
| Unit Selection | `selectedUnits: Seq<Unit>` | RTS-style unit selection [core/src/mindustry/input/InputHandler.java:110]() |
| Command Mode | `commandMode: boolean` | Whether RTS command mode is active [core/src/mindustry/input/InputHandler.java:112]() |
| Control Groups | `controlGroups: IntSeq[]` | Saved unit groups (hotkeys 1-10) [core/src/mindustry/input/InputHandler.java:117]() |
| Input Locks | `inputLocks: Seq<Boolp>` | Functions that can disable input [core/src/mindustry/input/InputHandler.java:86]() |

**Sources:** [core/src/mindustry/input/InputHandler.java:51-131]()

### Input Lock System

The `inputLocks` field [core/src/mindustry/input/InputHandler.java:86]() is a `Seq<Boolp>` containing predicates that determine if input should be blocked. The system checks these during the game loop to prevent interactions during cutscenes or UI overlays.

**Input Lock Predicate Logic**
```mermaid
graph TB
    LockedMethod["locked() check"]
    
    subgraph "Default Predicates"
        RendererCutscene["() -> renderer.isCutscene()"]
        LogicCutscene["() -> logicCutscene"]
    end
    
    subgraph "External Constraints"
        PlayerDead["player.dead()"]
        SceneHasMouse["scene.hasMouse()"]
        SceneHasDialog["scene.hasDialog()"]
    end
    
    LockedMethod --> RendererCutscene
    LockedMethod --> LogicCutscene
    
    RendererCutscene -->|"true"| ReturnTrue["return true (locked)"]
    LogicCutscene -->|"true"| ReturnTrue
    
    RendererCutscene -->|"false"| CheckSubclass
    LogicCutscene -->|"false"| CheckSubclass
    
    CheckSubclass["Subclass Overrides"] --> PlayerDead
    CheckSubclass --> SceneHasMouse
    CheckSubclass --> SceneHasDialog
```
**Sources:** [core/src/mindustry/input/InputHandler.java:80-86]()

### Fragment Components

The input handler creates and manages three UI fragments [core/src/mindustry/input/InputHandler.java:123-125]():
- **BlockInventoryFragment** (`inv`): Shows block inventory for configuration.
- **BlockConfigFragment** (`config`): Displays block configuration UI.
- **PlanConfigFragment** (`planConfig`): Configuration for build plans.

---

## Platform-Specific Implementations

### DesktopInput

`DesktopInput` [core/src/mindustry/input/DesktopInput.java:30]() handles mouse and keyboard input using `Binding` constants [core/src/mindustry/input/Binding.java:1]().

| Field | Type | Purpose |
|-------|------|---------|
| `movement` | `Vec2` | Keyboard-based movement input [core/src/mindustry/input/DesktopInput.java:31]() |
| `cursorType` | `Cursor` | Current cursor icon [core/src/mindustry/input/DesktopInput.java:33]() |
| `mode` | `PlaceMode` | Current placement mode (placing/breaking) [core/src/mindustry/input/DesktopInput.java:39]() |
| `deleting` | `boolean` | Whether deleting plans with right-click [core/src/mindustry/input/DesktopInput.java:45]() |

**Sources:** [core/src/mindustry/input/DesktopInput.java:30-64]()

### MobileInput

`MobileInput` [core/src/mindustry/input/MobileInput.java:32]() implements `GestureListener` for touch-based input, handling pinch-to-zoom and edge-panning.

| Field | Type | Purpose |
|-------|------|---------|
| `lastZoom` | `float` | Previous zoom level for pinch gestures |
| `lineMode` | `boolean` | Whether in line-placement mode |
| `manualShooting` | `boolean` | Manual targeting flag |

---

## Build Plan System

Build plans represent queued construction or deconstruction tasks. The system maintains multiple plan sequences for different purposes.

### BuildPlan Data Structure

Each `BuildPlan` contains tile coordinates (`x, y`), rotation, block type, and a `breaking` flag [core/src/mindustry/input/InputHandler.java:101-105]().

### Plan Lifecycle

```mermaid
graph LR
    subgraph "Plan States"
        LinePlans["linePlans<br/>Temporary line drag"]
        SelectPlans["selectPlans<br/>Schematic preview"]
        PlayerPlans["player.unit().plans()<br/>Queued for execution"]
        TeamPlans["team.data().plans<br/>Persistent team plans"]
    end
    
    ConfirmLine["Confirm Line Drag"]
    AddPlan["Add to Queue"]
    SyncServer["Call.deletePlans() RPC"]
    
    LinePlans --> ConfirmLine
    ConfirmLine --> PlayerPlans
    SelectPlans --> AddPlan
    AddPlan --> PlayerPlans
    PlayerPlans --> SyncServer
```
**Sources:** [core/src/mindustry/input/InputHandler.java:103-105](), [core/src/mindustry/input/InputHandler.java:148-151]()

### Spatial Indexing

For performance, plans are stored in a `QuadTree` [core/src/mindustry/input/InputHandler.java:120-121](). This allows O(log n) lookups when the user clicks on a tile to check for existing plans [core/src/mindustry/input/InputHandler.java:148-150]().

---

## Unit Selection and Command Mode

The input system supports RTS-style unit selection and commanding.

### Command Execution

Commands are synchronized via RPC calls to the server.

| Method | Purpose |
|---|---|
| `Call.commandUnits` | Issue movement/attack commands to a set of units [core/src/mindustry/input/InputHandler.java:296]() |
| `Call.setUnitCommand` | Change unit AI command type (e.g., Move, Mine) [core/src/mindustry/input/InputHandler.java:396]() |
| `Call.setUnitStance` | Toggle unit stances like "Hold Fire" [core/src/mindustry/input/InputHandler.java:430]() |

**Sources:** [core/src/mindustry/input/InputHandler.java:296-451]()

### Remote Procedure Calls (RPC)

The system uses `@Remote` annotations to bridge the gap between local input and server-side state.

**Input-to-RPC Translation**
```mermaid
graph LR
    subgraph "Local Logic (DesktopInput.java)"
        MouseClick["Mouse Click (x, y)"]
        FindUnit["Find Unit at Position"]
        CommandKey["Binding.command pressed"]
    end
    
    subgraph "Network Bridge (InputHandler.java)"
        RPC_Command["Call.commandUnits(...)"]
        RPC_Transfer["Call.transferItemTo(...)"]
    end
    
    subgraph "Server Execution (NetServer.java)"
        Validate["Admins.allowAction()"]
        ApplyAI["CommandAI.target = pos"]
    end
    
    MouseClick --> FindUnit
    FindUnit --> CommandKey
    CommandKey --> RPC_Command
    RPC_Command --> Validate
    Validate --> ApplyAI
```
**Sources:** [core/src/mindustry/input/InputHandler.java:160-200](), [core/src/mindustry/input/InputHandler.java:296](), [core/src/mindustry/input/DesktopInput.java:30]()

---

## Performance Considerations

### Spatial Querying
The use of `QuadTree<BuildPlan>` [core/src/mindustry/input/InputHandler.java:120]() is critical for maintaining high FPS when thousands of blocks are being placed via schematics.

### Input Throttling
`DesktopInput` uses `selectMillis` [core/src/mindustry/input/DesktopInput.java:49]() and `lastCtrlGroupSelectMillis` [core/src/mindustry/input/DesktopInput.java:56]() to throttle rapid input events and prevent network packet flooding.

**Sources:** [core/src/mindustry/input/DesktopInput.java:49-61](), [core/src/mindustry/input/InputHandler.java:120]()

---

# Page: Building and Schematic System

# Building and Schematic System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/BaseRegistry.java
- core/src/mindustry/ai/BlockIndexer.java
- core/src/mindustry/ai/ControlPathfinder.java
- core/src/mindustry/ai/Pathfinder.java
- core/src/mindustry/ai/WaveSpawner.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/Items.java
- core/src/mindustry/content/Liquids.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/editor/DrawOperation.java
- core/src/mindustry/editor/EditorRenderer.java
- core/src/mindustry/editor/EditorTile.java
- core/src/mindustry/editor/EditorTool.java
- core/src/mindustry/editor/MapEditor.java
- core/src/mindustry/editor/MapEditorDialog.java
- core/src/mindustry/editor/MapView.java
- core/src/mindustry/editor/WaveGraph.java
- core/src/mindustry/editor/WaveInfoDialog.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/Fires.java
- core/src/mindustry/entities/Puddles.java
- core/src/mindustry/entities/Units.java
- core/src/mindustry/entities/abilities/LiquidExplodeAbility.java
- core/src/mindustry/entities/abilities/LiquidRegenAbility.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuilderComp.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/PuddleComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/BuildPlan.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/game/Schematics.java
- core/src/mindustry/game/SpawnGroup.java
- core/src/mindustry/game/Team.java
- core/src/mindustry/game/Teams.java
- core/src/mindustry/graphics/CacheLayer.java
- core/src/mindustry/graphics/FloorRenderer.java
- core/src/mindustry/graphics/LightRenderer.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/graphics/Pixelator.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/maps/generators/BaseGenerator.java
- core/src/mindustry/type/CellLiquid.java
- core/src/mindustry/type/Item.java
- core/src/mindustry/type/Liquid.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/Build.java
- core/src/mindustry/world/Tile.java
- core/src/mindustry/world/Tiles.java
- core/src/mindustry/world/blocks/ConstructBlock.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/power/SolarGenerator.java
- core/src/mindustry/world/meta/Env.java
- gradle.properties

</details>



The Building and Schematic System in Mindustry handles the placement of individual blocks and pre-designed building patterns. The system consists of two main components: the `BuildPlan` system for individual block placement and queuing, and the `Schematic` system for saving, sharing, and placing multi-block patterns.

## Overview

The building system operates through several interconnected components:

**Building Pipeline Overview**

```mermaid
flowchart TD
    subgraph "Input Layer"
        DI["DesktopInput"] --> IH["InputHandler"]
        MI["MobileInput"] --> IH
    end
    
    subgraph "Planning Layer"
        IH -- "manages" --> BP["BuildPlan queue"]
        IH -- "creates" --> LP["linePlans Seq<BuildPlan>"]
        IH -- "maintains" --> SP["selectPlans Seq<BuildPlan>"]
        IH -- "tracks" --> LastP["lastPlans Queue<BuildPlan>"]
    end
    
    subgraph "Unit Building"
        BP --> UnitPlans["Unit.plans()"]
        UnitPlans --> Builder["BuilderComp"]
        Builder -- "executes" --> Place["Block Placement"]
    end
    
    subgraph "Schematic System"
        S["Schematic"] -- "contains" --> ST["Stile[] tiles"]
        SM["Schematics"] -- "converts" --> ToPlan["toPlans()"]
        ToPlan -- "generates" --> BP
        IH -- "creates from selection" --> SM
    end
    
    subgraph "Validation & Execution"
        BP -- "validated by" --> Valid["BuildPlan.placeable()"]
        Valid --> World["world.tile()"]
        World -- "calls" --> SetBlock["Tile.setBlock()"]
    end
```

Sources: [core/src/mindustry/input/InputHandler.java:98-119](), [core/src/mindustry/input/DesktopInput.java:30-45](), [core/src/mindustry/entities/comp/BuildingComp.java:112-140](), [core/src/mindustry/world/Block.java:43-150]()

## Core Components and Data Structure

The Building and Schematic System consists of several core components:

| Component | Description | Related Classes | File Location |
|-----------|-------------|----------------|---------------|
| BuildPlan | Represents a single planned block placement with position, rotation, config, and progress | `BuildPlan` | [core/src/mindustry/entities/units/BuildPlan.java]() |
| InputHandler | Abstract base managing build plans, selections, and user input | `InputHandler`, `DesktopInput`, `MobileInput` | [core/src/mindustry/input/InputHandler.java:51-139]() |
| Schematic | A saved collection of blocks with configurations | `Schematic` | [core/src/mindustry/game/Schematic.java]() |
| Schematics | Manager for schematic operations (save, load, place, serialize) | `Schematics` | [core/src/mindustry/game/Schematics.java]() |
| Stile | Represents a single tile within a schematic | `Stile` | [core/src/mindustry/game/Schematic.java]() |
| BuilderComp | Entity component that executes build plans | `BuilderComp` | [core/src/mindustry/entities/comp/BuilderComp.java]() |
| PlaceLine | Handles line/area placement calculations | `PlaceLine` | [core/src/mindustry/input/Placement.java]() |

## BuildPlan System

The `BuildPlan` class is the fundamental unit of the building system. Each plan represents a single block operation (placement or removal) in the build queue.

**BuildPlan Class Structure**

```mermaid
classDiagram
    class BuildPlan {
        +int x
        +int y
        +int rotation
        +Block block
        +Object config
        +boolean breaking
        +float progress
        +boolean initialized
        +boolean worldContext
        +float animScale
        +boolean removed
        +placeable(Team team) boolean
        +isRotation(Team team) boolean
        +samePos(BuildPlan other) boolean
        +pointConfig(Cons~Point2~ cons) void
        +copy() BuildPlan
        +set(int x, int y, int rotation, Block block) BuildPlan
        +build(boolean validPlace) boolean
        +block() Block
        +breaking() boolean
    }
    
    class InputHandler {
        +Seq~BuildPlan~ linePlans
        +Seq~BuildPlan~ selectPlans
        +Queue~BuildPlan~ lastPlans
        +BuildPlan resultplan
        +BuildPlan bplan
        +Schematic lastSchematic
        +updateLine(int x1, int y1) void
        +tryPlaceBlock(int x, int y) void
    }
    
    class Unit {
        +Seq~BuildPlan~ plans()
        +boolean isBuilding()
    }
    
    class BuilderComp {
        +updateBuilding(boolean moveToPlan) void
        +validatePlans() void
        +clearBuilding() void
    }
    
    InputHandler --> BuildPlan: creates and manages
    Unit --> BuildPlan: stores in plans queue
    BuilderComp --> BuildPlan: executes
```

Sources: [core/src/mindustry/input/InputHandler.java:98-121](), [core/src/mindustry/entities/comp/UnitComp.java:195-203]()

### Build Plan Lifecycle

Build plans flow through several stages from creation to execution:

**BuildPlan Lifecycle Stages**

```mermaid
stateDiagram-v2
    [*] --> Created: User input or schematic
    Created --> Queued: Added to linePlans/selectPlans
    Queued --> Validated: placeable() check
    Validated --> InUnitQueue: Added to Unit.plans()
    InUnitQueue --> Building: BuilderComp.updateBuilding()
    Building --> ProgressTracking: progress += buildSpeed
    ProgressTracking --> Completed: progress >= 1.0
    ProgressTracking --> Building: continue building
    Completed --> [*]: Block placed/removed
    
    Validated --> Rejected: Invalid placement
    Rejected --> [*]: Plan discarded
    
    InUnitQueue --> Canceled: Player removes plan
    Canceled --> [*]: Plan removed
```

The lifecycle involves:
1. **Creation**: Plans are created via `InputHandler` methods like `tryPlaceBlock()` or converted from schematics.
2. **Queuing**: Plans are added to temporary queues (`linePlans`, `selectPlans`) or directly to unit build queues.
3. **Validation**: `BuildPlan.placeable()` checks requirements, resources, and placement rules.
4. **Execution**: `BuilderComp.updateBuilding()` processes plans in order, tracking progress based on unit `buildSpeed`.
5. **Completion**: When `progress >= 1.0`, the block is placed via `tile.setBlock()` or removed.

Sources: [core/src/mindustry/input/InputHandler.java:101-105](), [core/src/mindustry/entities/comp/UnitComp.java:195-203](), [core/src/mindustry/type/UnitType.java:121-125]()

## Building Placement Mechanics

### Single Block Placement

Individual block placement is handled through the `InputHandler` and its platform-specific implementations.

**Block Placement Flow**

```mermaid
sequenceDiagram
    participant U as User Input
    participant IH as InputHandler
    participant BP as BuildPlan
    participant Unit as Unit
    participant BC as BuilderComp
    participant Tile as Tile
    
    U->>IH: Click/tap to place
    IH->>IH: selectBlock(x, y)
    IH->>IH: tryPlaceBlock(x, y)
    IH->>BP: Create BuildPlan(x, y, rotation, block)
    BP->>BP: placeable(team) check
    alt Placeable
        IH->>Unit: Add to plans()
        Unit->>BC: updateBuilding()
        BC->>BP: progress += buildSpeed * delta
        alt progress >= 1.0
            BC->>Tile: setBlock(block, team, rotation)
            Tile->>Tile: Building.create()
            BC->>Unit: Remove from plans()
        end
    else Not Placeable
        IH->>U: Show error/rejection
    end
```

Key methods involved:
- `InputHandler.tryPlaceBlock(x, y)`: Attempts to create and validate a build plan.
- `Tile.setBlock()`: Places the actual block in the world.
- `Building.create(block, team)`: Initializes the building instance on the tile.

Sources: [core/src/mindustry/input/InputHandler.java:101-105](), [core/src/mindustry/entities/comp/BuildingComp.java:112-140](), [core/src/mindustry/entities/comp/BuildingComp.java:143-161]()

### Line and Area Placement

The `PlaceLine` class handles drawing lines and filling areas with blocks.

**Line Placement Mechanics**

```mermaid
flowchart TD
    subgraph "Line Placement"
        Start["User starts drag"] --> UpdateLine["InputHandler.updateLine()"]
        UpdateLine --> PL["PlaceLine.calculateLine()"]
        PL --> Bresenham["Bresenham's algorithm"]
        Bresenham --> Points["Generate point sequence"]
        Points --> Filter["Filter by maxLength"]
        Filter --> Create["Create BuildPlan for each point"]
        Create --> LPQ["Add to linePlans"]
    end
    
    subgraph "Area Fill"
        StartFill["User selects area"] --> GetBounds["Calculate bounds"]
        GetBounds --> Iterate["Iterate x, y in bounds"]
        Iterate --> Valid["Check if valid placement"]
        Valid --> AddPlan["Create BuildPlan"]
        AddPlan --> SPQ["Add to selectPlans"]
    end
    
    LPQ --> Confirm["User confirms"]
    SPQ --> Confirm
    Confirm --> ToUnit["Transfer to Unit.plans()"]
```

The `PlaceLine` class generates point sequences, while `maxLength` (default 100) prevents excessively long lines.

Sources: [core/src/mindustry/input/InputHandler.java:61-62](), [core/src/mindustry/input/InputHandler.java:100-104]()

## Schematic Creation and Management

### Creating Schematics

Schematics are created by selecting an area in the game world and capturing all buildings within it.

**Schematic Creation Process**

```mermaid
sequenceDiagram
    participant U as User
    participant IH as InputHandler
    participant S as Schematics
    participant World as World
    participant UI as SchematicDialog
    
    U->>IH: Start selection (schemX, schemY)
    IH->>IH: Track selection rectangle
    U->>IH: End selection (x2, y2)
    IH->>S: create(x1, y1, x2, y2)
    S->>World: Iterate tiles in bounds
    loop Each tile
        World->>S: Return Building
        alt Building exists and visible
            S->>S: Add to Stile[] array
        end
    end
    S->>S: Calculate dimensions
    S->>S: Normalize positions (offset to 0,0)
    S->>S: new Schematic(tiles, tags, width, height)
    S->>UI: Show save dialog
    U->>UI: Enter name and confirm
    UI->>S: add(schematic)
```

Sources: [core/src/mindustry/input/DesktopInput.java:34-37](), [core/src/mindustry/input/DesktopInput.java:117-121]()

### Schematic Storage and Serialization

The schematic file format includes:
1. A header with magic bytes `'m', 's', 'c', 'h'`
2. A version byte
3. Width and height as shorts
4. Tags as key-value pairs
5. A block dictionary for efficient storage
6. Tile data including position, block type, configuration, and rotation

Sources: [core/assets/bundles/bundle.properties:68-90]()

## Build Queue Management

Units maintain a queue of `BuildPlan` objects that are executed in order by the `BuilderComp` component.

**Queue Management Operations**

| Method | Class | Purpose | Parameters |
|--------|-------|---------|------------|
| `updateBuilding(boolean)` | BuilderComp | Main build execution loop | `moveToPlan`: whether to move to plans |
| `validatePlans()` | BuilderComp | Removes invalid/completed plans | None |
| `clearBuilding()` | BuilderComp | Clears all build plans | None |
| `plans()` | Unit | Returns build queue | Returns `Seq<BuildPlan>` |

**Queue Data Structure Details**

| Queue Name | Type | Scope | Purpose |
|------------|------|-------|---------|
| `linePlans` | `Seq<BuildPlan>` | InputHandler | Active line/area being drawn |
| `selectPlans` | `Seq<BuildPlan>` | InputHandler | Selected area for operations |
| `lastPlans` | `Queue<BuildPlan>` | InputHandler | Undo functionality |
| `Unit.plans()` | `Seq<BuildPlan>` | Per unit | Persistent build queue |

Sources: [core/src/mindustry/input/InputHandler.java:103-105](), [core/src/mindustry/entities/comp/UnitComp.java:195-203]()

## Schematic Tags System

Schematics support a comprehensive tagging system for organization and filtering. Tags are stored in the `StringMap tags` field of the `Schematic` class.

**Tag Management Operations**

```mermaid
flowchart TD
    subgraph "Tag Creation"
        User["User action"] --> AddDialog["schematic.addtag dialog"]
        AddDialog --> Type{Tag type?}
        Type -->|"Text"| TextInput["Enter text tag"]
        Type -->|"Icon"| IconPicker["Select icon tag"]
        TextInput --> Store["Store in tags map"]
        IconPicker --> Store
    end
    
    subgraph "Tag Editing"
        EditTags["schematic.edittags"] --> List["Display all tags"]
        List --> Rename["schematic.renametag"]
        List --> Delete["schematic.tagdelconfirm"]
        Delete --> Remove["Remove from tags map"]
    end
```

**Tag Bundle Keys**

| Bundle Key | Purpose |
|------------|---------|
| `schematic.tags` | Display label "Tags:" |
| `schematic.edittags` | Opens tag editor dialog |
| `schematic.addtag` | Creates new tag |
| `schematic.texttag` | Text tag type |
| `schematic.icontag` | Icon tag type |
| `schematic.renametag` | Modifies existing tag |
| `schematic.tagged` | Shows "{0} tagged" |
| `schematic.tagdelconfirm` | Delete confirmation |
| `schematic.tagexists` | "That tag already exists." |

Sources: [core/assets/bundles/bundle.properties:81-89]()

## Advanced Features

### Build Plan Validation

The `BuildPlan.placeable()` method performs extensive validation.

**Validation Categories**

| Check Category | Method/Property | Purpose |
|----------------|----------------|---------|
| Breaking validation | `block.isStatic()` | Prevent removal of terrain |
| Requirements | `block.health` | Check if block is destructible |
| Environment | `block.requiresWater` | Check for liquid requirements |
| Solid checks | `block.solid` | Collision validation |

Sources: [core/src/mindustry/world/Block.java:104-150](), [core/src/mindustry/entities/comp/BuildingComp.java:143-161]()

### Configuration Handling

Many blocks have configurable properties that must be preserved.

**Configuration Types**

| Config Type | Example Blocks |
|-------------|----------------|
| Logic code | Logic processors |
| Recipe | Factories |
| Filter | Sorters |

Sources: [core/src/mindustry/world/Block.java:90-100]()

### Multiplayer Synchronization

Build plans and item transfers are synchronized using `@Remote` methods.

**Remote Building Actions**

| Method | Role | Purpose |
|--------|------|---------|
| `takeItems` | Server-called | Transfer items from building to unit |
| `setItem` | Server-called | Directly set building item amount |
| `setItems` | Server-called | Set building item stacks |
| `transferItemEffect` | Server-called | Visual effect for item movement |

Sources: [core/src/mindustry/input/InputHandler.java:160-193]()

---

# Page: Combat System

# Combat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Bullets.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/StatusEffects.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/bullet/EmpBulletType.java
- core/src/mindustry/entities/bullet/LiquidBulletType.java
- core/src/mindustry/entities/bullet/MassDriverBolt.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/HealthComp.java
- core/src/mindustry/entities/comp/ShieldComp.java
- core/src/mindustry/entities/comp/StatusComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/StatusEffect.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/type/weapons/PointDefenseWeapon.java
- core/src/mindustry/type/weapons/RepairBeamWeapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/PointDefenseTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java
- core/src/mindustry/world/blocks/defense/turrets/TractorBeamTurret.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/units/RepairTurret.java
- core/src/mindustry/world/meta/Stat.java
- core/src/mindustry/world/meta/StatUnit.java
- gradle.properties

</details>



This document provides a high-level overview of Mindustry's combat mechanics, including projectile lifecycles, damage calculations, and weapon implementations. The combat system is built on an Entity-Component System (ECS) architecture, separating static definitions (types) from runtime instances (entities).

## Overview

Combat in Mindustry is driven by the interaction between **Weapons** (attached to Units or Turrets), **Bullets** (the projectiles fired), and the **Damage** utility (which handles the math of destruction).

Sources:
[core/src/mindustry/entities/bullet/BulletType.java:29-50]()
[core/src/mindustry/type/Weapon.java:1-30]()
[core/src/mindustry/entities/Damage.java:1-20]()

## Core Systems

### 1. Bullet and Projectile System
The bullet system manages the lifecycle of every projectile in the game. It is split into static definitions (`BulletType`) and dynamic entities (`BulletComp`).

*   **BulletType**: Defines properties like `damage`, `speed`, `lifetime`, and visual effects. It serves as a template for bullets. [core/src/mindustry/entities/bullet/BulletType.java:32-155]()
*   **Bullet Entity**: The runtime instance (`Bullet` class generated from `BulletComp`) that tracks position, velocity, and the `owner` (the entity that fired it). [core/src/mindustry/entities/comp/BulletComp.java:1-50]()

For details on projectile lifecycles, collision detection, and fragmentation, see **[Bullet and Projectile System](#6.1)**.

### 2. Damage System
The damage system is a centralized utility for calculating how health is subtracted from entities. It accounts for complex mechanics like armor, elemental resistances, and area-of-effect (AoE) logic.

*   **Armor Calculation**: Incoming damage is reduced by the target's `armor` value. [core/src/mindustry/entities/Damage.java:455-465]()
*   **Splash Damage**: Handled via `Damage.damage(...)`, which applies force and health reduction in a radius. [core/src/mindustry/entities/Damage.java:135-150]()
*   **Status Effects**: Combat often applies `StatusEffect` instances (like `burning` or `freezing`) which modify unit stats over time. [core/src/mindustry/type/StatusEffect.java:1-30]()

For details on armor math, splash damage, and heal suppression, see **[Damage System](#6.2)**.

### 3. Turrets and Weapons
Weapons are the "emitters" of bullets. They are implemented differently depending on whether they are mounted on a unit or part of a world block.

*   **Turrets**: Blocks that extend `Turret` (or `ItemTurret`, `LiquidTurret`). They manage ammunition (items/liquids/power) and targeting AI. [core/src/mindustry/world/blocks/defense/turrets/Turret.java:36-100]()
*   **Unit Weapons**: Defined in the `Weapon` class and managed via `WeaponMount` on units. These allow units to have multiple independent firing points. [core/src/mindustry/type/Weapon.java:30-80]()

For details on targeting logic, shoot patterns, and ammunition systems, see **[Turrets and Weapons](#6.3)**.

## Combat Architecture

The following diagram illustrates the relationship between the static content definitions (Content Space) and the live game entities (Entity Space).

### Combat Entity Mapping
"This diagram bridges static Type definitions with runtime Entity instances."

```mermaid
graph TD
    subgraph "Content Space (Static Definitions)"
        UT["UnitType"]
        BT["BulletType"]
        W["Weapon"]
        T["Turret (Block)"]
    end

    subgraph "Entity Space (Runtime Instances)"
        UE["Unit (UnitComp)"]
        BE["Bullet (BulletComp)"]
        WM["WeaponMount"]
        BC["Building (BuildingComp)"]
    end

    UT -- "defines" --> UE
    T -- "defines" --> BC
    W -- "defines" --> WM
    BT -- "defines" --> BE

    UE -- "has" --> WM
    WM -- "creates" --> BE
    BC -- "creates" --> BE
    BE -- "applies" --> D["Damage.java"]
    D -- "modifies" --> UE
    D -- "modifies" --> BC
```

Sources:
[core/src/mindustry/type/UnitType.java:43-100]()
[core/src/mindustry/entities/comp/UnitComp.java:36-50]()
[core/src/mindustry/world/blocks/defense/turrets/Turret.java:157-170]()
[core/src/mindustry/entities/comp/BuildingComp.java:54-70]()

### Damage Application Flow
"This diagram shows how the Damage utility mediates interactions between Bullets and Targets."

```mermaid
sequenceDiagram
    participant B as Bullet (BulletComp)
    participant D as Damage.java
    participant T as Target (Healthc)
    
    B->>B: update() position
    B->>D: collideLine() / damage()
    Note over D: applyArmor(damage, target.armor)
    D->>T: damage(calculatedDamage)
    T->>T: health -= calculatedDamage
    Note over T: handle healSuppression
    alt isDead
        T->>T: kill()
    end
```

Sources:
[core/src/mindustry/entities/comp/BulletComp.java:100-140]()
[core/src/mindustry/entities/Damage.java:135-180]()
[core/src/mindustry/entities/comp/HealthComp.java:1-50]()

## Combat Attributes Table

Common attributes found across combat entities that dictate their performance:

| Attribute | Entity Type | File Reference |
| :--- | :--- | :--- |
| `health` | Units/Buildings | [core/src/mindustry/entities/comp/HealthComp.java:15]() |
| `armor` | Units/Buildings | [core/src/mindustry/entities/comp/UnitComp.java:41]() |
| `damage` | BulletType | [core/src/mindustry/entities/bullet/BulletType.java:41]() |
| `reload` | Weapon/Turret | [core/src/mindustry/type/Weapon.java:49]() |
| `inaccuracy` | Weapon/Turret | [core/src/mindustry/world/blocks/defense/turrets/Turret.java:58]() |
| `pierce` | BulletType | [core/src/mindustry/entities/bullet/BulletType.java:53]() |

Sources:
[core/src/mindustry/entities/bullet/BulletType.java:40-60]()
[core/src/mindustry/type/Weapon.java:40-60]()
[core/src/mindustry/world/blocks/defense/turrets/Turret.java:40-65]()

---

# Page: Bullet and Projectile System

# Bullet and Projectile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/defense/shock-mine-team-top.png
- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Bullets.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/Lightning.java
- core/src/mindustry/entities/Mover.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/bullet/ContinuousBulletType.java
- core/src/mindustry/entities/bullet/ContinuousFlameBulletType.java
- core/src/mindustry/entities/bullet/ContinuousLaserBulletType.java
- core/src/mindustry/entities/bullet/EmpBulletType.java
- core/src/mindustry/entities/bullet/LaserBulletType.java
- core/src/mindustry/entities/bullet/LightningBulletType.java
- core/src/mindustry/entities/bullet/LiquidBulletType.java
- core/src/mindustry/entities/bullet/MassDriverBolt.java
- core/src/mindustry/entities/bullet/PointLaserBulletType.java
- core/src/mindustry/entities/bullet/RailBulletType.java
- core/src/mindustry/entities/bullet/SapBulletType.java
- core/src/mindustry/entities/bullet/ShrapnelBulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/pattern/ShootAlternate.java
- core/src/mindustry/entities/pattern/ShootBarrel.java
- core/src/mindustry/entities/pattern/ShootHelix.java
- core/src/mindustry/entities/pattern/ShootMulti.java
- core/src/mindustry/entities/pattern/ShootPattern.java
- core/src/mindustry/entities/pattern/ShootSine.java
- core/src/mindustry/entities/pattern/ShootSpread.java
- core/src/mindustry/entities/pattern/ShootSummon.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/ShockMine.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



## Purpose and Scope

This document describes the bullet and projectile system in Mindustry, which handles the creation, behavior, and lifecycle of all projectile entities in the game. A "bullet" in Mindustry is any projectile fired by weapons, including traditional bullets, missiles, lasers, lightning, and even spawned units.

The system is built on two main components:
- `BulletType` - Content definition class that specifies bullet behavior.
- `BulletComp` - Entity component that represents runtime bullet instances.

For information about how bullets deal damage to entities and buildings, see [Damage System](#6.2). For information about turrets and weapons that fire bullets, see [Turrets and Weapons](#6.3).

---

## BulletType Class Structure

The `BulletType` class ([core/src/mindustry/entities/bullet/BulletType.java:29-823]()) serves as the base definition for all bullet behaviors. It is a `Content` type, meaning bullets are registered in the content system and can be defined by mods.

### Core Properties

| Property Category | Key Fields | Description |
|------------------|------------|-------------|
| **Motion** | `speed`, `lifetime`, `drag`, `accel` | Movement parameters [core/src/mindustry/entities/bullet/BulletType.java:33-51]() |
| **Damage** | `damage`, `splashDamage`, `splashDamageRadius` | Direct and area damage [core/src/mindustry/entities/bullet/BulletType.java:41-109]() |
| **Collision** | `pierce`, `pierceCap`, `pierceDamageFactor` | Piercing behavior [core/src/mindustry/entities/bullet/BulletType.java:53-59]() |
| **Effects** | `hitEffect`, `despawnEffect`, `shootEffect` | Visual and audio feedback [core/src/mindustry/entities/bullet/BulletType.java:71-75]() |
| **Status** | `status`, `statusDuration` | Status effect application [core/src/mindustry/entities/bullet/BulletType.java:117-119]() |
| **Homing** | `homingPower`, `homingRange`, `homingDelay` | Target tracking [core/src/mindustry/entities/bullet/BulletType.java:155-157]() |
| **Fragments** | `fragBullet`, `fragBullets`, `fragSpread` | Secondary bullet spawning [core/src/mindustry/entities/bullet/BulletType.java:184-188]() |
| **Intervals** | `intervalBullet`, `bulletInterval` | Periodic bullet spawning [core/src/mindustry/entities/bullet/BulletType.java:205-207]() |
| **Trail** | `trailLength`, `trailWidth`, `trailColor` | Visual trail rendering [core/src/mindustry/entities/bullet/BulletType.java:222-226]() |

### Lifecycle Methods

The following diagram illustrates the call sequence of key `BulletType` methods triggered by a `Bullet` entity.

Title: BulletType Lifecycle
```mermaid
graph TD
    Create["BulletType.create()"]
    Init["init(Bullet)"]
    Update["update(Bullet)"]
    Draw["draw(Bullet)"]
    Hit["hit(Bullet)"]
    Despawned["despawned(Bullet)"]
    Removed["removed(Bullet)"]
    
    Create --> Init
    Init --> Update
    Update --> Update
    Update --> Hit
    Update --> Despawned
    Hit --> Removed
    Despawned --> Removed
    
    Init -.-> |"spawn effects, bullets"| Init
    Update -.-> |"homing, weaving, intervals"| Update
    Hit -.-> |"fragments, splash, lightning"| Hit
    Despawned -.-> |"fragments, units"| Despawned
```

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:29-823]()

---

## Bullet Entity Lifecycle

Runtime bullet instances are managed by the `BulletComp` entity component ([core/src/mindustry/entities/comp/BulletComp.java:25-338]()), which is compiled into the `Bullet` class via annotation processing.

Title: Bullet Entity Update Flow
```mermaid
graph TB
    subgraph "Creation"
        CreateCall["BulletType.create()"]
        BulletEntity["Bullet entity spawned"]
        AddToGroups["Added to Groups.bullet"]
        TypeInit["BulletType.init(b)"]
    end
    
    subgraph "Update Loop (60 FPS)"
        UpdatePos["Update position<br/>x += vel.x * delta<br/>y += vel.y * delta"]
        UpdateVel["Apply drag/accel<br/>vel *= (1 - drag)"]
        TypeUpdate["BulletType.update(b)"]
        TileRaycast["Raycast for tile collisions"]
        CollisionCheck["Check entity collisions<br/>via QuadTree"]
        StickyUpdate["Update sticky position<br/>if stuck to target"]
    end
    
    subgraph "Collision Handling"
        HitEntity["collision(Hitboxc, x, y)"]
        HitBuilding["Building.collision(b)"]
        TypeHit["BulletType.hit(b, x, y)"]
        Pierce["Add to collided set<br/>if pierce = true"]
        Remove["Remove bullet<br/>if !pierce"]
    end
    
    subgraph "Despawn"
        LifetimeEnd["time >= lifetime"]
        TypeDespawned["BulletType.despawned(b)"]
        TypeRemoved["BulletType.removed(b)"]
        EntityRemove["Remove from Groups"]
    end
    
    CreateCall --> BulletEntity
    BulletEntity --> AddToGroups
    AddToGroups --> TypeInit
    TypeInit --> UpdatePos
    
    UpdatePos --> UpdateVel
    UpdateVel --> TypeUpdate
    TypeUpdate --> TileRaycast
    TileRaycast --> CollisionCheck
    CollisionCheck --> StickyUpdate
    StickyUpdate --> UpdatePos
    
    CollisionCheck --> HitEntity
    HitEntity --> HitBuilding
    HitBuilding --> TypeHit
    TypeHit --> Pierce
    TypeHit --> Remove
    Remove --> TypeRemoved
    
    UpdatePos --> LifetimeEnd
    LifetimeEnd --> TypeDespawned
    TypeDespawned --> TypeRemoved
    TypeRemoved --> EntityRemove
```

### Key Component Fields

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `BulletType` | Reference to bullet definition [core/src/mindustry/entities/comp/BulletComp.java:42]() |
| `vel` | `Vec2` | Velocity vector [core/src/mindustry/entities/comp/BulletComp.java:44]() |
| `team` | `Team` | Bullet team affiliation [core/src/mindustry/entities/comp/BulletComp.java:43]() |
| `owner` | `Entityc` | Entity that owns this bullet [core/src/mindustry/entities/comp/BulletComp.java:46]() |
| `shooter` | `Entityc` | Original entity that created the bullet chain [core/src/mindustry/entities/comp/BulletComp.java:47]() |
| `collided` | `IntSeq` | IDs of entities already hit (for pierce) [core/src/mindustry/entities/comp/BulletComp.java:55]() |
| `trail` | `Trail` | Visual trail renderer [core/src/mindustry/entities/comp/BulletComp.java:56]() |
| `aimX`, `aimY` | `float` | Target coordinates for homing [core/src/mindustry/entities/comp/BulletComp.java:49]() |
| `stickyTarget` | `Posc` | Entity this bullet is stuck to [core/src/mindustry/entities/comp/BulletComp.java:51]() |

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:25-338]()

---

## Specialized Bullet Types

The bullet system includes numerous specialized types for different weapon behaviors. Each extends `BulletType` and overrides key lifecycle methods.

Title: Bullet Class Hierarchy
```mermaid
graph TB
    BulletType["BulletType<br/>(base class)"]
    
    BasicBulletType["BasicBulletType<br/>Standard sprite bullet"]
    
    LaserTypes["Laser Types"]
    LaserBulletType["LaserBulletType<br/>Instant laser beam"]
    ContinuousLaserBulletType["ContinuousLaserBulletType<br/>Continuous damage laser"]
    ContinuousFlameBulletType["ContinuousFlameBulletType<br/>Flame thrower"]
    PointLaserBulletType["PointLaserBulletType<br/>Point-target laser"]
    
    InstantTypes["Instant Damage Types"]
    RailBulletType["RailBulletType<br/>Railgun with pierce"]
    ShrapnelBulletType["ShrapnelBulletType<br/>Shotgun cone"]
    LightningBulletType["LightningBulletType<br/>Lightning arc"]
    
    SpecialTypes["Special Types"]
    LiquidBulletType["LiquidBulletType<br/>Creates puddles"]
    SapBulletType["SapBulletType<br/>Life-stealing beam"]
    
    BulletType --> BasicBulletType
    BulletType --> LaserTypes
    BulletType --> InstantTypes
    BulletType --> SpecialTypes
    
    LaserTypes --> LaserBulletType
    LaserTypes --> ContinuousLaserBulletType
    LaserTypes --> ContinuousFlameBulletType
    LaserTypes --> PointLaserBulletType
    
    InstantTypes --> RailBulletType
    InstantTypes --> ShrapnelBulletType
    InstantTypes --> LightningBulletType
    
    SpecialTypes --> LiquidBulletType
    SpecialTypes --> SapBulletType
```

### Instant Damage Bullets

These bullets deal all damage immediately upon creation by raycasting or area queries.

#### RailBulletType
Deals instant line damage with piercing. Uses `Damage.collideLine()` to hit all entities in a straight line.
- **Key override:** `init(Bullet)` - performs line collision on bullet creation [core/src/mindustry/entities/bullet/RailBulletType.java:32-68]()
- **Unique fields:** `length`, `pierceEffect`, `pointEffect`, `lineEffect` [core/src/mindustry/entities/bullet/RailBulletType.java:10-14]()

#### ShrapnelBulletType
Creates a cone of instant damage, like a shotgun blast.
- **Key override:** `init(Bullet)` - performs laser collision [core/src/mindustry/entities/bullet/ShrapnelBulletType.java:31-48]()
- **Unique fields:** `length`, `width`, `serrations` [core/src/mindustry/entities/bullet/ShrapnelBulletType.java:13-16]()

#### LightningBulletType
Spawns a lightning arc using the `Lightning` entity system.
- **Key override:** `init(Bullet)` - creates `Lightning.create()` [core/src/mindustry/entities/bullet/LightningBulletType.java:23-28]()

**Sources:** [core/src/mindustry/entities/bullet/RailBulletType.java:9-92](), [core/src/mindustry/entities/bullet/ShrapnelBulletType.java:12-71](), [core/src/mindustry/entities/bullet/LightningBulletType.java:9-42]()

### Continuous Damage Bullets

These bullets persist and deal damage over time using interval timers.

#### ContinuousBulletType
Base class for continuous bullets with interval-based damage [core/src/mindustry/entities/bullet/ContinuousBulletType.java:8-96]().
- **Update cycle:** Calls `applyDamage()` every `damageInterval` ticks via timer [core/src/mindustry/entities/bullet/ContinuousBulletType.java:49-53]().

#### ContinuousLaserBulletType
Visual laser beam with fade-in/fade-out animations [core/src/mindustry/entities/bullet/ContinuousLaserBulletType.java:12-84]().
- **Length calculation:** Uses `Damage.findLength()` to handle laser absorption by blocks like Plastanium Walls [core/src/mindustry/entities/bullet/ContinuousLaserBulletType.java:33]().

### Special Mechanics Bullets

#### LiquidBulletType
Creates liquid puddles on impact and can extinguish fires [core/src/mindustry/entities/bullet/LiquidBulletType.java:16-106]().
- **Hit override:** Creates puddles via `Puddles.deposit()` [core/src/mindustry/entities/bullet/LiquidBulletType.java:95]().

#### SapBulletType
Life-stealing laser beam that heals the shooter [core/src/mindustry/entities/bullet/SapBulletType.java:14-101]().
- **Healing:** Heals owner by `damage * sapStrength` [core/src/mindustry/entities/bullet/SapBulletType.java:65]().

---

## Fragment and Interval Spawning

Bullets can spawn secondary bullets through two mechanisms: fragments (on hit/despawn) and intervals (periodic during flight).

Title: Fragment and Interval Spawning Systems
```mermaid
graph TB
    subgraph "Fragment System"
        FragTrigger["Trigger Events"]
        OnHit["On Hit<br/>fragOnHit = true"]
        OnDespawn["On Despawn<br/>!fragOnHit"]
        OnAbsorb["On Shield Absorb<br/>fragOnAbsorb"]
        
        FragCheck["Check Conditions"]
        FragBulletExists["fragBullet != null"]
        PierceCapCheck["frags < pierceFragCap"]
        
        FragSpawn["createFrags()"]
        FragLoop["For i = 0 to fragBullets"]
        FragCalc["Calculate angle:<br/>rotation + fragSpread*i<br/>+ fragRandomSpread"]
        FragCreate["fragBullet.create()<br/>with velocity/lifetime scale"]
        
        FragTrigger --> OnHit
        FragTrigger --> OnDespawn
        FragTrigger --> OnAbsorb
        OnHit --> FragCheck
        OnDespawn --> FragCheck
        OnAbsorb --> FragCheck
        FragCheck --> FragBulletExists
        FragBulletExists --> PierceCapCheck
        PierceCapCheck --> FragSpawn
        FragSpawn --> FragLoop
        FragLoop --> FragCalc
        FragCalc --> FragCreate
    end
    
    subgraph "Interval System"
        IntervalUpdate["Update Cycle"]
        IntervalTimer["timer.get(2, bulletInterval)"]
        IntervalDelay["time >= intervalDelay"]
        
        IntervalSpawn["Spawn Bullets"]
        IntervalLoop["For i = 0 to intervalBullets"]
        IntervalAngle["Calculate angle:<br/>rotation + intervalAngle<br/>+ intervalSpread*i<br/>+ intervalRandomSpread"]
        IntervalCreate["intervalBullet.create()"]
        
        IntervalUpdate --> IntervalTimer
        IntervalTimer --> IntervalDelay
        IntervalDelay --> IntervalSpawn
        IntervalSpawn --> IntervalLoop
        IntervalLoop --> IntervalAngle
        IntervalAngle --> IntervalCreate
    end
```

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:184-218](), [core/src/mindustry/entities/bullet/BulletType.java:577-586](), [core/src/mindustry/entities/bullet/BulletType.java:688-694]()

---

## Bullet Behavior Systems

The `BulletType.update()` method orchestrates multiple behavior systems that modify bullet motion and spawn effects.

Title: Bullet Update Behaviors
```mermaid
graph TD
    UpdateCall["BulletType.update(Bullet)"]
    
    UpdateTrail["updateTrail()<br/>Trail position tracking"]
    UpdateHoming["updateHoming()<br/>Target seeking"]
    UpdateWeaving["updateWeaving()<br/>Sine wave motion"]
    UpdateTrailEffects["updateTrailEffects()<br/>Particle spawning"]
    UpdateInterval["updateBulletInterval()<br/>Periodic bullet spawn"]
    
    UpdateCall --> UpdateTrail
    UpdateTrail --> UpdateHoming
    UpdateHoming --> UpdateWeaving
    UpdateWeaving --> UpdateTrailEffects
    UpdateTrailEffects --> UpdateInterval
    
    subgraph "Homing System"
        HomingCheck["homingPower > 0<br/>time >= homingDelay"]
        FindTarget["Units.closestTarget()<br/>in homingRange"]
        RotateVel["vel.setAngle()<br/>moveToward target"]
        
        HomingCheck --> FindTarget
        FindTarget --> RotateVel
    end
```

### Homing Behavior
- **Target selection:** `Units.closestTarget()` within `homingRange` [core/src/mindustry/entities/bullet/BulletType.java:708-713]().
- **Rotation:** Gradually rotates velocity vector towards target angle based on `homingPower` [core/src/mindustry/entities/bullet/BulletType.java:723]().

### Weaving and Rotation
- `weaveMag`: Amplitude of sine wave rotation per tick [core/src/mindustry/entities/bullet/BulletType.java:163]().
- `weaveScale`: Period of sine wave [core/src/mindustry/entities/bullet/BulletType.java:165]().
- `rotateSpeed`: Constant angular velocity per tick [core/src/mindustry/entities/bullet/BulletType.java:169]().

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:680-780]()

---

## Collision and Hit Detection

Bullet collision uses quadtree queries for entity collisions and tile raycasting for building collisions.

### Sticky Bullets
Sticky bullets attach to targets instead of dealing damage on collision.
- **Update:** Bullet follows target movement and rotation [core/src/mindustry/entities/comp/BulletComp.java:131-143]().
- **Lifetime:** Extended by `stickyExtraLifetime` [core/src/mindustry/entities/bullet/BulletType.java:274]().

### Pierce System
- **Tracking:** `collided` IntSeq stores hit entity IDs to prevent multiple hits on the same entity [core/src/mindustry/entities/comp/BulletComp.java:55]().
- **Damage reduction:** `pierceDamageFactor` reduces damage after each pierce [core/src/mindustry/entities/bullet/BulletType.java:59]().

### Under-Building Logic
Buildings with `underBullets = true` can let bullets pass underneath unless directly targeted [core/src/mindustry/world/Block.java:118]().
- **Hit logic:** Checks if the bullet was specifically aimed at the tile or if `hitUnder` is true [core/src/mindustry/entities/comp/BulletComp.java:208-221]().

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:112-306](), [core/src/mindustry/world/Block.java:118]()

---

## Bullet Creation and Spawning

Bullets are created through multiple overloaded `create()` methods on `BulletType`.

Title: Bullet Creation Hierarchy
```mermaid
graph TD
    Simplest["create(Teamc owner, x, y, angle)"]
    WithTeam["create(Entityc owner, Team team,<br/>x, y, angle)"]
    WithVelScale["create(..., velocityScl)"]
    WithLifeScale["create(..., velocityScl, lifetimeScl)"]
    Full["create(owner, shooter, team, x, y,<br/>angle, damage, velScl, lifeScl,<br/>data, mover, aimX, aimY, target)"]
    
    Simplest --> WithTeam
    WithTeam --> WithVelScale
    WithVelScale --> WithLifeScale
    WithLifeScale --> Full
    
    Full -.-> |"handles"| SpawnUnit["spawnUnit spawning"]
    Full -.-> |"handles"| Randomization["velocity/lifetime randomization"]
```

### Special Creation Features
- **Unit Spawning:** If `spawnUnit != null`, a unit is spawned instead of a bullet [core/src/mindustry/entities/bullet/BulletType.java:852-859]().
- **Random Scaling:** Velocity and lifetime are randomized based on `velocityScaleRand` and `lifeScaleRand` ranges [core/src/mindustry/entities/bullet/BulletType.java:866-867]().

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:825-923]()

---

## Content Integration

Bullets are registered content types accessible through the global content system.

### Internal Bullets
The `Bullets` class defines special internal bullets used by the engine [core/src/mindustry/content/Bullets.java:10-53]():
- `damageLightning`: Used by the `Lightning` entity system.
- `fireball`: Used for fire spread in explosions.

**Sources:** [core/src/mindustry/content/Bullets.java:10-53](), [core/src/mindustry/entities/bullet/BulletType.java:368-377]()

---

# Page: Damage System

# Damage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/StatusEffects.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/FireComp.java
- core/src/mindustry/entities/comp/HealthComp.java
- core/src/mindustry/entities/comp/ShieldComp.java
- core/src/mindustry/entities/comp/StatusComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/StatusEffect.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/type/weapons/PointDefenseWeapon.java
- core/src/mindustry/type/weapons/RepairBeamWeapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/PointDefenseTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java
- core/src/mindustry/world/blocks/defense/turrets/TractorBeamTurret.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/units/RepairTurret.java
- core/src/mindustry/world/meta/Stat.java
- core/src/mindustry/world/meta/StatUnit.java
- gradle.properties

</details>



## Purpose and Scope

The Damage System handles all damage calculation, application, and collision detection in Mindustry. It provides utility methods for dealing damage in various patterns (area, line, point), manages collision detection between projectiles and targets, and applies damage modifiers based on armor, team rules, and bullet properties.

For information about bullet projectiles and their lifecycle, see Bullet and Projectile System. For turrets and weapons that create damage-dealing projectiles, see Turrets and Weapons.

## System Overview

```mermaid
graph TB
    subgraph "Bullet Creation"
        BulletType["BulletType<br/>(damage, splashDamage, etc.)"]
        Weapon["Weapon.shoot()"]
        Turret["Turret.update()"]
    end
    
    subgraph "Collision Detection"
        BulletComp["BulletComp.update()"]
        Raycast["tileRaycast()"]
        QuadTree["QuadTree collision"]
        Collides["collides() check"]
    end
    
    subgraph "Damage Application"
        DamageUtil["Damage utility class"]
        AreaDamage["damage() - area"]
        LineDamage["collideLine() - line"]
        PointDamage["collidePoint() - point"]
    end
    
    subgraph "Damage Calculation"
        Modifiers["Damage modifiers"]
        Armor["applyArmor()"]
        TeamRules["state.rules.unitDamage()"]
        BuildingMult["buildingDamageMultiplier"]
    end
    
    subgraph "Target Response"
        UnitDamage["Unit.damage()"]
        BuildingDamage["Building.damage()"]
        HealthDecrease["Health reduction"]
        StatusEffect["Status application"]
    end
    
    Weapon --> BulletType
    Turret --> BulletType
    BulletType --> BulletComp
    
    BulletComp --> Raycast
    BulletComp --> QuadTree
    QuadTree --> Collides
    Raycast --> Collides
    
    Collides --> DamageUtil
    DamageUtil --> AreaDamage
    DamageUtil --> LineDamage
    DamageUtil --> PointDamage
    
    AreaDamage --> Modifiers
    LineDamage --> Modifiers
    PointDamage --> Modifiers
    
    Modifiers --> Armor
    Modifiers --> TeamRules
    Modifiers --> BuildingMult
    
    Armor --> UnitDamage
    TeamRules --> UnitDamage
    BuildingMult --> BuildingDamage
    
    UnitDamage --> HealthDecrease
    BuildingDamage --> HealthDecrease
    UnitDamage --> StatusEffect
```

**Sources:** [core/src/mindustry/entities/Damage.java:1-670](), [core/src/mindustry/entities/bullet/BulletType.java:1-1043](), [core/src/mindustry/entities/comp/BulletComp.java:1-339]()

## Core Damage Utility Class

The `Damage` class [core/src/mindustry/entities/Damage.java:24-670]() provides static utility methods for applying damage in various patterns. It maintains internal state for collision tracking and uses optimized spatial data structures.

### Damage Application Methods

```mermaid
graph LR
    subgraph "Damage Utility Methods"
        DamageClass["Damage class"]
        
        subgraph "Area Damage"
            AreaMethod["damage(team, x, y, radius, damage)"]
            TileDamage["tileDamage(team, x, y, radius, damage)"]
            CompleteDamage["completeDamage(team, x, y, radius, damage)"]
        end
        
        subgraph "Line Damage"
            CollideLine["collideLine(bullet, team, x, y, angle, length)"]
            CollideLaser["collideLaser(bullet, length, large, laser, pierceCap)"]
            FindLength["findLength(bullet, length, laser, pierceCap)"]
        end
        
        subgraph "Point Damage"
            CollidePoint["collidePoint(bullet, team, effect, x, y)"]
            Linecast["linecast(bullet, x, y, angle, length)"]
        end
        
        subgraph "Special Effects"
            StatusMethod["status(team, x, y, radius, effect, duration)"]
            DynamicExplosion["dynamicExplosion(x, y, flammability, explosiveness, power, radius)"]
            CreateIncend["createIncend(x, y, range, amount)"]
            Suppression["applySuppression(team, x, y, range, reload)"]
        end
    end
    
    DamageClass --> AreaMethod
    DamageClass --> CollideLine
    DamageClass --> CollidePoint
    DamageClass --> StatusMethod
```

**Sources:** [core/src/mindustry/entities/Damage.java:24-670]()

### Key Damage Methods

| Method | Purpose | Key Parameters | Usage Pattern |
|--------|---------|----------------|---------------|
| `damage()` | Area damage to enemies | `team`, `x`, `y`, `radius`, `damage` | Explosions, splash damage [core/src/mindustry/entities/Damage.java:456-542]() |
| `collideLine()` | Line damage (lasers) | `bullet`, `team`, `angle`, `length`, `pierceCap` | Laser beams, railguns [core/src/mindustry/entities/Damage.java:232-331]() |
| `collidePoint()` | Point damage at location | `bullet`, `team`, `x`, `y` | Point lasers, instantaneous hits [core/src/mindustry/entities/Damage.java:337-363]() |
| `tileDamage()` | Raycast damage to buildings | `team`, `x`, `y`, `radius`, `damage` | Building-specific area damage [core/src/mindustry/entities/Damage.java:544-628]() |
| `status()` | Apply status without damage | `team`, `x`, `y`, `radius`, `effect`, `duration` | Status application areas [core/src/mindustry/entities/Damage.java:472-487]() |
| `applyArmor()` | Calculate armored damage | `damage`, `armor` | Armor reduction [core/src/mindustry/entities/Damage.java:650-652]() |

**Sources:** [core/src/mindustry/entities/Damage.java:456-652]()

### Internal State Management

The `Damage` class maintains several static data structures for collision tracking and calculation optimization:

```java
private static final IntSet collidedBlocks = new IntSet();
private static final IntFloatMap damages = new IntFloatMap();
private static final Seq<Collided> collided = new Seq<>();
private static final Seq<Building> builds = new Seq<>();
private static final FloatSeq distances = new FloatSeq();
```

These structures are reused across calls to minimize garbage collection [core/src/mindustry/entities/Damage.java:27-40]().

**Sources:** [core/src/mindustry/entities/Damage.java:27-40]()

## Bullet Damage Properties

The `BulletType` class [core/src/mindustry/entities/bullet/BulletType.java:28-1043]() defines comprehensive damage-related properties that control how projectiles deal damage.

### Core Damage Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `damage` | float | 1f | Direct damage dealt on hit [core/src/mindustry/entities/bullet/BulletType.java:41]() |
| `splashDamage` | float | 0f | Damage dealt in splash radius [core/src/mindustry/entities/bullet/BulletType.java:109]() |
| `splashDamageRadius` | float | -1f | Radius of splash damage effect [core/src/mindustry/entities/bullet/BulletType.java:282]() |
| `buildingDamageMultiplier` | float | 1f | Multiplier for building damage [core/src/mindustry/entities/bullet/BulletType.java:99]() |
| `shieldDamageMultiplier` | float | 1f | Multiplier for shield damage [core/src/mindustry/entities/bullet/BulletType.java:101]() |
| `pierceArmor` | boolean | false | Whether to ignore unit armor [core/src/mindustry/entities/bullet/BulletType.java:174]() |
| `maxDamageFraction` | float | -1f | Limit damage to fraction of max health [core/src/mindustry/entities/bullet/BulletType.java:61]() |

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:39-101](), [core/src/mindustry/entities/bullet/BulletType.java:174]()

### Pierce Mechanics

Pierce allows bullets to pass through multiple targets:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `pierce` | boolean | false | Whether bullet pierces units [core/src/mindustry/entities/bullet/BulletType.java:53]() |
| `pierceBuilding` | boolean | false | Whether bullet pierces buildings [core/src/mindustry/entities/bullet/BulletType.java:55]() |
| `pierceCap` | int | -1 | Maximum pierce count (-1 = infinite) [core/src/mindustry/entities/bullet/BulletType.java:57]() |
| `pierceDamageFactor` | float | 0f | Damage reduction per pierce [core/src/mindustry/entities/bullet/BulletType.java:59]() |
| `removeAfterPierce` | boolean | true | Remove bullet when pierce cap exceeded [core/src/mindustry/entities/bullet/BulletType.java:63]() |

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:52-63]()

### Healing Properties

Bullets can heal friendly buildings instead of damaging:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `healPercent` | float | 0f | Percentage of max health healed [core/src/mindustry/entities/bullet/BulletType.java:158]() |
| `healAmount` | float | 0f | Flat amount of health healed [core/src/mindustry/entities/bullet/BulletType.java:160]() |
| `lifesteal` | float | 0f | Fraction of damage dealt healed to shooter [core/src/mindustry/entities/bullet/BulletType.java:162]() |

The method `heals()` returns true if either `healPercent > 0` or `healAmount > 0` [core/src/mindustry/entities/bullet/BulletType.java:417-419]().

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:158-162](), [core/src/mindustry/entities/bullet/BulletType.java:417-419]()

### Status Effects

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `status` | StatusEffect | none | Status effect applied on hit [core/src/mindustry/entities/bullet/BulletType.java:117]() |
| `statusDuration` | float | 60*8f | Duration of status effect (ticks) [core/src/mindustry/entities/bullet/BulletType.java:119]() |

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:117-119]()

## Collision Detection

Collision detection determines when and where bullets interact with targets. The system uses a combination of quadtrees, raycasting, and hitbox testing.

```mermaid
graph TB
    subgraph "Collision Entry Points"
        BulletUpdate["BulletComp.update()"]
        TileCheck["collidesTiles check"]
        EntityCheck["collides check"]
    end
    
    subgraph "Tile Collision"
        TileRaycast["tileRaycast(x1, y1, x2, y2)"]
        BuildingCheck["world.build(x, y)"]
        UnderBuildCheck["checkUnderBuild()"]
        CollideFloor["collideFloor check"]
        CollideTerrain["collideTerrain check"]
    end
    
    subgraph "Entity Collision"
        QuadTreeQuery["QuadTree.getCollisions()"]
        CollidesMethod["collides(other)"]
        TeamCheck["team != other.team"]
        AirGroundCheck["collidesAir/collidesGround"]
        HasCollided["hasCollided(id) pierce check"]
    end
    
    subgraph "Collision Response"
        CollisionMethod["collision(other, x, y)"]
        HitMethod["type.hit(bullet, x, y)"]
        HitEntity["hitEntity(bullet, entity, health)"]
        HitTile["hitTile(bullet, build, x, y, health, direct)"]
        HandlePierce["handlePierce(bullet, health, x, y)"]
    end
    
    BulletUpdate --> TileCheck
    BulletUpdate --> EntityCheck
    
    TileCheck --> TileRaycast
    TileRaycast --> BuildingCheck
    BuildingCheck --> UnderBuildCheck
    BuildingCheck --> CollideFloor
    BuildingCheck --> CollideTerrain
    
    EntityCheck --> QuadTreeQuery
    QuadTreeQuery --> CollidesMethod
    CollidesMethod --> TeamCheck
    CollidesMethod --> AirGroundCheck
    CollidesMethod --> HasCollided
    
    TileRaycast --> CollisionMethod
    CollidesMethod --> CollisionMethod
    
    CollisionMethod --> HitMethod
    HitMethod --> HitEntity
    HitMethod --> HitTile
    HitEntity --> HandlePierce
    HitTile --> HandlePierce
```

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:112-141](), [core/src/mindustry/entities/comp/BulletComp.java:154-195](), [core/src/mindustry/entities/comp/BulletComp.java:223-306]()

### Collision Checks

The `collides()` method [core/src/mindustry/entities/comp/BulletComp.java:112-116]() determines if a bullet can collide with a target:

```java
public boolean collides(Hitboxc other){
    return type.collides && (other instanceof Teamc t && t.team() != team)
        && !(other instanceof Unit f && !f.checkTarget(type.collidesAir, type.collidesGround))
        && !(type.pierce && hasCollided(other.id())) && stickyTarget == null;
}
```

**Collision Flags:**

| Property | Purpose |
|----------|---------|
| `collides` | Master toggle for collision [core/src/mindustry/entities/bullet/BulletType.java:131]() |
| `collidesAir` | Collide with flying units [core/src/mindustry/entities/bullet/BulletType.java:129]() |
| `collidesGround` | Collide with ground units [core/src/mindustry/entities/bullet/BulletType.java:129]() |
| `collidesTiles` | Collide with buildings [core/src/mindustry/entities/bullet/BulletType.java:125]() |
| `collidesTeam` | Collide with same-team entities [core/src/mindustry/entities/bullet/BulletType.java:127]() |
| `collideFloor` | Collide with non-surface floors [core/src/mindustry/entities/bullet/BulletType.java:133]() |
| `collideTerrain` | Collide with static walls [core/src/mindustry/entities/bullet/BulletType.java:135]() |

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:112-116](), [core/src/mindustry/entities/bullet/BulletType.java:125-135]()

### Tile Raycasting

The `tileRaycast()` method [core/src/mindustry/entities/comp/BulletComp.java:223-306]() uses a Bresenham line algorithm to check tiles along the bullet's path. This optimized implementation avoids lambda allocations:

1. Iterate through tiles from `(x1, y1)` to `(x2, y2)`
2. Check for building collision at each tile
3. Validate with `checkUnderBuild()` for bullets targeting specific tiles
4. Handle collision response or continue if piercing

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:223-306]()

### Entity Collision via QuadTree

Entity collision queries the team's quadtree structure [core/src/mindustry/entities/comp/BulletComp.java:57-64]():

```java
public void getCollisions(Cons<QuadTree> consumer){
    Seq<TeamData> data = state.teams.present;
    for(int i = 0; i < data.size; i++){
        if(data.items[i].team != team){
            consumer.get(data.items[i].tree());
        }
    }
}
```

This queries all enemy teams' spatial indices for potential collision targets.

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:57-64]()

## Damage Application Flow

```mermaid
graph TB
    subgraph "Hit Detection"
        Collision["collision() triggered"]
        HitCall["type.hit(bullet, x, y)"]
    end
    
    subgraph "Hit Processing"
        HitEntity["hitEntity(bullet, entity, health)"]
        HitTile["hitTile(bullet, build, x, y, health, direct)"]
        
        subgraph "Entity Hit"
            MaxDamage["Apply maxDamageFraction cap"]
            Lifesteal["Apply lifesteal to owner"]
            DamagePierce["damagePierce() if pierceArmor"]
            DamageNormal["damage() otherwise"]
            Knockback["Apply impulse knockback"]
            StatusApply["Apply status effect"]
            UnitDamageEvent["Fire UnitDamageEvent"]
        end
        
        subgraph "Building Hit"
            MakeFire["Create fire if makeFire"]
            HealCheck["Check if heals()"]
            HealBuilding["heal() if same team"]
            DamageBuilding["damage() if enemy"]
        end
    end
    
    subgraph "Secondary Effects"
        CreateSplash["createSplashDamage()"]
        CreateFrags["createFrags()"]
        CreateIncend["createIncend()"]
        CreatePuddles["createPuddles()"]
        CreateUnits["createUnits()"]
        Lightning["Create lightning"]
        Suppression["Apply suppression"]
    end
    
    subgraph "Pierce Handling"
        HandlePierceCall["handlePierce(bullet, health, x, y)"]
        SubtractDamage["damage -= health * pierceDamageFactor"]
        CheckRemove["Remove if damage <= 0"]
    end
    
    Collision --> HitCall
    HitCall --> HitEntity
    HitCall --> HitTile
    
    HitEntity --> MaxDamage
    MaxDamage --> Lifesteal
    Lifesteal --> DamagePierce
    Lifesteal --> DamageNormal
    DamagePierce --> Knockback
    DamageNormal --> Knockback
    Knockback --> StatusApply
    StatusApply --> UnitDamageEvent
    
    HitTile --> MakeFire
    MakeFire --> HealCheck
    HealCheck --> HealBuilding
    HealCheck --> DamageBuilding
    
    HitCall --> CreateSplash
    HitCall --> CreateFrags
    HitCall --> CreateIncend
    HitCall --> CreatePuddles
    HitCall --> CreateUnits
    HitCall --> Lightning
    HitCall --> Suppression
    
    HitEntity --> HandlePierceCall
    HitTile --> HandlePierceCall
    HandlePierceCall --> SubtractDamage
    SubtractDamage --> CheckRemove
```

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:449-488](), [core/src/mindustry/entities/bullet/BulletType.java:427-447](), [core/src/mindustry/entities/bullet/BulletType.java:508-539]()

### Hit Entity Process

When a bullet hits a unit [core/src/mindustry/entities/bullet/BulletType.java:449-488]():

1. **Damage Capping:** If `maxDamageFraction > 0`, limit damage to fraction of max health plus shield [core/src/mindustry/entities/bullet/BulletType.java:455-462]()
2. **Lifesteal:** If `lifesteal > 0`, heal shooter by fraction of actual damage dealt [core/src/mindustry/entities/bullet/BulletType.java:463-466]()
3. **Damage Application:** Apply damage via `damagePierce()` if `pierceArmor` is true, otherwise use `damage()` [core/src/mindustry/entities/bullet/BulletType.java:467-471]()
4. **Knockback:** Apply impulse in bullet direction (or opposite if `impact` is true) [core/src/mindustry/entities/bullet/BulletType.java:475-477]()
5. **Status Effect:** Apply status for duration [core/src/mindustry/entities/bullet/BulletType.java:478]()
6. **Event Firing:** Fire `UnitDamageEvent` and `UnitBulletDestroyEvent` [core/src/mindustry/entities/bullet/BulletType.java:480-485]()

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:449-488]()

### Hit Building Process

When a bullet hits a building [core/src/mindustry/entities/bullet/BulletType.java:427-447]():

1. **Fire Creation:** If `makeFire` is true and enemy building, create fire [core/src/mindustry/entities/bullet/BulletType.java:428-430]()
2. **Healing:** If `heals()` returns true and same team, heal building [core/src/mindustry/entities/bullet/BulletType.java:432-437]()
3. **Damage:** If enemy building and `direct` is true, apply damage with lifesteal [core/src/mindustry/entities/bullet/BulletType.java:437-444]()
4. **Pierce Handling:** Call `handlePierce()` to reduce bullet damage [core/src/mindustry/entities/bullet/BulletType.java:446]()

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:427-447]()

## Damage Modifiers and Calculations

```mermaid
graph LR
    subgraph "Base Damage"
        BulletDamage["bullet.damage"]
        TypeDamage["type.damage"]
    end
    
    subgraph "Team Modifiers"
        TeamMult["damageMultiplier(bullet)"]
        UnitOwner["owner is Unit → damageMultiplier() * unitDamage()"]
        BuildingOwner["owner is Building → blockDamage()"]
    end
    
    subgraph "Target Type Modifiers"
        BuildingMult["buildingDamageMultiplier"]
        ShieldMult["shieldDamageMultiplier"]
    end
    
    subgraph "Armor Calculation"
        ArmorCheck["Target has armor?"]
        ApplyArmor["applyArmor(damage, armor)"]
        MinDamage["max(damage - armor, minArmorDamage * damage)"]
    end
    
    subgraph "Special Modifiers"
        PierceArmor["pierceArmor → damagePierce()"]
        MaxDamageFrac["maxDamageFraction cap"]
        ScaledSplash["scaledSplashDamage for hitbox size"]
    end
    
    subgraph "Final Damage"
        ApplyDamage["Apply to health"]
    end
    
    BulletDamage --> TeamMult
    TypeDamage --> TeamMult
    TeamMult --> UnitOwner
    TeamMult --> BuildingOwner
    
    UnitOwner --> BuildingMult
    BuildingOwner --> BuildingMult
    BuildingMult --> ShieldMult
    
    ShieldMult --> ArmorCheck
    ArmorCheck -->|Has armor| ApplyArmor
    ApplyArmor --> MinDamage
    ArmorCheck -->|No armor| PierceArmor
    MinDamage --> PierceArmor
    
    PierceArmor --> MaxDamageFrac
    MaxDamageFrac --> ScaledSplash
    ScaledSplash --> ApplyDamage
```

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:501-506](), [core/src/mindustry/entities/Damage.java:643-652]()

### Damage Multiplier Calculation

The `damageMultiplier()` method [core/src/mindustry/entities/bullet/BulletType.java:501-506]() calculates team-based damage scaling:

```java
public float damageMultiplier(Bullet b){
    if(b.owner instanceof Unit u) return u.damageMultiplier() * state.rules.unitDamage(b.team);
    if(b.owner instanceof Building) return state.rules.blockDamage(b.team);
    return 1f;
}
```

This multiplier affects splash damage [core/src/mindustry/entities/bullet/BulletType.java:558]() and is applied during damage calculations.

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:501-506](), [core/src/mindustry/entities/bullet/BulletType.java:558]()

### Armor Application

Armor reduces incoming damage using `applyArmor()` [core/src/mindustry/entities/Damage.java:650-652]():

```java
public static float applyArmor(float damage, float armor){
    return Math.max(damage - armor, minArmorDamage * damage);
}
```

The `minArmorDamage` constant ensures armor never reduces damage below a minimum fraction. Bullets with `pierceArmor = true` bypass this by calling `damagePierce()` instead [core/src/mindustry/entities/bullet/BulletType.java:467-471]().

**Sources:** [core/src/mindustry/entities/Damage.java:650-652](), [core/src/mindustry/entities/bullet/BulletType.java:467-471]()

### Building Damage Calculation

Buildings receive modified damage through `buildingDamage()` [core/src/mindustry/entities/bullet/BulletType.java:624-626]():

```java
public float buildingDamage(Bullet b){
    return b.damage() * buildingDamageMultiplier;
}
```

This multiplier is applied in area damage calculations [core/src/mindustry/entities/Damage.java:537-540]() for building-specific damage scaling.

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:624-626](), [core/src/mindustry/entities/Damage.java:537-540]()

### Area Damage Falloff

The `calculateDamage()` method [core/src/mindustry/entities/Damage.java:643-647]() applies distance-based falloff for area damage:

```java
private static float calculateDamage(float dist, float radius, float damage){
    float falloff = 0.4f;
    float scaled = radius <= 0.00001f ? 1f : Mathf.lerp(1f - dist / radius, 1f, falloff);
    return damage * scaled;
}
```

The falloff constant (0.4) means that even at the edge of the radius, damage is reduced to 40% rather than 0%.

**Sources:** [core/src/mindustry/entities/Damage.java:643-647]()

## Pierce Mechanics

Pierce allows bullets to pass through multiple targets while optionally reducing damage.

```mermaid
graph TB
    subgraph "Pierce Configuration"
        PierceFlag["pierce = true"]
        PierceCap["pierceCap (max targets)"]
        PierceFactor["pierceDamageFactor (damage reduction)"]
        RemoveAfter["removeAfterPierce (auto-remove)"]
    end
    
    subgraph "Collision Tracking"
        CollidedSeq["collided IntSeq"]
        HasCollided["hasCollided(id) check"]
        AddId["collided.add(id)"]
    end
    
    subgraph "Pierce Damage Reduction"
        HandlePierce["handlePierce(bullet, health, x, y)"]
        CalcSub["sub = health * pierceDamageFactor"]
        ReduceDamage["bullet.damage -= min(bullet.damage, sub)"]
        CheckZero["bullet.damage <= 0?"]
    end
    
    subgraph "Pierce Removal"
        CapCheck["collided.size >= pierceCap?"]
        RemoveCheck["removeAfterPierce?"]
        RemoveBullet["Remove bullet"]
    end
    
    PierceFlag --> CollidedSeq
    PierceCap --> CapCheck
    PierceFactor --> HandlePierce
    RemoveAfter --> RemoveCheck
    
    CollidedSeq --> HasCollided
    HasCollided -->|Not hit| AddId
    
    AddId --> HandlePierce
    HandlePierce --> CalcSub
    CalcSub --> ReduceDamage
    ReduceDamage --> CheckZero
    
    CapCheck --> RemoveCheck
    RemoveCheck --> RemoveBullet
    CheckZero -->|Yes| RemoveBullet
```

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:53-63](), [core/src/mindustry/entities/bullet/BulletType.java:490-499](), [core/src/mindustry/entities/comp/BulletComp.java:30-51]()

### Pierce Tracking

Each bullet maintains an `IntSeq` of collided entity IDs [core/src/mindustry/entities/comp/BulletComp.java:30]():

```java
IntSeq collided = new IntSeq(6);
```

The `hasCollided(id)` method [core/src/mindustry/entities/comp/BulletComp.java:101-103]() checks if an entity was already hit. During collision [core/src/mindustry/entities/comp/BulletComp.java:136](), piercing bullets add the ID to prevent duplicate hits.

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:30](), [core/src/mindustry/entities/comp/BulletComp.java:101-103](), [core/src/mindustry/entities/comp/BulletComp.java:136]()

### Damage Reduction Per Pierce

The `handlePierce()` method [core/src/mindustry/entities/bullet/BulletType.java:490-499]() reduces bullet damage after each hit:

```java
public void handlePierce(Bullet b, float initialHealth, float x, float y){
    float sub = Mathf.zero(pierceDamageFactor) ? 0f : Math.max(initialHealth * pierceDamageFactor, 0);
    b.damage -= Float.isNaN(sub) ? b.damage : Math.min(b.damage, sub);
    
    if(removeAfterPierce && b.damage <= 0){
        b.hit = true;
        b.remove();
    }
}
```

The damage reduction is proportional to the target's health multiplied by `pierceDamageFactor`.

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:490-499]()

### Pierce Cap Enforcement

Bullets are removed when they exceed `pierceCap` [core/src/mindustry/entities/comp/BulletComp.java:186-189]():

```java
if(type.removeAfterPierce && type.pierceCap != -1 && collided.size >= type.pierceCap){
    hit = true;
    remove();
}
```

This check happens in the update loop after collision processing.

**Sources:** [core/src/mindustry/entities/comp/BulletComp.java:186-189]()

## Splash Damage

Splash damage deals area-of-effect damage around the impact point.

### Splash Damage Properties

| Property | Type | Purpose |
|----------|------|---------|
| `splashDamage` | float | Damage dealt in radius [core/src/mindustry/entities/bullet/BulletType.java:109]() |
| `splashDamageRadius` | float | Radius of splash effect [core/src/mindustry/entities/bullet/BulletType.java:282]() |
| `splashDamagePierce` | boolean | Whether splash pierces tiles [core/src/mindustry/entities/bullet/BulletType.java:284]() |
| `scaledSplashDamage` | boolean | Scale by unit hitbox size [core/src/mindustry/entities/bullet/BulletType.java:111]() |

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:109-111](), [core/src/mindustry/entities/bullet/BulletType.java:282-284]()

### Splash Damage Application

The `createSplashDamage()` method [core/src/mindustry/entities/bullet/BulletType.java:556-575]() applies splash damage when called from `hit()`:

```java
public void createSplashDamage(Bullet b, float x, float y){
    if(splashDamageRadius > 0 && !b.absorbed){
        Damage.damage(b.team, x, y, splashDamageRadius, splashDamage * b.damageMultiplier(), 
            splashDamagePierce, collidesAir, collidesGround, scaledSplashDamage, b);
        
        if(status != StatusEffects.none){
            Damage.status(b.team, x, y, splashDamageRadius, status, statusDuration, 
                collidesAir, collidesGround);
        }
        
        if(heals()){
            // Heal friendly buildings in radius
        }
        
        if(makeFire){
            // Create fires on enemy buildings
        }
    }
}
```

The damage is scaled by `damageMultiplier()` and respects the `collidesAir` and `collidesGround` flags.

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:556-575]()

## Continuous Damage

Continuous damage applies damage repeatedly over the bullet's lifetime, used for beam weapons.

### Continuous Bullet Types

Continuous bullets (like those from Meltdown or Repair turrets) apply damage at intervals:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `damageInterval` | float | 5f | Ticks between damage application |
| `continuous` | boolean | true | Whether to apply damage continuously |

**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:36-155]()

## Special Damage Types

### Lightning Damage

Lightning is created via the `Lightning` utility class, spawning chain lightning effects:

```java
for(int i = 0; i < lightning; i++){
    Lightning.create(b, lightningColor, lightningDamage < 0 ? damage : lightningDamage, 
        b.x, b.y, b.rotation() + Mathf.range(lightningCone/2) + lightningAngle, 
        lightningLength + Mathf.random(lightningLengthRand));
}
```

Lightning properties include `lightning` (count), `lightningLength`, `lightningDamage`, `lightningColor`, and `lightningCone` [core/src/mindustry/entities/bullet/BulletType.java:311-327]().

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:536-538](), [core/src/mindustry/entities/bullet/BulletType.java:311-327]()

### Fragmentation Damage

Fragmentation spawns child bullets on hit or despawn. The `createFrags()` method [core/src/mindustry/entities/bullet/BulletType.java:577-586]() creates multiple fragment bullets:

```java
public void createFrags(Bullet b, float x, float y){
    if(fragBullet != null && (fragOnAbsorb || !b.absorbed) && 
       !(b.frags >= pierceFragCap && pierceFragCap > 0)){
        for(int i = 0; i < fragBullets; i++){
            float len = Mathf.random(fragOffsetMin, fragOffsetMax);
            float a = b.rotation() + Mathf.range(fragRandomSpread / 2) + fragAngle + 
                      fragSpread * i - (fragBullets - 1) * fragSpread / 2f;
            fragBullet.create(b, x + Angles.trnsx(a, len), y + Angles.trnsy(a, len), a, 
                Mathf.random(fragVelocityMin, fragVelocityMax), 
                Mathf.random(fragLifeMin, fragLifeMax));
        }
        b.frags++;
    }
}
```

Fragment properties include `fragBullet`, `fragBullets` (count), `fragAngle`, `fragSpread`, `fragRandomSpread`, and velocity/lifetime ranges [core/src/mindustry/entities/bullet/BulletType.java:185-203]().

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:577-586](), [core/src/mindustry/entities/bullet/BulletType.java:185-203]()

### Incendiary Damage

Fire creation uses `createIncend()` [core/src/mindustry/entities/bullet/BulletType.java:541-545]():

```java
public void createIncend(Bullet b, float x, float y){
    if(incendChance > 0 && Mathf.chance(incendChance)){
        Damage.createIncend(x, y, incendSpread, incendAmount);
    }
}
```

The `Damage.createIncend()` utility [core/src/mindustry/entities/Damage.java:135-144]() randomly places fire tiles around the location.

**Sources:** [core/src/mindustry/entities/bullet/BulletType.java:541-545](), [core/src/mindustry/entities/Damage.java:135-144]()

### Suppression

Heal suppression prevents buildings from being healed for a duration. The `applySuppression()` method [core/src/mindustry/entities/Damage.java:42-71]() applies suppression to buildings in a radius:

```java
public static void applySuppression(Team team, float x, float y, float range, float reload, 
                                   float maxDelay, float applyParticleChance, 
                                   @Nullable Position source, Color effectColor){
    builds.clear();
    indexer.eachBlock(null, x, y, range, build -> build.team != team, build -> {
        float prev = build.healSuppressionTime;
        build.applyHealSuppression(reload + 1f, effectColor);
        
        if(build.wasRecentlyHealed(60f * 12f) || build.block.suppressable){
            if(!headless && prev - Time.time <= reload/2f){
                builds.add(build);
            }
        }
    });
}
```

Bullets apply suppression via `suppressionRange`, `suppressionDuration`, and `suppressionEffectChance` [core/src/mindustry/entities/bullet/BulletType.java:302-310]().

**Sources:** [core/src/mindustry/entities/Damage.java:42-71](), [core/src/mindustry/entities/bullet/BulletType.java:302-310](), [core/src/mindustry/entities/bullet/BulletType.java:529-532]()

### Dynamic Explosions

The `dynamicExplosion()` method [core/src/mindustry/entities/Damage.java:73-133]() creates complex explosions based on material properties:

```java
public static void dynamicExplosion(float x, float y, float flammability, float explosiveness, 
                                   float power, float radius, boolean damage, boolean fire, 
                                   @Nullable Team ignoreTeam, Effect explosionFx, float baseShake){
    if(damage){
        // Create lightning based on power
        for(int i = 0; i < Mathf.clamp(power / 700, 0, 8); i++){
            int length = 5 + Mathf.clamp((int)(Mathf.pow(power, 0.98f) / 500), 1, 18);
            Time.run(i * 0.8f + Mathf.random(4f), 
                () -> Lightning.create(Team.derelict, Pal.power, 3 + Mathf.pow(power, 0.35f), 
                      x, y, Mathf.random(360f), length + Mathf.range(2)));
        }
        
        // Create fireballs based on flammability
        if(fire){
            for(int i = 0; i < Mathf.clamp(flammability / 4, 0, 30); i++){
                Time.run(i / 2f, () -> Call.createBullet(Bullets.fireball, Team.derelict, 
                         x, y, Mathf.random(360f), Bullets.fireball.damage, 1, 1));
            }
        }
    }
}
```

This is used for reactor explosions, incendiary material detonations, and complex multi-stage damage effects.

**Sources:** [core/src/mindustry/entities/Damage.java:73-133]()

---

# Page: Turrets and Weapons

# Turrets and Weapons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/StatusEffects.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/HealthComp.java
- core/src/mindustry/entities/comp/ShieldComp.java
- core/src/mindustry/entities/comp/StatusComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/part/DrawPart.java
- core/src/mindustry/entities/part/FlarePart.java
- core/src/mindustry/entities/part/HaloPart.java
- core/src/mindustry/entities/part/RegionPart.java
- core/src/mindustry/entities/part/ShapePart.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/StatusEffect.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/type/weapons/PointDefenseWeapon.java
- core/src/mindustry/type/weapons/RepairBeamWeapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/BuildTurret.java
- core/src/mindustry/world/blocks/defense/turrets/BaseTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ContinuousLiquidTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ContinuousTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ItemTurret.java
- core/src/mindustry/world/blocks/defense/turrets/LaserTurret.java
- core/src/mindustry/world/blocks/defense/turrets/LiquidTurret.java
- core/src/mindustry/world/blocks/defense/turrets/PayloadAmmoTurret.java
- core/src/mindustry/world/blocks/defense/turrets/PointDefenseTurret.java
- core/src/mindustry/world/blocks/defense/turrets/PowerTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java
- core/src/mindustry/world/blocks/defense/turrets/TractorBeamTurret.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/units/RepairTurret.java
- core/src/mindustry/world/draw/DrawTurret.java
- core/src/mindustry/world/meta/Stat.java
- core/src/mindustry/world/meta/StatUnit.java
- core/src/mindustry/world/meta/StatValues.java
- gradle.properties

</details>



This page documents the turret block system and the weapon component system used by both turrets and units. Turrets are defensive blocks that automatically target and shoot at enemies. Weapons are reusable components that define shooting behavior for both turrets and units.

For information about bullets and projectiles fired by turrets/weapons, see [Bullet and Projectile System](#6.1). For damage calculation mechanics, see [Damage System](#6.2).

## Overview

The combat system separates targeting/shooting logic into two main abstractions:

- **Turrets**: Block entities ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:36]()) that provide structure, ammo management, and automated enemy detection.
- **Weapons**: Reusable components ([core/src/mindustry/type/Weapon.java:22]()) that define firing patterns, bullet types, and visual effects.

Units use the `Weapon` class directly via their `weapons` array ([core/src/mindustry/type/UnitType.java:232]()), while turret blocks may or may not use weapons depending on their implementation.

**Key Classes:**
- `Turret`: Base turret block class with targeting AI ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:36]()).
- `TurretBuild`: Building entity that executes turret logic ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:370]()).
- `Weapon`: Firing component used by units and some turrets ([core/src/mindustry/type/Weapon.java:22]()).
- `WeaponMount`: Runtime state for a weapon instance ([core/src/mindustry/entities/units/WeaponMount.java:8]()).
- `ShootPattern`: Defines bullet spray patterns ([core/src/mindustry/entities/pattern/ShootPattern.java:11]()).

## Turret Class Hierarchy

```mermaid
graph TB
    Block["Block<br/>(base block class)"]
    ReloadTurret["ReloadTurret<br/>reload timing logic"]
    Turret["Turret<br/>targeting & shooting"]
    ItemTurret["ItemTurret<br/>item ammo system"]
    LiquidTurret["LiquidTurret<br/>liquid ammo system"]
    PowerTurret["PowerTurret<br/>power consumption"]
    ContinuousTurret["ContinuousTurret<br/>continuous beam"]
    PointDefense["PointDefenseTurret<br/>anti-projectile"]
    TractorBeam["TractorBeamTurret<br/>pulls units"]
    
    Block --> ReloadTurret
    ReloadTurret --> Turret
    Turret --> ItemTurret
    Turret --> LiquidTurret
    Turret --> PowerTurret
    Turret --> ContinuousTurret
    Turret --> PointDefense
    Turret --> TractorBeam
```
**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:36](), [core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java:12](), [core/src/mindustry/world/blocks/defense/turrets/ItemTurret.java:14](), [core/src/mindustry/world/blocks/defense/turrets/PowerTurret.java:12]().

### Turret Base Class

The `Turret` class provides core turret functionality:

| Field | Type | Purpose |
|-------|------|---------|
| `targetInterval` | float | Ticks between target searches ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:42]()) |
| `maxAmmo` | int | Maximum ammo units stored ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:47]()) |
| `ammoPerShot` | int | Ammo consumed per shot ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:49]()) |
| `inaccuracy` | float | Bullet angle randomness in degrees ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:58]()) |
| `shootCone` | float | Max angle difference to shoot ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:64]()) |
| `shootX`, `shootY` | float | Bullet spawn offset ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:66]()) |
| `minRange` | float | Minimum firing range for artillery ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:74]()) |
| `shoot` | ShootPattern | Bullet spray pattern ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:86]()) |
| `targetAir`, `targetGround` | boolean | Target unit type filters ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:89-91]()) |
| `unitSort` | Sortf | Target prioritization function ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:107]()) |

**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:40-110]().

### TurretBuild Entity

Each turret block has a `TurretBuild` inner class that maintains runtime state:

```mermaid
graph LR
    TurretBuild["TurretBuild (Turret.java)"]
    
    TurretBuild --> rotation["rotation<br/>current angle"]
    TurretBuild --> reload["reload<br/>shot cooldown"]
    TurretBuild --> target["target<br/>current enemy"]
    TurretBuild --> wasShooting["wasShooting<br/>last frame state"]
    TurretBuild --> heat["heat<br/>visual effect"]
    TurretBuild --> curRecoil["curRecoil<br/>recoil animation"]
    
    TurretBuild --> updateTile["updateTile()<br/>main update loop"]
    TurretBuild --> findTarget["findTarget()<br/>enemy detection"]
    TurretBuild --> updateShooting["updateShooting()<br/>firing logic"]
    TurretBuild --> turnToTarget["turnToTarget()<br/>rotation"]
```
**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:370-500]().

## Weapon System

The `Weapon` class is a reusable shooting component used by both units and some advanced turrets.

### Weapon Configuration

```mermaid
graph TB
    Weapon["Weapon (Weapon.java)"]
    
    Weapon --> Visual["Visual Properties"]
    Weapon --> Behavior["Behavior Properties"]
    Weapon --> Mounting["Mounting Properties"]
    
    Visual --> name["name: sprite region"]
    Visual --> parts["parts: DrawPart[]"]
    Visual --> shootEffect["shootEffect: Effect"]
    
    Behavior --> bullet["bullet: BulletType"]
    Behavior --> reload["reload: float"]
    Behavior --> shoot["shoot: ShootPattern"]
    
    Mounting --> x["x, y: position offset"]
    Mounting --> mirror["mirror: bool (flip copy)"]
```
**Sources:** [core/src/mindustry/type/Weapon.java:22-150]().

### WeaponMount Runtime State

When a weapon is attached to a unit, a `WeaponMount` is created to track its state ([core/src/mindustry/entities/units/WeaponMount.java:8]()):

| Field | Type | Purpose |
|-------|------|---------|
| `reload` | float | Current reload timer ([core/src/mindustry/entities/units/WeaponMount.java:11]()) |
| `rotation` | float | Current weapon rotation ([core/src/mindustry/entities/units/WeaponMount.java:13]()) |
| `recoil` | float | Recoil animation offset ([core/src/mindustry/entities/units/WeaponMount.java:15]()) |
| `heat` | float | Heat buildup for visuals ([core/src/mindustry/entities/units/WeaponMount.java:17]()) |
| `target` | Position | Current aim point ([core/src/mindustry/entities/units/WeaponMount.java:23]()) |
| `shoot` | boolean | Whether shooting this frame ([core/src/mindustry/entities/units/WeaponMount.java:27]()) |

**Sources:** [core/src/mindustry/entities/units/WeaponMount.java:8-35]().

## Targeting System

Turrets use a multi-stage targeting algorithm to find enemies.

### Target Selection Flow

```mermaid
graph TD
    Start["updateTile()"]
    
    Start --> CheckInterval{"timer >= targetInterval?"}
    CheckInterval -->|Yes| FindTarget["findTarget()"]
    
    FindTarget --> ScanUnits["Units.bestTarget()"]
    ScanUnits --> ScanBuildings["Units.bestEnemy()"]
    
    ScanBuildings --> Complete["Set target"]
    Complete --> UpdateRotation["turnToTarget()"]
    
    UpdateRotation --> CheckShooting{"Can shoot?"}
    CheckShooting -->|Yes| Shoot["updateShooting()"]
```
**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:501-574]().

### Target Prioritization

Targeting uses `unitSort` to determine the "best" candidate. Common sorts include `closest`, `strongest`, and `weakest` ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:107]()). Custom logic can be applied via `unitFilter` ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:109]()) and `buildingFilter` ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:110]()).

## Shooting Mechanics

### Reload System

Turrets inherit from `ReloadTurret`, which manages cooldowns and basic timing ([core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java:12]()).

### Ammo Management

- **ItemTurret**: Maps items to `BulletType` definitions ([core/src/mindustry/world/blocks/defense/turrets/ItemTurret.java:14]()).
- **LiquidTurret**: Consumes liquids and can apply status effects ([core/src/mindustry/world/blocks/defense/turrets/LiquidTurret.java:13]()).
- **PowerTurret**: Directly consumes power from the grid ([core/src/mindustry/world/blocks/defense/turrets/PowerTurret.java:12]()).

### ShootPattern System

The `shoot` field ([core/src/mindustry/world/blocks/defense/turrets/Turret.java:86]()) uses `ShootPattern` implementations to define how bullets are spawned:
- `ShootSpread`: Fired in a fan ([core/src/mindustry/content/Blocks.java:1850]()).
- `ShootAlternate`: Alternates between barrel offsets.
- `ShootHelix`: Spawns bullets in a spiral.

**Sources:** [core/src/mindustry/entities/pattern/ShootPattern.java:11](), [core/src/mindustry/world/blocks/defense/turrets/Turret.java:86]().

## Integration with Bullet System

### Bullet Creation Flow

```mermaid
sequenceDiagram
    participant TB as TurretBuild
    participant BT as BulletType
    participant Bullet
    
    TB->>TB: updateShooting()
    TB->>BT: create(turret, team, x, y, angle)
    BT->>Bullet: new Bullet instance
    Bullet-->>TB: Bullet reference
    TB->>TB: Effects.shoot()
```
**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java:600-750](), [core/src/mindustry/entities/bullet/BulletType.java:155]().

## Visual Components

### DrawPart System

Weapons and turrets use `DrawPart` to render complex animations ([core/src/mindustry/entities/part/DrawPart.java:11]()):
- `RegionPart`: Renders a sprite region with optional transformations ([core/src/mindustry/entities/part/RegionPart.java:12]()).
- `ShapePart`: Renders geometric shapes like circles or triangles.
- `HaloPart`: Renders glowing rings.

These parts animate based on `PartProgress` variables such as `heat`, `recoil`, or `warmup` ([core/src/mindustry/entities/part/DrawPart.java:23]()).

**Sources:** [core/src/mindustry/entities/part/DrawPart.java:11-50](), [core/src/mindustry/entities/part/RegionPart.java:12-40]().

---
**Sources:** [core/src/mindustry/world/blocks/defense/turrets/Turret.java](), [core/src/mindustry/type/Weapon.java](), [core/src/mindustry/entities/units/WeaponMount.java](), [core/src/mindustry/entities/pattern/ShootPattern.java](), [core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java](), [core/src/mindustry/type/UnitType.java]().

---

# Page: Logic and Automation

# Logic and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/types/LogicAI.java
- core/src/mindustry/editor/MapProcessorsDialog.java
- core/src/mindustry/game/Saves.java
- core/src/mindustry/graphics/MenuRenderer.java
- core/src/mindustry/logic/GlobalVars.java
- core/src/mindustry/logic/LAssembler.java
- core/src/mindustry/logic/LCanvas.java
- core/src/mindustry/logic/LExecutor.java
- core/src/mindustry/logic/LStatement.java
- core/src/mindustry/logic/LStatements.java
- core/src/mindustry/logic/LUnitControl.java
- core/src/mindustry/logic/LogicDialog.java
- core/src/mindustry/logic/LogicOp.java
- core/src/mindustry/ui/dialogs/IconSelectDialog.java
- core/src/mindustry/ui/dialogs/LoadDialog.java
- core/src/mindustry/ui/dialogs/SchematicsDialog.java
- core/src/mindustry/world/blocks/logic/LogicBlock.java

</details>



The Logic and Automation system provides in-game visual programming capabilities through Logic Processors. This system allows players to create automated behaviors by assembling visual statement blocks that compile into executable instructions, enabling control of units, reading/writing data to memory blocks, drawing to displays, and interacting with linked buildings.

For information about the Block System architecture, see [Block System](#3.2). For Unit AI systems outside of logic control, see [Unit AI and Control Systems](#3.3.2).

## System Architecture

The logic system consists of three primary layers: a visual editor for constructing programs, a compilation pipeline that transforms statements into instructions, and a runtime executor that processes those instructions.

```mermaid
graph TB
    subgraph "Visual Editor Layer"
        LogicDialog["LogicDialog"]
        LCanvas["LCanvas<br/>(DragLayout)"]
        LStatements["LStatement<br/>Subclasses"]
        StatementElem["StatementElem<br/>(UI Elements)"]
    end
    
    subgraph "Compilation Layer"
        LAssembler["LAssembler"]
        LParser["LParser"]
        VarResolution["Variable Resolution"]
        GlobalVars["GlobalVars"]
    end
    
    subgraph "Execution Layer"
        LExecutor["LExecutor"]
        LInstruction["LInstruction<br/>Implementations"]
        LVar["LVar[]<br/>(Variable Pool)"]
        InstructionPointer["@counter"]
    end
    
    subgraph "Block System"
        LogicBlock["LogicBlock"]
        LogicBuild["LogicBuild"]
        MemoryBlock["MemoryBlock"]
        MessageBlock["MessageBlock"]
        CanvasBlock["CanvasBlock"]
        DisplayBlock["LogicDisplay"]
    end
    
    subgraph "Unit Control"
        LogicAI["LogicAI"]
        UnitControlI["UnitControlI"]
        UnitBindI["UnitBindI"]
        UnitLocateI["UnitLocateI"]
    end
    
    LogicDialog --> LCanvas
    LCanvas --> LStatements
    LStatements --> StatementElem
    
    LCanvas -->|"save()"| LAssembler
    LAssembler --> LParser
    LParser --> VarResolution
    VarResolution --> GlobalVars
    
    LAssembler -->|"produces"| LInstruction
    LAssembler -->|"creates"| LVar
    
    LogicBuild -->|"contains"| LExecutor
    LExecutor -->|"executes"| LInstruction
    LExecutor -->|"manages"| LVar
    LExecutor -->|"increments"| InstructionPointer
    
    LInstruction -->|"UnitControlI"| UnitControlI
    LInstruction -->|"UnitBindI"| UnitBindI
    UnitControlI --> LogicAI
    UnitBindI --> LogicAI
    
    LInstruction -->|"ReadI/WriteI"| MemoryBlock
    LInstruction -->|"PrintFlushI"| MessageBlock
    LInstruction -->|"DrawI/DrawFlushI"| CanvasBlock
    LInstruction -->|"DrawFlushI"| DisplayBlock
```

**Sources:** [core/src/mindustry/logic/LExecutor.java:40-65](), [core/src/mindustry/logic/LAssembler.java:11-40](), [core/src/mindustry/logic/LCanvas.java:22-60](), [core/src/mindustry/logic/LogicDialog.java:28-73]()

## Compilation Pipeline

The compilation pipeline transforms human-readable logic code into executable instructions through parsing, variable resolution, and instruction generation.

### LAssembler and Code Transformation

The `LAssembler` class orchestrates compilation by parsing statement strings into `LStatement` objects, resolving variables, and building `LInstruction` arrays.

```mermaid
graph LR
    TextCode["Text Code<br/>(Statements)"]
    LParser["LParser"]
    LStatementSeq["Seq&lt;LStatement&gt;"]
    LAssembler["LAssembler"]
    VarMap["OrderedMap&lt;String, LVar&gt;"]
    InstructionArray["LInstruction[]"]
    
    TextCode -->|"read()"| LParser
    LParser --> LStatementSeq
    LStatementSeq -->|"assemble()"| LAssembler
    LAssembler -->|"builds"| VarMap
    LAssembler -->|"produces"| InstructionArray
    
    GlobalVars["GlobalVars<br/>(@counter, @unit, @this)"]
    
    GlobalVars -->|"constant vars"| VarMap
```

The `LAssembler.assemble()` method [core/src/mindustry/logic/LAssembler.java:32-40]() performs the full compilation:

1. Parses text into `LStatement` objects using `LParser` via `read()` [core/src/mindustry/logic/LAssembler.java:53-57]()
2. Builds each statement into an `LInstruction` via `l.build(asm)` [core/src/mindustry/logic/LAssembler.java:38-38]()
3. Resolves variables through `var()` method [core/src/mindustry/logic/LAssembler.java:61-85]()
4. Returns instruction array for execution [core/src/mindustry/logic/LAssembler.java:38-39]()

### Variable Resolution

Variables are resolved with the following priority [core/src/mindustry/logic/LAssembler.java:61-85]():

| Priority | Type | Example | Resolution |
|----------|------|---------|------------|
| 1 | Global Constants | `@counter`, `@unit`, `@copper` | `Vars.logicVars.get()` |
| 2 | String Literals | `"hello"` | `putConst()` with string value |
| 3 | Numeric Literals | `42`, `0xFF`, `%FF00FF` | `putConst()` with numeric value |
| 4 | Variable Names | `myVar`, `result` | `putVar()` creates if needed |

Numeric parsing supports multiple formats [core/src/mindustry/logic/LAssembler.java:87-121]():
- Decimal: `123`, `-45.67`
- Hexadecimal: `0x`, `+0x`, `-0x`
- Binary: `0b`, `+0b`, `-0b`
- Colors: `%` (hex), `%[]` (named) [core/src/mindustry/logic/LAssembler.java:95-96]()

**Sources:** [core/src/mindustry/logic/LAssembler.java:11-156](), [core/src/mindustry/logic/GlobalVars.java:41-184]()

## Execution System

The `LExecutor` class provides a virtual machine that executes logic instructions with configurable instructions-per-tick rates and maintains runtime state including variables and unit bindings.

### Execution Model

```mermaid
graph TB
    subgraph "LExecutor State"
        Instructions["LInstruction[]<br/>instructions"]
        Variables["LVar[]<br/>vars"]
        Counter["LVar @counter<br/>(instruction pointer)"]
        Unit["LVar @unit<br/>(bound unit)"]
        This["LVar @this<br/>(processor building)"]
        Links["Building[]<br/>links"]
    end
    
    subgraph "Execution Loop"
        UpdateTile["LogicBuild.updateTile()"]
        CheckEnabled["enabled && initialized()"]
        RunOnce["executor.runOnce()"]
        IncrCounter["counter.numval++"]
        ExecuteInstruction["instructions[counter].run(exec)"]
    end
    
    UpdateTile --> CheckEnabled
    CheckEnabled -->|"true"| RunOnce
    RunOnce --> ExecuteInstruction
    ExecuteInstruction --> IncrCounter
```

### Key Execution Concepts

**Instructions Per Tick (IPT):** Controls execution speed. Standard processors define `instructionsPerTick` [core/src/mindustry/world/blocks/logic/LogicBlock.java:46](), while privileged world processors can scale up to `maxInstructionsPerTick` [core/src/mindustry/world/blocks/logic/LogicBlock.java:48]().

**Accumulator System:** Processors execute instructions until they yield or reach their tick limit. `runOnce()` handles the logic of incrementing the `@counter` and executing the instruction at the current index [core/src/mindustry/logic/LExecutor.java:111-121]().

**Counter Management:** [core/src/mindustry/logic/LExecutor.java:113-120]()
- Automatically resets to 0 if `@counter` is out of bounds (negative or exceeding instruction length).
- Incremented by 1 after each standard instruction execution.
- Can be manually manipulated by jump instructions to create loops and branches.

**Sources:** [core/src/mindustry/logic/LExecutor.java:40-164](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-107]()

## Statement Types and Categories

The logic system provides multiple statement types organized into functional categories. Each `LStatement` subclass defines its UI representation and compiles into corresponding `LInstruction` implementations.

### Statement Categories

Logic statements are categorized via `LCategory` [core/src/mindustry/logic/LStatement.java:51-53](). Common categories include:
- **I/O**: `read`, `write`, `draw`, `print` [core/src/mindustry/logic/LStatements.java:88-121]()
- **Operations**: `set`, `op`, `lookup`
- **Control**: `jump`, `wait`, `end`
- **Units**: `ubind`, `ucontrol`, `ulocate`

### Key Statement Implementations

| Statement | Instruction | Purpose | Source |
|-----------|-------------|---------|--------|
| `ReadStatement` | `ReadI` | Read value from a linked building | [core/src/mindustry/logic/LStatements.java:62-91]() |
| `WriteStatement` | `WriteI` | Write value to a linked building | [core/src/mindustry/logic/LStatements.java:93-123]() |
| `DrawStatement` | `DrawI` | Buffer graphics commands | [core/src/mindustry/logic/LStatements.java:125-236]() |
| `UnitBindI` | `UnitBindI` | Bind a unit of a specific type | [core/src/mindustry/logic/LExecutor.java:167-207]() |

**Sources:** [core/src/mindustry/logic/LStatements.java:30-236](), [core/src/mindustry/logic/LExecutor.java:162-207]()

## Unit Control System

Logic processors can take control of units through `UnitBindI` and command them via `UnitControlI` instructions. This replaces the unit's AI with `LogicAI` until control expires.

### Unit Control Commands

The `LogicAI` class [core/src/mindustry/ai/types/LogicAI.java:14-42]() manages logic-controlled units:

**Timeout Mechanism:**
- `logicControlTimeout` = 10 seconds (600 ticks) [core/src/mindustry/ai/types/LogicAI.java:18]().
- `controlTimer` is decremented by `Time.delta` each update [core/src/mindustry/ai/types/LogicAI.java:59-60]().
- If the timer hits zero or the controller becomes invalid, the unit resets its controller [core/src/mindustry/ai/types/LogicAI.java:61-64]().

**Movement Logic:** [core/src/mindustry/ai/types/LogicAI.java:66-110]()
- Supports `move`, `approach`, `pathfind`, and `autoPathfind` commands.
- Handles unit boosting for ground units with boost capabilities [core/src/mindustry/ai/types/LogicAI.java:112-115]().

**Sources:** [core/src/mindustry/ai/types/LogicAI.java:14-159](), [core/src/mindustry/logic/LExecutor.java:167-207]()

## Building I/O Operations

Logic processors interact with buildings through read/write operations and link management.

### Link System

Buildings are linked to processors and identified by a name and index.
- **Link Range**: Standard processors have a limited `range` [core/src/mindustry/world/blocks/logic/LogicBlock.java:49]().
- **Link Limit**: Processors support a high number of links, up to `maxLinks` (6000) [core/src/mindustry/world/blocks/logic/LogicBlock.java:38]().
- **Name Generation**: Link names are derived from the block name [core/src/mindustry/world/blocks/logic/LogicBlock.java:123-135]().

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-135](), [core/src/mindustry/logic/LExecutor.java:59-61]()

## Visual Editor

The `LCanvas` class provides a drag-and-drop interface for constructing logic programs using `StatementElem` UI components.

### Editor Architecture

- **Canvas**: The `LCanvas` manages the `DragLayout` and `ScrollPane` for the logic UI [core/src/mindustry/logic/LCanvas.java:32-34]().
- **Statements**: `LAssembler` provides `read()` and `write()` methods to serialize the UI state into logic code strings [core/src/mindustry/logic/LAssembler.java:42-57]().
- **Variable View**: `LogicDialog` provides a variable viewer to inspect `LVar` states during execution [core/src/mindustry/logic/LogicDialog.java:162-200]().

**Sources:** [core/src/mindustry/logic/LCanvas.java:22-159](), [core/src/mindustry/logic/LogicDialog.java:28-158](), [core/src/mindustry/logic/LAssembler.java:42-57]()

---

# Page: Logic Execution System

# Logic Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/types/LogicAI.java
- core/src/mindustry/editor/MapProcessorsDialog.java
- core/src/mindustry/game/Saves.java
- core/src/mindustry/graphics/MenuRenderer.java
- core/src/mindustry/logic/GlobalVars.java
- core/src/mindustry/logic/LAssembler.java
- core/src/mindustry/logic/LCanvas.java
- core/src/mindustry/logic/LExecutor.java
- core/src/mindustry/logic/LStatement.java
- core/src/mindustry/logic/LStatements.java
- core/src/mindustry/logic/LUnitControl.java
- core/src/mindustry/logic/LogicDialog.java
- core/src/mindustry/logic/LogicOp.java
- core/src/mindustry/ui/dialogs/IconSelectDialog.java
- core/src/mindustry/ui/dialogs/LoadDialog.java
- core/src/mindustry/ui/dialogs/SchematicsDialog.java
- core/src/mindustry/world/blocks/logic/LogicBlock.java

</details>



## Purpose and Scope

The Logic Execution System provides an in-game programmable virtual machine for automating buildings and units. It consists of a compiler (`LAssembler`), a virtual machine (`LExecutor`), and a variable system (`LVar`) that enables players to write logic code through visual programming or text.

For information about the logic blocks that host processors, see [Logic Blocks and Instructions](#7.2). For the visual programming UI, this page covers the execution model but not the canvas rendering.

---

## System Architecture

#### Overview Diagram

```mermaid
graph TB
    subgraph "UI Layer"
        LogicDialog["LogicDialog"]
        LCanvas["LCanvas"]
        StatementElem["StatementElem"]
        LStatement["LStatement<br/>(SetStatement, OpStatement, etc)"]
    end
    
    subgraph "Logic Block Integration"
        LogicBuild["LogicBlock.LogicBuild"]
        code["code: String"]
        links["links: Seq&lt;LogicLink&gt;"]
    end
    
    subgraph "Compilation Pipeline"
        LAssembler["LAssembler"]
        LParser["LParser"]
        instructions["instructions: LInstruction[]"]
    end
    
    subgraph "Execution Engine"
        LExecutor["LExecutor"]
        vars["vars: LVar[]"]
        counter["counter: LVar"]
        unit["unit: LVar"]
        thisv["thisv: LVar"]
    end
    
    subgraph "Global State"
        GlobalVars["GlobalVars"]
        constants["@time, @copper, @pi"]
    end
    
    LCanvas --> StatementElem
    StatementElem --> LStatement
    LStatement -->|"build(LAssembler)"| instructions
    
    LogicDialog --> LCanvas
    LogicDialog --> code
    
    code --> LAssembler
    LAssembler --> LParser
    LParser --> LStatement
    
    links --> LAssembler
    LogicBuild --> LExecutor
    
    LAssembler --> instructions
    LAssembler --> vars
    instructions --> LExecutor
    vars --> LExecutor
    
    counter --> LExecutor
    unit --> LExecutor
    thisv --> LExecutor
    
    GlobalVars --> constants
    constants --> LAssembler
```

**Sources**: [core/src/mindustry/logic/LExecutor.java:40-65](), [core/src/mindustry/logic/LAssembler.java:11-30](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-50](), [core/src/mindustry/logic/LCanvas.java:22-40](), [core/src/mindustry/logic/LStatements.java:30-46]()

---

## The LExecutor Virtual Machine

`LExecutor` is a simple register-based virtual machine that executes logic instructions at a configurable rate. Each logic processor building contains one executor instance.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `instructions` | `LInstruction[]` | Compiled instruction array |
| `vars` | `LVar[]` | Non-constant variables for network sync |
| `counter` | `LVar` | Instruction pointer (@counter) |
| `unit` | `LVar` | Currently bound unit (@unit) |
| `thisv` | `LVar` | Reference to host building (@this) |
| `links` | `Building[]` | Linked buildings array |
| `privileged` | `boolean` | World processor privilege flag |

**Sources**: [core/src/mindustry/logic/LExecutor.java:48-63]()

### Execution Model

```mermaid
graph LR
    subgraph "Per-Tick Execution"
        Accumulator["accumulator<br/>(float)"]
        IPT["ipt<br/>(instructions per tick)"]
        Check{accumulator >= 1?}
        RunOnce["runOnce()<br/>Execute 1 instruction"]
        Decrement["accumulator--"]
        YieldCheck{yield flag?}
    end
    
    Accumulator -->|"+= edelta() * ipt"| Check
    IPT --> Accumulator
    Check -->|Yes| RunOnce
    RunOnce --> Decrement
    Decrement --> YieldCheck
    YieldCheck -->|No| Check
    YieldCheck -->|Yes| Clear["yield = false<br/>break"]
    Check -->|No| End[End Frame]
```

The executor uses a fractional accumulator to handle variable instruction rates smoothly. The `ipt` (instructions per tick) defaults to `instructionsPerTick` (1) but can scale up to `maxInstructionsPerTick` (40) for privileged processors.

**Sources**: [core/src/mindustry/world/blocks/logic/LogicBlock.java:45-48](), [core/src/mindustry/logic/LExecutor.java:111-121]()

---

## Variable System

Variables in the logic system use the `LVar` class, which supports both numeric and object values through a tagged union design.

### LVar Structure

```mermaid
classDiagram
    class LVar {
        +String name
        +double numval
        +Object objval
        +boolean isobj
        +boolean constant
        +int id
    }
    
    class GlobalVars {
        +ObjectMap~String,LVar~ vars
        +update()
        +init()
    }
    
    class LAssembler {
        +OrderedMap~String,LVar~ vars
        +putVar(String name)
        +putConst(String name, Object value)
        +var(String symbol)
    }
    
    LAssembler --> LVar : creates
    GlobalVars --> LVar : provides constants
```

### Variable Types

| Type | `isobj` | `numval` | `objval` | Examples |
|------|---------|----------|----------|----------|
| Number | `false` | Used | Ignored | `42`, `3.14`, `@pi` |
| Object | `true` | Ignored | Used | `@copper`, `block1`, `"text"` |
| Null | `true` | Ignored | `null` | `null`, unbound unit |

**Sources**: [core/src/mindustry/logic/LAssembler.java:124-149](), [core/src/mindustry/logic/GlobalVars.java:53-56]()

### Special Variables

The executor maintains several special constant variables:

```mermaid
graph TB
    subgraph "Built-in Constants"
        Counter["@counter<br/>(instruction pointer)"]
        Unit["@unit<br/>(bound unit)"]
        This["@this<br/>(processor building)"]
        IPT["@ipt<br/>(instructions/tick)"]
        Links["@links<br/>(link count)"]
    end
    
    subgraph "Global Variables"
        Time["@time, @tick<br/>(game time)"]
        Wave["@waveNumber, @waveTime"]
        Map["@mapw, @maph"]
        Network["@server, @client"]
    end
    
    Counter -.->|"Set by VM"| LExecutor
    Unit -.->|"Set by unitbind"| LExecutor
    
    Time -.->|"Updated per frame"| GlobalVars
    Wave -.->|"Updated per frame"| GlobalVars
```

**Sources**: [core/src/mindustry/logic/LExecutor.java:52](), [core/src/mindustry/logic/GlobalVars.java:31-90](), [core/src/mindustry/logic/LAssembler.java:23-30]()

---

## Compilation Pipeline

The `LAssembler` compiles text-based logic code into an executable instruction array through a multi-stage process.

### Assembly Process

```mermaid
graph TB
    SourceCode["Source Code<br/>(String)"]
    LParser["LParser.parse()"]
    Statements["Seq&lt;LStatement&gt;<br/>(Intermediate Representation)"]
    BuildLoop["For each statement:<br/>statement.build(assembler)"]
    Instructions["LInstruction[]<br/>(Executable)"]
    LExecutor["LExecutor.load()"]
    
    SourceCode --> LParser
    LParser --> Statements
    Statements --> BuildLoop
    BuildLoop --> Instructions
    Instructions --> LExecutor
    
    subgraph "Variable Resolution"
        VarMethod["LAssembler.var(symbol)"]
        CheckGlobal{Global constant?}
        CheckString{String literal?}
        CheckNumber{Number?}
        CreateVar["Create/get variable"]
        
        VarMethod --> CheckGlobal
        CheckGlobal -->|Yes| GlobalConst["Return GlobalVars constant"]
        CheckGlobal -->|No| CheckString
        CheckString -->|Yes| StringConst["Create string constant"]
        CheckString -->|No| CheckNumber
        CheckNumber -->|Yes| NumConst["Create number constant"]
        CheckNumber -->|No| CreateVar
    end
    
    BuildLoop --> VarMethod
```

**Sources**: [core/src/mindustry/logic/LAssembler.java:32-41](), [core/src/mindustry/logic/LAssembler.java:61-85]()

### Symbol Resolution

The assembler resolves variable names through a priority system:

1. **Global Constants** (`GlobalVars`) - `@copper`, `@time`, `@pi`, etc.
2. **String Literals** - `"quoted text"` → constant string
3. **Numeric Literals** - `42`, `0xFF`, `0b1010`, `%ff0000` (color)
4. **Variables** - `myVar`, `result` → mutable variable

**Sources**: [core/src/mindustry/logic/LAssembler.java:61-98]()

---

## LStatements: Visual Programming Layer

The logic system provides a visual programming interface through `LStatement` classes that represent intermediate representations of instructions.

### Statement UI Architecture

#### LStatement to LInstruction Flow

```mermaid
graph LR
    subgraph "UI Representation"
        SetStatement["SetStatement<br/>to='result' from='0'"]
        ReadStatement["ReadStatement<br/>output='result' target='cell1'"]
    end
    
    subgraph "Compilation"
        buildMethod["build(LAssembler)"]
    end
    
    subgraph "Runtime Instruction"
        ReadI["ReadI<br/>(LVar target, LVar address, LVar output)"]
    end
    
    ReadStatement --> buildMethod
    buildMethod --> ReadI
```

**Sources**: [core/src/mindustry/logic/LStatement.java:47-53](), [core/src/mindustry/logic/LStatements.java:61-91]()

### Statement Categories

| Category | Example Statements |
|----------|-------------------|
| `io` | `ReadStatement`, `WriteStatement`, `DrawStatement` |
| `operation` | `SetStatement` |
| `control` | `JumpStatement` |

**Sources**: [core/src/mindustry/logic/LStatements.java:88-90](), [core/src/mindustry/logic/LStatement.java:51-53]()

---

## Instruction Types

Instructions implement the `LInstruction` interface with a single `run(LExecutor exec)` method.

### Major Instruction Categories

| Category | Example Instructions | Key Operations |
|----------|---------------------|----------------|
| Control Flow | `UnitBindI` | Modify `exec.unit` variable |
| I/O | `ReadI`, `WriteI` | Access memory cells |
| Unit Control | `UnitLocateI` | Search for world features |

**Sources**: [core/src/mindustry/logic/LExecutor.java:162-215]()

### Unit Control: LogicAI Execution Flow

The `LogicAI` class handles unit movement and actions when controlled by logic:

```mermaid
graph TB
    Start["LogicAI.updateMovement()"]
    TimeoutCheck{"controlTimer > 0?"}
    Reset["unit.resetController()"]
    SwitchType{"control type?"}
    
    Start --> TimeoutCheck
    TimeoutCheck -->|"No"| Reset
    TimeoutCheck -->|"Yes"| SwitchType
    
    SwitchType -->|"move"| MoveTo["moveTo(moveX, moveY)"]
    SwitchType -->|"stop"| Clear["unit.clearBuilding()"]
```

**Sources**: [core/src/mindustry/ai/types/LogicAI.java:50-123]()

---

## Visual Programming: LCanvas and LogicDialog

The `LogicDialog` provides the UI for editing logic code, using `LCanvas` as the main editing surface.

### UI Component Hierarchy

```mermaid
graph TB
    LogicDialog["LogicDialog"]
    LCanvas["LCanvas"]
    DragLayout["DragLayout"]
    StatementElem["StatementElem"]
    
    LogicDialog --> LCanvas
    LCanvas --> DragLayout
    DragLayout --> StatementElem
```

**Sources**: [core/src/mindustry/logic/LogicDialog.java:28-73](), [core/src/mindustry/logic/LCanvas.java:22-132]()

### Jump Visualization

Jump statements display curved lines connecting to their destination. The `DragLayout` manages the overlay of these curves.

**Sources**: [core/src/mindustry/logic/LCanvas.java:193-204]()

---

## Integration with LogicBlock

The `LogicBlock` class serves as the host for logic execution.

### Privilege System

Privileged processors (world processors) have special capabilities:

| Feature | Regular Processor | Privileged Processor |
|---------|------------------|---------------------|
| Link range | Limited by `range` | Unlimited |
| Instructions/tick | `instructionsPerTick` | `maxInstructionsPerTick` |
| Access | Restricted | Editor/World only |

**Sources**: [core/src/mindustry/world/blocks/logic/LogicBlock.java:45-49](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:114-116]()

---

## Performance Considerations

### Instruction Limits

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `maxInstructions` | 1000 | Maximum instructions in `LExecutor` |
| `maxByteLen` | 102400 | Maximum uncompressed logic data |
| `maxCompressedLen` | 16000 | Maximum compressed logic config |

**Sources**: [core/src/mindustry/logic/LExecutor.java:41](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:36-37]()

### Unit Action Timeouts

Unit actions like item transfers are rate-limited to prevent performance degradation:

```mermaid
graph LR
    UnitAction["Unit action (e.g. transfer)"]
    CheckTimeout{"timeoutDone(unit, delay)?"}
    Execute["Execute Action"]
    UpdateTimeout["updateTimeout(unit)"]
    
    UnitAction --> CheckTimeout
    CheckTimeout -->|"Yes"| Execute
    Execute --> UpdateTimeout
```

**Sources**: [core/src/mindustry/logic/LExecutor.java:98-104]()

---

# Page: Logic Blocks and Instructions

# Logic Blocks and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/environment/colored-wall-autotile.png
- core/src/mindustry/editor/MapProcessorsDialog.java
- core/src/mindustry/game/Saves.java
- core/src/mindustry/graphics/MenuRenderer.java
- core/src/mindustry/logic/GlobalVars.java
- core/src/mindustry/logic/LAssembler.java
- core/src/mindustry/logic/LCanvas.java
- core/src/mindustry/logic/LExecutor.java
- core/src/mindustry/logic/LStatement.java
- core/src/mindustry/logic/LStatements.java
- core/src/mindustry/logic/LogicDialog.java
- core/src/mindustry/logic/LogicOp.java
- core/src/mindustry/ui/dialogs/IconSelectDialog.java
- core/src/mindustry/ui/dialogs/LoadDialog.java
- core/src/mindustry/ui/dialogs/SchematicsDialog.java
- core/src/mindustry/world/blocks/TileBitmask.java
- core/src/mindustry/world/blocks/environment/CharacterOverlay.java
- core/src/mindustry/world/blocks/environment/ColoredFloor.java
- core/src/mindustry/world/blocks/environment/ColoredWall.java
- core/src/mindustry/world/blocks/environment/Floor.java
- core/src/mindustry/world/blocks/environment/RemoveOre.java
- core/src/mindustry/world/blocks/environment/RemoveWall.java
- core/src/mindustry/world/blocks/environment/StaticWall.java
- core/src/mindustry/world/blocks/logic/CanvasBlock.java
- core/src/mindustry/world/blocks/logic/LogicBlock.java
- core/src/mindustry/world/blocks/logic/LogicDisplay.java
- core/src/mindustry/world/blocks/logic/MemoryBlock.java
- core/src/mindustry/world/blocks/logic/MessageBlock.java
- core/src/mindustry/world/blocks/logic/SwitchBlock.java
- core/src/mindustry/world/blocks/logic/TileableLogicDisplay.java
- core/src/mindustry/world/meta/BuildVisibility.java

</details>



This page documents the logic processor blocks and the instruction set they execute. Logic blocks allow in-game programming through visual and text-based interfaces. For information about the execution system and virtual machine, see [Logic Execution System](#7.1).

## Overview

The logic system consists of:
- **LogicBlock**: The processor block that executes logic code.
- **Instruction Types**: Operations that control units, buildings, and game state.
- **Interactive Blocks**: Buildings that logic can read from or write to (Memory, Message, Canvas, Display).
- **Privilege System**: Differentiates world processors from regular processors for map-making.

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-69]()

---

## LogicBlock Architecture

### Block Structure

The `LogicBlock` class extends `Block` and provides programmable logic execution. Each logic processor maintains:

- **Code storage**: Assembly-like instructions stored as text, compiled into `LInstruction` arrays.
- **Link system**: Connections to other buildings (up to 6000 links).
- **Execution state**: Runtime variables and instruction counter managed by `LExecutor`.
- **Privilege mode**: World processors versus regular processors.

**Code to Entity Mapping: Logic System Architecture**
```mermaid
graph TB
    LogicBlock["LogicBlock (Block)"]
    LogicBuild["LogicBuild (Building)"]
    LExecutor["LExecutor (Runtime)"]
    LInstruction["LInstruction[] (Compiled Code)"]
    LogicLink["LogicLink[] (Connections)"]
    
    LogicBlock -->|"creates"| LogicBuild
    LogicBuild -->|"owns"| LExecutor
    LogicBuild -->|"stores"| LogicLink
    LExecutor -->|"executes"| LInstruction
    LExecutor -->|"references"| LogicBuild
```
**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-60](), [core/src/mindustry/logic/LExecutor.java:40-63]()

### LogicBuild Class

The `LogicBuild` inner class manages processor state:

| Field | Type | Purpose |
|-------|------|---------|
| `code` | String | Source code as assembly statements. |
| `executor` | `LExecutor` | Virtual machine instance. |
| `links` | `Seq<LogicLink>` | Connected buildings. |
| `ipt` | `int` | Instructions per tick. |
| `tag` | `String` | Display name (privileged only). |
| `iconTag` | `char` | Icon character (privileged only). |
| `privileged` | `boolean` | World processor flag. |

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:230-250](), [core/src/mindustry/logic/LExecutor.java:48-63]()

### Link Management

Buildings connect to processors through the `LogicLink` system. A link resolves a local name (e.g., `cell1`) to a specific building instance on the map.

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:220-228](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:85-106]()

### Privilege System

Logic processors come in two types:

| Type | Privileged | Accessibility | Range | Permissions |
|------|-----------|---------------|-------|-------------|
| **Regular Processor** | `false` | Always accessible. | Limited (80 tiles default). | Team-restricted. |
| **World Processor** | `true` | Editor/special modes only. | Unlimited. | Cross-team access, invulnerable. |

World processors are controlled by rules such as `state.rules.editor` or `state.rules.allowEditWorldProcessors`.

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:114-116](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:45-49]()

---

## Instruction Types

Instructions are defined as inner classes in `LExecutor` and represent operations the VM can execute.

### Instruction Hierarchy

**Logic Instruction Implementation Map**
```mermaid
graph TB
    LInstruction["LExecutor.LInstruction (Interface)"]
    
    subgraph UnitOps ["Unit Operations"]
        UnitBindI["UnitBindI"]
        UnitControlI["UnitControlI"]
        UnitLocateI["UnitLocateI"]
    end
    
    subgraph BlockOps ["Block Operations"]
        ControlI["ControlI"]
        SenseI["SenseI"]
        RadarI["RadarI"]
    end
    
    subgraph IOOps ["I/O Operations"]
        ReadI["ReadI"]
        WriteI["WriteI"]
        GetLinkI["GetLinkI"]
    end
    
    LInstruction --> UnitBindI
    LInstruction --> ControlI
    LInstruction --> ReadI
```
**Sources:** [core/src/mindustry/logic/LExecutor.java:162-164](), [core/src/mindustry/logic/LExecutor.java:167-175](), [core/src/mindustry/logic/LExecutor.java:555-580]()

### Unit Control Instructions

#### UnitBindI
Binds the processor to a unit for control. It cycles through units of the specified `UnitType` on the processor's team.
**Sources:** [core/src/mindustry/logic/LExecutor.java:167-207]()

#### UnitLocateI
Uses a unit to find something that may not be in its range, such as ores, buildings with specific flags, or damaged structures.
**Sources:** [core/src/mindustry/logic/LExecutor.java:210-267]()

### I/O Instructions

#### ReadI
Reads a numeric value from an object implementing `LReadable`, such as a `MemoryBlock`.
**Sources:** [core/src/mindustry/logic/LExecutor.java:555-580](), [core/src/mindustry/logic/LStatements.java:62-91]()

#### WriteI
Writes a numeric value to an object implementing `LWritable`, such as a `MemoryBlock` or `CanvasBlock`.
**Sources:** [core/src/mindustry/logic/LExecutor.java:582-602](), [core/src/mindustry/logic/LStatements.java:93-123]()

### Graphics Instructions

#### DrawI
Queues graphics commands to a buffer. Commands include `clear`, `color`, `stroke`, `line`, `rect`, `poly`, `triangle`, and `image`.
**Sources:** [core/src/mindustry/logic/LExecutor.java:840-954](), [core/src/mindustry/logic/LStatements.java:125-135]()

#### DrawFlushI
Flushes the `graphicsBuffer` to a `LogicDisplay`.
**Sources:** [core/src/mindustry/logic/LExecutor.java:955-975]()

---

## Interactive Logic Blocks

### MessageBlock
Displays text and allows logic to read individual character codes.
- **Capacity**: 400 characters.
- **Interface**: Implements `LReadable`.
**Sources:** [core/src/mindustry/world/blocks/logic/MessageBlock.java:26-74]()

### MemoryBlock
Stores a sequence of numeric values (doubles).
- **Capacity**: Variable (e.g., 64 for Memory Cell).
- **Interface**: Implements `LReadable` and `LWritable`.
**Sources:** [core/src/mindustry/world/blocks/logic/MemoryBlock.java:1-30]()

### CanvasBlock
A pixel-based block that logic can draw on by setting individual pixels.
- **Palette**: Configurable set of colors (default 8).
- **Storage**: Pixels are bit-packed based on the palette size (`bitsPerPixel`).
**Sources:** [core/src/mindustry/world/blocks/logic/CanvasBlock.java:21-70](), [core/src/mindustry/world/blocks/logic/CanvasBlock.java:151-169]()

### LogicDisplay
Renders the `graphicsBuffer` sent from a processor.
- **Display Size**: Default 64x64 or 176x176.
- **Buffer**: Uses a `LongQueue` to store packed command data.
**Sources:** [core/src/mindustry/world/blocks/logic/LogicDisplay.java:22-55](), [core/src/mindustry/world/blocks/logic/LogicDisplay.java:85-113]()

---

## Variable and Variable Resolution

Variables are managed by `LAssembler` during compilation and `LExecutor` during runtime.

### Global Variables
`GlobalVars` provides constants and state-dependent variables available to all processors:
- **Constants**: `@pi`, `@e`, `true`, `false`, `null`.
- **Environment**: `@time`, `@tick`, `@waveNumber`, `@mapw`, `@maph`.
- **Content**: References to items (e.g., `@copper`), liquids, and units.
- **Sensors**: Access keys like `@health`, `@ammo`, `@enabled`.

**Sources:** [core/src/mindustry/logic/GlobalVars.java:41-148]()

### Variable Resolution
`LAssembler.var(String symbol)` resolves strings into `LVar` objects:
1. Checks if the symbol is a global constant.
2. Handles string literals (wrapped in quotes).
3. Parses numeric literals (including hex `0x` and binary `0b`).
4. Creates a new variable if not a constant or literal.

**Sources:** [core/src/mindustry/logic/LAssembler.java:61-85]()

---

## UI and Interaction

### LogicDialog
The primary interface for editing logic code. It uses `LCanvas` to render a visual representation of the assembly statements.
**Sources:** [core/src/mindustry/logic/LogicDialog.java:28-73]()

### LCanvas
A UI component that handles the visual layout of `LStatement` elements. It supports:
- **Dragging**: Reordering statements.
- **Jumps**: Visual curves representing jump instructions.
- **Loading/Saving**: Converting between the UI state and assembly text via `LAssembler`.

**Sources:** [core/src/mindustry/logic/LCanvas.java:22-60](), [core/src/mindustry/logic/LCanvas.java:137-159]()

---

# Page: Networking and Multiplayer

# Networking and Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SERVERLIST.md
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/ServerGroup.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java
- servers_v6.json
- servers_v7.json

</details>



## Overview

The Mindustry networking system implements an authoritative server architecture with snapshot-based state synchronization. The server maintains the canonical game state and broadcasts snapshots to clients at regular intervals, while clients send input snapshots containing player actions. This page documents the core networking implementation, including connection management, packet handling, state synchronization, and server administration.

For information about the logic system's network capabilities, see [Logic and Automation](#7). For multiplayer UI components, see [User Interface](#11).

## Network Architecture

The networking system is organized into distinct layers: a high-level abstraction (`Net`), provider implementations (`ArcNetProvider`, `SNet`), and server/client logic (`NetServer`, `NetClient`).

```mermaid
graph TB
    subgraph "Client Application"
        NetClient["NetClient<br/>core/NetClient.java"]
        Player["Player Entity<br/>PlayerComp.java"]
        InputHandler["InputHandler"]
    end
    
    subgraph "Network Abstraction"
        Net["Net<br/>core/net/Net.java"]
        NetProvider["NetProvider<br/>Interface"]
    end
    
    subgraph "Network Providers"
        ArcNetProvider["ArcNetProvider<br/>TCP/UDP Sockets"]
        SNet["SNet<br/>Steam P2P"]
    end
    
    subgraph "Server Application"
        NetServer["NetServer<br/>core/NetServer.java"]
        Administration["Administration<br/>Bans/Permissions"]
        ServerControl["ServerControl<br/>Dedicated Server"]
    end
    
    subgraph "Serialization"
        TypeIO["TypeIO<br/>Packet Serialization"]
        NetworkIO["NetworkIO<br/>World Data I/O"]
    end
    
    NetClient --> Net
    InputHandler --> NetClient
    Player --> NetClient
    
    Net --> NetProvider
    NetProvider --> ArcNetProvider
    NetProvider --> SNet
    
    ArcNetProvider --> NetServer
    SNet --> NetServer
    
    NetServer --> Administration
    ServerControl --> NetServer
    
    Net --> TypeIO
    NetServer --> NetworkIO
    NetClient --> NetworkIO
```

**Sources:** [core/src/mindustry/net/Net.java:1-100](), [core/src/mindustry/core/NetServer.java:1-100](), [core/src/mindustry/core/NetClient.java:1-100](), [core/src/mindustry/net/ArcNetProvider.java:1-100](), [core/src/mindustry/entities/comp/PlayerComp.java:33-53]()

### Net Abstraction Layer

The `Net` class provides a unified interface for all networking operations, abstracting over different network providers:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Net` | [core/src/mindustry/net/Net.java]() | Central networking coordinator |
| `NetProvider` | [core/src/mindustry/net/Net.java:17-30]() | Interface for network implementations |
| `ArcNetProvider` | [core/src/mindustry/net/ArcNetProvider.java]() | Standard TCP/UDP implementation |
| `SNet` | [desktop/src/mindustry/desktop/steam/SNet.java]() | Steam P2P implementation |

For details, see [Server and Client Architecture](#8.1).

**Sources:** [core/src/mindustry/net/Net.java:23-75](), [core/src/mindustry/net/ArcNetProvider.java:29-42]()

### Packet Registration System

All network packets must be registered before use. Registration happens statically during class initialization:

```mermaid
graph LR
    PacketClasses["Packet Classes<br/>StreamBegin, StreamChunk<br/>ConnectPacket, etc"]
    RegisterPacket["Net.registerPacket()"]
    PacketProvs["packetProvs Seq<br/>Packet Factories"]
    PacketToId["packetToId Map<br/>Class to Byte ID"]
    
    PacketClasses --> RegisterPacket
    RegisterPacket --> PacketProvs
    RegisterPacket --> PacketToId
    
    PacketProvs --> Serialization["Packet Deserialization"]
    PacketToId --> GetPacketId["Net.getPacketId()"]
```

The `Call` class (generated code) registers all RPC packets automatically via `Call.registerPackets()` during static initialization. Each packet is assigned a sequential byte ID used for serialization.

**Sources:** [core/src/mindustry/net/Net.java:45-61]()

## Connection Management

### Connection Lifecycle

A `NetConnection` represents a single client-server connection and tracks connection state, timing, and rate limiting:

```mermaid
stateDiagram-v2
    [*] --> Connecting: Client connects
    Connecting --> Authenticating: Connection established
    Authenticating --> Loading: ConnectPacket validated
    Loading --> Connected: World data received
    Connected --> Disconnected: Disconnect/Kick
    Disconnected --> [*]
    
    note right of Authenticating
        - UUID/USID validation
        - Ban checking
        - Mod compatibility
        - Whitelist verification
    end note
    
    note right of Loading
        - WorldStream sent
        - Client loads map
        - connectConfirm RPC
    end note
```

**Sources:** [core/src/mindustry/net/NetConnection.java:1-125](), [core/src/mindustry/core/NetServer.java:143-306]()

### Authentication Flow

When a client connects, the server performs several validation steps through `NetServer` and `Administration`. For details on the security checks performed during this flow, see [Administration and Security](#8.2).

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant A as Administration
    
    C->>S: TCP Connection
    S->>A: Check IP/Subnet Ban
    alt Banned
        S->>C: Kick (banned)
    end
    
    C->>S: ConnectPacket (uuid, usid, mods)
    S->>A: Check UUID Ban
    S->>A: Check Kick Time
    S->>A: Check Player Limit
    S->>A: Check Mod Compatibility
    S->>A: Check Whitelist
    S->>A: Validate Version
    
    alt Authentication Failed
        S->>C: Kick (reason)
    else Success
        S->>S: Create Player Entity
        S->>S: Assign Team
        S->>C: WorldStream (compressed)
        C->>C: Load World
        C->>S: connectConfirm RPC
        S->>C: Begin Snapshots
    end
```

**Sources:** [core/src/mindustry/core/NetServer.java:143-303](), [core/src/mindustry/net/Administration.java:109-140]()

## State Synchronization

The server maintains authoritative state and synchronizes it to clients through a snapshot system. Clients send input snapshots, and the server broadcasts entity, block, and game state snapshots.

### Client Snapshot (Input)

Clients send their input state at regular intervals (defined by `playerSyncTime` in `NetClient`). This includes movement, shooting state, and build plans.

```mermaid
graph TB
    subgraph "Client Snapshot Data"
        SnapshotID["snapshotID<br/>Incremental Counter"]
        Position["x, y<br/>Player Position"]
        Pointer["mouseX, mouseY<br/>Aim Position"]
        Rotation["selectedRotation<br/>Build Rotation"]
        Velocity["shooting, boosting<br/>typing, building"]
        BuildQueue["BuildPlan Queue<br/>Construction Plans"]
    end
    
    ClientSync["NetClient.sync()"] --> ClientSnapshotRPC["Call.clientSnapshot()"]
    ClientSnapshotRPC --> SnapshotID
    ClientSnapshotRPC --> Position
    ClientSnapshotRPC --> Pointer
    ClientSnapshotRPC --> Rotation
    ClientSnapshotRPC --> Velocity
    ClientSnapshotRPC --> BuildQueue
```

The server validates client snapshots in `NetServer`, correcting position when necessary and processing build plans through action filters.

**Sources:** [core/src/mindustry/core/NetClient.java:42-45](), [core/src/mindustry/core/NetServer.java:637-784](), [core/src/mindustry/entities/comp/PlayerComp.java:43-47]()

### Server Snapshots

The server broadcasts three types of snapshots to clients:
1.  **Entity Snapshot**: Synchronizes unit and bullet positions/health using unreliable UDP.
2.  **Block Snapshot**: Synchronizes building state (e.g., power levels, item counts) for buildings in `buildHealthChanged`.
3.  **State Snapshot**: Broadcasts global game rules, wave timers, and core inventories.

For details on the snapshot serialization and compression, see [Server and Client Architecture](#8.1).

**Sources:** [core/src/mindustry/core/NetServer.java:862-1077](), [core/src/mindustry/core/NetClient.java:538-579]()

## Administration and Security

The `Administration` class manages server security, moderation, and rate limiting. It handles IP bans, UUID bans, and subnet bans.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| Ban Management | `admins.isIPBanned()` | Check for banned IP addresses |
| Rate Limiting | `Ratekeeper` | Limit chat and interaction frequency |
| Action Filtering | `ActionFilter` | Validate block placement/destruction |
| Chat Filtering | `ChatFilter` | Transform or block chat messages |

For details, see [Administration and Security](#8.2).

**Sources:** [core/src/mindustry/net/Administration.java:23-94](), [core/src/mindustry/core/NetServer.java:55-56]()

## Server Discovery

Mindustry supports local LAN discovery via multicast and global discovery via a central list.

- **LAN Discovery**: Uses `ArcNetProvider` to listen for multicast packets on the local network.
- **Global List**: Fetches `servers_v7.json` from GitHub to populate the community server list.

For details, see [Server Discovery and Listings](#8.3).

**Sources:** [core/src/mindustry/net/ArcNetProvider.java:110-118](), [servers_v7.json:1-10]()

---

# Page: Server and Client Architecture

# Server and Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/environment/data-patch-reserved-env.png
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/MapIO.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java

</details>



## Purpose and Scope

This document describes Mindustry's multiplayer networking architecture, focusing on the client-server model, packet synchronization, and network providers. It covers how the server maintains authoritative game state, how clients synchronize with the server, and the abstraction layer that enables multiple network backends.

For server administration features (bans, whitelist, rate limiting), see Administration and Security. For server discovery and listing mechanisms, see Server Discovery and Listings.

---

## Architecture Overview

Mindustry uses a **server-authoritative** client-server model where the server maintains the canonical game state and validates all client actions. Clients send player input and receive state updates from the server.

### Client-Server Model

```mermaid
graph TB
    subgraph "Server (NetServer)"
        ServerState["Game State<br/>(authoritative)"]
        Validation["Action Validation"]
        SnapshotGen["Snapshot Generation"]
    end
    
    subgraph "Client 1 (NetClient)"
        ClientState1["Game State<br/>(predicted)"]
        InputCapture1["Input Capture"]
    end
    
    subgraph "Client 2 (NetClient)"
        ClientState2["Game State<br/>(predicted)"]
        InputCapture2["Input Capture"]
    end
    
    InputCapture1 -->|"clientSnapshot<br/>~12 Hz UDP"| Validation
    InputCapture2 -->|"clientSnapshot<br/>~12 Hz UDP"| Validation
    
    Validation --> ServerState
    ServerState --> SnapshotGen
    
    SnapshotGen -->|"entitySnapshot<br/>continuous UDP"| ClientState1
    SnapshotGen -->|"blockSnapshot<br/>6s TCP"| ClientState1
    SnapshotGen -->|"stateSnapshot<br/>continuous UDP"| ClientState1
    
    SnapshotGen -->|"entitySnapshot<br/>continuous UDP"| ClientState2
    SnapshotGen -->|"blockSnapshot<br/>6s TCP"| ClientState2
    SnapshotGen -->|"stateSnapshot<br/>continuous UDP"| ClientState2
```

**Sources:** [core/src/mindustry/core/NetServer.java:38-1150](), [core/src/mindustry/core/NetClient.java:39-729]()

---

## Core Components

### NetServer

The `NetServer` class maintains server authority and manages all connected clients. It runs validation logic, generates snapshots, and enforces game rules.

**Key Responsibilities:**
- **Connection Management**: Handles player connections via `Connect` and `ConnectPacket` handlers [core/src/mindustry/core/NetServer.java:140-303]()
- **Snapshot Generation**: Creates entity, block, state, and health snapshots at different frequencies [core/src/mindustry/core/NetServer.java:905-1030]()
- **Action Validation**: Validates client build requests, position updates, and commands [core/src/mindustry/core/NetServer.java:637-784]()
- **Chat and Commands**: Processes client commands and chat messages [core/src/mindustry/core/NetServer.java:313-491]()

**Critical Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| `admins` | `Administration` | Manages bans, whitelist, and permissions [core/src/mindustry/core/NetServer.java:55]() |
| `clientCommands` | `CommandHandler` | Handles "/" commands from clients [core/src/mindustry/core/NetServer.java:56]() |
| `buildHealthChanged` | `IntSet` | Tracks buildings needing health sync [core/src/mindustry/core/NetServer.java:107]() |
| `assigner` | `TeamAssigner` | Assigns teams in PVP mode [core/src/mindustry/core/NetServer.java:57]() |

**Sources:** [core/src/mindustry/core/NetServer.java:38-150]()

### NetClient

The `NetClient` class manages client-side state, sends player snapshots to the server, and applies server updates.

**Key Responsibilities:**
- **State Synchronization**: Receives and applies entity, block, and state snapshots [core/src/mindustry/core/NetClient.java:483-579]()
- **Input Transmission**: Sends player position, actions, and build plans to server [core/src/mindustry/core/NetClient.java:685-711]()
- **Connection State**: Manages connecting, connected, and disconnected states [core/src/mindustry/core/NetClient.java:52-60]()
- **Entity Tracking**: Maintains removed entity list to prevent duplicate addition [core/src/mindustry/core/NetClient.java:64-65]()

**Critical Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| `connecting` | `boolean` | True during world data loading [core/src/mindustry/core/NetClient.java:52]() |
| `removed` | `IntSet` | Entity IDs that were removed [core/src/mindustry/core/NetClient.java:65]() |
| `lastSent` | `int` | Snapshot ID counter [core/src/mindustry/core/NetClient.java:62]() |
| `lastSnapshotTimestamp` | `long` | UDP timeout detection [core/src/mindustry/core/NetClient.java:60]() |

**Sources:** [core/src/mindustry/core/NetClient.java:39-149]()

### NetProvider Interface

The `NetProvider` interface abstracts network implementations, enabling multiple backends (Arc TCP/UDP, Steam P2P).

```mermaid
graph TB
    Net["Net<br/>(facade)"]
    NetProvider["NetProvider<br/>(interface)"]
    ArcNetProvider["ArcNetProvider<br/>(TCP/UDP)"]
    SNet["SNet<br/>(Steam P2P)"]
    
    Net --> NetProvider
    NetProvider -.implements.-> ArcNetProvider
    NetProvider -.implements.-> SNet
    
    ArcNetProvider --> ArcClient["Arc Client<br/>(8KB send, 16KB recv)"]
    ArcNetProvider --> ArcServer["Arc Server<br/>(32KB send, 16KB recv)"]
    
    SNet --> SteamNetworking["SteamNetworking<br/>(P2P packets)"]
    SNet --> SteamMatchmaking["SteamMatchmaking<br/>(lobby system)"]
```

**Sources:** [core/src/mindustry/net/Net.java:24-84](), [core/src/mindustry/net/ArcNetProvider.java:29-169](), [desktop/src/mindustry/desktop/steam/SNet.java:24-44]()

---

## Packet Flow and Serialization

### Packet Registration

All packets are registered in static initializers and assigned numeric IDs for network transmission.

```mermaid
graph LR
    PacketClass["Packet Class<br/>(e.g., ConnectPacket)"]
    Prov["Prov&lt;Packet&gt;<br/>(constructor reference)"]
    Registry["packetProvs<br/>(Seq)"]
    PacketId["Packet ID<br/>(byte index)"]
    
    PacketClass -->|"registerPacket()"| Prov
    Prov --> Registry
    Registry -->|"index in array"| PacketId
```

**Packet Registration Flow:**
1. `Call.registerPackets()` invokes auto-generated registration code [core/src/mindustry/net/Net.java:55]()
2. Each packet type gets a `Prov<T>` constructor reference [core/src/mindustry/net/Net.java:59]()
3. Packets receive sequential byte IDs based on registration order [core/src/mindustry/net/Net.java:60]()
4. `getPacketId()` and `newPacket()` enable bidirectional conversion [core/src/mindustry/net/Net.java:68-81]()

**Sources:** [core/src/mindustry/net/Net.java:46-81]()

### TypeIO Serialization

`TypeIO` provides thread-safe read/write methods for all game objects transmitted over the network via code-generated entity systems.

**Key Serialization Methods:**

| Method | Purpose | Type ID Range |
|--------|---------|---------------|
| `writeObject(Writes, Object)` | Writes typed objects with type byte prefix | 0-23 [core/src/mindustry/io/TypeIO.java:42-155]() |
| `readObject(Reads)` | Reads typed objects using type discriminator | - [core/src/mindustry/io/TypeIO.java:157-180]() |
| `writeString(Writes, String)` | Serializes strings with null handling | - [core/src/mindustry/io/TypeIO.java:554-563]() |
| `writeVec2(Writes, Vec2)` | Serializes 2D vectors | 19 [core/src/mindustry/io/TypeIO.java:127-130]() |

**Object Type Encoding:**
```mermaid
graph TD
    Object["Object to serialize"]
    TypeByte["TypeIO.writeObject()"]
    
    Object --> TypeByte
    TypeByte --> IntCase["1: Integer"]
    TypeByte --> FloatCase["3: Float"]
    TypeByte --> StringCase["4: String"]
    TypeByte --> ContentCase["5: Content (id)"]
    TypeByte --> BuildingCase["12: Building (pos)"]
    TypeByte --> UnitCase["17: Unit (id)"]
    
    IntCase --> WriteData["write.i(i)"]
    FloatCase --> WriteData["write.f(f)"]
    StringCase --> WriteData["TypeIO.writeString()"]
    ContentCase --> WriteData["write.b(type); write.s(id)"]
    BuildingCase --> WriteData["write.i(pos)"]
    UnitCase --> WriteData["write.i(id)"]
```

**Sources:** [core/src/mindustry/io/TypeIO.java:39-213]()

---

## Synchronization Mechanisms

The server uses differentiated synchronization strategies based on data criticality and update frequency.

### Snapshot Types and Frequencies

```mermaid
graph TB
    subgraph "Client → Server"
        ClientSnap["clientSnapshot<br/>~12 Hz (every 4 ticks)<br/>UDP unreliable"]
        ClientData["• Position (x,y)<br/>• Velocity<br/>• Pointer (aimX, aimY)<br/>• Actions (shooting, boosting)<br/>• Build plans"]
        ClientSnap --> ClientData
    end
    
    subgraph "Server → Client (Continuous)"
        EntitySnap["entitySnapshot<br/>Continuous UDP<br/>unreliable"]
        EntityData["• SyncComp entities<br/>• Position/rotation<br/>• Interpolated state"]
        
        StateSnap["stateSnapshot<br/>Continuous UDP<br/>unreliable"]
        StateData["• Wave time/number<br/>• Enemy count<br/>• Paused state<br/>• Core items"]
        
        EntitySnap --> EntityData
        StateSnap --> StateData
    end
    
    subgraph "Server → Client (Periodic)"
        BlockSnap["blockSnapshot<br/>6 seconds (360 ticks)<br/>TCP reliable"]
        BlockData["• Building state<br/>• Module data<br/>• Config values"]
        
        HealthSnap["healthSnapshot<br/>0.5 seconds (batched)<br/>UDP unreliable"]
        HealthData["• Building health<br/>• Compressed format"]
        
        BlockSnap --> BlockData
        HealthSnap --> HealthData
    end
```

**Sources:** [core/src/mindustry/core/NetServer.java:38-44](), [core/src/mindustry/core/NetClient.java:39-45]()

### Client Snapshot Transmission

Clients send snapshots at ~12 Hz (every 4 ticks) containing player state and intentions:

**clientSnapshot Packet Contents:**
1. **Identity**: Snapshot ID, unit ID, dead flag
2. **Position**: x, y, velocity (validated against max speed)
3. **Aim**: mouse position (`mouseX`, `mouseY`), rotation
4. **Actions**: `typing`, `shooting`, `boosting` [core/src/mindustry/entities/comp/PlayerComp.java:44-47]()
5. **Build Plans**: Queue of build requests (size-limited to 20) [core/src/mindustry/io/TypeIO.java:40]()

**Position Validation:**
The server validates client-reported positions and teleports players back if they deviate beyond `correctDist` (14 tiles):

```mermaid
graph TD
    ClientPos["Client reports position"]
    ServerCalc["NetServer.handleServerReceived(clientSnapshot)"]
    DistCheck["dist > correctDist?"]
    
    ClientPos --> ServerCalc
    ServerCalc --> DistCheck
    
    DistCheck -->|Yes| Teleport["Call.setPosition()<br/>teleport client back"]
    DistCheck -->|No| Accept["Accept position"]
```

**Sources:** [core/src/mindustry/core/NetServer.java:53, 637-784](), [core/src/mindustry/core/NetClient.java:685-711]()

### Entity Snapshot Distribution

The server continuously sends entity state via UDP:

**Entity Snapshot Process:**
1. Server iterates through `Groups.sync` entities in view range.
2. For each entity, writes: ID, type ID, and sync data via `writeSync()`.
3. Compresses batch with LZ4 if size exceeds threshold.
4. Sends as unreliable UDP to each client [core/src/mindustry/core/NetServer.java:932-1030]().

**Client Reception:**
1. Decompresses snapshot data using `LZ4SafeDecompressor` [core/src/mindustry/net/ArcNetProvider.java:37]().
2. For each entity: looks up by ID or creates new instance.
3. Calls `entity.readSync()` to update state.
4. Adds new entities to world [core/src/mindustry/core/NetClient.java:447-498]().

**Sources:** [core/src/mindustry/core/NetServer.java:932-1030](), [core/src/mindustry/core/NetClient.java:483-509]()

### Block Synchronization

Building state uses reliable TCP transmission every 6 seconds:

**Block Sync Timing:**
- `blockSyncTime = Timekeeper.ofSeconds(6f)` [core/src/mindustry/core/NetServer.java:42]().

**Sync Process:**
1. Server checks timer for block synchronization.
2. Iterates buildings in each client's view bounds.
3. Writes: position, block ID, building data via `writeSync()`.
4. Sends as reliable TCP packet [core/src/mindustry/core/NetServer.java:949-988]().

**Health Updates:**
Building health changes are batched and sent via `healthSyncTime` (0.5s) [core/src/mindustry/core/NetServer.java:43]().

**Sources:** [core/src/mindustry/core/NetServer.java:38-44, 906-988]()

---

## Connection Lifecycle

### Connection Handshake

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    
    C->>S: TCP Connect
    S->>C: ConnectionEvent
    Note over S: NetServer.admins.isIPBanned()
    
    C->>S: ConnectPacket<br/>{uuid, name, mods, version, mobile}
    Note over S: Validate UUID, check whitelist
    Note over S: Check version match
    Note over S: Check mod compatibility
    Note over S: Assign team
    
    S->>C: WorldStream (BEGIN)
    S->>C: StreamChunk 1..N
    Note over C: NetworkIO.loadWorld()
    
    C->>S: requestWorld() / connectConfirm()
    Note over S: Player.add()
    S-->>All: PlayerJoin event
```

**Sources:** [core/src/mindustry/core/NetServer.java:140-303](), [core/src/mindustry/core/NetClient.java:78-148]()

### Connection Validation

The server performs multiple validation checks during connection:

| Check | File/Line | Rejection Reason |
|-------|-----------|------------------|
| IP/Subnet ban | [core/src/mindustry/core/NetServer.java:143-150]() | `KickReason.banned` |
| UUID null | [core/src/mindustry/core/NetServer.java:168-171]() | `ui.showErrorMessage("@invalidid")` |
| Recent kick | [core/src/mindustry/core/NetServer.java:178-181]() | `KickReason.recentKick` |
| Player limit | [core/src/mindustry/core/NetServer.java:183-186]() | `KickReason.playerLimit` |
| Mod mismatch | [core/src/mindustry/core/NetServer.java:188-204]() | Custom message with mod list |
| Version mismatch | [core/src/mindustry/core/NetServer.java:217-220]() | `KickReason.typeMismatch` |

**Sources:** [core/src/mindustry/core/NetServer.java:143-303]()

---

## Network Providers

### ArcNetProvider (TCP/UDP)

Standard network implementation using Arc networking library:

**Buffer Sizes:**
- **Client**: 16KB TCP/UDP buffers [core/src/mindustry/net/ArcNetProvider.java:62]()
- **Server**: 32KB TCP / 16KB UDP buffers [core/src/mindustry/net/ArcNetProvider.java:110]()

**Connection Management:**

```mermaid
graph TD
    ArcServer["arc.net.Server"]
    Listener["NetListener.connected()"]
    
    ArcServer --> Listener
    Listener --> CheckDOS{admins.isDosBlacklisted?}
    CheckDOS -->|Yes| Close["connection.close()"]
    CheckDOS -->|No| AddConn["Create ArcConnection<br/>net.handleServerReceived()"]
    
    ArcServer --> Received["NetListener.received()"]
    Received --> CheckSpam{packetRate.allow?}
    CheckSpam -->|No| Blacklist["Blacklist IP<br/>close connection"]
    CheckSpam -->|Yes| Process["net.handleServerReceived(packet)"]
```

**Sources:** [core/src/mindustry/net/ArcNetProvider.java:110-168]()

### Steam Networking Provider (SNet)

Alternative provider for Steam P2P networking:

**Steam Integration:**
- **SteamNetworking**: Handles P2P packet transmission via `snet.readP2PPacket()` [desktop/src/mindustry/desktop/steam/SNet.java:57]().
- **SteamMatchmaking**: Manages lobby creation and discovery [desktop/src/mindustry/desktop/steam/SNet.java:26]().

**Address Format:**
Steam connections use addresses prefixed with `"steam:"` followed by the account ID [desktop/src/mindustry/desktop/steam/SNet.java:79]().

**Sources:** [desktop/src/mindustry/desktop/steam/SNet.java:24-106]()

---

## Anti-Spam and Rate Limiting

### Chat and Action Rate Limits

The `Administration` system enforces multiple rate limits to prevent griefing:

**Chat Filtering:**
- **Message Rate**: `Config.messageRateLimit` controls delay between messages [mindustry/net/Administration.java:43]().
- **Duplicate detection**: Prevents sending identical messages within 10 seconds [mindustry/net/Administration.java:60]().

**Action Filtering:**
- **Interaction Rate**: Tracks block interactions via `Ratekeeper` [mindustry/net/Administration.java:79]().
- **Thresholds**: Kicks players if they exceed `Config.interactRateKick` occurrences [mindustry/net/Administration.java:83]().

**Sources:** [core/src/mindustry/net/Administration.java:38-94]()

---

# Page: Administration and Security

# Administration and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/async/AsyncCore.java
- core/src/mindustry/async/AvoidanceProcess.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/graphics/DebugCollisionRenderer.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java
- server/src/mindustry/server/ServerLauncher.java

</details>



This page documents Mindustry's administration system, covering security measures, player management, and server configuration. The administration logic is primarily centered around the `Administration` class, which handles filters, bans, and persistent player data.

## Overview

The administration system provides tools for server administrators to moderate players, configure server behavior, and prevent common network attacks. It integrates directly with the networking core to validate every connection and player action.

```mermaid
flowchart TD
    subgraph "Administration Core"
        ADM["Administration.java"]
        PI["PlayerInfo"]
        CF["ChatFilter"]
        AF["ActionFilter"]
    end

    subgraph "Security Systems"
        BAN["Ban System (IP/UUID/Subnet)"]
        AS["Anti-Spam / Rate Limiting"]
        WL["Whitelist"]
        DOS["DOS Blacklist"]
    end

    subgraph "Server Interface"
        SC["ServerControl.java"]
        NS["NetServer.java"]
        UI["Admins/Bans Dialogs"]
    end

    ADM --> PI
    ADM --> BAN
    ADM --> AS
    ADM --> WL
    ADM --> DOS
    NS --> ADM
    SC --> ADM
    UI --> ADM
```

Sources: [core/src/mindustry/net/Administration.java:23-34](), [core/src/mindustry/core/NetServer.java:55-56](), [server/src/mindustry/server/ServerControl.java:47-57]()

## Administration Data Model

The `Administration` class manages a mapping of UUIDs to `PlayerInfo` objects. This data is persistent and tracks player history across sessions.

### Player Information tracking
The `PlayerInfo` class (inner class of `Administration`) stores:
- **Identifiers**: UUID, USID, and a history of used IPs and Names. [core/src/mindustry/net/Administration.java:24-25]()
- **Moderation State**: Ban status and admin status. [core/src/mindustry/net/Administration.java:26-33]()
- **Statistics**: Join count, kick count, and last seen timestamp. [core/src/mindustry/net/Administration.java:114-120]()
- **Security Context**: Rate-limiting objects (`Ratekeeper`) and message infraction counters. [core/src/mindustry/net/Administration.java:46-52]()

Sources: [core/src/mindustry/net/Administration.java:23-36](), [core/src/mindustry/net/Administration.java:109-120]()

## Security and Moderation Systems

### Ban Management
Mindustry supports three layers of banning, handled in `Administration.java`:
1. **UUID Ban**: Blocks a specific unique identifier. [core/src/mindustry/net/Administration.java:24-25]()
2. **IP Ban**: Blocks a specific IPv4/IPv6 address. [core/src/mindustry/net/Administration.java:26]()
3. **Subnet Ban**: Blocks an entire IP range (prefix-based). [core/src/mindustry/net/Administration.java:30]()

When a connection is initiated in `NetServer`, it checks these lists before allowing the `ConnectPacket` to be processed. [core/src/mindustry/core/NetServer.java:143-150]()

### Anti-Spam and Rate Limiting
The system uses `ChatFilter` and `ActionFilter` to implement real-time security.

- **Chat Rate Limiting**: Prevents players from sending messages faster than `Config.messageRateLimit`. It also blocks identical consecutive messages within 10 seconds. [core/src/mindustry/net/Administration.java:42-70]()
- **Interaction Rate Limiting**: Uses an `ActionFilter` to track how quickly a player interacts with blocks (configuring, breaking, placing). If the rate exceeds `Config.interactRateLimit`, the action is blocked or the player is kicked. [core/src/mindustry/net/Administration.java:73-93]()

### DOS Protection
The `ArcNetProvider` includes logic to detect and mitigate potential Denial of Service attacks:
- **IP Blacklisting**: IPs that spam malformed or high-frequency packets are added to `dosBlacklist`. [core/src/mindustry/net/ArcNetProvider.java:163-168]()
- **Connection Limits**: The server enforces a maximum connection count per IP and a global player limit. [core/src/mindustry/net/ArcNetProvider.java:127-132]()

Sources: [core/src/mindustry/net/Administration.java:41-94](), [core/src/mindustry/net/ArcNetProvider.java:160-175]()

## Server Control and Commands

`ServerControl` (in the `server` module) is the entry point for headless server administration. It manages the `CommandHandler` for console input.

### Command Execution Flow
When a string is entered into the server console, it follows this path:

```mermaid
sequenceDiagram
    participant Console as System.in / LineReader
    participant SC as ServerControl
    participant CH as CommandHandler
    participant NS as NetServer

    Console->>SC: handleCommandString(line)
    SC->>CH: handleMessage(line)
    Note right of CH: Validates arguments & permissions
    CH->>SC: Execute registered Runnable/Cons
    SC->>NS: (Optional) Broadcast say/kick/map change
```

Sources: [server/src/mindustry/server/ServerControl.java:83-104](), [server/src/mindustry/server/ServerControl.java:319-325]()

### Core Administrative Commands
| Command | Implementation Site | Purpose |
| :--- | :--- | :--- |
| `ban` / `unban` | `ServerControl.java` | Manages UUID and IP ban lists via `admins`. |
| `kick` | `NetServer.java` | Disconnects a player with a `KickReason`. |
| `votekick` | `NetServer.java` | Initiates a `VoteSession` for players to remove a user. |
| `whitelist` | `ServerControl.java` | Toggles and manages the server whitelist. |
| `config` | `ServerControl.java` | Modifies `Config` values like `antiSpam` or `strict`. |

Sources: [server/src/mindustry/server/ServerControl.java:320-659](), [core/src/mindustry/core/NetServer.java:109-117]()

## Votekick System Implementation

The votekick system is managed by `NetServer` and allows players to remove disruptive users without admin intervention.

- **Session Management**: Only one `VoteSession` can be active at a time (`currentlyKicking`). [core/src/mindustry/core/NetServer.java:110]()
- **Scaling Requirements**: The number of votes required is calculated based on the current player count.
- **Cooldowns**: To prevent abuse, players have a cooldown between starting votes (`voteCooldown`). [core/src/mindustry/core/NetServer.java:116]()

Sources: [core/src/mindustry/core/NetServer.java:109-117](), [core/src/mindustry/core/NetServer.java:359-426]()

## UI Administration Tools

For non-headless environments (Host/Play), the `UI` class provides dialogs for managing administration tasks:
- `BansDialog`: Visual interface for `bannedIPs` and `playerInfo` (banned). [core/src/mindustry/core/UI.java:68]()
- `AdminsDialog`: Interface for promoting or demoting players to admin status. [core/src/mindustry/core/UI.java:69]()
- `TraceDialog`: Allows admins to view technical details and packet information for a specific player. [core/src/mindustry/core/UI.java:70]()

Sources: [core/src/mindustry/core/UI.java:68-70](), [core/src/mindustry/core/UI.java:219-221]()

## Implementation Details: Action Filtering

The `ActionFilter` system allows plugins or core logic to intercept any player action.

```java
// Example of how NetServer uses allowAction to validate a tile interaction
if(!admins.allowAction(player, ActionType.configure, tile, action -> {
    action.tile = tile;
    action.value = value;
})){
    return; // Action is suppressed by filters
}
```

This system is used for:
1. **Permission Plugins**: Restricting certain blocks to specific ranks.
2. **Grief Prevention**: Blocking mass-deconstruction or spam-configuring.
3. **Internal Validation**: Ensuring players are within reach of the block they are interacting with.

Sources: [core/src/mindustry/net/Administration.java:163-182](), [core/src/mindustry/net/Administration.java:73-93]()

---

# Page: Server Discovery and Listings

# Server Discovery and Listings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SERVERLIST.md
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/ServerGroup.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java
- servers_v6.json
- servers_v7.json

</details>



## Purpose and Scope

This document describes how Mindustry clients discover and connect to multiplayer servers. It covers the four primary discovery mechanisms: LAN multicast, user-saved remote servers, GitHub-hosted community server lists, and Steam matchmaking. For information about the actual server-client connection process and packet handling, see [Server and Client Architecture](#8.1). For server administration and security features, see [Administration and Security](#8.2).

---

## Discovery Mechanisms Overview

Mindustry implements multiple parallel server discovery systems to maximize server visibility across different network environments. The system is abstracted through the `NetProvider` interface, allowing platform-specific implementations like `ArcNetProvider` (standard UDP) and `SNet` (Steam P2P).

```mermaid
graph TB
    Client["Client<br/>(NetClient)"]
    
    subgraph "Discovery Methods"
        LAN["LAN Multicast<br/>UDP Broadcast<br/>(ArcNetProvider)"]
        Remote["Remote Servers<br/>User Settings<br/>(ServerGroup)"]
        GitHub["GitHub Community Lists<br/>servers_v7.json"]
        Steam["Steam Matchmaking<br/>Lobby System<br/>(SNet)"]
    end
    
    subgraph "Results"
        HostList["Host Objects<br/>IP + Metadata"]
        ServerUI["Server Browser UI<br/>JoinDialog"]
    end
    
    Client --> LAN
    Client --> Remote
    Client --> GitHub
    Client --> Steam
    
    LAN --> HostList
    Remote --> HostList
    GitHub --> HostList
    Steam --> HostList
    
    HostList --> ServerUI
```

**Sources**: [core/src/mindustry/net/ArcNetProvider.java:111-118](), [desktop/src/mindustry/desktop/steam/SNet.java:24-42](), [core/src/mindustry/ui/dialogs/JoinDialog.java:1-50]()

---

## LAN Discovery via Multicast

### Multicast Configuration

LAN discovery uses UDP multicast to discover servers on the local network. The `ArcNetProvider` broadcasts discovery packets to a specific multicast group and listens for responses from active servers.

| Parameter | Value | Location |
|-----------|-------|----------|
| Multicast Group | `227.2.4.7` | `Vars.multicastGroup` |
| Multicast Port | `20151` | `Vars.multicastPort` |
| Buffer Size | 512 bytes | `ArcNetProvider.packetSupplier` |

**Sources**: [core/src/mindustry/net/ArcNetProvider.java:31](), [core/src/mindustry/net/ArcNetProvider.java:111-112]()

### Discovery Protocol

```mermaid
sequenceDiagram
    participant C as Client (ArcNetProvider)
    participant N as Network
    participant S as Server (ArcNetProvider)
    
    C->>N: UDP Multicast to 227.2.4.7:20151
    N->>S: Discovery Request Received
    S->>S: NetworkIO.writeServerData()
    S->>C: UDP Unicast Response (ByteBuffer)
    C->>C: NetworkIO.readServerData()
    C->>C: Create Host object
```

**Sources**: [core/src/mindustry/net/ArcNetProvider.java:112-118](), [core/src/mindustry/io/NetworkIO.java:1-100]()

### Server Response Handler

Servers running `ArcNetProvider` set up a `DiscoveryHandler`. When a discovery packet is received, the server responds with a serialized snapshot of its current state using `NetworkIO.writeServerData()`.

- **Response Content**: Includes server name, current map, player count, player limit, wave number, and version info.
- **Implementation**: [core/src/mindustry/net/ArcNetProvider.java:112-118]()

---

## Remote Server Lists and Data Model

### ServerGroup Data Model

Servers added by the user or fetched from remote lists are managed via the `ServerGroup` class. This model handles persistence and organization in the UI.

```mermaid
classDiagram
    class ServerGroup {
        +String name
        +String[] addresses
        +boolean prioritized
        +boolean hidden()
        +boolean favorite()
        +void setHidden(boolean)
        +void setFavorite(boolean)
        -String key()
    }
    
    note for ServerGroup "Persists in Core.settings\nvia key prefix 'server-'"
```

**Sources**: [core/src/mindustry/net/ServerGroup.java:1-43]()

### Persistence Logic

The `ServerGroup` uses `Core.settings` to store user preferences. The settings key is derived from the group name or the first address in the list to ensure uniqueness.

- **Hidden State**: `server-<key>-hidden` [core/src/mindustry/net/ServerGroup.java:31]()
- **Favorite State**: `server-<key>-favorite` [core/src/mindustry/net/ServerGroup.java:39]()

---

## GitHub Community Server Lists

### servers_v7.json Format

Mindustry fetches a curated list of public servers from GitHub. The current stable list is `servers_v7.json`. This file is structured as an array of objects, where each object represents a server provider hosting multiple instances.

**Example Entry Analysis**:
```json
{
  "name": "EscoCorp",
  "address": [
    "194.164.245.98:6567",
    "194.164.245.98:6568",
    "194.164.245.98:6569"
  ]
}
```

**Key List Statistics**:
- **Address Variety**: Includes raw IPs, subdomains (e.g., `node1.stellarch.org`), and custom ports. [servers_v7.json:17, 30, 217]()
- **Scaling**: Providers like "XCore" or "MinDurka" list 9-12 instances per entry. [servers_v7.json:45-57, 58-74]()

**Sources**: [servers_v7.json:1-284]()

### Legacy and Community Maintenance

- **Legacy Support**: `servers_v6.json` remains for v6 clients, featuring older community hubs like "Ranked" and "TWS". [servers_v6.json:1-22]()
- **Deprecation**: The community server lists in the main repository are currently frozen. New listings are directed to a dedicated `MindustryServerList` repository. [SERVERLIST.md:1-4]()

---

## Steam Matchmaking Integration

### SNet Implementation

On desktop platforms with Steam enabled, `SNet` provides an alternative `NetProvider` that utilizes Steam's P2P networking and matchmaking lobbies.

```mermaid
graph LR
    SNet["SNet (NetProvider)"]
    Matchmaking["SteamMatchmaking"]
    Networking["SteamNetworking"]
    
    SNet --> Matchmaking
    SNet --> Networking
    
    Matchmaking -- "Lobby Search" --> Results["Host Objects"]
    Networking -- "P2P Packets" --> ClientServer["NetClient/NetServer"]
```

**Sources**: [desktop/src/mindustry/desktop/steam/SNet.java:24-42]()

### Steam Connection Handling

Steam "addresses" are formatted as `steam:<AccountID>`. When a client receives a `Connect` packet via Steam, it identifies the sender's `SteamID` to establish the P2P pipe.

- **Connection Receipt**: [desktop/src/mindustry/desktop/steam/SNet.java:76-85]()
- **Address Translation**: `ConnectPacket.uuid` is populated with the Steam Account ID when the address starts with `steam:`. [core/src/mindustry/core/NetServer.java:161-163]()

---

## Technical Discovery Flow

### Ping and Metadata Retrieval

When the `JoinDialog` is opened, the client pings all known server addresses. This is performed using UDP datagrams containing a "ping" header.

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Client sends `[-2, 1]` to server UDP port | [core/src/mindustry/net/ArcNetProvider.java:277]() |
| 2 | Server receives and calls `DiscoveryHandler` | [core/src/mindustry/net/ArcNetProvider.java:112]() |
| 3 | Client parses response into `Host` object | [core/src/mindustry/net/ArcNetProvider.java:280-290]() |

### Connection Initiation

Once a server is selected, the `NetClient` handles the transition from discovery to connection.

1. **Address Resolution**: The client parses the IP and port.
2. **Handshake**: A `ConnectPacket` is sent containing client metadata (name, version, mods, UUID). [core/src/mindustry/core/NetClient.java:105-114]()
3. **Validation**: The `NetServer` checks for bans (IP, UUID, or Subnet) before allowing the connection. [core/src/mindustry/core/NetServer.java:143-150]()

**Sources**: [core/src/mindustry/core/NetClient.java:78-123](), [core/src/mindustry/core/NetServer.java:140-150](), [core/src/mindustry/net/Administration.java:136-142]()

---

## Server Browser UI Components

The `JoinDialog` is the primary interface for discovery. It orchestrates several fragments:

- **Local Discovery**: Automatically triggers multicast search.
- **Remote Fetching**: Fetches the JSON lists from GitHub.
- **Server Entry Rendering**: Displays the `Host` information (ping, players, map).

**Sources**: [core/src/mindustry/core/UI.java:61](), [core/src/mindustry/ui/dialogs/JoinDialog.java:1-50]()

---

# Page: Modding System

# Modding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/content/TechTree.java
- core/src/mindustry/ctype/Content.java
- core/src/mindustry/ctype/UnlockableContent.java
- core/src/mindustry/editor/data/MapAssetsDialog.java
- core/src/mindustry/editor/data/MapAudioView.java
- core/src/mindustry/editor/data/MapBundlesView.java
- core/src/mindustry/editor/data/MapContentView.java
- core/src/mindustry/editor/data/MapImagesView.java
- core/src/mindustry/editor/data/MapPatchesView.java
- core/src/mindustry/graphics/MultiPacker.java
- core/src/mindustry/io/SaveFileReader.java
- core/src/mindustry/io/SaveIO.java
- core/src/mindustry/io/SaveReadState.java
- core/src/mindustry/io/SaveVersion.java
- core/src/mindustry/io/versions/LegacyRegionSaveVersion.java
- core/src/mindustry/io/versions/Save11.java
- core/src/mindustry/io/versions/Save12.java
- core/src/mindustry/mod/ContentParser.java
- core/src/mindustry/mod/DataAssetCache.java
- core/src/mindustry/mod/DataAudioLoader.java
- core/src/mindustry/mod/DataBundleLoader.java
- core/src/mindustry/mod/DataImagePacker.java
- core/src/mindustry/mod/DataManager.java
- core/src/mindustry/mod/DataPatcher.java
- core/src/mindustry/mod/ModListing.java
- core/src/mindustry/mod/Mods.java
- core/src/mindustry/mod/data/BundleAsset.java
- core/src/mindustry/mod/data/ContentAsset.java
- core/src/mindustry/mod/data/DataAsset.java
- core/src/mindustry/mod/data/DataAssetType.java
- core/src/mindustry/mod/data/ImageAsset.java
- core/src/mindustry/mod/data/PatchAsset.java
- core/src/mindustry/net/NetworkIO.java
- core/src/mindustry/ui/dialogs/ContentInfoDialog.java
- core/src/mindustry/ui/dialogs/DatabaseDialog.java
- core/src/mindustry/ui/dialogs/ModBrowserDialog.java
- core/src/mindustry/ui/dialogs/ModsDialog.java
- core/src/mindustry/ui/dialogs/ResearchDialog.java
- core/src/mindustry/world/blocks/environment/OreBlock.java
- core/src/mindustry/world/blocks/environment/ShallowLiquid.java
- core/src/mindustry/world/meta/Stats.java
- tests/src/test/java/PatcherTests.java

</details>



The Mindustry modding system allows developers to extend the game by adding new content, including blocks, units, weapons, and more. This page covers the core components of the modding framework and their technical implementation.

## Overview

Mindustry's modding system consists of a set of core components that handle mod loading, content parsing, and integration with the game. Mods can add new content, override existing assets, and execute custom logic through scripts.

```mermaid
graph TD
    subgraph "Mod Structure"
        meta["mod.json/hjson"] --> mod["LoadedMod"]
        scripts["scripts/*.js"] --> mod
        content["content/*.json"] --> mod
        sprites["sprites/*.png"] --> mod
        bundles["bundles/*"] --> mod
        override["sprites-override/*.png"] --> mod
    end
    
    subgraph "Core Mod System"
        mod --> mods["Mods"]
        mods --> parser["ContentParser"]
        mods --> scriptsEngine["Scripts"]
        mods --> packer["MultiPacker"]
    end
    
    subgraph "Game Integration"
        parser --> contentRegistry["ContentRegistry"]
        scriptsEngine --> events["Events System"]
        packer --> atlas["TextureAtlas"]
        bundles --> localization["Localization"]
    end
```

Sources: [core/src/mindustry/mod/Mods.java:33-60](), [core/src/mindustry/mod/ContentParser.java:57-75]()

## Key Components

### Mods Class

The `Mods` class is the central manager for the modding system. It handles discovery, dependency resolution, and lifecycle management for all `LoadedMod` instances.

```mermaid
classDiagram
    class Mods {
        +Seq~LoadedMod~ mods
        +Json json
        +Scripts scripts
        +ContentParser parser
        +ModClassLoader mainLoader
        +importMod(Fi file)
        +loadAsync()
        +eachEnabled(Cons~LoadedMod~ cons)
        +getConfig(Mod mod)
        +getConfigFolder(Mod mod)
    }
    
    class LoadedMod {
        +String name
        +Fi file
        +Fi root
        +ModMeta meta
        +Mod main
        +ClassLoader loader
        +boolean enabled()
    }
    
    Mods --> "0..*" LoadedMod
```

The `Mods` class handles:
- Loading mods from files or directories [core/src/mindustry/mod/Mods.java:107-149]()
- Managing enabled/disabled states via `Core.settings` [core/src/mindustry/mod/Mods.java:134-134]()
- Processing and packing sprite resources asynchronously [core/src/mindustry/mod/Mods.java:153-180]()
- Providing configuration utilities for mods [core/src/mindustry/mod/Mods.java:68-80]()

Sources: [core/src/mindustry/mod/Mods.java:33-180]()

### ContentParser

The `ContentParser` class parses JSON/HJSON content definitions into usable game objects. It uses a `classParsers` map to handle complex types like `Effect`, `Color`, and `StatusEffect`.

```mermaid
graph TD
    subgraph "Content Parsing Flow"
        json["JSON Content Definition"] --> typeResolve["Resolve Content Type"]
        typeResolve --> instance["Create Content Instance"]
        instance --> fields["Parse Fields"]
        fields --> references["Resolve References"]
    end
    
    subgraph "Field Parser Map"
        classParsers["classParsers: ObjectMap"]
        classParsers --> effect["Effect.class"]
        classParsers --> color["Color.class"]
        classParsers --> region["TextureRegion.class"]
        classParsers --> status["StatusEffect.class"]
    end
```

The ContentParser:
- Maps `ContentType` to concrete classes [core/src/mindustry/mod/ContentParser.java:59-62]()
- Determines the appropriate Java class for the content type [core/src/mindustry/mod/ContentParser.java:71-154]()
- Processes fields based on their types using specialized parsers [core/src/mindustry/mod/ContentParser.java:89-143]()

Sources: [core/src/mindustry/mod/ContentParser.java:57-166]()

## Mod Structure

A typical Mindustry mod consists of metadata, content definitions, scripts, and assets. The system recognizes metadata in several formats: `mod.json`, `mod.hjson`, `plugin.json`, or `plugin.hjson` [core/src/mindustry/mod/Mods.java:34-34]().

The `LoadedMod` class encapsulates the mod's file system root and metadata [core/src/mindustry/mod/Mods.java:48-55](). Mods can also include:
- `sprites/`: New textures to be packed into the game's atlas [core/src/mindustry/mod/Mods.java:166-166]().
- `sprites-override/`: Textures that replace vanilla assets [core/src/mindustry/mod/Mods.java:167-167]().
- `bundles/`: Localization files [core/src/mindustry/mod/Mods.java:45-46]().

Sources: [core/src/mindustry/mod/Mods.java:34-170]()

## Mod Loading and Management

Mods are discovered in the local filesystem, Steam Workshop, or imported via GitHub. The system uses a `ModClassLoader` to isolate mod classes and handles dependency resolution to ensure mods load in the correct order.

For details, see [Mod Loading and Management](#9.1).

## Content Extensions and Parsing

Mindustry uses a flexible JSON/HJSON system for defining content. The `DataPatcher` system allows for modifying existing game data at runtime without overwriting core files, supporting features like unit factory plan additions or weapon reassignments.

For details, see [Content Extensions and Parsing](#9.2).

```mermaid
graph LR
    subgraph "Data Modification Space"
        json["JSON Patch"] -- "DataPatcher.apply()" --> patch["PatchAsset"]
        patch -- "ContentParser.parse()" --> content["Content Entity"]
    end

    subgraph "Code Entity Space"
        content --> Block["mindustry.world.Block"]
        content --> UnitType["mindustry.type.UnitType"]
        patch --> Stats["mindustry.world.meta.Stats"]
    end
```

Sources: [core/src/mindustry/mod/DataPatcher.java:86-138](), [tests/src/test/java/PatcherTests.java:51-84]()

## Mod Management UI

The `ModsDialog` provides the user interface for managing mods. It includes:
- **Mod Browser**: For discovering and installing mods from GitHub [core/src/mindustry/ui/dialogs/ModsDialog.java:79-106]().
- **Importing**: Support for importing `.zip` or `.jar` files and GitHub URLs [core/src/mindustry/ui/dialogs/ModsDialog.java:127-167]().
- **Reloading**: Logic to detect when a mod change requires a game restart [core/src/mindustry/mod/Mods.java:132-132]().

Sources: [core/src/mindustry/ui/dialogs/ModsDialog.java:30-176](), [core/src/mindustry/mod/Mods.java:132-132]()

## Integration with Game Systems

### Tech Tree and Research
Mods integrate with the tech tree via `TechNode` definitions. The `TechTree` class manages the hierarchy of researchable content [core/src/mindustry/content/TechTree.java:13-29](). Unlockable content tracks its own research state and requirements [core/src/mindustry/ctype/UnlockableContent.java:87-95]().

### Save System
Mods can register custom data to be saved with world files using `SaveVersion.addCustomChunk` [core/src/mindustry/io/SaveVersion.java:39-41](). This allows mods to persist complex state across save/load cycles [core/src/mindustry/io/SaveVersion.java:89-111]().

Sources: [core/src/mindustry/content/TechTree.java:13-102](), [core/src/mindustry/io/SaveVersion.java:30-111](), [core/src/mindustry/ctype/UnlockableContent.java:25-95]()

---

# Page: Mod Loading and Management

# Mod Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/ctype/UnlockableContent.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/graphics/MultiPacker.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/ModListing.java
- core/src/mindustry/mod/Mods.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/type/Weather.java
- core/src/mindustry/ui/dialogs/ContentInfoDialog.java
- core/src/mindustry/ui/dialogs/DatabaseDialog.java
- core/src/mindustry/ui/dialogs/ModBrowserDialog.java
- core/src/mindustry/ui/dialogs/ModsDialog.java
- core/src/mindustry/world/blocks/environment/OreBlock.java
- core/src/mindustry/world/blocks/environment/ShallowLiquid.java
- core/src/mindustry/world/meta/Stats.java
- desktop/src/mindustry/desktop/DesktopLauncher.java
- ios/src/mindustry/ios/IOSLauncher.java
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



This page explains how Mindustry handles loading, management, and execution of mods. For information about creating mods or the scripting system, see [Content Extensions and Parsing](#9.2).

## Overview

Mindustry's mod system allows players to extend the game with custom content, behaviors, and scripts. The mod system handles discovering, loading, validating, and managing these mods throughout the game's lifecycle.

### Mod Lifecycle

```mermaid
flowchart TD
    A["Discovery Phase\nFind mods in directories/archives"] --> B["Load Phase\nParse metadata & initialize"]
    B --> C["Validation Phase\nCheck compatibility & dependencies"]
    C --> D["Execution Phase\nLoad content & run scripts"]
    D --> E["Runtime Phase\nMods active in game"]
    
    F["User Management\nEnable/disable mods"] --> A
    F --> C
```

Sources: [core/src/mindustry/mod/Mods.java:490-543](), [core/src/mindustry/mod/Mods.java:857-867]()

## Mod Discovery

Mindustry discovers mods from three primary sources:

### Discovery Sources

| Source | Implementation | Method |
|--------|---------------|--------|
| Local Directory | `modDirectory.list()` | Scans for `.jar`, `.zip` files and directories containing metadata |
| Steam Workshop | `platform.getWorkshopContent(LoadedMod.class)` | Returns `Fi` objects from Workshop subscriptions |
| Internal Assets | `mods.listFiles("maps", ...)` | Loads mod-provided maps and content |

**Discovery Process in `Mods.load()`**

```mermaid
flowchart TD
    load["load()"] --> scanLocal["Scan modDirectory\nfor jar/zip/folders"]
    scanLocal --> checkMeta["Check for metaFiles:\nmod.json/hjson\nplugin.json/hjson"]
    checkMeta --> addCandidate["Add to candidates"]
    
    load --> workshopScan["platform.getWorkshopContent()"]
    workshopScan --> addCandidate
    
    addCandidate --> findMeta["findMeta(resolveRoot(file))"]
    findMeta --> createMapping["mapping.put(meta.internalName, file)"]
    createMapping --> resolveDeps["resolveDependencies(metas)"]
    resolveDeps --> loadEach["loadMod(file, false, enabled)"]
    loadEach --> addToList["mods.add(mod)"]
```

The discovery process:
1. Lists all potential mod files from `modDirectory` using file extension filters [core/src/mindustry/mod/Mods.java:490-500]().
2. Checks each candidate for valid metadata files defined in `metaFiles` array: `["mod.json", "mod.hjson", "plugin.json", "plugin.hjson"]` [core/src/mindustry/mod/Mods.java:34-35]().
3. Reads metadata using `findMeta()` to create `ModMeta` objects [core/src/mindustry/mod/Mods.java:506-516]().
4. Resolves dependencies and load order using topological sort [core/src/mindustry/mod/Mods.java:518-543]().

Sources: [core/src/mindustry/mod/Mods.java:490-543](), [core/src/mindustry/mod/Mods.java:34-35]()

## Mod Structure

Mods can be packaged as a zip file, a folder, or a Steam Workshop item.

### Mod Directory Structure

```mermaid
flowchart TD
    A["Mod Package"] --> B["Metadata\nmod.json/hjson"]
    A --> C["Assets"]
    A --> D["Scripts"] 
    A --> E["Content Definitions"]
    
    C --> C1["sprites/\nNew sprites"]
    C --> C2["sprites-override/\nReplace existing sprites"]
    C --> C3["bundles/\nLocalization"]
    
    D --> D1["scripts/\nJavaScript files"]
    
    E --> E1["content/\nJSON/HJSON definitions"]
```

The `specialFolders` set defines which directories receive special handling: `["bundles", "sprites", "sprites-override", ".git"]` [core/src/mindustry/mod/Mods.java:46-47]().

Sources: [core/src/mindustry/mod/Mods.java:41-47](), [core/src/mindustry/mod/Mods.java:606-624]()

## Dependency Resolution

After mod discovery, the system resolves dependencies and determines load order using topological sort in `resolveDependencies()`.

### Dependency Resolution Process

**Dependency Graph in `resolveDependencies()`**

```mermaid
flowchart TD
    resolveDeps["resolveDependencies(Seq&lt;ModMeta&gt; metas)"] --> buildGraph["Build dependency graph\nObjectMap&lt;String, Seq&lt;String&gt;&gt;"]
    buildGraph --> detectCircular["Detect circular dependencies\nDFS traversal"]
    detectCircular --> topSort["Topological sort\nReverse post-order"]
    topSort --> returnOrdered["Return OrderedMap\nwith load order"]
    
    detectCircular --> circFound{"Circular\ndependency?"}
    circFound -->|"Yes"| markCircular["Mark as\ncircularDependencies"]
    circFound -->|"No"| topSort
```

The `resolveDependencies()` method:
1. Creates a dependency graph mapping each mod to its dependencies [core/src/mindustry/mod/Mods.java:518-525]().
2. Performs depth-first search to detect circular dependencies [core/src/mindustry/mod/Mods.java:530-535]().
3. Uses topological sort to determine safe loading order [core/src/mindustry/mod/Mods.java:536-540]().

Sources: [core/src/mindustry/mod/Mods.java:518-543](), [core/src/mindustry/mod/Mods.java:566-583]()

## Loading Process

### Loading Phase 

**`loadMod()` Method Flow**

```mermaid
flowchart TD
    loadMod["loadMod(Fi file, boolean add, boolean init)"] --> resolveRoot["resolveRoot(file)\nHandle zip vs directory"]
    resolveRoot --> findMeta["findMeta(root)\nParse metadata"]
    findMeta --> createMod["new LoadedMod(file, root, meta)"]
    
    createMod --> hasMain{"meta.main\nexists?"}
    hasMain -->|"Yes"| loadJar["platform.loadJar(file, mainLoader)"]
    loadJar --> addChild["mainLoader.addChild(loader)"]
    addChild --> loadMainClass["loader.loadClass(meta.main)"]
    loadMainClass --> instantiate["newInstance() as Mod"]
    hasMain -->|"No"| skipMain["No main class"]
    
    instantiate --> shouldInit{"init\nparameter?"}
    skipMain --> shouldInit
    shouldInit -->|"Yes"| callInit["mod.main.init()"]
    shouldInit -->|"No"| skipInit["Skip initialization"]
    callInit --> returnMod["return LoadedMod"]
    skipInit --> returnMod
```

Key steps in `loadMod()`:
1. Resolves root directory (handles both zip archives via `ZipFi` and folders) [core/src/mindustry/mod/Mods.java:557-564]().
2. If `meta.main` exists, loads JAR/zip with platform-specific `loadJar()` [core/src/mindustry/mod/Mods.java:585-595]().
3. Adds child loader to `mainLoader` (enabling child-first class loading) [core/src/mindustry/mod/Mods.java:594]().
4. Calls `mod.init()` if initialization requested [core/src/mindustry/mod/Mods.java:611-615]().

Sources: [core/src/mindustry/mod/Mods.java:557-624](), [core/src/mindustry/ClientLauncher.java:154-178]()

## ModClassLoader Architecture

The `ModClassLoader` implements a child-first class loading strategy, allowing mods to override game classes.

### ModClassLoader Class Structure

```mermaid
classDiagram
    class ModClassLoader {
        -Seq~ClassLoader~ children
        -ThreadLocal~Boolean~ inChild
        +ModClassLoader(ClassLoader parent)
        +addChild(ClassLoader child)
        #findClass(String name)
    }
    
    class Platform {
        <<interface>>
        +loadJar(Fi jar, ClassLoader parent)
    }
    
    ModClassLoader --|> ClassLoader
    ModClassLoader --> "*" ClassLoader : children
    Platform ..> URLClassLoader : creates (Desktop)
    Platform ..> DexClassLoader : creates (Android)
```

### Child-First Loading Mechanism

**`findClass()` Implementation Flow**

```mermaid
flowchart TD
    findClass["findClass(String name)"] --> checkInChild{"inChild.get()\nThreadLocal?"}
    checkInChild -->|"true"| preventRecursion["inChild.set(false)\nthrow ClassNotFoundException"]
    checkInChild -->|"false"| iterateChildren["Iterate children loaders"]
    
    iterateChildren --> tryChild["Set inChild = true\nchild.loadClass(name)"]
    tryChild --> found{"Class\nfound?"}
    found -->|"Yes"| resetFlag["inChild.set(false)"]
    resetFlag --> returnClass["return Class"]
    found -->|"No"| nextChild["Try next child"]
    nextChild --> moreChildren{"More\nchildren?"}
    moreChildren -->|"Yes"| tryChild
    moreChildren -->|"No"| throwNotFound["throw ClassNotFoundException"]
```

The child-first loading strategy tries each child loader first. It uses `ThreadLocal<Boolean> inChild` to prevent infinite recursion when children delegate back to parent [core/src/mindustry/core/Platform.java:21-41](). On Android, `DexClassLoader` is used to handle Dalvik-specific class loading [android/src/mindustry/android/AndroidLauncher.java:80-100]().

Sources: [core/src/mindustry/core/Platform.java:21-42](), [android/src/mindustry/android/AndroidLauncher.java:76-100]()

## Mod Management UI

The `ModsDialog` class provides the user interface for mod management.

### Dialog Structure and Components

**Main Dialog Layout**

```mermaid
flowchart TD
    ModsDialog["ModsDialog extends BaseDialog"] --> topButtons["Top Button Row"]
    ModsDialog --> modsList["Mods List Pane"]
    
    topButtons --> importBtn["Import Button\nmod.import dialog"]
    topButtons --> browserBtn["Browser Button\nModBrowserDialog"]
    
    modsList --> scrollPane["ScrollPane\nDynamic mod list"]
    scrollPane --> modEntry["For each LoadedMod"]
    modEntry --> modButton["Mod Button\nIcon + Name + Description"]
```

### GitHub Import Flow

**`githubImportMod()` Method**

```mermaid
flowchart TD
    import["githubImportMod(repo, isJava, release)"] --> showLoading["ui.loadfrag.show"]
    
    showLoading --> checkType{"isJava\nparameter?"}
    checkType -->|"Unknown"| detectType["HTTP GET repo info"]
    detectType --> isJavaCheck{"language is Java?"}
    
    isJavaCheck -->|"Yes"| javaFlow["githubImportJavaMod()"]
    isJavaCheck -->|"No"| contentFlow["githubImportBranch()"]
    
    javaFlow --> fetchRelease["HTTP GET releases"]
    fetchRelease --> downloadJAR["Download JAR"]
    
    contentFlow --> fetchZip["Download ZIP"]
    
    downloadJAR --> handleMod["handleMod(repo, result)"]
    fetchZip --> handleMod
    handleMod --> importMod["mods.importMod(file)"]
```

Sources: [core/src/mindustry/ui/dialogs/ModsDialog.java:127-176](), [core/src/mindustry/ui/dialogs/ModsDialog.java:188-240]()

### Local Import Process

**`Mods.importMod()` Method**

```mermaid
flowchart TD
    importMod["importMod(Fi file)"] --> cleanName["Clean filename"]
    cleanName --> destFile["Create dest in modDirectory"]
    
    destFile --> tryCopy["Try file.copyTo(dest)"]
    tryCopy --> loadMod["loadMod(dest, true, true)"]
    loadMod --> addList["mods.add(loaded)"]
    addList --> setReload["requiresReload = true"]
    setReload --> enableSetting["Core.settings.put(mod-enabled)"]
```

Sources: [core/src/mindustry/mod/Mods.java:107-149]()

## Content Loading and Scripts

### Content Loading Phase

1. Sprites from `sprites/` and `sprites-override/` are loaded and packed into the texture atlas via `MultiPacker` [core/src/mindustry/mod/Mods.java:159-178]().
2. Content JSON files are parsed using `ContentParser` [core/src/mindustry/mod/Mods.java:44]().
3. Scripts are loaded and evaluated if present using Rhino [core/src/mindustry/mod/Scripts.java:18-38]().

### Script Handling

The `Scripts` class handles the Rhino context and global scope [core/src/mindustry/mod/Scripts.java:24-38](). It loads `scripts/global.js` to provide base functions like `extend` and `importPackage` [core/assets/scripts/global.js:28-43]().

Sources: [core/src/mindustry/mod/Mods.java:153-183](), [core/src/mindustry/mod/Scripts.java:17-38](), [core/assets/scripts/global.js:1-111]()

---

# Page: Content Extensions and Parsing

# Content Extensions and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/TechTree.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/ctype/Content.java
- core/src/mindustry/ctype/UnlockableContent.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/editor/data/MapAssetsDialog.java
- core/src/mindustry/editor/data/MapAudioView.java
- core/src/mindustry/editor/data/MapBundlesView.java
- core/src/mindustry/editor/data/MapContentView.java
- core/src/mindustry/editor/data/MapImagesView.java
- core/src/mindustry/editor/data/MapPatchesView.java
- core/src/mindustry/graphics/MultiPacker.java
- core/src/mindustry/io/SaveFileReader.java
- core/src/mindustry/io/SaveIO.java
- core/src/mindustry/io/SaveReadState.java
- core/src/mindustry/io/SaveVersion.java
- core/src/mindustry/io/versions/LegacyRegionSaveVersion.java
- core/src/mindustry/io/versions/Save11.java
- core/src/mindustry/io/versions/Save12.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/ContentParser.java
- core/src/mindustry/mod/DataAssetCache.java
- core/src/mindustry/mod/DataAudioLoader.java
- core/src/mindustry/mod/DataBundleLoader.java
- core/src/mindustry/mod/DataImagePacker.java
- core/src/mindustry/mod/DataManager.java
- core/src/mindustry/mod/DataPatcher.java
- core/src/mindustry/mod/ModListing.java
- core/src/mindustry/mod/Mods.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/mod/data/BundleAsset.java
- core/src/mindustry/mod/data/ContentAsset.java
- core/src/mindustry/mod/data/DataAsset.java
- core/src/mindustry/mod/data/DataAssetType.java
- core/src/mindustry/mod/data/ImageAsset.java
- core/src/mindustry/mod/data/PatchAsset.java
- core/src/mindustry/net/NetworkIO.java
- core/src/mindustry/type/Weather.java
- core/src/mindustry/ui/dialogs/ContentInfoDialog.java
- core/src/mindustry/ui/dialogs/DatabaseDialog.java
- core/src/mindustry/ui/dialogs/ModBrowserDialog.java
- core/src/mindustry/ui/dialogs/ModsDialog.java
- core/src/mindustry/ui/dialogs/ResearchDialog.java
- core/src/mindustry/world/blocks/environment/OreBlock.java
- core/src/mindustry/world/blocks/environment/ShallowLiquid.java
- core/src/mindustry/world/meta/Stats.java
- desktop/src/mindustry/desktop/DesktopLauncher.java
- ios/src/mindustry/ios/IOSLauncher.java
- tests/src/test/java/PatcherTests.java
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



## Overview

This page documents how mods extend Mindustry's content through multiple systems:

- **JSON/HJSON content parsing** via `ContentParser` to define blocks, units, items, etc.
- **Asset packing pipeline** that integrates mod sprites into texture atlases.
- **Sprite override system** allowing mods to replace core game textures.
- **JavaScript execution** via Rhino for dynamic mod logic.
- **Version compatibility** checking to ensure mods work with the current game version.

These systems work together during mod loading to extend the game without requiring Java code (though Java mods are also supported).

For information about mod discovery, dependency resolution, and class loading, see [Mod Loading and Management](#9.1).

---

## ContentParser Architecture

The `ContentParser` class ([core/src/mindustry/mod/ContentParser.java:57-57]()) serves as the central system for converting JSON/HJSON content definitions into Java objects. It maintains a registry of field parsers that handle the conversion of various types.

### Field Parser Registry

The parser maintains an `ObjectMap<Class<?>, FieldParser> classParsers` ([core/src/mindustry/mod/ContentParser.java:71-71]()) that maps Java classes to their parsing logic:

| Parser Type | Handles | Example Usage |
|-------------|---------|---------------|
| `Effect.class` | Visual effects | `"shootEffect": "shootBig"` |
| `Color.class` | Color values | `"heatColor": "ff0000"` |
| `TextureRegion.class` | Sprite references | `"region": "block-copper"` |
| `StatusEffect.class` | Status effects | `"status": "burning"` |
| `BulletType.class` | Bullet definitions | Nested bullet configs |
| `Attribute.class` | Block attributes | `"attributes": {"heat": 0.5}` |

**Diagram: ContentParser Type Resolution Flow**

```mermaid
graph TD
    JSONFile["JSON/HJSON File<br/>(content/*.json)"]
    Parser["ContentParser.parse()"]
    TypeResolver["Type Resolution<br/>ClassMap.classes"]
    FieldParsers["Field Parser Registry<br/>classParsers"]
    ContentObject["Content Instance<br/>(Block, UnitType, etc.)"]
    
    JSONFile -->|"Read & validate"| Parser
    Parser -->|"Determine content type"| TypeResolver
    TypeResolver -->|"Create instance"| ContentObject
    Parser -->|"Parse each field"| FieldParsers
    FieldParsers -->|"Set field values"| ContentObject
    
    FieldParsers -.->|"Effect parser"| EffectParser["field(Fx.class, data)"]
    FieldParsers -.->|"Color parser"| ColorParser["Color.valueOf()"]
    FieldParsers -.->|"Content ref"| ContentRef["locate() by name"]
    FieldParsers -.->|"Nested object"| NestedParser["Recursive parse()"]
```

**Sources:** [core/src/mindustry/mod/ContentParser.java:71-442](), [core/src/mindustry/mod/ClassMap.java:7-100]()

### JSON to Content Object Pipeline

The parsing process follows this sequence:

```mermaid
graph LR
    subgraph "Input Sources"
        CoreJSON["Core Content<br/>Blocks.java, UnitTypes.java"]
        ModJSON["Mod JSON Files<br/>content/*.json"]
    end
    
    subgraph "Parsing Layer"
        ReadJSON["Jval.read()<br/>Parse JSON/HJSON"]
        Validate["Validate Structure<br/>Check required fields"]
        Instantiate["make(Class)<br/>Create instance"]
        ReadFields["readFields()<br/>Apply all properties"]
    end
    
    subgraph "Field Processing"
        Primitives["Primitive Types<br/>int, float, boolean"]
        Objects["Complex Objects<br/>Recursive parsing"]
        References["Content References<br/>locate() by name"]
        Arrays["Arrays & Sequences<br/>Seq, ObjectMap"]
    end
    
    subgraph "Output"
        ContentRegistry["Content.all()<br/>Registered content"]
    end
    
    ModJSON --> ReadJSON
    ReadJSON --> Validate
    Validate --> Instantiate
    Instantiate --> ReadFields
    
    ReadFields --> Primitives
    ReadFields --> Objects
    ReadFields --> References
    ReadFields --> Arrays
    
    Primitives --> ContentRegistry
    Objects --> ContentRegistry
    References --> ContentRegistry
    Arrays --> ContentRegistry
    
    CoreJSON -.->|"Reference impl"| ContentRegistry
```

**Sources:** [core/src/mindustry/mod/ContentParser.java:450-700](), [core/src/mindustry/mod/ContentParser.java:800-950]()

---

## Sprite Asset Pipeline

Mods extend the game's visual assets through sprite packing, which integrates custom textures into the main texture atlas at load time.

### Sprite Folder Structure

Mods organize sprites in two special directories defined in `Mods` ([core/src/mindustry/mod/Mods.java:46-46]()):

| Folder | Purpose | Priority |
|--------|---------|----------|
| `sprites/` | Add new sprites | Normal - appended to atlas |
| `sprites-override/` | Replace core sprites | High - overrides existing sprites |

**Diagram: Sprite Packing Pipeline**

```mermaid
graph TB
    subgraph "Mod Directories"
        SpritesDir["sprites/<br/>New sprites"]
        OverrideDir["sprites-override/<br/>Replacement sprites"]
    end
    
    subgraph "Packing Process"
        Discovery["findAll(f -> f.extension == 'png')"]
        AsyncPack["Async Packing Tasks<br/>ExecutorService"]
        ImageLoad["Pixmap.loadAsync()"]
        ProcessImage["Process Image<br/>Resize, validate"]
        AddToAtlas["packer.add()<br/>Add to texture page"]
    end
    
    subgraph "MultiPacker"
        Pages["Texture Pages<br/>MultiPacker.packer"]
        Atlas["TextureAtlas<br/>Regions lookup"]
    end
    
    subgraph "Output"
        Texture["Loaded Textures<br/>Vars.atlas"]
        Regions["TextureRegion lookup<br/>find('block-name')"]
    end
    
    SpritesDir --> Discovery
    OverrideDir --> Discovery
    Discovery --> AsyncPack
    AsyncPack --> ImageLoad
    ImageLoad --> ProcessImage
    ProcessImage --> AddToAtlas
    AddToAtlas --> Pages
    Pages --> Atlas
    Atlas --> Texture
    Texture --> Regions
    
    OverrideDir -.->|"Overrides"| Texture
```

**Sources:** [core/src/mindustry/mod/Mods.java:153-200](), [core/src/mindustry/mod/Mods.java:240-292]()

### Atlas Packing Implementation

The sprite packing occurs in `Mods.loadAsync()` ([core/src/mindustry/mod/Mods.java:153-153]()). It uses `MultiPacker` ([core/src/mindustry/mod/Mods.java:159-159]()) to manage the aggregation of textures.

Key parameters ([core/src/mindustry/mod/Mods.java:160-180]()):
- **Texture filter**: Linear or nearest based on settings.
- **Async loading**: Parallel image loading via `Future<Runnable>` tasks ([core/src/mindustry/mod/Mods.java:163-163]()).
- **Main Mod Packing**: Java mods can also participate in packing via `mod.main.packSprites(packer)` ([core/src/mindustry/mod/Mods.java:174-174]()).

---

## JavaScript Execution via Rhino

Mods can execute JavaScript code using the Rhino engine, enabling dynamic content creation and game logic modification.

### Script Loading System

The `Scripts` class ([core/src/mindustry/mod/Scripts.java:17-17]()) manages JavaScript execution. It initializes a `Context` ([core/src/mindustry/mod/Scripts.java:18-18]()) and a global `scope` ([core/src/mindustry/mod/Scripts.java:19-19]()) using `ImporterTopLevel` to allow importing Java packages.

**Diagram: Script Execution Flow**

```mermaid
graph TD
    ModFolder["Mod Folder"]
    ScriptsDir["scripts/<br/>main.js or single .js"]
    LoadScripts["Mods.loadScripts()"]
    CreateContext["platform.getScriptContext()<br/>Initialize Rhino"]
    RunGlobal["run('global.js')<br/>Setup Mindustry JS Environment"]
    RunScript["scripts.run(mod, file)"]
    ExecuteJS["Execute JavaScript"]
    ModifyContent["Access Mindustry API<br/>Vars, content, etc."]
    
    ModFolder --> ScriptsDir
    ScriptsDir --> LoadScripts
    LoadScripts --> CreateContext
    CreateContext --> RunGlobal
    RunGlobal --> RunScript
    RunScript --> ExecuteJS
    ExecuteJS --> ModifyContent
```

**Sources:** [core/src/mindustry/mod/Scripts.java:24-38](), [core/src/mindustry/mod/Mods.java:838-868]()

### Global Environment

The file `global.js` ([core/assets/scripts/global.js:1-154]()) defines the Mindustry-specific JavaScript environment:
- **Package Imports**: Automatically imports common packages like `arc`, `mindustry.gen`, and `mindustry.world.blocks` ([core/assets/scripts/global.js:45-130]()).
- **Utility Functions**: Provides `extend()` for Java inheritance ([core/assets/scripts/global.js:28-43]()) and functional wrappers like `cons()`, `prov()`, and `run()` ([core/assets/scripts/global.js:14-21]()).
- **Event Mapping**: Maps Mindustry `EventType` classes to shorter JS constants ([core/assets/scripts/global.js:131-154]()).

### Platform-Specific Contexts

Rhino context creation is delegated to the `Platform` interface ([core/src/mindustry/mod/Scripts.java:27-27]()):
- **Android**: Uses `AndroidRhinoContext` to handle DEX bytecode generation and security restrictions ([android/src/mindustry/android/AndroidRhinoContext.java:33-45]()).
- **Desktop**: Standard `Context` initialization with high optimization levels ([desktop/src/mindustry/desktop/DesktopLauncher.java:152-160]()).

---

## Content Definition and Versioning

### Tech Tree Integration

Mod content is integrated into the tech tree via `TechTree` ([core/src/mindustry/content/TechTree.java:13-13]()). Nodes define requirements and objectives for unlocking content.

```mermaid
graph TD
    TechNode["TechNode"]
    Content["UnlockableContent"]
    Requirements["ItemStack[]"]
    Objectives["Seq<Objective>"]
    
    TechNode -->|"references"| Content
    TechNode -->|"costs"| Requirements
    TechNode -->|"gated by"| Objectives
    
    Objectives -.->|"SectorComplete"| Sector["SectorPreset"]
    Objectives -.->|"Research"| OtherContent["UnlockableContent"]
```

**Sources:** [core/src/mindustry/content/TechTree.java:78-102](), [core/src/mindustry/ui/dialogs/ResearchDialog.java:36-100]()

### Version Compatibility

The game tracks mod compatibility using the `build` version ([core/src/mindustry/io/SaveVersion.java:131-131]()). 
- **Mod Meta**: Mod metadata includes a `minGameVersion` field.
- **Save State**: Saves record the list of active mods and the build version they were created with ([core/src/mindustry/io/SaveVersion.java:140-140]()).
- **Patching**: The `SaveVersion` handles data patches when loading older saves to ensure content remains consistent across versions ([core/src/mindustry/io/SaveVersion.java:65-65]()).

### Localization

Mod localization is handled by `UnlockableContent` constructors ([core/src/mindustry/ctype/UnlockableContent.java:87-95]()) which look up keys in the global `Core.bundle` using the pattern `contentType.name.name` and `contentType.name.description`.

**Sources:** [core/src/mindustry/ctype/UnlockableContent.java:90-94](), [core/src/mindustry/mod/Mods.java:45-45]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle_be.properties
- core/assets/bundles/bundle_da.properties
- core/assets/bundles/bundle_de.properties
- core/assets/bundles/bundle_es.properties
- core/assets/bundles/bundle_et.properties
- core/assets/bundles/bundle_eu.properties
- core/assets/bundles/bundle_fil.properties
- core/assets/bundles/bundle_fr.properties
- core/assets/bundles/bundle_hu.properties
- core/assets/bundles/bundle_id_ID.properties
- core/assets/bundles/bundle_ko.properties
- core/assets/bundles/bundle_lt.properties
- core/assets/bundles/bundle_nl_BE.properties
- core/assets/bundles/bundle_pl.properties
- core/assets/bundles/bundle_pt_BR.properties
- core/assets/bundles/bundle_pt_PT.properties
- core/assets/bundles/bundle_ru.properties
- core/assets/bundles/bundle_sv.properties
- core/assets/bundles/bundle_tk.properties
- core/assets/bundles/bundle_uk_UA.properties
- core/assets/bundles/bundle_vi.properties
- core/assets/bundles/bundle_zh_CN.properties
- core/assets/bundles/bundle_zh_TW.properties

</details>



This document covers the internationalization (i18n) system in Mindustry, which supports 30+ languages through a bundle-based localization architecture. The system uses `.properties` files with hierarchical keys, supports rich text formatting, and provides runtime string interpolation.

For information about UI text display and rendering, see [User Interface](#11). For mod content localization, see [Content Extensions and Parsing](#9.2).

---

## Bundle File Architecture

Mindustry's localization system is built on Java's `.properties` file format, with bundles stored in `core/assets/bundles/`. Each language has a dedicated bundle file following the naming convention `bundle_<locale>.properties`.

```mermaid
graph TB
    subgraph "Bundle Storage [core/assets/bundles/]"
        Default["bundle.properties\n(English default)"]
        Russian["bundle_ru.properties"]
        Korean["bundle_ko.properties"]
        Chinese["bundle_zh_CN.properties"]
        Spanish["bundle_es.properties"]
        Other["... 25+ more languages"]
    end
    
    subgraph "Bundle Structure"
        KeyValue["Key-Value Pairs"]
        Hierarchy["Hierarchical Keys\n(prefix.category.item)"]
        Placeholders["Format Placeholders\n({0}, {1}, ...)"]
        RichText["Rich Text Tags\n([accent], [royal], ...)"]
    end
    
    subgraph "Runtime System [Arc/libGDX]"
        LocaleManager["LocaleManager"]
        I18NBundle["I18NBundle\n(com.badlogic.gdx.utils.I18NBundle)"]
        KeyResolver["Key Resolution"]
        Formatter["String Formatting"]
    end
    
    Default --> LocaleManager
    Russian --> LocaleManager
    Korean --> LocaleManager
    Chinese --> LocaleManager
    Spanish --> LocaleManager
    Other --> LocaleManager
    
    LocaleManager --> I18NBundle
    I18NBundle --> KeyResolver
    KeyResolver --> Formatter
    
    KeyValue --> I18NBundle
    Hierarchy --> KeyResolver
    Placeholders --> Formatter
    RichText --> Formatter
```

For details on how bundles are loaded and managed at runtime, see [Bundle Architecture and Key Hierarchy](#10.1).

**Sources:** [core/assets/bundles/bundle_ru.properties:1-30](), [core/assets/bundles/bundle_ko.properties:1-30](), [core/assets/bundles/bundle_zh_CN.properties:1-30](), [core/assets/bundles/bundle_es.properties:1-30]()

---

## Bundle File Format

Each bundle file uses the Java `.properties` format with key-value pairs separated by `=`. Keys are hierarchical identifiers, and values are the localized text strings.

### Basic Key-Value Structure

| Key | Value | Purpose |
|-----|-------|---------|
| `credits.text` | Translated author credits | Main credits display [bundle_ru.properties:1]() |
| `credits` | "Credits" (localized) | Button/menu label [bundle_ru.properties:2]() |
| `gameover` | "Game Over" (localized) | End game message [bundle_ru.properties:23]() |
| `highscore` | "[accent]New high score!" | Achievement notification [bundle_ru.properties:27]() |

### Example Bundle Entries

```properties
# Simple strings
credits = Credits
quit = Quit
close = Close

# Strings with formatting placeholders
screenshot = Screenshot saved to {0}
wave = [accent]Wave {0}
players = {0} players

# Strings with rich text markup
coreattack = < Core is under attack! >
gameover.pvp = [accent]{0}[] team is victorious!
highscore = [accent]New high score!
```

**Sources:** [core/assets/bundles/bundle_ru.properties:1-100](), [core/assets/bundles/bundle_ko.properties:1-100]()

---

## Hierarchical Key Namespace

Bundle keys follow a hierarchical namespace structure with dot-separated components. This organizes translations by feature area and makes key discovery easier.

```mermaid
graph LR
    subgraph "Top-Level Categories"
        Root["Bundle Root"]
        Mods["mods.*"]
        Server["server.*"]
        Schematic["schematic.*"]
        Save["save.*"]
        Editor["editor.*"]
    end
    
    subgraph "mods.* Hierarchy"
        ModsBrowser["mods.browser"]
        ModsBrowserSelected["mods.browser.selected"]
        ModsBrowserAdd["mods.browser.add"]
        ModsGithub["mods.github.open"]
    end
    
    subgraph "schematic.* Hierarchy"
        SchematicAdd["schematic.add"]
        SchematicTags["schematic.tags"]
        SchematicEdit["schematic.edittags"]
    end
    
    Root --> Mods
    Root --> Server
    Root --> Schematic
    Root --> Save
    Root --> Editor
    
    Mods --> ModsBrowser
    Mods --> ModsGithub
    ModsBrowser --> ModsBrowserSelected
    ModsBrowser --> ModsBrowserAdd
    
    Schematic --> SchematicAdd
    Schematic --> SchematicTags
    Schematic --> SchematicEdit
```

**Common Key Prefixes:**

| Prefix | Purpose | Example Keys |
|--------|---------|--------------|
| `mods.*` | Mod system UI and messages | `mods.browser`, `mods.guide`, `mod.enabled` [bundle_ru.properties:47,144,159]() |
| `schematic.*` | Blueprint system | `schematic.add`, `schematic.tags`, `schematic.edittags` [bundle_ru.properties:69,81,82]() |
| `load.*` | Asset loading status | `load.sound`, `load.map`, `load.content` [bundle_ru.properties:32-35]() |
| `be.*` | Bleeding Edge (Beta) updates | `be.update`, `be.check`, `be.updating` [bundle_ru.properties:40,42,45]() |

For details on the full namespace, see [Bundle Architecture and Key Hierarchy](#10.1).

**Sources:** [core/assets/bundles/bundle_ru.properties:40-197](), [core/assets/bundles/bundle_ko.properties:40-197]()

---

## String Formatting System

The localization system supports placeholder interpolation and rich text markup.

### Placeholder Interpolation

Placeholders use the format `{N}` where N is a zero-indexed integer. These are replaced with arguments at runtime via `I18NBundle.format()`.

| Bundle Entry | Runtime Usage | Result |
|--------------|-------------------|--------|
| `screenshot = Screenshot saved to {0}` | `format("screenshot", path)` | "Screenshot saved to /path" [bundle_ru.properties:20]() |
| `gameover.pvp = [accent]{0}[] team won!` | `format("gameover.pvp", team)` | "[accent]Alpha[] team won!" [bundle_ru.properties:25]() |
| `schematic.info = {0}x{1}, {2} blocks` | `format("schematic.info", w, h, b)` | "10x10, 50 blocks" [bundle_ru.properties:79]() |

### Rich Text Markup

Bundle values support inline markup tags for text styling, processed by the `Scene2D` font rendering system.

**Common Rich Text Tags:**

| Tag | Effect | Example Usage |
|-----|--------|---------------|
| `[accent]..[]` | Accent color (orange) | `[accent]New record![]` [bundle_ru.properties:27]() |
| `[royal]..[]` | Royal purple | `[royal]Anuken[]` [bundle_ru.properties:1]() |
| `[scarlet]..[]` | Scarlet red (errors) | `[scarlet]Schematics disabled[]` [bundle_ru.properties:80]() |
| `[lightgray]..[]` | Light gray (secondary) | `[lightgray]Nothing found[]` [bundle_ru.properties:117]() |

**Sources:** [core/assets/bundles/bundle_ru.properties:1-120](), [core/assets/bundles/bundle_ko.properties:1-120]()

---

## Supported Languages

Mindustry supports 30+ languages. Each language has a dedicated bundle file with its ISO locale code.

| Language | Bundle File | ISO Code |
|----------|------------|-------------|
| English (Default) | `bundle.properties` | - |
| Russian | `bundle_ru.properties` | ru |
| Korean | `bundle_ko.properties` | ko |
| Chinese (Simplified) | `bundle_zh_CN.properties` | zh_CN |
| Spanish | `bundle_es.properties` | es |
| French | `bundle_fr.properties` | fr |
| German | `bundle_de.properties` | de |
| Polish | `bundle_pl.properties` | pl |
| Vietnamese | `bundle_vi.properties` | vi |
| Portuguese (Brazil) | `bundle_pt_BR.properties` | pt_BR |

**Sources:** [core/assets/bundles/bundle_ru.properties](), [core/assets/bundles/bundle_ko.properties](), [core/assets/bundles/bundle_zh_CN.properties](), [core/assets/bundles/bundle_es.properties](), [core/assets/bundles/bundle_fr.properties](), [core/assets/bundles/bundle_de.properties](), [core/assets/bundles/bundle_pl.properties](), [core/assets/bundles/bundle_vi.properties](), [core/assets/bundles/bundle_pt_BR.properties]()

---

# Page: Bundle Architecture and Key Hierarchy

# Bundle Architecture and Key Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle_be.properties
- core/assets/bundles/bundle_bg.properties
- core/assets/bundles/bundle_cs.properties
- core/assets/bundles/bundle_da.properties
- core/assets/bundles/bundle_de.properties
- core/assets/bundles/bundle_es.properties
- core/assets/bundles/bundle_et.properties
- core/assets/bundles/bundle_eu.properties
- core/assets/bundles/bundle_fil.properties
- core/assets/bundles/bundle_fr.properties
- core/assets/bundles/bundle_hu.properties
- core/assets/bundles/bundle_id_ID.properties
- core/assets/bundles/bundle_it.properties
- core/assets/bundles/bundle_ja.properties
- core/assets/bundles/bundle_ko.properties
- core/assets/bundles/bundle_lt.properties
- core/assets/bundles/bundle_nl.properties
- core/assets/bundles/bundle_nl_BE.properties
- core/assets/bundles/bundle_pl.properties
- core/assets/bundles/bundle_pt_BR.properties
- core/assets/bundles/bundle_pt_PT.properties
- core/assets/bundles/bundle_ro.properties
- core/assets/bundles/bundle_ru.properties
- core/assets/bundles/bundle_sv.properties
- core/assets/bundles/bundle_tk.properties
- core/assets/bundles/bundle_tr.properties
- core/assets/bundles/bundle_uk_UA.properties
- core/assets/bundles/bundle_vi.properties
- core/assets/bundles/bundle_zh_CN.properties
- core/assets/bundles/bundle_zh_TW.properties
- core/assets/bundles/global.properties
- core/assets/maps/serpulo/coastline.msav
- core/assets/maps/serpulo/hidden/202.msav
- core/assets/maps/serpulo/perilousHarbor.msav
- core/assets/maps/serpulo/testingGrounds.msav
- core/assets/sounds/loops/loopBuild.ogg
- core/assets/sounds/loops/loopDifferential.ogg
- core/assets/sounds/loops/loopHover.ogg
- core/assets/sounds/loops/loopHover2.ogg
- core/src/mindustry/type/SectorDifficulty.java

</details>



**Purpose:** This document describes the localization (i18n) bundle system in Mindustry, including the `.properties` file format, hierarchical key organization, bundle loading mechanics, string placeholder formatting, and rich text tag support. The system enables translation of all in-game text across 30+ languages.

**Scope:** Covers bundle file structure, key naming conventions, the `LocaleManager` loading system, hierarchical key resolution, and formatting mechanisms. For information about the mod loading pipeline that processes bundle files during build time, see [9.2 Content Extensions and Parsing](). For UI components that display localized text, see [11.1 UI Framework and Dialogs]().

---

## Bundle File Format and Structure

Mindustry uses Java `.properties` files for all localization data. Each language has a dedicated bundle file stored at `core/assets/bundles/bundle_{locale}.properties`.

**File Naming Convention:**
- Base English bundle: `bundle.properties`
- Localized variants: `bundle_{locale}.properties` (e.g., `bundle_ru.properties`, `bundle_zh_CN.properties`)
- Locale codes follow standard ISO conventions (language codes, with optional region codes like `zh_CN`, `zh_TW`, `pt_BR`, `pt_PT`).

**Properties File Format:**
```properties
key = value
hierarchical.key.name = Translated text with [accent]formatting[] and {0} placeholders
```

Each line contains a key-value pair separated by `=`. Keys use dot notation for hierarchy, and values support both plain text and rich text formatting.

### Bundle File Loading Flow

```mermaid
graph TB
    subgraph "Build Time"
        PreGen["PreGen Gradle Task"]
        BundleGen["Bundle File Generation"]
    end
    
    subgraph "Runtime Initialization"
        GameInit["Game Initialization"]
        LocaleManager["LocaleManager"]
        BundleLoader["Bundle File Loader"]
    end
    
    subgraph "Bundle Storage"
        BundleFiles["Bundle Files<br/>core/assets/bundles/"]
        EnglishBase["bundle.properties"]
        LocaleVariants["bundle_ru.properties<br/>bundle_ko.properties<br/>bundle_zh_CN.properties<br/>...30+ languages"]
    end
    
    subgraph "Runtime Usage"
        KeyResolver["KeyResolver<br/>Hierarchical Lookup"]
        StringFormat["String Formatter<br/>Placeholder Resolution"]
        RichTextParser["Rich Text Tag Parser"]
        UIComponents["UI Components"]
    end
    
    PreGen --> BundleGen
    BundleGen --> BundleFiles
    
    GameInit --> LocaleManager
    LocaleManager --> BundleLoader
    BundleLoader --> BundleFiles
    BundleFiles --> EnglishBase
    BundleFiles --> LocaleVariants
    
    BundleLoader --> KeyResolver
    KeyResolver --> StringFormat
    StringFormat --> RichTextParser
    RichTextParser --> UIComponents
```

**Sources:** [core/assets/bundles/bundle_ru.properties:1-30](), [core/assets/bundles/bundle_ko.properties:1-30](), [core/assets/bundles/bundle_zh_CN.properties:1-30]()

---

## Hierarchical Key Organization

Bundle keys follow a hierarchical namespace structure using dot (`.`) separators. This organization enables logical grouping of related translations and facilitates maintainability across the 30+ supported languages.

### Key Hierarchy Tree

```mermaid
graph TB
    Root["Root Namespace"]
    
    Credits["credits.*<br/>Game credits"]
    Load["load.*<br/>Loading screens"]
    Mods["mods.*<br/>Mod system"]
    Schematic["schematic.*<br/>Blueprints"]
    Stats["stats.*<br/>Statistics"]
    Campaign["campaign.*<br/>Campaign mode"]
    Be["be.*<br/>Bleeding Edge updates"]
    Link["link.*<br/>External URLs"]
    
    Root --> Credits
    Root --> Load
    Root --> Mods
    Root --> Schematic
    Root --> Stats
    Root --> Campaign
    Root --> Be
    Root --> Link
    
    Mods --> ModsBrowser["mods.browser<br/>mods.browser.add<br/>mods.browser.sortdate"]
    Schematic --> SchematicOps["schematic.add<br/>schematic.replace<br/>schematic.tags"]
    Campaign --> CampaignSelect["campaign.select<br/>campaign.erekir<br/>campaign.serpulo"]
```

### Primary Key Namespaces

| Namespace | Purpose | Example Keys |
|-----------|---------|--------------|
| `credits.*` | Attribution and contributor information | `credits.text`, `credits`, `contributors` [core/assets/bundles/bundle_ru.properties:1-3]() |
| `link.*` | Descriptions for community links | `link.discord.description`, `link.github.description` [core/assets/bundles/bundle_ru.properties:5-7]() |
| `load.*` | Loading screen status messages | `load.sound`, `load.map`, `load.content`, `load.mod` [core/assets/bundles/bundle_ru.properties:32-37]() |
| `be.*` | Bleeding Edge update system | `be.update`, `be.updating`, `be.check` [core/assets/bundles/bundle_ru.properties:40-45]() |
| `mods.*` | Mod browser and management | `mods.browser`, `mods.guide`, `mods.reload` [core/assets/bundles/bundle_ru.properties:47-151]() |
| `schematic.*` | Blueprint system operations | `schematic.add`, `schematic.import`, `schematic.tags` [core/assets/bundles/bundle_ru.properties:68-84]() |
| `stats.*` | Game statistics tracking | `stats.wave`, `stats.unitsCreated`, `stats.built` [core/assets/bundles/bundle_ru.properties:91-98]() |
| `campaign.*` | Campaign mode text | `campaign.select`, `campaign.erekir`, `campaign.serpulo` [core/assets/bundles/bundle_zh_CN.properties:223-226]() |
| `techtree.*` | Research tree UI | `techtree.select`, `techtree.serpulo` [core/assets/bundles/bundle_zh_CN.properties:231-233]() |

**Sources:** [core/assets/bundles/bundle_ru.properties:1-151](), [core/assets/bundles/bundle_zh_CN.properties:223-233]()

---

## Key Resolution and Fallback Mechanism

The localization system performs hierarchical key lookups with fallback behavior to ensure strings are always present.

### Resolution Process

```mermaid
graph TB
    Request["UI requests localized string<br/>key: 'mods.browser'"]
    
    CheckLocale["Check Current Locale Bundle<br/>e.g., bundle_ru.properties"]
    
    KeyFound{"Key exists in<br/>locale bundle?"}
    
    ReturnLocale["Return localized value<br/>from locale bundle"]
    
    FallbackEnglish["Fallback to base English<br/>bundle.properties"]
    
    EnglishFound{"Key exists in<br/>English bundle?"}
    
    ReturnEnglish["Return English value"]
    
    ReturnKey["Return key itself<br/>as fallback"]
    
    Request --> CheckLocale
    CheckLocale --> KeyFound
    
    KeyFound -->|Yes| ReturnLocale
    KeyFound -->|No| FallbackEnglish
    
    FallbackEnglish --> EnglishFound
    
    EnglishFound -->|Yes| ReturnEnglish
    EnglishFound -->|No| ReturnKey
```

**Resolution Algorithm:**
1. **Primary Lookup:** Search for key in current language bundle (e.g., `bundle_ru.properties`).
2. **Fallback to English:** If not found, search in base `bundle.properties`.
3. **Return Key:** If still not found, return the key name itself (useful for debugging missing translations).

**Sources:** [core/assets/bundles/bundle_ru.properties:30]() (Reference to successful external bundle loading)

---

## String Formatting and Placeholder Substitution

Bundle values support dynamic content insertion via indexed placeholders: `{0}`, `{1}`, `{2}`, etc.

### Placeholder Syntax Examples

**From bundle files:**
```properties
# Simple placeholder
screenshot = Screenshot saved to {0}
# [core/assets/bundles/bundle_ru.properties:20]

# Multiple placeholders
schematic.info = {0}x{1}, {2} blocks
# [core/assets/bundles/bundle_ru.properties:79]

# Placeholders with rich text
mod.display = [gray]Mod:[orange] {0}
# [core/assets/bundles/bundle_ru.properties:158]
```

### String Formatting Flow

```mermaid
graph LR
    BundleKey["Bundle Key<br/>'screenshot'"]
    Template["Template String<br/>'Screenshot saved to {0}'"]
    
    FormatCall["StringFormat.format()"]
    
    Args["Arguments<br/>arg0 = '/path/to/file.png'"]
    
    Substitution["Placeholder Substitution<br/>Replace {0} with arg0"]
    
    Result["Final String<br/>'Screenshot saved to /path/to/file.png'"]
    
    BundleKey --> Template
    Template --> FormatCall
    Args --> FormatCall
    FormatCall --> Substitution
    Substitution --> Result
```

**Sources:** [core/assets/bundles/bundle_ru.properties:20](), [core/assets/bundles/bundle_ru.properties:79](), [core/assets/bundles/bundle_ru.properties:158]()

---

## Rich Text Tag System

Bundle values support inline rich text tags for text styling and colors. Tags use square bracket syntax: `[tagname]text[]` or `[tagname]` for self-closing tags.

### Common Tags

| Tag | Effect | Example |
|-----|--------|---------|
| `[accent]` | UI Accent color (Gold/Yellow) | `[accent]New Record![]` [core/assets/bundles/bundle_ru.properties:27]() |
| `[scarlet]` | Red color (Errors/Warnings) | `[scarlet]Schematics disabled[]` [core/assets/bundles/bundle_ru.properties:80]() |
| `[royal]` | Blue color (Author names) | `[royal]Anuken[]` [core/assets/bundles/bundle_ru.properties:1]() |
| `[sky]` | Light blue color (Links/Emails) | `[sky]anukendev@gmail.com[]` [core/assets/bundles/bundle_ru.properties:1]() |
| `[lightgray]` | Secondary text color | `[lightgray]Maps not found![]` [core/assets/bundles/bundle_ru.properties:128]() |
| `\n` | Newline character | `Line 1\nLine 2` [core/assets/bundles/bundle_ru.properties:17]() |

### Rich Text Parsing Process

```mermaid
graph TB
    RawString["Raw Bundle String<br/>'[accent]Value: {0}[] blocks'"]
    
    PlaceholderSub["1. Substitute Placeholders<br/>'[accent]Value: 42[] blocks'"]
    
    TagParse["2. Parse Rich Text Tags<br/>Identify: [accent], []"]
    
    ColorStack["3. Build Color Stack<br/>Push/pop color states"]
    
    RenderSegments["4. Generate Render Segments<br/>Apply colors to text segments"]
    
    RawString --> PlaceholderSub
    PlaceholderSub --> TagParse
    TagParse --> ColorStack
    ColorStack --> RenderSegments
```

**Sources:** [core/assets/bundles/bundle_ru.properties:1-100](), [core/assets/bundles/bundle_zh_CN.properties:1-100]()

---

## Locale Management

The `LocaleManager` (and related internal logic) handles the selection and loading of these bundles at startup.

### Locale Discovery
The game scans the `core/assets/bundles/` directory for files matching the `bundle_*.properties` pattern.

### Language Selection
1. **User Setting:** The game checks the `locale` setting in `Core.settings`.
2. **System Default:** If no setting exists, it attempts to match the system's default locale.
3. **English Fallback:** If no match is found, it defaults to the base English bundle.

### Bundle Merging
When a locale like `ru` is selected:
1. `bundle.properties` is loaded first.
2. `bundle_ru.properties` is loaded second, with its keys overwriting the English ones.
3. Mod bundles are loaded last, allowing mods to override base game text or add new keys.

**Sources:** [core/assets/bundles/bundle_ru.properties:30]() (Reference to external translation bundle loading), [core/assets/bundles/bundle_zh_CN.properties:143]() (Reference to mod-related initialization failure and settings)

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/ui/discord-banner.png
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/Styles.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- core/src/mindustry/ui/fragments/MenuFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java

</details>



The User Interface system provides the graphical interface layer for Mindustry, managing all menus, dialogs, HUD elements, and player interactions. This system is built on the Arc framework's Scene2d UI library and handles everything from the main menu to in-game overlays and settings screens.

For information about input handling and control schemes, see [Input and Control](#5). For rendering of world elements, see [Rendering System](#2.4).

## Overview and Architecture

The UI system is initialized in the `UI` class [core/src/mindustry/core/UI.java:36-244]() which serves as the central manager for all interface components. The system is divided into two main contexts: **menu UI** (main menu, server browser) and **game UI** (HUD, minimap, chat).

```mermaid
graph TB
    subgraph "UI Manager (UI.java)"
        UIClass["UI Class<br/>Core Initialization"]
        MenuGroup["menuGroup<br/>WidgetGroup"]
        HudGroup["hudGroup<br/>WidgetGroup"]
    end
    
    subgraph "Dialog System"
        BaseDialog["BaseDialog<br/>Base Class"]
        ModsDialog["ModsDialog"]
        SettingsDialog["SettingsMenuDialog"]
        JoinDialog["JoinDialog"]
        PlanetDialog["PlanetDialog"]
        CustomGame["CustomGameDialog"]
        OtherDialogs["20+ Other Dialogs"]
    end
    
    subgraph "Fragment System"
        HudFrag["HudFragment<br/>In-game Overlay"]
        MenuFrag["MenuFragment<br/>Main Menu"]
        ChatFrag["ChatFragment"]
        MinimapFrag["MinimapFragment"]
        ConsoleFrag["ConsoleFragment"]
        ListFrag["PlayerListFragment"]
    end
    
    subgraph "Scene2d Integration"
        CoreScene["Core.scene<br/>Scene Root"]
        Input["Core.input<br/>Input Processor"]
    end
    
    subgraph "Style System"
        Tex["Tex<br/>Textures & Drawables"]
        Icon["Icon<br/>Icon Atlas"]
        Styles["Styles<br/>UI Styles"]
        Fonts["Fonts<br/>Font Loading"]
    end
    
    UIClass --> MenuGroup
    UIClass --> HudGroup
    UIClass --> BaseDialog
    UIClass --> HudFrag
    UIClass --> MenuFrag
    
    BaseDialog --> ModsDialog
    BaseDialog --> SettingsDialog
    BaseDialog --> JoinDialog
    BaseDialog --> PlanetDialog
    
    MenuGroup --> MenuFrag
    HudGroup --> HudFrag
    HudGroup --> ChatFrag
    HudGroup --> MinimapFrag
    
    CoreScene --> MenuGroup
    CoreScene --> HudGroup
    Input --> CoreScene
    
    UIClass --> Tex
    UIClass --> Icon
    UIClass --> Styles
    UIClass --> Fonts
```

**Sources:** [core/src/mindustry/core/UI.java:36-244](), [core/src/mindustry/core/UI.java:186-244]()

## UI Framework and Dialogs

The UI system uses a fragment-based architecture for persistent overlays and a dialog system for modal interactions. The `UI` class manages global state, including the `Core.scene` root and specialized cursors like `drillCursor` and `targetCursor` [core/src/mindustry/core/UI.java:86-87]().

### Dialog System
All modal windows extend `BaseDialog` (or the standard Arc `Dialog`). The system includes over 30 specialized dialog types:
- **Multiplayer:** `JoinDialog` [core/src/mindustry/core/UI.java:61](), `BansDialog` [core/src/mindustry/core/UI.java:68](), and `AdminsDialog` [core/src/mindustry/core/UI.java:69]().
- **Campaign:** `PlanetDialog` [core/src/mindustry/core/UI.java:73]() and `ResearchDialog` [core/src/mindustry/core/UI.java:74]().
- **Tools:** `LogicDialog` [core/src/mindustry/core/UI.java:79]() and `SchematicsDialog` [core/src/mindustry/core/UI.java:75]().

For details on the framework and dialog implementations, see [UI Framework and Dialogs](#11.1).

**Sources:** [core/src/mindustry/core/UI.java:36-244](), [core/src/mindustry/ui/Menus.java:13-117]()

## Settings and Configuration

Configuration is managed via `SettingsMenuDialog` [core/src/mindustry/core/UI.java:64](). This system provides a structured way to handle game preferences, graphics options, and keybinds.

- **SettingsTable:** A specialized layout for organized setting entries [core/src/mindustry/core/UI.java:215]().
- **Persistence:** Settings are backed by `Core.settings` and handle errors via a dedicated error handler that alerts the user if local storage is inaccessible [core/src/mindustry/core/UI.java:144-147]().
- **Types:** Supports various interactive elements including sliders for volume/sensitivity and checkboxes for toggles.

For details on configuration management, see [Settings and Configuration](#11.2).

**Sources:** [core/src/mindustry/core/UI.java:144-147](), [core/src/mindustry/core/UI.java:215]()

## Minimap and HUD

The in-game interface is driven by `HudFragment` [core/src/mindustry/core/UI.java:44]() and `MinimapFragment` [core/src/mindustry/core/UI.java:47]().

- **HudFragment:** Manages the main game overlay, including item displays, wave counters, and build menus.
- **Minimap:** The `MinimapRenderer` handles the actual drawing of the map, including unit icons and fog-of-war [core/src/mindustry/core/UI.java:198]().
- **Bars:** The UI utilizes a `Bar` widget system to display health, power levels, and progress throughout the HUD.
- **World Labels:** Real-time world labels are managed via an `IntMap<WorldLabel>` to track and update text floating in world space [core/src/mindustry/core/UI.java:93]().

For details on the HUD and minimap systems, see [Minimap and HUD](#11.3).

```mermaid
graph LR
    subgraph "In-Game HUD System"
        HudFrag["HudFragment<br/>Main Container"]
        BarSystem["Bar Widget<br/>Health/Power"]
        Minimap["MinimapFragment<br/>Map Display"]
        Labels["WorldLabel<br/>Floating Text"]
    end

    subgraph "Core Logic"
        NetC["NetClient<br/>Update Status"]
        Logic["Logic<br/>Game State"]
    end

    HudFrag --> BarSystem
    HudFrag --> Minimap
    Logic --> HudFrag
    NetC --> HudFrag
    Labels --> Logic
```

**Sources:** [core/src/mindustry/core/UI.java:44-52](), [core/src/mindustry/core/UI.java:93-99](), [core/src/mindustry/core/NetClient.java:92-98]()

## Localization and Styling

The UI system integrates deeply with the localization system to provide a multi-language experience.

- **Bundles:** Large numbers are formatted using localized units for billions, millions, and thousands [core/src/mindustry/core/UI.java:39]().
- **Styling:** `Styles.load()` and `Tex.load()` initialize the visual theme, including fonts with markup support enabled for rich text [core/src/mindustry/core/UI.java:119-132]().
- **Colors:** A global color registry (e.g., "accent", "highlight") is used to maintain visual consistency across all components [core/src/mindustry/core/UI.java:104-110]().

**Sources:** [core/src/mindustry/core/UI.java:104-132](), [core/src/mindustry/core/UI.java:187-189]()

---

# Page: UI Framework and Dialogs

# UI Framework and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/ui/discord-banner.png
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/core/World.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/GameOverDialog.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/BlockInventoryFragment.java
- core/src/mindustry/ui/fragments/HintsFragment.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- core/src/mindustry/ui/fragments/MenuFragment.java
- core/src/mindustry/ui/fragments/PlayerListFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java

</details>



This page documents the user interface framework and dialog system in Mindustry. It covers the core `UI` class, the scene graph architecture, dialog lifecycle management, and the major dialog implementations.

## UI Framework Architecture

The UI framework is built on Arc's `scene2d` system and is centralized in the `UI` class, which serves as the main entry point for all user interface elements. The framework manages two primary UI groups: the menu UI (visible in menu state) and the HUD UI (visible during gameplay).

### UI System Hierarchy
The following diagram illustrates the relationship between the global UI manager and specific UI components.

**UI System Structure**
```mermaid
graph TB
    subgraph "Application Layer"
        Vars["Vars<br/>(Global State)"]
        UI["UI<br/>(Main UI Controller)"]
    end
    
    subgraph "Arc Scene Framework"
        Scene["Core.scene<br/>(Scene Graph Root)"]
        MenuGroup["menuGroup<br/>(Menu State UI)"]
        HudGroup["hudGroup<br/>(Game State UI)"]
    end
    
    subgraph "Dialog Instances"
        ModsDialog["ModsDialog"]
        SettingsMenuDialog["SettingsMenuDialog"]
        JoinDialog["JoinDialog"]
        PlanetDialog["PlanetDialog"]
        OtherDialogs["... 20+ other dialogs"]
    end
    
    subgraph "Fragment Instances"
        HudFragment["HudFragment"]
        MenuFragment["MenuFragment"]
        LoadingFragment["LoadingFragment"]
    end
    
    Vars --> UI
    UI --> Scene
    Scene --> MenuGroup
    Scene --> HudGroup
    
    UI --> ModsDialog
    UI --> SettingsMenuDialog
    UI --> JoinDialog
    UI --> PlanetDialog
    
    MenuGroup --> MenuFragment
    HudGroup --> HudFragment
    Scene --> LoadingFragment
```
**Sources:** [core/src/mindustry/core/UI.java:36-80](), [core/src/mindustry/Vars.java:31-32]()

### UI Class Initialization

The `UI` class is initialized during application startup. It sets up fonts, textures, styles, and the scene graph. It maintains references to all major dialogs as public fields for global access via `Vars.ui`.

| Dialog Field | Type | Purpose |
|--------------|------|---------|
| `join` | `JoinDialog` | Multiplayer server browser [core/src/mindustry/core/UI.java:59]() |
| `settings` | `SettingsMenuDialog` | Game settings with categories [core/src/mindustry/core/UI.java:65]() |
| `mods` | `ModsDialog` | Mod browser and management [core/src/mindustry/core/UI.java:66]() |
| `planet` | `PlanetDialog` | Campaign planet view [core/src/mindustry/core/UI.java:70]() |
| `loadfrag` | `LoadingFragment` | Global progress/loading indicator [core/src/mindustry/core/UI.java:90]() |
| `hudfrag` | `HudFragment` | In-game heads-up display [core/src/mindustry/core/UI.java:84]() |

**Sources:** [core/src/mindustry/core/UI.java:54-95]()

## Dialog System

Dialogs in Mindustry extend Arc's `BaseDialog` class, which provides standard dialog functionality including title bars, content areas, and button rows.

### BaseDialog Structure

Each dialog has three main areas managed by `scene2d` tables:

| Area | Field | Purpose |
|------|-------|---------|
| Title Bar | `title` | Dialog title text |
| Content | `cont` | Main dialog content area (Table) |
| Buttons | `buttons` | Bottom button row (Table) |

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:50-53](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:78-110]()

## Major Dialog Implementations

### PlanetDialog
The `PlanetDialog` is the primary interface for the campaign. It handles 3D planet rendering via `PlanetRenderer` and manages sector selection.

**Planet Selection Flow**
```mermaid
graph LR
    PD["PlanetDialog"] --> PR["PlanetRenderer"]
    PD --> LLD["LaunchLoadoutDialog"]
    PD --> SSD["SectorSelectDialog"]
    
    subgraph "State Management"
        PP["PlanetParams state"]
        Zoom["float zoom"]
        Selected["Sector selected"]
    end
    
    PD --> PP
    PD --> Zoom
    PD --> Selected
```
**Sources:** [core/src/mindustry/ui/dialogs/PlanetDialog.java:47-75]()

Key features:
- **3D Rendering**: Uses a `FrameBuffer` to render planets [core/src/mindustry/ui/dialogs/PlanetDialog.java:52]().
- **Input Handling**: Manages camera rotation and zooming on the planet surface [core/src/mindustry/ui/dialogs/PlanetDialog.java:114-148]().
- **Sector Selection**: Tracks `hovered` and `selected` sectors [core/src/mindustry/ui/dialogs/PlanetDialog.java:58]().

### SettingsMenuDialog
The `SettingsMenuDialog` provides a categorized settings interface. It uses `SettingsTable` to build specific configuration sections.

**Settings Architecture**
```mermaid
graph TB
    SMD["SettingsMenuDialog"]
    SMD --> ST_Main["main: SettingsTable"]
    SMD --> ST_Game["game: SettingsTable"]
    SMD --> ST_Graphics["graphics: SettingsTable"]
    SMD --> ST_Sound["sound: SettingsTable"]
    
    subgraph "Persistence"
        CS["Core.settings"]
    end
    
    ST_Main --> CS
    ST_Game --> CS
```
**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:36-43]()

Key features:
- **Data Management**: Includes sub-dialogs for clearing planet research, campaign saves, or all game data [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:127-210]().
- **Dynamic Rebuild**: Rebuilds UI components on resize events to maintain layout integrity [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:62-72]().

### JoinDialog
The `JoinDialog` manages server discovery and manual connection. It interacts with `NetClient` and `Net` to find and ping hosts.

**JoinDialog Components**
```mermaid
graph TD
    JD["JoinDialog"]
    JD -->|"pingHost()"| Net["mindustry.net.Net"]
    JD -->|"connect()"| NC["mindustry.core.NetClient"]
    JD -->|"fetch servers"| SJSON["serverJsonURLs"]
```
**Sources:** [core/src/mindustry/Vars.java:88-89](), [core/src/mindustry/core/NetClient.java:78-123]()

### ModsDialog
The `ModsDialog` handles mod discovery, installation, and management. It uses the `Mods` module to load and toggle mod state.

**Mod Management Flow**
```mermaid
graph LR
    MD["ModsDialog"] --> M_Module["mindustry.mod.Mods"]
    M_Module --> M_Loader["ModClassLoader"]
    MD -->|"Import"| GH["GitHub API"]
```
**Sources:** [core/src/mindustry/Vars.java:78-79](), [core/src/mindustry/core/UI.java:66]()

## UI Utilities and Integration

### Common UI Functions
The `UI` class provides utility methods for common interface tasks:

| Method | Purpose |
|--------|---------|
| `showInfo(text)` | Displays a simple information dialog [core/src/mindustry/core/UI.java:381]() |
| `showConfirm(title, text, confirmed)` | Displays a confirmation prompt [core/src/mindustry/core/UI.java:363]() |
| `showException(exception)` | Displays a detailed error/exception dialog [core/src/mindustry/core/UI.java:411]() |
| `showTextInput(...)` | Platform-aware text input (native on mobile) [core/src/mindustry/core/UI.java:283]() |

### HUD and Fragments
Fragments are UI components that are part of the permanent overlay rather than temporary dialogs.

- **HudFragment**: Manages the main in-game UI, including block selection and core item displays [core/src/mindustry/ui/fragments/HudFragment.java:40-44]().
- **LoadingFragment**: Handles the progress bar and text during world loading or connecting [core/src/mindustry/ui/fragments/LoadingFragment.java:13-15]().

**Sources:** [core/src/mindustry/ui/fragments/HudFragment.java:40-44](), [core/src/mindustry/core/UI.java:84-95]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/fontgen/config.json
- core/assets-raw/icons/defense.png
- core/assets-raw/sprites/blocks/environment/rune-overlay/rune-overlay-crux89.png
- core/assets-raw/sprites/blocks/environment/rune-overlay/rune-overlay89.png
- core/assets/fonts/font.woff
- core/assets/fonts/icon.ttf
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/ui/Styles.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/RuneOverlay.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java
- tools/src/mindustry/tools/IconConverter.java

</details>



This page documents the settings and configuration system used throughout Mindustry. It covers the `SettingsMenuDialog` UI, the `SettingsTable` container class, different setting types (`CheckSetting`, `SliderSetting`, `TextSetting`, `AreaTextSetting`), data management operations (export/import/clear), and the `Core.settings` persistence layer.

For information about keybindings and input configuration, see [Input Handling System](#5.1). For platform-specific settings, see [Desktop Platform](#12.1) and [Android Platform](#12.2).

---

## System Architecture

The settings system consists of four main layers: the UI dialog, setting containers, individual setting types, and the persistence backend.

**Architecture Overview**

```mermaid
graph TB
    subgraph "UI Layer"
        Dialog["SettingsMenuDialog"]
        Menu["Menu Navigation"]
        Categories["Setting Categories"]
    end
    
    subgraph "Container Layer"
        GameTable["game: SettingsTable"]
        GraphicsTable["graphics: SettingsTable"]
        SoundTable["sound: SettingsTable"]
        CustomTable["Custom Categories"]
    end
    
    subgraph "Setting Types"
        CheckSetting["CheckSetting<br/>boolean toggles"]
        SliderSetting["SliderSetting<br/>numeric ranges"]
        TextSetting["TextSetting<br/>text input"]
        AreaTextSetting["AreaTextSetting<br/>multi-line text"]
    end
    
    subgraph "Persistence Layer"
        CoreSettings["Core.settings"]
        SettingsFile["settings.bin"]
        Defaults["defaults()"]
    end
    
    subgraph "Data Management"
        Export["exportData"]
        Import["importData"]
        Clear["Clear Operations"]
    end
    
    Dialog --> Menu
    Menu --> Categories
    Categories --> GameTable
    Categories --> GraphicsTable
    Categories --> SoundTable
    Categories --> CustomTable
    
    GameTable --> CheckSetting
    GameTable --> SliderSetting
    GameTable --> TextSetting
    GraphicsTable --> CheckSetting
    GraphicsTable --> SliderSetting
    SoundTable --> SliderSetting
    
    CheckSetting --> CoreSettings
    SliderSetting --> CoreSettings
    TextSetting --> CoreSettings
    AreaTextSetting --> CoreSettings
    
    CoreSettings --> SettingsFile
    CoreSettings --> Defaults
    
    Dialog --> Export
    Dialog --> Import
    Dialog --> Clear
    Export --> SettingsFile
    Import --> SettingsFile
    Clear --> SettingsFile
```

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:35-233]()

---

## SettingsMenuDialog

The `SettingsMenuDialog` class manages the main settings UI, providing navigation between setting categories and handling data operations.

### Dialog Structure

The dialog is organized into categories, each containing a `SettingsTable`:

| Field | Type | Purpose |
|-------|------|---------|
| `graphics` | `SettingsTable` | Graphics and rendering settings |
| `game` | `SettingsTable` | Gameplay and behavior settings |
| `sound` | `SettingsTable` | Audio volume settings |
| `dev` | `SettingsTable` | Developer-only settings |
| `prefs` | `Table` | Container holding current visible category |
| `menu` | `Table` | Navigation menu with category buttons |
| `dataDialog` | `BaseDialog` | Sub-dialog for data management operations |
| `categories` | `Seq<SettingsCategory>` | Custom categories added by mods |

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:36-47]()

### Category Navigation

```mermaid
graph LR
    Menu["Menu (Table)"]
    Game["Game Settings"]
    Graphics["Graphics Settings"]
    Sound["Sound Settings"]
    Language["Language Dialog"]
    Controls["Controls Dialog"]
    Data["Data Dialog"]
    Custom["Custom Categories"]
    
    Menu -->|"visible(0)"| Game
    Menu -->|"visible(1)"| Graphics
    Menu -->|"visible(2)"| Sound
    Menu -->|"ui.language.show"| Language
    Menu -->|"ui.controls.show"| Controls
    Menu -->|"dataDialog.show"| Data
    Menu -->|"visible(3+)"| Custom
    
    Game --> GameTable["game: SettingsTable"]
    Graphics --> GraphicsTable["graphics: SettingsTable"]
    Sound --> SoundTable["sound: SettingsTable"]
    Custom --> CustomTables["Custom SettingsTables"]
```

The `rebuildMenu()` method constructs the navigation buttons. When clicked, each button calls `visible(index)` to switch the displayed category.

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:269-297]()

### Adding Custom Categories

Mods can add custom setting categories using overloaded methods:

```java
addCategory(String name, @Nullable String region, Cons<SettingsTable> builder)
addCategory(String name, @Nullable Drawable icon, Cons<SettingsTable> builder)
addCategory(String name, Cons<SettingsTable> builder)
```

The `builder` consumer receives a `SettingsTable` where settings can be added.

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:250-263]()

---

## SettingsTable

`SettingsTable` is a specialized `Table` subclass that manages a collection of settings and provides convenience methods for adding them.

### Core Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `checkPref` | `(String name, boolean def)` | Add boolean checkbox setting |
| `sliderPref` | `(String name, int def, int min, int max, StringProcessor s)` | Add slider setting |
| `textPref` | `(String name, String def)` | Add text field setting |
| `areaTextPref` | `(String name, String def)` | Add multi-line text area |
| `rebuild` | `()` | Reconstruct UI from setting list |

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:656-734]()

### Setting Registration Flow

```mermaid
graph TD
    AddMethod["checkPref/sliderPref/textPref"]
    CreateSetting["Create Setting Object"]
    AddToList["list.add(setting)"]
    SetDefault["settings.defaults(name, def)"]
    Rebuild["rebuild()"]
    ClearChildren["clearChildren()"]
    BuildUI["for each setting: setting.add(this)"]
    
    AddMethod --> CreateSetting
    CreateSetting --> AddToList
    AddToList --> SetDefault
    SetDefault --> Rebuild
    Rebuild --> ClearChildren
    ClearChildren --> BuildUI
```

When any `*Pref` method is called, it registers the default value with `Core.settings.defaults()` and triggers a UI rebuild.

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:667-734]()

---

## Setting Types

Each setting type extends the abstract `Setting` base class and implements its own UI construction.

### CheckSetting

Boolean toggle setting displayed as a checkbox. Changes are persisted immediately via `Core.settings.put()`.

```java
CheckBox box = new CheckBox(title);
box.update(() -> box.setChecked(settings.getBool(name)));
box.changed(() -> {
    settings.put(name, box.isChecked());
    if(changed != null) changed.get(box.isChecked());
});
```

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:755-782]()

### SliderSetting

Numeric range setting with a slider control. The `StringProcessor` functional interface formats the displayed value.

```java
Slider slider = new Slider(min, max, step, false);
slider.setValue(settings.getInt(name));
slider.changed(() -> {
    settings.put(name, (int)slider.getValue());
    value.setText(sp.get((int)slider.getValue()));
});
```

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:784-820]()

---

## Settings Persistence

The `Core.settings` object handles all persistence operations. Settings are stored in `settings.bin` within the platform-specific data directory.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Vars as "Vars.loadSettings()"
    participant Settings as "Core.settings"
    participant UI as "SettingsMenuDialog"
    
    App->>Vars: Startup
    Vars->>Settings: setAppName("Mindustry")
    Vars->>Settings: defaults()
    Settings->>Settings: load()
    Note over Settings: Read settings.bin
    Vars->>Vars: Initialize systems
    Note over UI: Later UI init
    UI->>Settings: defaults() for UI settings
    UI->>UI: rebuild() UI from settings
```

**Sources:** [core/src/mindustry/Vars.java:465-539](), [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:45-233]()

### Usage in Game Systems

Systems read settings via `Core.settings.get*()` to drive behavior:

*   **Renderer:** Uses `bloom`, `animatedshields`, `unitlaseropacity`, and `drawlight`. [core/src/mindustry/core/Renderer.java:166-177]()
*   **Logic:** Saves settings on world load. [core/src/mindustry/core/Logic.java:124-125]()
*   **JoinDialog:** Uses `communityservers` to filter server listings. [core/src/mindustry/ui/dialogs/JoinDialog.java:140-142]()
*   **PlanetDialog:** Persists the last visited planet in `lastplanet`. [core/src/mindustry/ui/dialogs/PlanetDialog.java:84-85]()

---

## Data Management Operations

Accessible via the `dataDialog` in `SettingsMenuDialog`.

### Clear Operations

The "Clear All Data" operation is destructive but preserves user identification keys.

```java
// Preserving USID/UUID during full reset
ObjectMap<String, Object> map = new ObjectMap<>();
for(String value : Core.settings.keys()){
    if(value.contains("usid") || value.contains("uuid")){
        map.put(value, Core.settings.get(value, null));
    }
}
Core.settings.clear();
Core.settings.putAll(map);
```

**Sources:** [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:180-195]()

### Data Export/Import

*   **Export:** Bundles settings, maps, saves, mods, and schematics into a ZIP archive. [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:538-570]()
*   **Import:** Validates `settings.bin`, clears current data, extracts the ZIP, and exits the app to reload. [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:572-595]()

---

## Rules and Custom Configuration

While `Core.settings` handles global application configuration, the `Rules` class defines per-game session configuration.

### CustomRulesDialog

Allows players to configure session rules (waves, resource costs, block health) in the editor or before starting a custom game.

| Rule Category | Example Rules |
|---------------|---------------|
| Waves | `waves`, `waveTimer`, `waveSpacing` |
| Resources | `infiniteResources`, `buildCostMultiplier` |
| Combat | `unitDamageMultiplier`, `blockHealthMultiplier` |

**Sources:** [core/src/mindustry/ui/dialogs/CustomRulesDialog.java:150-175](), [core/src/mindustry/game/Rules.java:23-142]()

---

# Page: Minimap and HUD

# Minimap and HUD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/game/FogControl.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/graphics/FogRenderer.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/OverlayRenderer.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java

</details>



This page documents the minimap rendering system and its integration with the heads-up display (HUD). The minimap provides a real-time, top-down view of the game world with entities, objectives, and fog of war.

## Overview

The minimap system maintains a cached texture representation of the world that is incrementally updated as tiles change. It renders entities (units, players), objective markers, spawn points, and fog of war overlays. The minimap is displayed as part of the HUD via fragments and can be toggled or expanded into a full-screen view.

**Core Components:**
- `MinimapRenderer`: Main rendering logic and tile color caching [core/src/mindustry/graphics/MinimapRenderer.java:23]().
- `MinimapFragment`: UI element for the full-screen minimap view [core/src/mindustry/ui/fragments/MinimapFragment.java:23]().
- `OverlayRenderer`: Handles world-space HUD indicators like player pointers and core protection boundaries [core/src/mindustry/graphics/OverlayRenderer.java:23]().
- `FogControl`: Manages the visibility data for teams [core/src/mindustry/game/FogControl.java:21]().

**Sources:** [core/src/mindustry/graphics/MinimapRenderer.java:1-400](), [core/src/mindustry/ui/fragments/MinimapFragment.java:1-184]()

## MinimapRenderer Architecture

The `MinimapRenderer` maintains separate CPU and GPU representations of the world. The `Pixmap` holds per-tile color data, while the `Texture` is the GPU-resident version. Updates are batched to minimize GPU texture uploads.

```mermaid
graph TB
    subgraph "MinimapRenderer Data Flow"
        Pixmap["Pixmap (CPU Buffer)"]
        Texture["Texture (GPU Memory)"]
        Updates["IntSet updates (Batched Tiles)"]
        
        TileEvent["TileChangeEvent"] --> Updates
        Updates -->|"update() every 2 frames"| Pixmap
        Pixmap -->|"glTexSubImage2D"| Texture
    end
    
    subgraph "Rendering Pipeline"
        Texture --> Draw["Draw World Texture"]
        Units["Groups.unit"] --> DrawEnts["drawEntities()"]
        Fog["FogControl"] --> DrawFog["Draw Fog Overlay"]
        Markers["MapObjectives"] --> DrawMarkers["Draw Markers"]
    end
```

**Sources:** [core/src/mindustry/graphics/MinimapRenderer.java:26-35](), [core/src/mindustry/graphics/MinimapRenderer.java:71-89]()

### Update System
The minimap uses an event-driven system to handle tile changes. Updates are processed in the `update()` method, which runs every 2 frames to batch `glTexSubImage2D` calls [core/src/mindustry/graphics/MinimapRenderer.java:71-89]().

| Event | Logic |
| :--- | :--- |
| `WorldLoadEvent` | Resets the pixmap and performs a full `updateAll()` [core/src/mindustry/graphics/MinimapRenderer.java:37-40](). |
| `TileChangeEvent` | Marks the specific tile for a pixel update. If the block is solid, it also updates the floor below to handle shadows [core/src/mindustry/graphics/MinimapRenderer.java:42-56](). |
| `BuildTeamChangeEvent` | Triggers a color update for the tile occupied by the building [core/src/mindustry/graphics/MinimapRenderer.java:68](). |

**Sources:** [core/src/mindustry/graphics/MinimapRenderer.java:37-69]()

## HUD Fragments and Overlay

The HUD consists of various fragments and an `OverlayRenderer` that draws information directly into the world space.

### MinimapFragment
This fragment provides the interactive full-screen minimap. It handles gestures like panning, zooming, and location pinging.

- **Zooming:** Clamped between 0.25x and 10x [core/src/mindustry/ui/fragments/MinimapFragment.java:84]().
- **Pinging:** Double-tapping (mobile) or pressing the ping binding (desktop) sends a location ping to other players via `Call.pingLocation` [core/src/mindustry/ui/fragments/MinimapFragment.java:108-137]().
- **Coordinate Conversion:** The `convert(x, y)` function translates screen/UI coordinates back into world coordinates for camera panning [core/src/mindustry/ui/fragments/MinimapFragment.java:159-162]().

**Sources:** [core/src/mindustry/ui/fragments/MinimapFragment.java:76-140]()

### OverlayRenderer
Draws non-UI elements that track entities or game rules in world space.

- **Player Indicators:** Draws pointers at the screen edges showing the direction of teammates [core/src/mindustry/graphics/OverlayRenderer.java:94-108]().
- **Core Protection:** When `polygonCoreProtection` is enabled, it uses a Voronoi diagram to calculate and draw boundaries between team cores [core/src/mindustry/graphics/OverlayRenderer.java:43-73]().
- **Build Plans:** Renders the ghost structures of blocks currently being placed by the player or allies [core/src/mindustry/graphics/OverlayRenderer.java:78-89]().

**Sources:** [core/src/mindustry/graphics/OverlayRenderer.java:91-185]()

## Fog of War Integration

The minimap renders fog of war by sampling textures from `FogControl`.

```mermaid
graph TD
    subgraph "Fog Logic Space"
        FogControl["FogControl"]
        StaticFog["Static Fog (Unexplored)"]
        DynamicFog["Dynamic Fog (Out of Sight)"]
    end

    subgraph "Code Entity Space"
        Renderer["MinimapRenderer.drawEntities()"]
        Shader["Shaders.fog"]
        StaticTex["renderer.fog.getStaticTexture()"]
        DynamicTex["renderer.fog.getDynamicTexture()"]
    end

    FogControl --> StaticFog & DynamicFog
    StaticFog --> StaticTex
    DynamicFog --> DynamicTex
    StaticTex & DynamicTex --> Shader
    Shader --> Renderer
```

- **Visibility Check:** The renderer skips units that are `inFogTo(player.team())` [core/src/mindustry/graphics/MinimapRenderer.java:158]().
- **Shader Composition:** The minimap applies `Shaders.fog` and draws the static and dynamic fog textures over the map pixels [core/src/mindustry/graphics/MinimapRenderer.java:211-224]().
- **Static Fog:** If `state.rules.staticFog` is active, areas that have never been visited are rendered as pitch black [core/src/mindustry/game/FogControl.java:104-111]().

**Sources:** [core/src/mindustry/graphics/MinimapRenderer.java:158-224](), [core/src/mindustry/game/FogControl.java:113-124]()

## Objective Markers

Objective markers are defined in `MapObjectives` and rendered by `MinimapRenderer`.

| Marker Type | Description |
| :--- | :--- |
| `PointMarker` | A simple icon/point on the map [core/src/mindustry/game/MapObjectives.java:69](). |
| `ShapeMarker` | Draws geometric shapes (circles, rects) [core/src/mindustry/game/MapObjectives.java:70](). |
| `TextMarker` | Displays text at a specific location [core/src/mindustry/game/MapObjectives.java:71](). |

Markers can be toggled to appear on the world, the minimap, or both. The `MinimapRenderer` iterates through all running objectives and calls `marker.draw(1)` for those flagged for minimap display [core/src/mindustry/graphics/MinimapRenderer.java:254-267]().

**Sources:** [core/src/mindustry/game/MapObjectives.java:50-78](), [core/src/mindustry/graphics/MinimapRenderer.java:254-267]()

## The Bar Widget System

The HUD frequently uses `Bar` widgets to display status (health, power, liquid levels). While `Bar.java` is not in the provided context, its usage is standard across HUD fragments for displaying entity stats.

- **Dynamic Coloring:** Bars often lerp colors based on the value (e.g., green to red for health).
- **Unit HUD:** Units draw their health bars and status effects when hovered or selected, managed by the `OverlayRenderer` logic for `unitFade` [core/src/mindustry/graphics/OverlayRenderer.java:130-151]().

**Sources:** [core/src/mindustry/graphics/OverlayRenderer.java:130-151]()

---

# Page: Platform-Specific Implementation

# Platform-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/build.gradle
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/net/BeControl.java
- core/src/mindustry/type/Weather.java
- desktop/build.gradle
- desktop/src/mindustry/desktop/DesktopLauncher.java
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- ios/src/mindustry/ios/IOSLauncher.java
- server/build.gradle
- settings.gradle
- tests/build.gradle
- tools/build.gradle
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



## Purpose and Scope

This document describes how Mindustry abstracts platform-specific functionality across desktop, mobile (Android/iOS), and server deployments. It covers the platform interface, launcher implementations, native integrations (Steam, Discord), file system access, and platform-specific class loading mechanisms.

For information about mod loading and content parsing, see [Mod Loading and Management](#9.1). For scripting execution details, see [Content Extensions and Parsing](#9.2).

---

## Platform Abstraction Architecture

Mindustry uses the `Platform` interface to abstract platform-specific operations. Each platform (desktop, Android, iOS, server) implements this interface through its launcher class, which extends `ClientLauncher` (or runs headless for servers).

### Platform Hierarchy

```mermaid
graph TB
    Platform["Platform Interface<br/>(interface)"]
    ClientLauncher["ClientLauncher<br/>(abstract base)"]
    DesktopLauncher["DesktopLauncher"]
    AndroidLauncher["AndroidLauncher"]
    IOSLauncher["IOSLauncher"]
    
    ClientLauncher -->|"implements"| Platform
    DesktopLauncher -->|"extends"| ClientLauncher
    AndroidLauncher -->|"extends"| ClientLauncher
    IOSLauncher -->|"extends"| ClientLauncher
    
    subgraph "Platform Capabilities"
        FileChooser["showFileChooser()"]
        ModLoader["loadJar()"]
        NetProvider["getNet()"]
        ScriptContext["getScriptContext()"]
        UUID["getUUID()"]
    end
    
    Platform -.->|"defines"| FileChooser
    Platform -.->|"defines"| ModLoader
    Platform -.->|"defines"| NetProvider
    Platform -.->|"defines"| ScriptContext
    Platform -.->|"defines"| UUID
    
    subgraph "Desktop-Specific"
        Steam["Steam Integration"]
        Discord["Discord RPC"]
        NativeDialogs["Native File Dialogs"]
    end
    
    DesktopLauncher -.-> Steam
    DesktopLauncher -.-> Discord
    DesktopLauncher -.-> NativeDialogs
    
    subgraph "Android-Specific"
        DEX["DEX Class Loading"]
        SAF["Storage Access Framework"]
        AndroidContext["AndroidRhinoContext"]
    end
    
    AndroidLauncher -.-> DEX
    AndroidLauncher -.-> SAF
    AndroidLauncher -.-> AndroidContext
    
    subgraph "iOS-Specific"
        UIDocBrowser["UIDocumentBrowserViewController"]
        FileSharing["File Sharing"]
    end
    
    IOSLauncher -.-> UIDocBrowser
    IOSLauncher -.-> FileSharing
```

**Sources:** [core/src/mindustry/core/Platform.java:23-319](), [core/src/mindustry/ClientLauncher.java:34-210](), [desktop/src/mindustry/desktop/DesktopLauncher.java:37-419](), [android/src/mindustry/android/AndroidLauncher.java:32-335](), [ios/src/mindustry/ios/IOSLauncher.java:31-260]()

---

## Platform Interface

The `Platform` interface defines the contract for platform-specific operations. All platforms must implement or provide default implementations for these methods:

| Method | Purpose | Default Implementation |
|--------|---------|----------------------|
| `loadJar(Fi jar, ClassLoader parent)` | Dynamic JAR loading with child-first class loading | URLClassLoader (desktop/iOS) |
| `getNet()` | Network provider (Arc vs Steam) | `ArcNetProvider` |
| `createScripts()` | JavaScript engine initialization | `Scripts` |
| `getScriptContext()` | Rhino context setup | Standard Rhino context |
| `showFileChooser()` | Native/custom file dialogs | Platform-specific |
| `showMultiFileChooser()` | Multi-file selection | Platform-specific |
| `getUUID()` | Persistent device identifier | Base64-encoded random bytes |
| `shareFile(Fi file)` | Share functionality (mobile) | No-op (desktop) |

**Sources:** [core/src/mindustry/core/Platform.java:23-319]()

---

## Desktop Platform

The desktop platform uses SDL as its backend and optionally integrates with Steam and Discord.

### Desktop Launcher Architecture

```mermaid
graph TB
    Main["main()"]
    SdlApplication["SdlApplication"]
    DesktopLauncher["DesktopLauncher"]
    
    Main -->|"creates"| SdlApplication
    SdlApplication -->|"initializes"| DesktopLauncher
    
    subgraph "Configuration"
        SdlConfig["SdlConfig"]
        GLVersions["GL Version Selection"]
        WindowSettings["Window Settings"]
    end
    
    DesktopLauncher -->|"configures"| SdlConfig
    SdlConfig --> GLVersions
    SdlConfig --> WindowSettings
    
    subgraph "Steam Integration"
        SteamAPI["SteamAPI.init()"]
        SVars["SVars (static)"]
        SNet["SNet (networking)"]
        SWorkshop["SWorkshop (content)"]
    end
    
    DesktopLauncher -->|"if steam build"| SteamAPI
    
    subgraph "Discord Integration"
        DiscordRPC["DiscordRPC.connect()"]
        RichPresence["RichPresence updates"]
    end
    
    DesktopLauncher -->|"if !nodiscord"| DiscordRPC
    
    subgraph "Intel GPU Workaround"
        IntelGpuCheck["IntelGpuCheck.wasIntel()"]
        ForceGL2["Force OpenGL 2.x"]
    end
    
    DesktopLauncher --> IntelGpuCheck
    IntelGpuCheck -->|"if true"| ForceGL2
```

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:44-117](), [desktop/src/mindustry/desktop/DesktopLauncher.java:152-264]()

### OpenGL Version Selection

Desktop launcher selects OpenGL versions based on platform and GPU to handle driver bugs:

| Platform | Versions Attempted | Notes |
|----------|-------------------|-------|
| Windows (Intel GPU) | 2.1, 2.0 | Intel drivers buggy with 3.x [DesktopLauncher.java:61-64]() |
| macOS | 4.1, 3.2, 2.1, 2.0 | macOS supports 4.1 max [DesktopLauncher.java:65-67]() |
| Linux/Other | 4.6, 4.5, 4.4... 2.0 | Try essentially every version [DesktopLauncher.java:70]() |

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:53-113]()

### Steam Integration Details

Steam initialization occurs in the `DesktopLauncher` constructor [desktop/src/mindustry/desktop/DesktopLauncher.java:149-162](). If Steam is not running, the build sets `loadError = true` and displays an error on client load. The launcher also handles the `+connect_lobby` argument for joining Steam lobbies directly [desktop/src/mindustry/desktop/DesktopLauncher.java:241-250]().

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:152-264]()

---

## Android Platform

Android platform handles DEX-based class loading, storage access framework integration, and Android 14+ security requirements.

### Android DEX Class Loading

Android 14+ requires special handling for JAR loading due to security restrictions:

```mermaid
graph TB
    LoadJar["loadJar(Fi jar, parent)"]
    SetReadOnly["jar.file().setReadOnly()"]
    CreateDex["new DexClassLoader()"]
    
    LoadJar --> SetReadOnly
    SetReadOnly -->|"success"| CreateDex
    SetReadOnly -->|"SecurityException"| CopyToCache
    
    subgraph "Cache Strategy"
        CacheDir["getCacheDir()/mods"]
        ModCache["hash.zip"]
    end
    
    CopyToCache --> CacheDir
    CacheDir --> ModCache
    ModCache --> SetReadOnly2["modCache.setReadOnly()"]
    SetReadOnly2 --> RecursiveLoad["loadJar(modCache, parent)"]
```

**Sources:** [android/src/mindustry/android/AndroidLauncher.java:76-128]()

The `loadJar()` implementation [AndroidLauncher.java:76-128]() attempts to set the JAR as read-only. On Android 14+ with `/sdcard` storage, this can fail, so the code copies the JAR to the app's cache directory [AndroidLauncher.java:101-127]().

### Android Rhino Context

The `AndroidRhinoContext` [AndroidRhinoContext.java:28-233]() converts Java bytecode to DEX bytecode on-the-fly for Rhino script compilation. This is necessary because Android's Dalvik/ART virtual machine cannot execute standard JVM bytecode.

**Sources:** [android/src/mindustry/android/AndroidRhinoContext.java:28-233](), [android/src/mindustry/android/AndroidLauncher.java:67-69]()

---

## iOS and Server Platforms

### iOS Platform
iOS uses `UIDocumentBrowserViewController` for file access and provides share sheet functionality. Orientation is enforced for specific UI states like the map editor [ios/src/mindustry/ios/IOSLauncher.java:167-211]().

### Server Platform
Server deployments run in headless mode using `ServerControl`. It bypasses the `ClientLauncher` asset loading pipeline and provides a console command system for administration.

For details, see [iOS and Server Platforms](#12.3).

**Sources:** [ios/src/mindustry/ios/IOSLauncher.java:34-260](), [core/src/mindustry/net/BeControl.java:1-100]()

---

## Build System and Deployment

Mindustry uses a multi-module Gradle project structure [settings.gradle:5-18]().

### Build Pipeline

```mermaid
graph LR
    subgraph "Core Tasks"
        Pack["tools:pack<br/>(Sprite Packing)"]
        Compile["compileJava"]
    end
    
    subgraph "Platform Tasks"
        Dist["desktop:dist<br/>(Fat JAR)"]
        Packr["desktop:packr<br/>(Native Executable)"]
        APK["android:assembleRelease"]
    end
    
    Pack --> Compile
    Compile --> Dist
    Dist --> Packr
    Compile --> APK
```

**Sources:** [build.gradle:34-179](), [desktop/build.gradle:41-195](), [android/build.gradle:22-28](), [tools/build.gradle:123-193]()

The build system handles sprite packing, antialiasing [tools/build.gradle:158-174](), and platform-specific packaging like `packr` for desktop [desktop/build.gradle:100-195]() and APK signing for Android [android/build.gradle:84-100]().

**Sources:** [build.gradle:1-180](), [desktop/build.gradle:1-195](), [android/build.gradle:1-167](), [tools/build.gradle:1-206]()

---

# Page: Desktop Platform

# Desktop Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/entities/comp/WeaponsComp.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/service/Achievement.java
- core/src/mindustry/service/GameService.java
- core/src/mindustry/type/Weather.java
- desktop/src/mindustry/desktop/DesktopLauncher.java
- desktop/src/mindustry/desktop/steam/SStats.java
- ios/src/mindustry/ios/IOSLauncher.java
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



The desktop platform implementation serves as the primary entry point for Mindustry on Windows, macOS, and Linux. It leverages the **Arc** framework's SDL backend for window management, input, and graphics, while integrating platform-specific services such as **Steamworks**, **Discord Rich Presence**, and native file dialogs.

## Desktop Launcher and SDL Configuration

The entry point for the desktop application is `DesktopLauncher`, which extends `ClientLauncher`. It initializes the game environment, configures the graphics backend, and handles command-line arguments.

**Desktop Startup Sequence**
```mermaid
sequenceDiagram
    participant M as main()
    participant S as SdlApplication
    participant DL as DesktopLauncher
    participant CL as ClientLauncher
    participant V as Vars

    M->>V: loadLogger()
    M->>DL: checkJavaVersion()
    M->>S: new SdlApplication(DesktopLauncher, SdlConfig)
    S->>DL: setup()
    DL->>CL: setup() (Core Initialization)
    CL->>V: platform = this
    CL->>V: net = new Net(platform.getNet())
```

### Graphics Configuration
The launcher dynamically adjusts OpenGL versions based on the hardware and OS. On Windows, it specifically checks for Intel GPUs to mitigate driver bugs by disabling OpenGL 3.0 features if necessary [desktop/src/mindustry/desktop/DesktopLauncher.java:60-64]().

- **Windows/Intel**: Defaults to OpenGL 2.1/2.0 [desktop/src/mindustry/desktop/DesktopLauncher.java:64]().
- **macOS**: Supports up to version 4.1 [desktop/src/mindustry/desktop/DesktopLauncher.java:67]().
- **Default**: Attempts a range from 4.6 down to 2.0 [desktop/src/mindustry/desktop/DesktopLauncher.java:70]().

Sources: [desktop/src/mindustry/desktop/DesktopLauncher.java:44-113](), [core/src/mindustry/ClientLauncher.java:34-77]()

## Steam Integration

Steam integration is handled via the `steamworks4j` library. The `DesktopLauncher` initializes the Steam API if the game is running in a Steam environment [desktop/src/mindustry/desktop/DesktopLauncher.java:181-190]().

### Steam Statistics and Achievements
The `SStats` class implements `SteamUserStatsCallback` to synchronize in-game progress with Steam's backend.
- **Data Flow**: Statistics are requested upon initialization [desktop/src/mindustry/desktop/steam/SStats.java:17]().
- **Persistence**: Stats are stored periodically (default every 4 minutes) during gameplay [desktop/src/mindustry/desktop/steam/SStats.java:20-25]().

### Workshop and Networking
The `Platform` interface provides default hooks for Steam-specific features, which are overridden in the desktop module's platform implementation:
- **Workshop**: `getWorkshopContent` retrieves maps and mods from the Steam Workshop directory [core/src/mindustry/core/Platform.java:59-62]().
- **SNet**: Steam's networking API (SNet) is utilized for lobby management and friend invites [core/src/mindustry/core/Platform.java:44-51]().

Sources: [desktop/src/mindustry/desktop/steam/SStats.java:10-51](), [core/src/mindustry/core/Platform.java:44-66](), [core/src/mindustry/maps/Maps.java:155-167]()

## Discord Rich Presence (RPC)

Discord integration provides real-time game status updates on the user's Discord profile.
- **Initialization**: Connected via `DiscordRPC.connect(discordID)` using the application ID `610508934456934412L` [desktop/src/mindustry/desktop/DesktopLauncher.java:38, 156]().
- **Shutdown**: A shutdown hook ensures the RPC connection is closed when the game exits [desktop/src/mindustry/desktop/DesktopLauncher.java:153]().

Sources: [desktop/src/mindustry/desktop/DesktopLauncher.java:38-41](), [desktop/src/mindustry/desktop/DesktopLauncher.java:152-162]()

## Native File Dialogs

Desktop Mindustry uses native system dialogs for file operations (importing maps, exporting saves, etc.) rather than in-game UI widgets where possible.

**File Chooser Implementation**
```mermaid
flowchart LR
    UI["UI Action (Export/Import)"] --> FC["FileChooser.show()"]
    FC --> P["Platform.showFileChooser(params)"]
    P --> NFD["arc.filedialogs.NativeFileDialog"]
    NFD --> OS["OS Native Dialog (Win/Mac/Linux)"]
```

The `Platform` interface defines `showFileChooser` [core/src/mindustry/core/Platform.java:106-108](), which the desktop backend implements using the `arc.filedialogs` native extensions included in the build [desktop/src/mindustry/desktop/DesktopLauncher.java:9]().

Sources: [core/src/mindustry/core/Platform.java:105-108](), [desktop/src/mindustry/desktop/DesktopLauncher.java:9-31]()

## Scripting and Modding (Rhino)

The desktop platform utilizes the **Rhino** engine for JavaScript execution. The `Scripts` class manages the JS context and global scope.

- **Global Scope**: Loads `scripts/global.js` to provide common Mindustry types and functions to the JS environment [core/src/mindustry/mod/Scripts.java:34]().
- **Platform Context**: `Platform.getScriptContext()` configures the Rhino `Context` with an optimization level of 9 for desktop performance [core/src/mindustry/core/Platform.java:77-82]().
- **Class Mapping**: A generated `ClassMap` allows JSON-based mods to reference Java classes by their simple names [core/src/mindustry/mod/ClassMap.java:6-25]().

Sources: [core/src/mindustry/mod/Scripts.java:17-38](), [core/src/mindustry/core/Platform.java:73-82](), [core/assets/scripts/global.js:1-43]()

## Summary of Desktop Platform Components

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Launcher** | `DesktopLauncher` | SDL setup, GL profile selection, arg parsing. |
| **Stats** | `SStats` | Syncs `SteamUserStats` with game events. |
| **Networking** | `Net` / `NetProvider` | Wraps platform networking (Arc/Steam). |
| **Scripting** | `Scripts` | Rhino engine wrapper for mods and console. |
| **Files** | `Fi` / `NativeFileDialog` | Abstraction for local and native file access. |

Sources: [desktop/src/mindustry/desktop/DesktopLauncher.java:37](), [desktop/src/mindustry/desktop/steam/SStats.java:10](), [core/src/mindustry/mod/Scripts.java:17](), [core/src/mindustry/ClientLauncher.java:152]()

---

# Page: Android Platform

# Android Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/build.gradle
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/net/BeControl.java
- core/src/mindustry/type/Weather.java
- desktop/build.gradle
- desktop/src/mindustry/desktop/DesktopLauncher.java
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- ios/src/mindustry/ios/IOSLauncher.java
- server/build.gradle
- settings.gradle
- tests/build.gradle
- tools/build.gradle
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



The Android platform implementation in Mindustry facilitates running the game on mobile devices. This involves bridging the core game engine (LibGDX-based) with Android-specific APIs for lifecycle management, high-performance script execution via Rhino, and secure file handling under modern Android security models.

## AndroidLauncher and Lifecycle

`AndroidLauncher` is the primary entry point for the Android application. It extends `AndroidApplication` from the Arc/LibGDX backend and initializes the `ClientLauncher`.

### Initialization Data Flow

```mermaid
graph TD
    subgraph "Android Startup Sequence"
        A["Android OS"] -->|"onCreate(Bundle)"| B["AndroidLauncher"]
        B -->|"initialize()"| C["ClientLauncher (Anonymous)"]
        C -->|"setup()"| D["Vars.loadLogger()"]
        C -->|"setup()"| E["ContentLoader.createBaseContent()"]
        C -->|"setup()"| F["Mods.load()"]
    end

    subgraph "Entity Mapping"
        B -- "Class" --> AL["mindustry.android.AndroidLauncher"]
        C -- "Base Class" --> CL["mindustry.ClientLauncher"]
    end
```

Sources: [android/src/mindustry/android/AndroidLauncher.java:32-59](), [core/src/mindustry/ClientLauncher.java:44-60]()

## Scripting and AndroidRhinoContext

Mindustry uses the Rhino engine for JavaScript modding. On Android, standard Rhino execution is slow due to interpreted mode. `AndroidRhinoContext` optimizes this by providing a cache directory for compiled classes, allowing for faster execution.

### AndroidRhinoContext Integration

The `AndroidLauncher` overrides `getScriptContext()` to return a specialized Rhino context that is aware of the Android environment.

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| Context Creation | `AndroidRhinoContext.enter(getCacheDir())` | Initializes Rhino with Android-specific optimizations. |
| Cache Management | `getCacheDir()` | Uses the application's internal cache for compiled JS classes. |
| Global Scope | `Scripts.java` | Loads `global.js` to expose game APIs to the engine. |

Sources: [android/src/mindustry/android/AndroidLauncher.java:67-69](), [core/src/mindustry/mod/Scripts.java:24-38](), [android/src/mindustry/android/AndroidRhinoContext.java:1-20]()

## Dynamic Class Loading (DEX)

Android cannot load standard `.jar` files (JVM bytecode) directly at runtime. It requires `.dex` (Dalvik Executable) files. Mindustry handles this for Java-based mods by utilizing `DexClassLoader`.

### Android 14+ Security Handling

Starting with Android 14, dynamic code loading is restricted for security. Mindustry implements a workaround to comply with these requirements:
1. **Read-Only Requirement**: Jar files must be set to read-only before loading [android/src/mindustry/android/AndroidLauncher.java:79-79]().
2. **Internal Storage Fallback**: If a mod is located in public storage (like `/sdcard`), it is copied to the internal app data directory (`/data/user/0/...`) where the `setReadOnly` permission is respected by the OS [android/src/mindustry/android/AndroidLauncher.java:108-126]().

```mermaid
sequenceDiagram
    participant M as Mod Manager
    participant AL as AndroidLauncher
    participant DCL as DexClassLoader
    participant OS as Android OS

    M->>AL: loadJar(jarFile, parent)
    AL->>OS: file.setReadOnly()
    alt Success
        AL->>DCL: new DexClassLoader(path, ...)
    else SecurityException (Android 14+ /sdcard)
        AL->>AL: Copy jar to getCacheDir()
        AL->>OS: cacheFile.setReadOnly()
        AL->>DCL: new DexClassLoader(cachePath, ...)
    end
    DCL-->>M: Return ClassLoader
```

Sources: [android/src/mindustry/android/AndroidLauncher.java:76-128]()

## Storage Access Framework (SAF)

Modern Android versions (API 30+) restrict direct file access. Mindustry integrates with the Storage Access Framework to allow users to import/export maps, schematics, and saves.

### File Chooser Implementation

The `showFileChooser` method in `AndroidLauncher` handles the transition between the game's UI and the system's file picker.

*   **Intent Types**: Uses `ACTION_OPEN_DOCUMENT` for loading and `ACTION_CREATE_DOCUMENT` for saving [android/src/mindustry/android/AndroidLauncher.java:136-136]().
*   **MIME Handling**: Dynamically sets types (e.g., `application/zip` for mods/backups) [android/src/mindustry/android/AndroidLauncher.java:138-138]().
*   **URI Resolution**: Converts the returned Android `Uri` into an `InputStream` or `OutputStream` that the game's `Fi` (File Interface) can consume [android/src/mindustry/android/AndroidLauncher.java:160-175]().

Sources: [android/src/mindustry/android/AndroidLauncher.java:131-180]()

## Build and ProGuard Configuration

The Android module uses a specific Gradle configuration to handle asset packaging and code shrinking.

### Build Dependencies
The `android/build.gradle` file includes the `dalvik-dx` library, which is used for on-the-fly DEX conversion in certain modding scenarios.

```gradle
dependencies {
    implementation project(":core")
    implementation arcModule("backends:backend-android")
    implementation 'com.jakewharton.android.repackaged:dalvik-dx:9.0.0_r3'
}
```

### ProGuard / R8
To prevent the removal of classes used dynamically (via JSON or JS reflection), the `proguard-rules.pro` file must keep the `mindustry.**` and `rhino.**` packages.

*   **Minification**: Enabled for release builds to reduce APK size [android/build.gradle:108-108]().
*   **Shrinking**: Enabled to remove unused resources [android/build.gradle:109-109]().

Sources: [android/build.gradle:123-127](), [android/build.gradle:102-112](), [android/proguard-rules.pro:1-12]()

## Android Manifest and Features

The `AndroidManifest.xml` defines the hardware requirements and entry points.

| Component | Detail | Source |
| :--- | :--- | :--- |
| **Graphics** | Requires OpenGL ES 2.0 | [android/AndroidManifest.xml:4-4]() |
| **Permissions** | Storage Read/Write, Internet | [android/AndroidManifest.xml:6-8]() |
| **Activity** | `mindustry.android.AndroidLauncher` | [android/AndroidManifest.xml:24-24]() |
| **Intent Filter** | Supports `mindustry://` URI scheme | [android/AndroidManifest.xml:35-40]() |
| **Config Changes** | Handles orientation and screen size internally | [android/AndroidManifest.xml:28-28]() |

Sources: [android/AndroidManifest.xml:1-46]()

---

# Page: iOS and Server Platforms

# iOS and Server Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/build.gradle
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/async/AsyncCore.java
- core/src/mindustry/async/AvoidanceProcess.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/graphics/DebugCollisionRenderer.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/BeControl.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/build.gradle
- desktop/src/mindustry/desktop/steam/SNet.java
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- server/build.gradle
- server/src/mindustry/server/ServerControl.java
- server/src/mindustry/server/ServerLauncher.java
- settings.gradle
- tests/build.gradle
- tools/build.gradle

</details>



This page documents the iOS platform implementation and the dedicated server platform. iOS uses the Arc framework's RoboVM backend with specific security restrictions, while the server platform provides a headless environment for dedicated hosting with a comprehensive console command system.

## iOS Platform Architecture

### IOSLauncher Implementation

The iOS platform entry point is `IOSLauncher`, which extends `IOSApplication.Delegate`. It initializes the game using the RoboVM backend and handles platform-specific UI scaling and file system integration.

**Class Hierarchy and Initialization**

```mermaid
graph TD
    IOSDelegate["IOSApplication.Delegate<br/>(RoboVM)"]
    IOSLauncher["IOSLauncher<br/>Platform Implementation"]
    ClientLauncher["ClientLauncher<br/>Core Game Entry"]
    Platform["Platform Interface<br/>mindustry.core.Platform"]
    
    IOSDelegate --> IOSLauncher
    IOSLauncher -->|"creates"| ClientLauncher
    ClientLauncher -.->|"implements"| Platform
    
    IOSLauncher -->|"createApplication()"| IOSApp["IOSApplication"]
    IOSLauncher -->|"configures"| Config["IOSApplicationConfiguration"]
    
    IOSApp -->|"runs"| VarsInit["Vars.init()"]
```

**Sources:** [ios/src/mindustry/ios/IOSLauncher.java:1-30]()

### File System and Document Browser

iOS uses `UIDocumentPickerViewController` to handle file operations, ensuring compliance with iOS sandboxing.

**File Selection Flow**

```mermaid
graph TB
    subgraph "File Selection System"
        showFileChooser["showFileChooser(open, extension, consumer)"]
        DocPicker["UIDocumentPickerViewController"]
        Delegate["UIDocumentPickerDelegate"]
    end
    
    subgraph "Security Scoping"
        StartAccess["startAccessingSecurityScopedResource()"]
        StopAccess["stopAccessingSecurityScopedResource()"]
        CopyFile["Fi.copyTo()"]
    end
    
    showFileChooser --> DocPicker
    DocPicker -->|"User Selects"| Delegate
    Delegate --> StartAccess
    StartAccess --> CopyFile
    CopyFile --> StopAccess
    StopAccess -->|"Callback"| consumer["consumer.accept(file)"]
```

**Sources:** [ios/src/mindustry/ios/IOSLauncher.java:46-120]()

### Platform Restrictions and Scaling

iOS enforces strict limitations on dynamic code execution, which affects modding capabilities.

| Feature | Implementation | Notes |
|---------|----------------|-------|
| **JAR Loading** | `loadJar(file, name)` | Throws `UnsupportedOperationException` due to iOS restrictions. [ios/src/mindustry/ios/IOSLauncher.java:92-98]() |
| **UI Scaling** | `Scl.setAddition()` | Adjusts by `+0.5f` for iPads and `-0.5f` for iPhones. [ios/src/mindustry/ios/IOSLauncher.java:37-41]() |
| **Sharing** | `UIActivityViewController` | Uses native share sheet for exporting maps/schematics. [ios/src/mindustry/ios/IOSLauncher.java:122-144]() |

---

## Server Platform (Dedicated Server)

The dedicated server platform is a headless implementation designed for high-performance hosting. It is managed via `ServerControl`, which implements `ApplicationListener`.

### ServerControl Architecture

`ServerControl` manages the game loop, console input, and server-side logic without a graphical backend.

**Server System Interaction**

```mermaid
graph TB
    subgraph "Input Management"
        SystemIn["System.in / JLine"]
        serverInput["serverInput Runnable"]
        handleCommand["handleCommandString(line)"]
    end
    
    subgraph "Core Logic"
        ServerControl["ServerControl Instance"]
        NetServer["mindustry.core.NetServer"]
        CommandHandler["arc.util.CommandHandler"]
    end
    
    subgraph "Persistence"
        Settings["Core.settings"]
        Admins["NetServer.admins"]
        LogFile["logToFile()"]
    end
    
    SystemIn --> serverInput
    serverInput --> handleCommand
    handleCommand --> CommandHandler
    CommandHandler --> ServerControl
    ServerControl --> NetServer
    ServerControl --> LogFile
    ServerControl --> Settings
    NetServer --> Admins
```

**Sources:** [server/src/mindustry/server/ServerControl.java:47-104](), [server/src/mindustry/server/ServerControl.java:135-138]()

### Console Command System

The server utilizes `arc.util.CommandHandler` to register and process administrative commands. Commands are registered in `registerCommands()`.

| Command | Functionality | Code Reference |
|---------|---------------|----------------|
| `host` | Starts hosting a map with specific rules. | [server/src/mindustry/server/ServerControl.java:400-430]() |
| `stop` | Stops hosting the current game. | [server/src/mindustry/server/ServerControl.java:432-440]() |
| `status` | Returns current player count and TPS. | [server/src/mindustry/server/ServerControl.java:500-515]() |
| `kick` | Kicks a player by ID or name. | [server/src/mindustry/server/ServerControl.java:600-620]() |
| `config` | Modifies `Config` values at runtime. | [server/src/mindustry/server/ServerControl.java:700-750]() |

**Sources:** [server/src/mindustry/server/ServerControl.java:350-850]()

### Headless Lifecycle Management

The server handles game state transitions automatically, including map shuffling and auto-pausing.

**Game Over and Map Rotation**

```mermaid
sequenceDiagram
    participant State as GameState
    participant Control as ServerControl
    participant Net as NetServer
    participant Maps as Map System

    State->>Control: gameOverListener (Triggered)
    Control->>Maps: getNextMap(lastMode, currentMap)
    Maps-->>Control: returns next Map
    Control->>Net: Call.infoMessage(Next Map Info)
    Control->>Control: play(loadMap Task)
    Note over Control: New game begins after roundExtraTime
```

**Sources:** [server/src/mindustry/server/ServerControl.java:106-133]()

### Administration and Security

The server's security is handled by `NetServer.admins`, which manages bans, whitelists, and anti-spam filters.

- **Bans**: Supports IP, UUID, and Subnet bans. [core/src/mindustry/net/Administration.java:122-143]()
- **Anti-Spam**: Implements rate limiting for chat and block interactions. [core/src/mindustry/net/Administration.java:41-94]()
- **DOS Protection**: Maintains a `dosBlacklist` for malicious IP addresses. [core/src/mindustry/net/Administration.java:96-106]()

---

## Build and Deployment Configuration

### RoboVM and iOS Build

The iOS module is built using the RoboVM Gradle plugin. The configuration includes native library mapping and asset inclusion.

- **Assets**: Assets are sourced from `../core/assets`.
- **Natives**: Native libraries (FreeType, etc.) are bundled into the IPA.
- **Fastlane**: Metadata for App Store and Google Play (for Android) is managed via the `fastlane/` directory for automated deployments.

**Sources:** [build.gradle:112-121](), [android/build.gradle:22-28]()

### Server Deployment

The server is typically deployed as a standalone JAR.

- **Task**: `server:dist` creates the executable JAR.
- **Entry Point**: `mindustry.server.ServerLauncher` initializes `ServerControl`. [server/src/mindustry/server/ServerLauncher.java:1-20]()
- **Logging**: The server uses a custom `logger` that handles ANSI color codes and file persistence in the `logs/` folder. [server/src/mindustry/server/ServerControl.java:161-182]()

**Sources:** [server/src/mindustry/server/ServerControl.java:58-63]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SERVERLIST.md
- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/assets/bundles/bundle.properties
- core/assets/bundles/bundle_de.properties
- core/assets/bundles/bundle_es.properties
- core/assets/bundles/bundle_fr.properties
- core/assets/bundles/bundle_ko.properties
- core/assets/bundles/bundle_pl.properties
- core/assets/bundles/bundle_pt_BR.properties
- core/assets/bundles/bundle_ru.properties
- core/assets/bundles/bundle_tk.properties
- core/assets/bundles/bundle_uk_UA.properties
- core/assets/bundles/bundle_zh_CN.properties
- core/assets/bundles/bundle_zh_TW.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/assets/shaders/planet.vert
- core/build.gradle
- core/src/mindustry/Vars.java
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/core/World.java
- core/src/mindustry/ctype/UnlockableContent.java
- core/src/mindustry/editor/MapProcessorsDialog.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/Saves.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/MenuRenderer.java
- core/src/mindustry/graphics/MultiPacker.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/logic/GlobalVars.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/logic/LAssembler.java
- core/src/mindustry/logic/LCanvas.java
- core/src/mindustry/logic/LExecutor.java
- core/src/mindustry/logic/LStatement.java
- core/src/mindustry/logic/LStatements.java
- core/src/mindustry/logic/LogicDialog.java
- core/src/mindustry/logic/LogicOp.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/mod/ModListing.java
- core/src/mindustry/mod/Mods.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/BeControl.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/ServerGroup.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/ContentInfoDialog.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/DatabaseDialog.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/IconSelectDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LoadDialog.java
- core/src/mindustry/ui/dialogs/ModBrowserDialog.java
- core/src/mindustry/ui/dialogs/ModsDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SchematicsDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/environment/OreBlock.java
- core/src/mindustry/world/blocks/environment/ShallowLiquid.java
- core/src/mindustry/world/blocks/logic/LogicBlock.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java
- core/src/mindustry/world/meta/Stats.java
- desktop/build.gradle
- desktop/src/mindustry/desktop/steam/SNet.java
- gradle.properties
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- server/build.gradle
- server/src/mindustry/server/ServerControl.java
- servers_v6.json
- servers_v7.json
- settings.gradle
- tests/build.gradle
- tools/build.gradle

</details>



This page provides definitions for codebase-specific terminology, jargon, and abbreviations used throughout the Mindustry project. It is intended to help onboarding engineers navigate the custom architectural patterns and systems unique to this engine.

## Engine and ECS Terminology

Mindustry uses a custom Entity-Component System (ECS) where entities are defined by interfaces and generated into concrete classes via annotation processing.

*   **Comp (Component):** An interface defining data fields and methods for a specific entity trait (e.g., `BuildingComp`, `UnitComp`). These are located in `core/src/mindustry/entities/comp/` [core/src/mindustry/entities/comp/BuildingComp.java:1-10]().
*   **EntityDef:** An annotation used to define a group of components that form a concrete entity type. For example, a Mech unit is defined by `{Unitc.class, Mechc.class}` [core/src/mindustry/content/UnitTypes.java:34-35]().
*   **Gen (Generated):** Refers to classes in the `mindustry.gen` package. These classes (like `Unit`, `Building`, `Bullet`) are autogenerated by the `annotations` module based on the `Comp` interfaces.
*   **Building:** A runtime instance of a block on the tile grid. Unlike the static `Block` definition, a `Building` holds state like health, items, and efficiency [core/src/mindustry/entities/comp/BuildingComp.java:15-30]().
*   **Unit:** A mobile entity (robot, ship, etc.) defined by a `UnitType` and managed by a `UnitController` [core/src/mindustry/type/UnitType.java:43-50]().

### ECS Data Flow: Interface to Generation
The following diagram illustrates how the annotation processor transforms component definitions into the final usable entity classes.

**Entity Generation Pipeline**
```mermaid
graph TD
    subgraph "Source Space (Developer Defined)"
        A["BuildingComp.java (Interface)"]
        B["UnitComp.java (Interface)"]
        C["UnitTypes.java (@EntityDef)"]
    end

    subgraph "Annotation Processing (Build Time)"
        D["BaseProcessor.java"]
        E["TypeHandler.java"]
    end

    subgraph "Code Entity Space (Generated)"
        F["Building.java (Concrete Class)"]
        G["Unit.java (Concrete Class)"]
        H["Unitc.java (Interface)"]
    end

    A --> D
    B --> D
    C --> E
    D --> H
    E --> G
    H --> G
    D --> F
```
Sources: [core/src/mindustry/entities/comp/BuildingComp.java:1-10](), [core/src/mindustry/entities/comp/UnitComp.java:1-10](), [core/src/mindustry/content/UnitTypes.java:34-45](), [build.gradle:152-164]().

## Content System Concepts

*   **Content:** Static data definitions for game objects (Blocks, Units, Items).
*   **UnlockableContent:** Content that can be researched or unlocked in the tech tree (e.g., `Block`, `UnitType`, `Item`) [core/src/mindustry/type/UnitType.java:43-43]().
*   **ContentType:** An enum categorizing all loadable content (e.g., `block`, `unit`, `item`, `liquid`) [core/src/mindustry/Vars.java:40-60]().
*   **Vars:** The global registry class `mindustry.Vars` containing references to all core game systems and content registries [core/src/mindustry/Vars.java:1-50]().

## Logic and Automation Jargon

The "Logic" system (Logic Processors) has its own internal vocabulary.

*   **LExecutor:** The runtime engine that executes compiled logic instructions [core/src/mindustry/logic/LExecutor.java:1-20]().
*   **LStatement:** A high-level visual instruction (e.g., `LJump`, `LSensor`) used in the UI [core/src/mindustry/logic/LStatements.java:1-15]().
*   **Instruction:** The low-level opcode executed by the processor (e.g., `JumpI`, `SetI`).
*   **Senseable:** An interface for entities that can be queried by a logic "sensor" instruction [core/src/mindustry/type/UnitType.java:43-43]().

## Campaign and Sector Mechanics

*   **Planet:** A spherical world containing a grid of sectors (e.g., Serpulo, Erekir) [core/src/mindustry/type/Planet.java:1-20]().
*   **Sector:** A specific landing zone on a planet. Sectors can be "Attack" (destroy enemy core) or "Survival" (withstand waves).
*   **Rules:** A set of parameters governing a match (e.g., `buildSpeedMultiplier`, `infiniteResources`) [core/src/mindustry/game/Rules.java:1-30]().
*   **Launch Loadout:** The resources a player brings from a global pool when starting a new sector.

## Networking and Discovery

*   **NetServer / NetClient:** The primary handlers for server-side and client-side network traffic [core/src/mindustry/core/NetServer.java:1-10](), [core/src/mindustry/core/NetClient.java:1-10]().
*   **Snapshot:** A compressed state of the world sent from server to client to ensure synchronization.
*   **Remote Annotation:** Marks methods that are called across the network via RPC [core/src/mindustry/input/InputHandler.java:160-161]().
*   **Server Discovery:** The process of finding LAN or public servers using `servers_v7.json` [servers_v7.json:1-10]().

### Logic to Code Mapping: Networking
The following table maps common networking terms to their primary implementation classes.

| Natural Language Term | Code Entity / Symbol | Purpose |
| :--- | :--- | :--- |
| Server Logic | `NetServer` | Manages player connections and state broadcasting [core/src/mindustry/core/NetServer.java:1-10]() |
| Client Logic | `NetClient` | Handles incoming packets and interpolation [core/src/mindustry/core/NetClient.java:1-10]() |
| RPC Call | `@Remote` | Annotation for network-synced functions [core/src/mindustry/input/InputHandler.java:160-161]() |
| Packet Transfer | `TypeIO` | Serializes/Deserializes game objects for the wire |
| Host Control | `ServerControl` | Headless server CLI and lifecycle management [server/src/mindustry/server/ServerControl.java:1-20]() |

## Build System Jargon

*   **Arc:** The underlying game engine/framework that Mindustry extends [build.gradle:5-13]().
*   **archash:** The specific commit hash of the Arc repository used for the current build [gradle.properties:29-29]().
*   **Bleeding Edge (BE):** Unstable development builds often hosted on GitHub [core/assets/bundles/bundle.properties:40-45]().
*   **Packer:** A tool in the build pipeline that combines individual sprites into a texture atlas (`sprites.aatls`) [build.gradle:24-24]().
*   **Kapt:** The Kotlin Annotation Processing Tool used for entity generation [gradle.properties:17-19]().

**Build Pipeline Visualization**
```mermaid
graph LR
    subgraph "Input Assets"
        A["Individual Sprites"]
        B["HJSON Content"]
        C["Properties Bundles"]
    end

    subgraph "Gradle Tasks"
        D["arcModule(':extensions:packer')"]
        E["writeVersion"]
        F["generateLocales"]
    end

    subgraph "Output Binaries"
        G["sprites.aatls"]
        H["version.properties"]
        I["locales list"]
    end

    A --> D --> G
    B --> E --> H
    C --> F --> I
```
Sources: [build.gradle:24-27](), [build.gradle:112-121](), [build.gradle:123-150](), [core/assets/bundles/bundle.properties:1-40]().