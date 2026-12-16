<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 3 Content System · fetched 2026-11-12 -->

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

