<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 9 Modding System · fetched 2026-11-12 -->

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

