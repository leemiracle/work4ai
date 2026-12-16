<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 3 Game Engine Core · fetched 2026-11-12 -->

# Game Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Activities/Activity.cs
- OpenRA.Game/Actor.cs
- OpenRA.Game/Game.cs
- OpenRA.Game/Map/CellLayer.cs
- OpenRA.Game/Map/CellRegion.cs
- OpenRA.Game/Map/Map.cs
- OpenRA.Game/Map/MapCache.cs
- OpenRA.Game/Map/MapCoordsRegion.cs
- OpenRA.Game/Map/MapPreview.cs
- OpenRA.Game/Map/ProjectedCellRegion.cs
- OpenRA.Game/ModData.cs
- OpenRA.Game/Network/Connection.cs
- OpenRA.Game/Network/Order.cs
- OpenRA.Game/Network/OrderIO.cs
- OpenRA.Game/Network/OrderManager.cs
- OpenRA.Game/Network/ReplayConnection.cs
- OpenRA.Game/Network/ReplayRecorder.cs
- OpenRA.Game/Network/Session.cs
- OpenRA.Game/Network/UnitOrders.cs
- OpenRA.Game/Player.cs
- OpenRA.Game/Server/Connection.cs
- OpenRA.Game/Server/ProtocolVersion.cs
- OpenRA.Game/Server/Server.cs
- OpenRA.Game/Support/PerfTickLogger.cs
- OpenRA.Game/TraitDictionary.cs
- OpenRA.Game/Traits/ActivityUtils.cs
- OpenRA.Game/Traits/Target.cs
- OpenRA.Game/World.cs
- OpenRA.Mods.Common/ServerTraits/LobbyCommands.cs
- OpenRA.Mods.Common/ServerTraits/PlayerPinger.cs
- OpenRA.Mods.Common/Traits/RejectsOrders.cs
- OpenRA.Mods.Common/Traits/Render/RenderSprites.cs
- OpenRA.Mods.Common/Traits/Render/WithCargoPipsDecoration.cs
- OpenRA.Mods.Common/Traits/World/ActorMap.cs
- OpenRA.Mods.Common/Traits/World/ValidateOrder.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/LobbyUtils.cs
- OpenRA.Mods.Common/Widgets/Logic/Lobby/SpawnSelectorTooltipLogic.cs
- OpenRA.Mods.Common/Widgets/MapPreviewWidget.cs

</details>



This page documents the core runtime systems that drive game execution in OpenRA. The engine is built around a deterministic, component-based architecture where a central game loop orchestrates world simulation, actor behaviors, and synchronized networking.

## Core Engine Overview

OpenRA is centered on a central `Game` class [OpenRA.Game/Game.cs:32-33]() that manages the lifecycle of the application, including the main loop, world state, and network connectivity. The engine separates the high-level orchestration from the specific simulation logic contained within a `World`.

### Code Entity Map: Engine Architecture
The following diagram maps high-level engine concepts to their primary implementing classes in the codebase.

```mermaid
flowchart TD
    subgraph "Orchestration [Game.cs]"
        Game["Game (Static Class)"]
        OrderManager["OrderManager"]
    end

    subgraph "Simulation [World.cs]"
        World["World (Class)"]
        Actor["Actor (Class)"]
        Trait["Trait (Interfaces/Classes)"]
        Activity["Activity (Abstract Class)"]
    end

    subgraph "Networking [Network/]"
        Connection["IConnection (Interface)"]
        Order["Order (Class)"]
        Server["Server (Class)"]
    end

    Game -->|"manages"| OrderManager
    OrderManager -->|"contains"| World
    World -->|"contains"| Actor
    Actor -->|"composed of"| Trait
    Actor -->|"executes"| Activity
    OrderManager -->|"uses"| Connection
    Connection -.->|"syncs"| Order
    Order -.->|"targets"| Actor
```

Sources:
- [OpenRA.Game/Game.cs:32-62]()
- [OpenRA.Game/World.cs:31-57]()
- [OpenRA.Game/Actor.cs:36-55]()
- [OpenRA.Game/Network/OrderManager.cs:22-50]()

## Game Orchestration and Lifecycle
The `Game` class is a static entry point that handles engine initialization, mod loading, and the main execution loop. It manages the transition between different game states, such as the "Shellmap" (the animated background in menus) and active gameplay sessions.

*   **Initialization**: Sets up the `Renderer`, `Sound`, and `ModData` [OpenRA.Game/Game.cs:55-58]().
*   **Game Loop**: Coordinates `LogicTick` (simulation) and `RenderTick` (visuals) [OpenRA.Game/Game.cs:623-770]().
*   **Session Management**: Handles joining servers [OpenRA.Game/Game.cs:66-81]() or loading replays [OpenRA.Game/Game.cs:106-109]().

For details, see [Game Orchestration and Lifecycle](#3.1).

Sources:
- [OpenRA.Game/Game.cs:32-109]()
- [OpenRA.Game/ModData.cs:29-54]()

## Actor-Trait-Activity System
The heart of OpenRA's gameplay logic is a specialized Entity-Component System (ECS). Instead of a deep inheritance hierarchy, game entities (**Actors**) are composed of small, reusable behaviors called **Traits**.

*   **Actors**: The basic unit of the game world (units, buildings, even the world itself) [OpenRA.Game/Actor.cs:36-53]().
*   **Traits**: Components that provide specific functionality, such as `Health`, `Mobile`, or `Attack` [OpenRA.Game/Actor.cs:168-193]().
*   **Activities**: Task-based logic (e.g., "Move to X") that actors execute over time [OpenRA.Game/Actor.cs:61-66]().

For details, see [Actor-Trait-Activity System](#3.2).

Sources:
- [OpenRA.Game/Actor.cs:36-193]()
- [OpenRA.Game/Activities/Activity.cs:19-30]()

## World and Simulation
The `World` class represents a single instance of a game simulation. It maintains the spatial state of the map and coordinates the ticking of all actors and effects.

*   **World Ticking**: The simulation advances in discrete steps (ticks). Each tick, the world updates all actors and traits [OpenRA.Game/World.cs:422-464]().
*   **Spatial Indexing**: The `ActorMap` and `ScreenMap` traits provide efficient ways to find actors in specific cells or screen regions [OpenRA.Game/World.cs:204-205]().
*   **Deterministic Random**: Uses `MersenneTwister` with a synchronized seed to ensure all players in a match calculate the same results [OpenRA.Game/World.cs:199-200]().

For details, see [World and Simulation](#3.3).

Sources:
- [OpenRA.Game/World.cs:31-213]()
- [OpenRA.Game/Map/Map.cs:153-225]()

## Order Processing and Networking
OpenRA uses a deterministic lockstep networking model. Instead of synchronizing the positions of thousands of units, the engine only synchronizes the **Orders** (commands) issued by players.

*   **OrderManager**: Manages the local and network frame numbers, ensuring orders are executed on the correct frame [OpenRA.Game/Network/OrderManager.cs:22-50]().
*   **Deterministic Sync**: If any client's simulation deviates from the host, a "Desync" occurs. Determinism is enforced by only allowing synced code to affect the `World` state [OpenRA.Game/World.cs:162-167]().
*   **Server Logic**: The `Server` class handles client connections, lobby management, and order broadcasting [OpenRA.Game/Server/Server.cs:49-145]().

### Code Entity Map: Order Flow
This diagram tracks how a player command (Order) moves from the UI to the game simulation.

```mermaid
sequenceDiagram
    participant UI as "UI/Input"
    participant OM as "OrderManager"
    participant Conn as "NetworkConnection"
    participant Srv as "Server"
    participant W as "World"

    UI->>OM: IssueOrder(order)
    OM->>Conn: Send(order)
    Conn->>Srv: TCP Packet
    Srv->>Srv: Timestamp Order for Frame X
    Srv->>Conn: Broadcast Order for Frame X
    Conn->>OM: Receive Order
    Note over OM: Wait until LocalFrame == X
    OM->>W: ProcessOrder(order)
    W->>W: Actor Trait Logic executes
```

For details, see [Order Processing and Networking](#3.4).

Sources:
- [OpenRA.Game/Network/Order.cs:19-45]()
- [OpenRA.Game/Network/OrderManager.cs:22-50]()
- [OpenRA.Game/Server/Server.cs:238-305]()
- [OpenRA.Game/Network/UnitOrders.cs:48-51]()

---

