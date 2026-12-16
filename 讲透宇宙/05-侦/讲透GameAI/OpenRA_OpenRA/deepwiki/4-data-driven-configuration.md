<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 4 Data-Driven Configuration · fetched 2026-11-12 -->

# Data-Driven Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/Exts.cs
- OpenRA.Game/FieldLoader.cs
- OpenRA.Game/FieldSaver.cs
- OpenRA.Game/FluentBundle.cs
- OpenRA.Game/FluentProvider.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Manifest.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Lint/CheckFluentReferences.cs
- OpenRA.Mods.Common/Lint/CheckFluentSyntax.cs
- OpenRA.Mods.Common/Lint/LintExts.cs
- OpenRA.Mods.Common/UtilityCommands/ExtractMapRules.cs
- OpenRA.Mods.Common/UtilityCommands/GetMapHashCommand.cs
- OpenRA.Mods.Common/UtilityCommands/ResizeMapCommand.cs
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FieldLoaderTest.cs
- OpenRA.Test/OpenRA.Game/FieldSaverTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs
- mods/all/mod.yaml
- mods/cnc/mod.yaml
- mods/d2k/mod.yaml
- mods/ra/mod.yaml
- mods/ts/mod.yaml

</details>



OpenRA's architecture is fundamentally data-driven. Gameplay mechanics, unit statistics, visual animations, and user interface layouts are defined through a declarative YAML-based system rather than hard-coded logic. This approach allows the engine to support vastly different games—such as Red Alert, Tiberian Dawn, and Dune 2000—using the same underlying C# simulation code.

This page explains the pipeline that transforms static YAML files into runtime game objects, the role of the `Manifest` in mod definition, and how the `FieldLoader` maps data to code entities.

## Configuration Pipeline Overview

The configuration system follows a structured pipeline from raw text files to initialized C# objects.

```mermaid
graph TD
    subgraph "Data Layer (YAML)"
        ModYaml["mod.yaml (Manifest)"]
        RulesYaml["rules/*.yaml"]
        SequencesYaml["sequences/*.yaml"]
    end

    subgraph "Parser Space (Code Entity: MiniYaml)"
        Parser["MiniYaml.FromStream()"]
        Merge["MiniYaml.Merge()"]
    end

    subgraph "Runtime Space (Code Entity: ObjectCreator)"
        FL["FieldLoader.Load()"]
        OC["ObjectCreator.CreateObject()"]
        Ruleset["Ruleset / ActorInfo"]
    end

    ModYaml --> Parser
    RulesYaml --> Parser
    Parser --> Merge
    Merge --> FL
    FL --> OC
    OC --> Ruleset
```

### The MiniYaml Format
OpenRA uses a custom subset of YAML called **MiniYaml**. It is designed for high performance and low memory overhead, featuring a "key: value" structure where indentation defines hierarchy. The `MiniYaml` class provides the foundational parsing logic used throughout the engine.

- **Parser**: `MiniYaml.FromStream` reads lines and constructs a tree of `MiniYamlNode` objects [[OpenRA.Game/MiniYaml.cs:201-210]]().
- **String Pooling**: To reduce memory usage, the parser uses a `HashSet<string>` to de-duplicate repeated keys and values (e.g., "Health", "HP") [[OpenRA.Game/MiniYaml.cs:208-213]]().
- **Merging**: The engine supports a "last-one-wins" merge strategy, allowing mods or maps to override specific properties of base definitions [[OpenRA.Game/MiniYaml.cs:400-410]]().

Sources: [OpenRA.Game/MiniYaml.cs:60-105](), [OpenRA.Game/MiniYaml.cs:107-200](), [OpenRA.Game/MiniYaml.cs:201-250]()

## Mod System and Manifest

The `Manifest` class is the root of a mod's configuration. It parses the `mod.yaml` file to determine which assemblies to load, which rules files to include, and how the virtual file system should be structured.

- **Metadata**: Stores the mod title, version, and website [[OpenRA.Game/Manifest.cs:21-38]]().
- **Inclusion**: Supports `Include` nodes to split large configurations across multiple files [[OpenRA.Game/Manifest.cs:98-111]]().
- **Asset Formats**: Defines the supported sprite (`SpriteFormats`), audio (`SoundFormats`), and video (`VideoFormats`) extensions for that specific mod [[OpenRA.Game/Manifest.cs:69-72]]().

For details on mod directory structure and the virtual file system, see [Mod System and Structure (#4.2)]().

Sources: [OpenRA.Game/Manifest.cs:51-89](), [OpenRA.Game/Manifest.cs:91-140](), [mods/ra/mod.yaml:1-58]()

## Dynamic Object Loading

The bridge between YAML data and C# logic is handled by the `FieldLoader` and `ObjectCreator`.

### ObjectCreator
The `ObjectCreator` is responsible for dynamically instantiating classes defined in mod assemblies.
- **Assembly Loading**: It loads the core `OpenRA.Game.dll` and any mod-specific DLLs (e.g., `OpenRA.Mods.Common.dll`) listed in the manifest [[OpenRA.Game/ObjectCreator.cs:36-40]]().
- **Type Mapping**: It resolves string names from YAML (e.g., "Mobile") to concrete C# types (e.g., `OpenRA.Traits.MobileInfo`) [[OpenRA.Game/ObjectCreator.cs:104-109]]().

### FieldLoader
The `FieldLoader` populates the fields of an instantiated object using YAML values.
- **Reflection**: It uses reflection to find fields in a class and matches them to YAML keys [[OpenRA.Game/FieldLoader.cs:57-58]]().
- **Type Parsers**: It contains a dictionary of `TypeParsers` for standard engine types like `Color`, `WDist` (World Distance), `CPos` (Cell Position), and `Hotkey` [[OpenRA.Game/FieldLoader.cs:64-96]]().

```mermaid
classDiagram
    class ObjectCreator {
        +CreateObject(className)
        +FindType(className)
    }
    class FieldLoader {
        +Load(object, miniYaml)
        +GetValue(type, string)
    }
    class MiniYaml {
        +Nodes
        +Value
    }
    ObjectCreator ..> FieldLoader : Uses
    FieldLoader ..> MiniYaml : Consumes
```

Sources: [OpenRA.Game/ObjectCreator.cs:21-44](), [OpenRA.Game/ObjectCreator.cs:78-102](), [OpenRA.Game/FieldLoader.cs:26-49](), [OpenRA.Game/FieldLoader.cs:64-109]()

## Entity and Rule Definitions

Gameplay entities, called **Actors**, are defined in rules files. An actor is simply a named collection of **Traits**.

- **ActorInfo**: A template for an actor. It stores the collection of `TraitInfo` objects parsed from YAML [[OpenRA.Game/GameRules/ActorInfo.cs:23-38]]().
- **Inheritance**: Actors can use the `Inherits` keyword to copy traits from "abstract" templates (prefixed with `^`) [[OpenRA.Game/GameRules/ActorInfo.cs:25-34]]().
- **Trait Composition**: Each trait is a C# class. For example, adding `Health:` in YAML causes the `ObjectCreator` to create a `HealthInfo` object, which `FieldLoader` then configures [[OpenRA.Game/GameRules/ActorInfo.cs:76-102]]().

For a deep dive into how units and buildings are constructed, see [Entity Definitions and Rules (#4.3)]().

Sources: [OpenRA.Game/GameRules/ActorInfo.cs:38-66](), [OpenRA.Game/GameRules/ActorInfo.cs:104-130](), [mods/ra/rules/defaults.yaml:231-313]()

## Child Pages

- **[Configuration System Architecture (#4.1)]()**: Foundational infrastructure: MiniYaml, Ruleset management, and the YAML-to-object pipeline.
- **[Mod System and Structure (#4.2)]()**: Mod manifests (`mod.yaml`), asset loading order, and mod coexistence.
- **[Entity Definitions and Rules (#4.3)]()**: The actor-trait YAML system, archetypes, and unit/building definitions.
- **[World and Player Configuration (#4.4)]()**: `world.yaml` and `player.yaml`: locomotors, factions, and resource systems.
- **[Visual Asset Definitions (#4.5)]()**: `sequences.yaml`: sprite animations, palettes, and visual effects.

---

