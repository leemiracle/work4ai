<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Directory.Build.props
- INSTALL.md
- OpenRA.Game/CPos.cs
- OpenRA.Game/CVec.cs
- OpenRA.Game/Exts.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/GameRules/ActorInfo.cs
- OpenRA.Game/GameRules/Ruleset.cs
- OpenRA.Game/Graphics/SpriteCache.cs
- OpenRA.Game/MPos.cs
- OpenRA.Game/Manifest.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapGrid.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/MiniYaml.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Connection.cs
- OpenRA.Game/Network/Order.cs
- OpenRA.Game/Network/OrderIO.cs
- OpenRA.Game/Network/OrderManager.cs
- OpenRA.Game/Network/ReplayConnection.cs
- OpenRA.Game/Network/ReplayRecorder.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/ObjectCreator.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Primitives/Int32Matrix4x4.cs
- OpenRA.Game/Primitives/float2.cs
- OpenRA.Game/Primitives/int2.cs
- OpenRA.Game/Server/Connection.cs
- OpenRA.Game/Server/ProtocolVersion.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/HttpQueryBuilder.cs
- OpenRA.Game/Support/Log.cs
- OpenRA.Game/Support/VariableExpression.cs
- OpenRA.Game/Traits/Target.cs
- OpenRA.Game/Traits/TraitsInterfaces.cs
- OpenRA.Game/WAngle.cs
- OpenRA.Game/WDist.cs
- OpenRA.Game/WPos.cs
- OpenRA.Game/WRot.cs
- OpenRA.Game/WVec.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Cnc/Graphics/ClassicSpriteSequence.cs
- OpenRA.Mods.Cnc/Graphics/ClassicTilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Cnc/Traits/ClassicFacingBodyOrientation.cs
- OpenRA.Mods.Cnc/Util.cs
- OpenRA.Mods.Cnc/UtilityCommands/LegacyTilesetImporter.cs
- OpenRA.Mods.Common/Activities/FindAndDeliverResources.cs
- OpenRA.Mods.Common/Activities/HarvestResource.cs
- OpenRA.Mods.Common/Activities/Move/Move.cs
- OpenRA.Mods.Common/Activities/Move/MoveAdjacentTo.cs
- OpenRA.Mods.Common/Activities/Move/MoveOnto.cs
- OpenRA.Mods.Common/Activities/Move/MoveWithinRange.cs
- OpenRA.Mods.Common/Graphics/DefaultSpriteSequence.cs
- OpenRA.Mods.Common/Graphics/TilesetSpecificSpriteSequence.cs
- OpenRA.Mods.Common/Pathfinder/CellInfo.cs
- OpenRA.Mods.Common/Pathfinder/HierarchicalPathFinder.cs
- OpenRA.Mods.Common/Pathfinder/PathSearch.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/PlayerPinger.cs
- OpenRA.Mods.Common/Traits/Air/Aircraft.cs
- OpenRA.Mods.Common/Traits/BodyOrientation.cs
- OpenRA.Mods.Common/Traits/Harvester.cs
- OpenRA.Mods.Common/Traits/Mobile.cs
- OpenRA.Mods.Common/Traits/QuantizeFacingsFromSequence.cs
- OpenRA.Mods.Common/Traits/Turreted.cs
- OpenRA.Mods.Common/Traits/World/Locomotor.cs
- OpenRA.Mods.Common/Traits/World/PathFinder.cs
- OpenRA.Mods.Common/Traits/World/WeatherOverlay.cs
- OpenRA.Mods.Common/TraitsInterfaces.cs
- OpenRA.Mods.Common/Util.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/PerfDebugLogic.cs
- OpenRA.Mods.D2k/Graphics/D2kSpriteSequence.cs
- OpenRA.Test/OpenRA.Game/ActorInfoTest.cs
- OpenRA.Test/OpenRA.Game/CPosTest.cs
- OpenRA.Test/OpenRA.Game/CoordinateTest.cs
- OpenRA.Test/OpenRA.Game/FluentTest.cs
- OpenRA.Test/OpenRA.Game/MediatorTest.cs
- OpenRA.Test/OpenRA.Game/MiniYamlTest.cs
- OpenRA.Test/OpenRA.Game/OrderTest.cs
- OpenRA.Test/OpenRA.Game/PlatformTest.cs
- OpenRA.Test/OpenRA.Game/PngTest.cs
- OpenRA.Test/OpenRA.Game/VariableExpressionTest.cs
- mods/all/mod.yaml
- mods/cnc/mod.yaml
- mods/cnc/rules/aircraft.yaml
- mods/cnc/rules/civilian-desert.yaml
- mods/cnc/rules/civilian.yaml
- mods/cnc/rules/defaults.yaml
- mods/cnc/rules/infantry.yaml
- mods/cnc/rules/ships.yaml
- mods/cnc/rules/structures.yaml
- mods/cnc/rules/tech.yaml
- mods/cnc/rules/vehicles.yaml
- mods/d2k/mod.yaml
- mods/d2k/rules/aircraft.yaml
- mods/d2k/rules/defaults.yaml
- mods/d2k/rules/infantry.yaml
- mods/d2k/rules/structures.yaml
- mods/d2k/rules/vehicles.yaml
- mods/ra/mod.yaml
- mods/ra/rules/aircraft.yaml
- mods/ra/rules/civilian.yaml
- mods/ra/rules/defaults.yaml
- mods/ra/rules/husks.yaml
- mods/ra/rules/infantry.yaml
- mods/ra/rules/ships.yaml
- mods/ra/rules/structures.yaml
- mods/ra/rules/vehicles.yaml
- mods/ts/mod.yaml
- mods/ts/rules/defaults.yaml

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the OpenRA engine and its associated mods. It serves as a technical reference for onboarding engineers to understand how natural language game concepts map to specific code entities and implementation patterns.

## Engine & Simulation Terms

### Actor
The fundamental entity in the OpenRA world. Everything from a tank to a tree or a building is an `Actor`. Actors are "empty shells" composed of **Traits** that define their behavior and **Activities** that define their current actions.
*   **Code Pointer:** `OpenRA.Game/Actor.cs` (Class `Actor`), `OpenRA.Game/ActorReference.cs`.

### Trait
A modular component attached to an `Actor` that provides specific functionality (e.g., `Health`, `Mobile`, `RenderSprites`). Traits are defined in YAML and instantiated at runtime.
*   **Code Pointer:** `OpenRA.Game/Traits/ITrait.cs`, `OpenRA.Mods.Common/Traits/`.
*   **Interfaces:** Traits often implement interfaces like `ITick` [OpenRA.Game/Traits/TraitsInterfaces.cs:109-109](), `IRender` [OpenRA.Game/Traits/TraitsInterfaces.cs:112-116](), or `INotifyCreated` [OpenRA.Game/Traits/TraitsInterfaces.cs:154-154]().

### Activity
A task or behavior being performed by an Actor (e.g., moving to a cell, attacking a target). Activities can be queued into a linked list, where the completion of one triggers the next.
*   **Code Pointer:** `OpenRA.Game/Activities/Activity.cs`.
*   **Usage:** `Actor.QueueActivity(new Move(target))` [OpenRA.Mods.Common/Activities/Move/Move.cs]().

### World
The container for the entire simulation state, including the map, all actors, and the spatial partitioner used for physics and rendering.
*   **Code Pointer:** `OpenRA.Game/World.cs`.
*   **Types:** `WorldType.Regular`, `WorldType.Shellmap` (the animated background in menus), `WorldType.Editor` [OpenRA.Game/Game.cs:187-187]().

### Locomotor
A specific trait that defines how an actor moves across different terrain types. It handles pathfinding costs and movement speeds.
*   **Code Pointer:** `OpenRA.Mods.Common/Traits/World/Locomotor.cs`.
*   **YAML Definition:** Found under the `Mobile` trait, e.g., `Locomotor: wheeled` [mods/ra/rules/vehicles.yaml:250-250]().

---

## Mod & Configuration Terms

### Mod
A self-contained game (e.g., Red Alert, Tiberian Dawn, Dune 2000) built on the OpenRA engine. Each mod has its own assets, rules, and logic.
*   **Code Pointer:** `OpenRA.Game/Manifest.cs` (Mod Manifest), `OpenRA.Game/ModData.cs`.

### Rules (YAML)
The data-driven definitions of game objects. Rules define which traits are attached to which actors and their default properties.
*   **Key Files:** `rules/defaults.yaml` [mods/ra/rules/defaults.yaml:1-1](), `rules/vehicles.yaml` [mods/ra/rules/vehicles.yaml:1-1](), `rules/structures.yaml` [mods/ra/rules/structures.yaml:1-1]().

### Inheritance (YAML)
OpenRA YAML supports a pseudo-inheritance system using the `Inherits` key, allowing actor definitions to share common trait sets (e.g., `^Vehicle`).
*   **Example:** `V2RL` inherits from `^Vehicle` [mods/ra/rules/vehicles.yaml:1-2]().

### MiniYaml
OpenRA's custom, simplified YAML-like format used for configuration. It supports hierarchical nodes and "tags" (e.g., `TraitName@Identifier`).
*   **Code Pointer:** `OpenRA.Game/MiniYaml.cs`.

---

## Networking & Order Terms

### Order
A serialized command issued by a player (e.g., "Move this unit to X, Y"). Orders are the only way to change the simulation state in a multiplayer-safe way.
*   **Code Pointer:** `OpenRA.Game/Network/Order.cs`.

### OrderManager
Manages the synchronization of orders between the local client and the server. It ensures that every client executes the same orders on the same "NetFrame."
*   **Code Pointer:** `OpenRA.Game/Network/OrderManager.cs`.
*   **Frame Handling:** Tracks `LocalFrameNumber` and `NetFrameNumber` [OpenRA.Game/Game.cs:135-136]().

### Sync Report
A diagnostic tool used to detect "desyncs" in multiplayer. It records a hash of the simulation state every tick; if hashes differ between players, the game disconnects.
*   **Implementation:** `OpenRA.Game/Sync.cs`.

---

## Technical Mapping Diagrams

### Diagram 1: From Natural Language to Code Entities
This diagram maps common RTS concepts to their specific implementation classes in the OpenRA engine.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Unit["A Tank or Soldier"]
        Action["Moving or Attacking"]
        Command["Player clicks to move"]
        Environment["The Battlefield"]
        GameRules["Unit Stats (HP, Speed)"]
    end

    subgraph "Code Entity Space"
        ActorClass["Actor"]
        ActivityClass["Activity"]
        OrderClass["Order"]
        WorldClass["World"]
        TraitClass["Trait / MiniYaml"]
    end

    Unit -.-> ActorClass
    Action -.-> ActivityClass
    Command -.-> OrderClass
    Environment -.-> WorldClass
    GameRules -.-> TraitClass

    ActorClass --> TraitClass
    ActorClass --> ActivityClass
    OrderClass --> OrderManager["OrderManager"]
    OrderManager --> ActorClass
```
*Sources: [OpenRA.Game/Actor.cs:1-30](), [OpenRA.Game/World.cs:1-50](), [OpenRA.Game/Network/Order.cs:1-20](), [OpenRA.Game/Activities/Activity.cs:1-15]()*

### Diagram 2: Order Execution Flow
This diagram shows the data flow from a User Interface interaction to the actual simulation update.

**User Interaction to Simulation Data Flow**
```mermaid
sequenceDiagram
    participant UI as "Widget / MouseHandler"
    participant OM as "OrderManager"
    participant NC as "NetworkConnection"
    participant W as "World / Simulation"
    participant A as "Actor / Activity"

    UI->>OM: IssueOrder(Order)
    Note over OM: [OpenRA.Game/Network/OrderManager.cs]
    OM->>NC: Send(Order)
    NC-->>OM: Receive(FrameData)
    OM->>W: Tick()
    W->>A: ResolveOrder(Order)
    Note over A: [OpenRA.Traits/TraitsInterfaces.cs:149-149]
    A->>A: QueueActivity(New Activity)
```
*Sources: [OpenRA.Game/Game.cs:66-81](), [OpenRA.Game/Network/OrderManager.cs:10-50](), [OpenRA.Game/Traits/TraitsInterfaces.cs:140-155]()*

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **SHP** | Sprite (Shape) | Legacy sprite format used for 2D assets. | `OpenRA.Graphics` |
| **CPos** | Cell Position | Integer coordinates representing a tile on the map grid. | `OpenRA.Game/Primitives/CPos.cs` |
| **WPos** | World Position | High-precision 3D coordinates (x, y, z) in world units. | `OpenRA.Game/Primitives/WPos.cs` |
| **WDist** | World Distance | A 1D distance measurement in world units (1024 units = 1 cell). | `OpenRA.Game/Primitives/WDist.cs` |
| **WAngle** | World Angle | Integer-based angular measurement (1024 units = 360 degrees). | `OpenRA.Game/Primitives/WAngle.cs` |
| **MCV** | Mobile Const. Vehicle | Unit that deploys into a Base Building (`FACT`). | [mods/cnc/rules/vehicles.yaml]() |

*Sources: [OpenRA.Game/Game.cs:1-100](), [OpenRA.Game/Traits/TraitsInterfaces.cs:1-200](), [mods/ra/rules/vehicles.yaml:1-300]()*